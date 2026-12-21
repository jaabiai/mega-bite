#!/usr/bin/env node
'use strict';
/*
 * Adds Flipkart products to the site from nothing but their links.
 *
 * For every link (or product id) it asks the Flipkart Affiliate API for the name, brand, photo and price,
 * saves the photo in public/images/products/, adds the product at the TOP of data/products.json (newest first)
 * and stores the first price in data/prices.json. Your tracking id is added to the link by build.js, as always.
 *
 * Normally it runs as the GitHub Action "Add Flipkart products" (Actions tab > Run workflow). It can also run by hand:
 *
 *   FLIPKART_AFFILIATE_ID=... FLIPKART_AFFILIATE_TOKEN=... node scripts/add-flipkart.js <link> [<link> ...] \
 *       [--category "Kitchen"] [--name "Short name"] [--amazon <link>] [--meesho <link>] [--meesho-price 499] \
 *       [--remove-samples] [--dry-run]
 *
 * To FIND products by name instead (nothing is saved, it only prints the best 10 matches with their product ids):
 *   node scripts/add-flipkart.js --search "k&f concept 67mm nd filter"
 * (several searches can be given at once, separated by "|")
 *
 * With NO links at all, every product in data/products.json that has "pending": true and a Flipkart link is finished
 * in one go (photo and price are added, what was written stays): the usual way to publish many products written by hand.
 *
 * The same options can come from environment variables (used by the GitHub Action):
 *   LINKS, SEARCH, CATEGORY, NAME, AMAZON_LINK, MEESHO_LINK, MEESHO_PRICE, REMOVE_SAMPLES (true/false)
 *
 * The product text (summary / description / highlights) is NOT copied from Flipkart: write it in your own words.
 * Credentials come from environment variables only and are never written to a file or log line.
 */

const fs = require('node:fs');
const path = require('node:path');
const prices = require('../lib/prices.js');
const history = require('../lib/history.js');

const ROOT = path.resolve(__dirname, '..');
const MAX_PRODUCTS = 10;
const MAX_PENDING_RUN = 60; // finishing the products written by hand ("pending") with an empty links box
const UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';

/* ------------------------------------------------------------------ input */

const argv = process.argv.slice(2);
const VALUE_FLAGS = new Set(['category', 'name', 'amazon', 'meesho', 'meesho-price', 'search']);
const flags = new Set();
const values = {};
const positional = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (!a.startsWith('--')) positional.push(a);
  else if (VALUE_FLAGS.has(a.slice(2))) values[a.slice(2)] = argv[++i] || '';
  else flags.add(a.slice(2));
}
const flag = (name) => flags.has(name);
const option = (name) => values[name] || '';
const env = (n) => String(process.env[n] || '').trim();

const input = {
  search: option('search') || env('SEARCH'),
  links: [env('LINKS'), ...positional].filter(Boolean).join(' '),
  category: option('category') || env('CATEGORY'),
  name: option('name') || env('NAME'),
  amazon: option('amazon') || env('AMAZON_LINK'),
  meesho: option('meesho') || env('MEESHO_LINK'),
  meeshoPrice: option('meesho-price') || env('MEESHO_PRICE'),
  removeSamples: flag('remove-samples') || /^(true|yes|1)$/i.test(env('REMOVE_SAMPLES')),
  dry: flag('dry-run'),
};

function readJSON(rel, fallback) {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
  } catch (e) {
    if (fallback !== undefined && e.code === 'ENOENT') return fallback;
    fail(`Could not read ${rel}: ${e.message}`);
  }
}
function fail(msg) {
  console.error(`\n✗ ${msg}\n`);
  writeSummary([`### ✗ Nothing was added`, '', msg]);
  process.exit(1);
}
function writeSummary(lines) {
  if (process.env.GITHUB_STEP_SUMMARY) {
    try {
      fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `${lines.join('\n')}\n`);
    } catch {
      /* the summary is a nicety only */
    }
  }
}

// file names: lower case, at most about 50 characters, cut at a whole word
const slugify = (s) => {
  const full = String(s)
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return full.length <= 50 ? full : full.slice(0, 50).replace(/-[^-]*$/, '') || full.slice(0, 50);
};

/* --------------------------------------------------------------- link helpers */

const FLIPKART_HOST = /(^|\.)flipkart\.com$/i;
const FLIPKART_SHORT = /(^|\.)(fkrt\.(it|cc|to)|dl\.flipkart\.com)$/i;
const AMAZON_SHORT = /(^|\.)(amzn\.(to|in)|a\.co)$/i;
const AMAZON_HOST = /(^|\.)amazon\.[a-z.]+$/i;
const MEESHO_HOST = /(^|\.)meesho\.com$/i;

const hostOf = (u) => {
  try {
    return new URL(u).hostname;
  } catch {
    return '';
  }
};

/** Follows redirects by hand (a few hops) and returns the last URL and, if the page was reached, its text. */
async function follow(url, stop) {
  let cur = url;
  for (let hop = 0; hop < 7; hop++) {
    const res = await fetch(cur, {
      redirect: 'manual',
      headers: { 'user-agent': UA, accept: 'text/html,application/xhtml+xml,*/*;q=0.8' },
      signal: AbortSignal.timeout(15000),
    });
    const loc = res.headers.get('location');
    if (res.status >= 300 && res.status < 400 && loc) {
      cur = new URL(loc, cur).toString();
      if (stop(cur)) return { url: cur, text: '' };
      continue;
    }
    const text = res.ok ? (await res.text()).slice(0, 400000) : '';
    return { url: cur, text };
  }
  return { url: cur, text: '' };
}

function cleanFlipkartLink(url) {
  try {
    const u = new URL(url);
    const pid = u.searchParams.get('pid');
    u.search = '';
    if (pid) u.searchParams.set('pid', pid);
    u.hash = '';
    u.protocol = 'https:';
    return u.toString();
  } catch {
    return url;
  }
}

/**
 * Splits what was typed into Flipkart product ids. Accepts full links, share links (dl.flipkart.com/s/...,
 * fkrt.*), and bare ids (the code after "pid=" in a link).
 * Returns { items: [{ pid, link }], problems: [text] }; link is '' when only an id is known.
 */
async function readFlipkartInput(text) {
  const items = [];
  const problems = [];
  const urls = text.match(/https?:\/\/[^\s,;]+/gi) || [];
  const rest = urls.reduce((t, u) => t.replace(u, ' '), text);

  for (const raw of urls) {
    const url = raw.replace(/[)>\]]+$/, '');
    const host = hostOf(url);
    if (!FLIPKART_HOST.test(host) && !FLIPKART_SHORT.test(host)) {
      problems.push(`${url} — this is not a Flipkart link`);
      continue;
    }
    let pid = prices.flipkartPid(url);
    let link = pid ? cleanFlipkartLink(url) : '';
    if (!pid) {
      try {
        const r = await follow(url, (u) => Boolean(prices.flipkartPid(u)));
        pid = prices.flipkartPid(r.url);
        if (pid) link = cleanFlipkartLink(r.url);
        else {
          const m = r.text.match(/[?&]pid=([A-Z0-9]{8,40})/);
          if (m) pid = m[1];
        }
      } catch {
        /* handled below */
      }
    }
    if (pid) items.push({ pid, link });
    else problems.push(`${url} — could not find the product id in this link. Open the product on the Flipkart website, copy the full link from the address bar (it contains "pid=...") and use that.`);
  }
  for (const m of rest.matchAll(/\b[A-Z0-9]{12,20}\b/g)) {
    if (/\d/.test(m[0])) items.push({ pid: m[0], link: '' });
  }

  const seen = new Set();
  const unique = items.filter((x) => (seen.has(x.pid) ? false : (seen.add(x.pid), true)));
  return { items: unique, problems };
}

/** Amazon link -> https://www.amazon.in/dp/ASIN when the product id can be found; otherwise the link as given. */
async function cleanAmazonLink(link) {
  const host = hostOf(link);
  if (!AMAZON_HOST.test(host) && !AMAZON_SHORT.test(host)) throw new Error('this is not an Amazon link');
  let asin = prices.amazonAsin(link);
  if (!asin && AMAZON_SHORT.test(host)) {
    try {
      const r = await follow(link, (u) => Boolean(prices.amazonAsin(u)));
      asin = prices.amazonAsin(r.url);
    } catch {
      /* keep the link as it is */
    }
  }
  if (asin && (/(^|\.)amazon\.in$/i.test(host) || AMAZON_SHORT.test(host))) return `https://www.amazon.in/dp/${asin}`;
  return link; // other Amazon country sites and unresolved short links stay untouched
}

/* ------------------------------------------------------------ product helpers */

function cleanTitle(t) {
  let s = String(t).replace(/\s+/g, ' ').trim();
  s = s.replace(/\s*\([^)]*\)\s*$/, '').trim(); // "(Black, With USB Cable)" at the end
  if (s.length > 70) {
    s = s.slice(0, 70).replace(/\s+\S*$/, '').replace(/[\s,;:–-]+$/, '');
  }
  return s || String(t).trim();
}

const CATEGORY_RULES = [
  ['Car & Bike', /\b(car|bike|motorcycle|scooter|automotive|vehicle|helmet|tyre|tire|dashcam)\b/i],
  ['Beauty & Hair', /\b(hair|beauty|makeup|skin|trimmer|shaver|straightener|cosmetic|perfume|grooming|facial|lipstick)\b/i],
  ['Kitchen', /\b(kitchen|cookware|chopper|blender|mixer|grinder|cooker|bottle|lunch|tiffin|utensil|knife|kettle|air ?fryer|dinnerware|peeler|cutter|slicer)\b/i],
  ['Kids & Toys', /\b(toy|toys|kids|baby|child|children|puzzle|remote control|rc car)\b/i],
  ['Tools & DIY', /\b(tool|tools|drill|screwdriver|wrench|plier|hammer|multimeter|soldering|repair)\b/i],
  ['Fitness & Sports', /\b(fitness|yoga|gym|sports|dumbbell|exercise|cycling|badminton|cricket|resistance|skipping)\b/i],
  ['Lights & Decor', /\b(light|lights|lamp|led|decor|decoration|candle|fairy|string lights)\b/i],
  ['Travel & Outdoor', /\b(travel|backpack|luggage|camping|trekking|outdoor|trolley|neck pillow)\b/i],
  ['Home & Cleaning', /\b(cleaning|cleaner|mop|vacuum|broom|storage|organizer|organiser|home|furniture|curtain|bedsheet|steamer|iron|brush)\b/i],
  ['Fashion', /\b(fashion|shirt|t-shirt|tshirt|shoe|shoes|sandal|dress|jeans|clothing|footwear|sunglass|sunglasses|wallet|saree|kurta)\b/i],
  ['Tech & Gadgets', /\b(mobile|phone|charger|cable|earphone|earphones|earbuds|headphone|headphones|speaker|watch|smart|bluetooth|power ?bank|laptop|tablet|camera|electronic|electronics|gadget|usb|adapter|tws|neckband|mouse|keyboard)\b/i],
];

function guessCategory(info, allowed) {
  const hay = `${info.categoryPath.join(' ')} ${info.title}`;
  for (const [name, re] of CATEGORY_RULES) {
    if (re.test(hay) && allowed.includes(name)) return name;
  }
  return allowed.includes('More') ? 'More' : '';
}

/** Image urls, best first: about 800px, then bigger/smaller sizes, then the "unknown" (original) one. */
function imageCandidates(images) {
  const px = (k) => {
    const m = k.match(/^(\d+)x(\d+)$/);
    return m ? Number(m[1]) * Number(m[2]) : 0;
  };
  const keys = Object.keys(images);
  const sized = keys.filter((k) => px(k) > 0);
  const target = 800 * 800;
  const good = sized.filter((k) => px(k) >= 600 * 600 && px(k) <= 1400 * 1400).sort((a, b) => Math.abs(px(a) - target) - Math.abs(px(b) - target));
  const small = sized.filter((k) => px(k) < 600 * 600).sort((a, b) => px(b) - px(a));
  const big = sized.filter((k) => px(k) > 1400 * 1400).sort((a, b) => px(a) - px(b));
  const order = [...good, ...keys.filter((k) => !px(k)), ...big, ...small];
  return order.map((k) => images[k].replace(/\{@width\}/g, '800').replace(/\{@height\}/g, '800').replace(/\{@quality\}/g, '80'));
}

const EXT = { 'image/jpeg': 'jpg', 'image/jpg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };

async function downloadImage(urls, baseName) {
  const errors = [];
  for (const raw of urls) {
    for (const url of raw.startsWith('http://') ? [raw.replace(/^http:/, 'https:'), raw] : [raw]) {
      try {
        const res = await fetch(url, {
          headers: { 'user-agent': UA, accept: 'image/jpeg,image/png,image/webp;q=0.9,*/*;q=0.5', referer: 'https://www.flipkart.com/' },
          signal: AbortSignal.timeout(30000),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const type = String(res.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
        const ext = EXT[type];
        if (!ext) throw new Error(`not a usable picture (${type || 'unknown type'})`);
        const buf = Buffer.from(await res.arrayBuffer());
        if (buf.length < 3000) throw new Error('picture is too small');
        if (buf.length > 6 * 1024 * 1024) throw new Error('picture is too big');
        let name = baseName;
        for (let n = 2; fs.existsSync(path.join(ROOT, 'public/images/products', `${name}.${ext}`)); n++) name = `${baseName}-${n}`;
        return { buf, file: `${name}.${ext}`, web: `/images/products/${name}.${ext}` };
      } catch (e) {
        errors.push(`${url.replace(/\?.*$/, '')}: ${e.message}`);
      }
    }
  }
  throw new Error(`the photo could not be downloaded (${errors.slice(0, 2).join('; ')})`);
}

const money = (n) => (n ? `₹${Number(n).toLocaleString('en-IN')}` : 'no price');

/* ------------------------------------------------------------------------ search */

// Prints the best matches of a Flipkart keyword search, to pick product ids from. Saves nothing.
async function runSearch(query, creds, apiOptions) {
  const base = (apiOptions.flipkartApiUrl || 'https://affiliate-api.flipkart.net/affiliate/1.0/product.json').replace(/product\.json$/, 'search.json');
  const res = await fetch(`${base}?query=${encodeURIComponent(query)}&resultCount=10`, {
    headers: { 'Fk-Affiliate-Id': creds.id, 'Fk-Affiliate-Token': creds.token, Accept: 'application/json', 'User-Agent': UA },
    signal: AbortSignal.timeout(30000),
  });
  const text = await res.text();
  if (!res.ok) fail(`The Flipkart search failed: HTTP ${res.status} ${text.slice(0, 200)}`);
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    fail(`The Flipkart search did not return JSON: ${text.slice(0, 200)}`);
  }
  const amount = (v) => (v && typeof v === 'object' ? Number(v.amount) : Number(v)) || 0;
  const found = [];
  const walk = (o) => {
    if (!o || typeof o !== 'object') return;
    if (Array.isArray(o)) return o.forEach(walk);
    const idn = o.productIdentifier && o.productIdentifier.productId;
    const attrs = o.productAttributes || o;
    const pid = idn || o.productId;
    if (typeof pid === 'string' && attrs && attrs.title) {
      const sell = amount(attrs.flipkartSpecialPrice || attrs.specialPrice) || amount(attrs.flipkartSellingPrice || attrs.sellingPrice);
      found.push({ pid, title: String(attrs.title), brand: attrs.productBrand || '', price: sell, mrp: amount(attrs.maximumRetailPrice), inStock: attrs.inStock });
      return;
    }
    Object.values(o).forEach(walk);
  };
  walk(json);
  console.log(`\nFlipkart search: "${query}"`);
  if (!found.length) {
    console.log(`  No products were recognised in the answer. Raw answer (first 2500 characters):\n${text.slice(0, 2500)}\n`);
    return;
  }
  found.forEach((f, i) =>
    console.log(`  ${i + 1}. ${f.pid} | ${money(f.price)}${f.mrp ? ` (MRP ${money(f.mrp)})` : ''} | ${f.inStock === false ? 'OUT OF STOCK | ' : ''}${f.brand ? `${f.brand} | ` : ''}${f.title.slice(0, 150)}`),
  );
  console.log('');
  writeSummary([`### Flipkart search: ${query}`, '', ...found.map((f) => `- \`${f.pid}\` ${money(f.price)} — ${f.title.slice(0, 120)}`)]);
}

/* ------------------------------------------------------------------------ run */

(async () => {
  const site = readJSON('data/site.json', {});
  const products = readJSON('data/products.json');
  if (!Array.isArray(products)) fail('data/products.json must contain a JSON array [ ... ]');
  const priceFile = readJSON('data/prices.json', { items: {} });
  const allowed = Array.isArray(site.categories) ? site.categories.map(String) : [];

  const creds = { id: env('FLIPKART_AFFILIATE_ID'), token: env('FLIPKART_AFFILIATE_TOKEN') };
  if (!creds.id || !creds.token) fail('The secrets FLIPKART_AFFILIATE_ID and FLIPKART_AFFILIATE_TOKEN are missing (GitHub: Settings > Secrets and variables > Actions).');
  const apiOptions = env('FLIPKART_API_URL') ? { flipkartApiUrl: env('FLIPKART_API_URL') } : {};

  if (input.search) {
    // Several searches can be given in one go, separated by "|".
    for (const q of input.search.split('|').map((x) => x.trim()).filter(Boolean)) await runSearch(q, creds, apiOptions);
    return;
  }

  // With nothing in the "links" box, every product that was written by hand with "pending": true and a Flipkart
  // link is finished in one go (photo and price are added). The ids come from the product's own Flipkart link.
  let read;
  let finishPending = false;
  if (!input.links) {
    const waiting = [];
    for (const p of products) {
      if (!p.pending) continue;
      for (const o of Array.isArray(p.offers) ? p.offers : []) {
        const ref = prices.refFor(o);
        if (ref && ref.store === 'flipkart') {
          waiting.push(ref.id);
          break;
        }
      }
    }
    if (!waiting.length) fail('No Flipkart link was given, and no product is waiting for its photo. Paste at least one Flipkart product link (or product id) into the "links" box.');
    finishPending = true;
    read = { items: [...new Set(waiting)].map((pid) => ({ pid, link: '' })), problems: [] };
    console.log(`No links were given: finishing the ${read.items.length} product(s) that wait for their photo ("pending": true).`);
  } else {
    read = await readFlipkartInput(input.links);
  }
  if (!read.items.length) {
    fail(`No Flipkart product could be recognised.\n${read.problems.length ? read.problems.map((p) => `- ${p}`).join('\n') : 'Paste the full link from the Flipkart website or app (Share > Copy link).'}`);
  }
  const limit = finishPending ? MAX_PENDING_RUN : MAX_PRODUCTS;
  if (read.items.length > limit) fail(`That is ${read.items.length} products at once. Please add at most ${limit} per run.`);
  if ((input.amazon || input.meesho || input.meeshoPrice || input.name) && read.items.length !== 1) {
    fail('The extra boxes (name, Amazon link, Meesho link, Meesho price) can only be used when you add ONE Flipkart product. Add the products one by one, or leave those boxes empty.');
  }

  // the optional boxes are checked first, so a typo is reported before anything is downloaded
  let meeshoPrice = null;
  if (input.meesho && (!/^https?:\/\//i.test(input.meesho.trim()) || !MEESHO_HOST.test(hostOf(input.meesho.trim())))) {
    fail('The Meesho link must be a full link from meesho.com (it starts with https://).');
  }
  if (input.meeshoPrice) {
    if (!input.meesho) fail('A Meesho price was given without a Meesho link.');
    meeshoPrice = Number(String(input.meeshoPrice).replace(/[₹,\s]/g, ''));
    if (!(meeshoPrice > 0)) fail('The Meesho price must be a number, for example 499.');
  }
  if (input.amazon && !AMAZON_HOST.test(hostOf(input.amazon.trim())) && !AMAZON_SHORT.test(hostOf(input.amazon.trim()))) {
    fail('The Amazon link must be a full amazon.in link or a short amzn.in / amzn.to link.');
  }

  let category = '';
  const wanted = input.category.trim();
  if (wanted && !/^auto/i.test(wanted)) {
    category = allowed.find((c) => c.toLowerCase() === wanted.toLowerCase()) || '';
    if (!category) fail(`The category "${wanted}" is not in "categories" of data/site.json. Choose one of: ${allowed.join(', ')}.`);
  }

  // products already on the site (so that nothing is added twice)
  const have = new Set();
  const stubs = new Map(); // products written by hand with "pending": true: they only wait for their Flipkart photo
  for (const p of products) for (const o of Array.isArray(p.offers) ? p.offers : []) {
    const ref = prices.refFor(o);
    if (ref && ref.store === 'flipkart') {
      have.add(ref.id);
      if (p.pending) stubs.set(ref.id, p);
    }
  }

  const added = [];
  const completed = [];
  const skipped = [];
  const failed = read.problems.map((p) => ({ what: p.split(' — ')[0], why: p.split(' — ').slice(1).join(' — ') }));
  const newPriceItems = {};
  const now = new Date().toISOString();
  const today = now.slice(0, 10);
  const imageFiles = [];

  for (const { pid, link } of read.items) {
    if (have.has(pid) && !stubs.has(pid)) {
      skipped.push({ what: pid, why: 'this Flipkart product is already on the site' });
      continue;
    }
    try {
      const info = await prices.fetchFlipkartProduct(pid, creds, apiOptions);
      if (!info.title) throw new Error('Flipkart returned no product name');
      if (info.currency !== 'INR') throw new Error(`the price is in ${info.currency}, not INR`);

      const stub = stubs.get(pid);
      if (stub) {
        // finish a product that was written by hand: keep everything written, add the photo (and what is missing)
        const stubTitle = String(stub.title || '').trim() || cleanTitle(info.title);
        const candidates = imageCandidates(info.images);
        if (!candidates.length) throw new Error('Flipkart gave no photo for this product');
        const img = await downloadImage(candidates, slugify(stubTitle) || `flipkart-${pid.toLowerCase()}`);
        stub.title = stubTitle;
        if (!stub.category) stub.category = category || guessCategory(info, allowed);
        if (!stub.brand && info.brand) stub.brand = info.brand;
        stub.images = [img.web, ...(Array.isArray(stub.images) ? stub.images.filter((x) => x && x !== img.web) : [])];
        stub.priceUpdated = today;
        if (!stub.added) stub.added = today; // the home-page slideshow likes new products
        delete stub.pending;
        imageFiles.push(img);
        completed.push({ product: stub, info });
        newPriceItems[`flipkart:${pid}`] = {
          price: info.price,
          currency: 'INR',
          inStock: info.inStock,
          updated: now,
          ...(info.title ? { title: info.title.slice(0, 120) } : {}),
          ...(info.mrp ? { mrp: info.mrp } : {}),
          ...(info.special ? { special: info.special } : {}),
        };
        stubs.delete(pid);
        continue;
      }

      let flipLink = link || cleanFlipkartLink(info.productUrl);
      if (!prices.flipkartPid(flipLink)) flipLink = `https://www.flipkart.com/product/p/item?pid=${pid}`;

      const title = (input.name || cleanTitle(info.title)).trim();
      const cat = category || guessCategory(info, allowed);

      const candidates = imageCandidates(info.images);
      if (!candidates.length) throw new Error('Flipkart gave no photo for this product');
      const img = await downloadImage(candidates, slugify(title) || `flipkart-${pid.toLowerCase()}`);

      const offers = [{ store: 'Flipkart', link: flipLink }];
      if (input.amazon) {
        try {
          offers.push({ store: 'Amazon', link: await cleanAmazonLink(input.amazon.trim()) });
        } catch (e) {
          throw new Error(`Amazon link: ${e.message}`);
        }
      }
      if (input.meesho) {
        const offer = { store: 'Meesho', link: input.meesho.trim() };
        if (meeshoPrice) offer.price = meeshoPrice;
        offers.push(offer);
      }

      const product = { title, category: cat };
      if (info.brand) product.brand = info.brand;
      product.images = [img.web];
      product.priceUpdated = today;
      product.added = today; // the home-page slideshow likes new products
      product.offers = offers;

      imageFiles.push(img);
      added.push({ product, info, cat, guessed: !category, stores: offers.map((o) => o.store) });
      newPriceItems[`flipkart:${pid}`] = {
        price: info.price,
        currency: 'INR',
        inStock: info.inStock,
        updated: now,
        ...(info.title ? { title: info.title.slice(0, 120) } : {}),
        ...(info.mrp ? { mrp: info.mrp } : {}),
        ...(info.special ? { special: info.special } : {}),
      };
      have.add(pid);
    } catch (e) {
      failed.push({ what: pid, why: e.message });
    }
    await new Promise((r) => setTimeout(r, 100));
  }

  /* ---- report ---- */
  const out = [];
  const md = [];
  for (const a of added) {
    const line = `Added "${a.product.title}" — Flipkart ${money(a.info.price)}${a.info.mrp ? ` (MRP ${money(a.info.mrp)})` : ''} — category: ${a.cat || '(none)'}${a.guessed ? ' (guessed)' : ''} — stores: ${a.stores.join(', ')}`;
    out.push(`✓ ${line}`);
    md.push(`- ✅ ${line}`);
    if (a.info.categoryPath.length) out.push(`    Flipkart category: ${a.info.categoryPath.join(' > ')}`);
    if (a.info.keySpecs.length) out.push(`    Key specs (for your own description): ${a.info.keySpecs.join(' | ')}`);
    if (a.info.description) out.push(`    Flipkart description (do not copy, write your own): ${a.info.description.slice(0, 200)}`);
  }
  for (const c of completed) {
    const line = `Finished "${c.product.title}" — photo added, Flipkart ${money(c.info.price)}${c.info.mrp ? ` (MRP ${money(c.info.mrp)})` : ''}`;
    out.push(`✓ ${line}`);
    md.push(`- ✅ ${line}`);
  }
  for (const s of skipped) {
    out.push(`– Skipped ${s.what}: ${s.why}`);
    md.push(`- ⏭️ Skipped \`${s.what}\`: ${s.why}`);
  }
  for (const f of failed) {
    out.push(`✗ ${f.what}: ${f.why}`);
    md.push(`- ❌ \`${f.what}\`: ${f.why}`);
  }
  console.log(`\nAdd Flipkart products\n${out.map((l) => `  ${l}`).join('\n')}`);

  /* ---- save ---- */
  let next = products;
  if (input.removeSamples) {
    next = products.filter((p) => !p.sample);
    out.push(`Removed ${products.length - next.length} sample product(s)`);
    md.push(`- 🧹 Removed ${products.length - next.length} sample product(s)`);
    console.log(`  Removed ${products.length - next.length} sample product(s).`);
  }
  if (added.length || completed.length || (input.removeSamples && next.length !== products.length)) {
    if (input.dry) {
      console.log('  --dry-run: nothing was saved.\n');
    } else {
      fs.mkdirSync(path.join(ROOT, 'public/images/products'), { recursive: true });
      for (const f of imageFiles) fs.writeFileSync(path.join(ROOT, 'public/images/products', f.file), f.buf);
      fs.writeFileSync(path.join(ROOT, 'data/products.json'), `${JSON.stringify([...added.map((a) => a.product), ...next], null, 2)}\n`);
      if (added.length || completed.length) {
        const hist = history.load(path.join(ROOT, 'data/price-history.json'));
        for (const a of [...added, ...completed]) if (a.info.inStock !== false) history.record(hist, `flipkart:${a.info.pid}`, a.info.price, now);
        history.save(path.join(ROOT, 'data/price-history.json'), hist);
        const file = {
          _note: 'Written automatically by scripts/update-prices.js and scripts/add-flipkart.js. Do not edit by hand.',
          updated: now,
          items: { ...((priceFile && priceFile.items) || {}), ...newPriceItems },
        };
        fs.writeFileSync(path.join(ROOT, 'data/prices.json'), `${JSON.stringify(file, null, 2)}\n`);
      }
      console.log('  Saved data/products.json, data/prices.json, data/price-history.json and the photos.\n');
    }
  }

  writeSummary([
    `### Add Flipkart products: ${added.length} added${completed.length ? `, ${completed.length} finished` : ''}${skipped.length ? `, ${skipped.length} skipped` : ''}${failed.length ? `, ${failed.length} problem(s)` : ''}`,
    '',
    ...md,
    '',
    added.length ? 'The site updates by itself in a minute or two. Then send the product names to Claude to write the descriptions.' : completed.length ? 'The site updates by itself in a minute or two.' : '',
  ]);

  if (failed.length) {
    console.error(`✗ ${failed.length} product(s) could not be added. See the messages above.\n`);
    process.exit(1);
  }
})().catch((e) => {
  fail(e && e.message ? e.message : String(e));
});
