'use strict';
/*
 * Automatic price lookup. No dependencies (uses the built-in fetch of Node 18+).
 *
 *  - Amazon India  -> Amazon Creators API  (the successor of PA-API 5.0)
 *  - Flipkart      -> Flipkart Affiliate API  (product-by-id)
 *
 * Meesho and Shopsy have no public price API, so their prices stay manual.
 *
 * This file only talks to the APIs. scripts/update-prices.js uses it to write data/prices.json,
 * and build.js reads that file. Credentials come from environment variables and are never
 * written to any file or log line.
 */

const DEFAULTS = {
  // India belongs to Amazon's "EU" region (credential version 3.2).
  amazonTokenUrl: 'https://api.amazon.co.uk/auth/o2/token',
  amazonApiUrl: 'https://creatorsapi.amazon/catalog/v1/getItems',
  amazonMarketplace: 'www.amazon.in',
  flipkartApiUrl: 'https://affiliate-api.flipkart.net/affiliate/1.0/product.json',
  timeoutMs: 20000,
  retryWaitMs: [1500, 4000], // waits before retry 1 and 2 (rate limit / server error)
  amazonPauseMs: 1100, // Amazon starts at 1 request per second
  flipkartPauseMs: 80, // Flipkart allows 20 per second
};

/* ----------------------------------------------------------- link -> product id */

// Amazon India, its short links (amzn.to ...), Flipkart and its short links (fkrt.cc ...).
const AMAZON_HOST = /(^|\.)(amazon\.in|amzn\.(to|in)|a\.co)$/i;
const FLIPKART_HOST = /(^|\.)(flipkart\.com|fkrt\.(it|cc|to))$/i;

function hostOf(url) {
  try {
    return new URL(url).hostname;
  } catch {
    return '';
  }
}

const ASIN_IN_PATH = /\/(?:dp|gp\/product|gp\/aw\/d|product|ASIN)\/([A-Z0-9]{10})(?=[/?#]|$)/i;

function amazonAsin(link, override) {
  const given = String(override || '').trim().toUpperCase();
  if (/^[A-Z0-9]{10}$/.test(given)) return given;
  const m = String(link || '').match(ASIN_IN_PATH);
  return m ? m[1].toUpperCase() : '';
}

function flipkartPid(link, override) {
  const given = String(override || '').trim().toUpperCase();
  if (/^[A-Z0-9]{8,40}$/.test(given)) return given;
  const m = String(link || '').match(/[?&]pid=([A-Za-z0-9]{8,40})(?=&|#|$)/);
  return m ? m[1].toUpperCase() : '';
}

/**
 * Which store/product-id does this offer refer to?
 *   offer = { link, store?, asin?, productId?, auto? }
 * Returns { store: 'amazon' | 'flipkart', id, key } or null when the offer cannot be priced
 * automatically (other store, short link without an id, or "auto": false).
 */
function refFor(offer) {
  if (!offer || offer.auto === false) return null;
  const link = String(offer.link || '');
  const host = hostOf(link);
  const named = String(offer.store || '').trim().toLowerCase();
  let store = '';
  if (named === 'amazon' || AMAZON_HOST.test(host)) store = 'amazon';
  else if (named === 'flipkart' || FLIPKART_HOST.test(host)) store = 'flipkart';
  if (!store) return null;
  const id = store === 'amazon' ? amazonAsin(link, offer.asin) : flipkartPid(link, offer.productId);
  return id ? { store, id, key: `${store}:${id}` } : null;
}

/* ----------------------------------------------------------------- HTTP helpers */

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Replace every secret value in a message by *** (secrets must never reach a log). */
function scrubber(secrets) {
  const list = secrets.filter((s) => s && String(s).length >= 4).map(String);
  return (text) => list.reduce((t, s) => t.split(s).join('***'), String(text));
}

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(fetchFn, url, init, cfg, scrub) {
  const waits = cfg.retryWaitMs;
  let last;
  for (let attempt = 0; attempt <= waits.length; attempt++) {
    try {
      const res = await fetchFn(url, { ...init, signal: AbortSignal.timeout(cfg.timeoutMs) });
      const text = await res.text();
      if (res.ok) {
        try {
          return JSON.parse(text);
        } catch {
          throw new ApiError('the answer was not valid JSON', res.status);
        }
      }
      const snippet = scrub(text.replace(/\s+/g, ' ').slice(0, 160));
      last = new ApiError(`HTTP ${res.status}${snippet ? ` — ${snippet}` : ''}`, res.status);
      if (res.status !== 429 && res.status < 500) throw last; // no point retrying a 401/403/404
    } catch (e) {
      if (e instanceof ApiError && e.status && e.status !== 429 && e.status < 500) throw e;
      last = e instanceof ApiError ? e : new ApiError(`network problem: ${scrub(e.message || e)}`, 0);
    }
    if (attempt < waits.length) await sleep(waits[attempt]);
  }
  throw last;
}

const chunk = (list, n) => Array.from({ length: Math.ceil(list.length / n) }, (_, i) => list.slice(i * n, i * n + n));
const num = (v) => {
  const n = Number(v);
  return Number.isFinite(n) && n > 0 ? n : null;
};

/* ----------------------------------------------------------------------- Amazon */

// The login token is valid for an hour, so it is reused (also across requests of a long-running worker).
const tokenMemo = new Map();

async function amazonToken(creds, cfg, fetchFn, scrub) {
  const memoKey = `${cfg.amazonTokenUrl}|${creds.id}`;
  const hit = tokenMemo.get(memoKey);
  if (hit && hit.expires > Date.now()) return hit.token;
  const t = await request(
    fetchFn,
    cfg.amazonTokenUrl,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        grant_type: 'client_credentials',
        client_id: creds.id,
        client_secret: creds.secret,
        scope: 'creatorsapi::default',
      }),
    },
    cfg,
    scrub,
  );
  if (!t.access_token) throw new ApiError('no access_token in the answer', 200);
  const seconds = Number(t.expires_in) > 120 ? Number(t.expires_in) : 3600;
  tokenMemo.set(memoKey, { token: t.access_token, expires: Date.now() + (seconds - 60) * 1000 });
  return t.access_token;
}

/**
 * ids: array of ASINs.
 * Returns { found: { ASIN: { price, currency, inStock } }, errors: [..], fatal: bool }
 */
async function fetchAmazon(ids, creds, options = {}) {
  const cfg = { ...DEFAULTS, ...options };
  const fetchFn = options.fetch || globalThis.fetch;
  const scrub = scrubber([creds.id, creds.secret]);
  const out = { found: {}, errors: [], fatal: false };

  let token;
  try {
    token = await amazonToken(creds, cfg, fetchFn, scrub);
  } catch (e) {
    out.fatal = true;
    out.errors.push(`Amazon login failed: ${e.message}`);
    return out;
  }

  const batches = chunk(ids, 10);
  for (let b = 0; b < batches.length; b++) {
    if (b) await sleep(cfg.amazonPauseMs);
    let json;
    try {
      json = await request(
        fetchFn,
        cfg.amazonApiUrl,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
            'x-marketplace': cfg.amazonMarketplace,
          },
          body: JSON.stringify({
            itemIds: batches[b],
            itemIdType: 'ASIN',
            marketplace: cfg.amazonMarketplace,
            partnerTag: creds.partnerTag,
            resources: ['offersV2.listings.price', 'offersV2.listings.availability'],
          }),
        },
        cfg,
        scrub,
      );
    } catch (e) {
      out.errors.push(`Amazon request for ${batches[b].join(', ')} failed: ${e.message}`);
      if (e.status === 401 || e.status === 403) {
        tokenMemo.clear();
        out.fatal = true;
        break;
      }
      continue;
    }

    // The docs show both spellings of the top-level key.
    const result = json.itemsResult || json.itemResults || {};
    for (const item of result.items || []) {
      const asin = String(item.asin || item.ASIN || '').toUpperCase();
      if (!asin) continue;
      const listings = (item.offersV2 && item.offersV2.listings) || [];
      const withPrice = listings.filter((l) => l && l.price && l.price.money && num(l.price.money.amount));
      const pick = withPrice.find((l) => l.isBuyBoxWinner) || withPrice[0];
      if (!pick) {
        out.found[asin] = { price: null, currency: 'INR', inStock: false }; // no offer = out of stock
        continue;
      }
      const money = pick.price.money;
      const currency = String(money.currency || 'INR').toUpperCase();
      if (currency !== 'INR') {
        out.errors.push(`Amazon ${asin}: price is in ${currency}, not INR — ignored`);
        continue;
      }
      const type = String((pick.availability && pick.availability.type) || '').toUpperCase();
      out.found[asin] = { price: num(money.amount), currency, inStock: type ? !/OUT_OF_STOCK|UNAVAILABLE/.test(type) : true };
    }
    for (const e of json.errors || []) {
      out.errors.push(`Amazon: ${scrub(e.code || '')} ${scrub(e.message || '')}`.trim());
    }
  }
  return out;
}

/* --------------------------------------------------------------------- Flipkart */

function flipkartPrice(json) {
  // Current shape: { productBaseInfoV1: { flipkartSellingPrice: { amount, currency }, inStock, ... } }
  // Older shape:   { productBaseInfo: { productAttributes: { sellingPrice: { amount, currency }, inStock } } }
  const b = json.productBaseInfoV1 || (json.productBaseInfo && (json.productBaseInfo.productAttributes || json.productBaseInfo)) || {};
  // The price shown on the Flipkart page is the lowest of the selling price and the special price
  // ("price after extra offers"), so that is the one we show.
  const positive = (m) => m && num(m.amount) > 0;
  const money =
    [b.flipkartSellingPrice || b.sellingPrice, b.flipkartSpecialPrice].filter(positive).sort((x, y) => num(x.amount) - num(y.amount))[0] || null;
  // title / mrp / special are only kept for checking that the id is the product you meant.
  const other = (m) => (m && num(m.amount) ? num(m.amount) : undefined);
  return {
    price: money ? num(money.amount) : null,
    currency: money ? String(money.currency || 'INR').toUpperCase() : 'INR',
    inStock: b.inStock === undefined || b.inStock === null ? null : Boolean(b.inStock),
    title: typeof b.title === 'string' ? b.title.trim().slice(0, 120) : undefined,
    mrp: other(b.maximumRetailPrice),
    special: other(b.flipkartSpecialPrice),
    known: Boolean(Object.keys(b).length),
  };
}

/**
 * ids: array of Flipkart product ids (the "pid" in a flipkart.com link).
 * Returns { found: { PID: { price, currency, inStock } }, errors: [..], fatal: bool }
 */
async function fetchFlipkart(ids, creds, options = {}) {
  const cfg = { ...DEFAULTS, ...options };
  const fetchFn = options.fetch || globalThis.fetch;
  const scrub = scrubber([creds.id, creds.token]);
  const out = { found: {}, errors: [], fatal: false };

  for (const pid of ids) {
    if (out.fatal) break;
    try {
      const json = await request(
        fetchFn,
        `${cfg.flipkartApiUrl}?id=${encodeURIComponent(pid)}`,
        { headers: { 'Fk-Affiliate-Id': creds.id, 'Fk-Affiliate-Token': creds.token } },
        cfg,
        scrub,
      );
      const r = flipkartPrice(json);
      if (!r.known) {
        out.errors.push(`Flipkart ${pid}: unexpected answer (no product info)`);
      } else if (r.currency !== 'INR') {
        out.errors.push(`Flipkart ${pid}: price is in ${r.currency}, not INR — ignored`);
      } else {
        out.found[pid] = { price: r.price, currency: 'INR', inStock: r.inStock === null ? r.price !== null : r.inStock };
        for (const k of ['title', 'mrp', 'special']) if (r[k] !== undefined) out.found[pid][k] = r[k];
      }
    } catch (e) {
      out.errors.push(`Flipkart ${pid}: ${e.message}`);
      if (e.status === 401 || e.status === 403) out.fatal = true; // wrong/expired token: stop here
    }
    await sleep(cfg.flipkartPauseMs);
  }
  return out;
}

/**
 * "categoryPath" comes as a string that holds a JSON array of { node_id, node_name } (sometimes escaped twice).
 * Returns the node names, e.g. ["Home & Kitchen", "Kitchen Tools"]; [] when it cannot be read.
 */
function parseCategoryPath(raw) {
  let v = raw;
  for (let i = 0; i < 2 && typeof v === 'string'; i++) {
    try {
      v = JSON.parse(v);
    } catch {
      break;
    }
  }
  if (!Array.isArray(v)) return typeof v === 'string' && v.trim() ? [v.trim()] : [];
  return v.map((n) => (n && typeof n === 'object' ? n.node_name : n)).filter((s) => typeof s === 'string' && s.trim()).map((s) => s.trim());
}

/**
 * Everything the Flipkart product API tells about one product (used when ADDING a product).
 * Throws an Error with a readable message when the product cannot be read.
 * Returns { pid, title, brand, description, images: { '800x800': url, ... }, productUrl, categoryPath: [..],
 *           price, mrp, special, inStock, keySpecs: [..] }
 */
async function fetchFlipkartProduct(pid, creds, options = {}) {
  const cfg = { ...DEFAULTS, ...options };
  const fetchFn = options.fetch || globalThis.fetch;
  const scrub = scrubber([creds.id, creds.token]);
  const json = await request(
    fetchFn,
    `${cfg.flipkartApiUrl}?id=${encodeURIComponent(pid)}`,
    { headers: { 'Fk-Affiliate-Id': creds.id, 'Fk-Affiliate-Token': creds.token } },
    cfg,
    scrub,
  );
  const b = json.productBaseInfoV1 || {};
  if (!Object.keys(b).length) throw new ApiError('Flipkart did not return any product information for this id', 200);
  const r = flipkartPrice(json);
  const images = {};
  for (const [k, v] of Object.entries(b.imageUrls && typeof b.imageUrls === 'object' ? b.imageUrls : {})) {
    if (typeof v === 'string' && /^https?:\/\//i.test(v)) images[k] = v;
  }
  const specs = json.categorySpecificInfoV1 && Array.isArray(json.categorySpecificInfoV1.keySpecs) ? json.categorySpecificInfoV1.keySpecs : [];
  return {
    pid,
    title: String(b.title || '').replace(/\s+/g, ' ').trim(),
    brand: String(b.productBrand || '').trim(),
    description: String(b.productDescription || '').trim(),
    images,
    productUrl: String(b.productUrl || '').trim(),
    categoryPath: parseCategoryPath(b.categoryPath),
    price: r.price,
    currency: r.currency,
    mrp: r.mrp,
    special: r.special,
    inStock: r.inStock === null ? r.price !== null : r.inStock,
    keySpecs: specs.filter((s) => typeof s === 'string').map((s) => s.trim()).filter(Boolean).slice(0, 8),
  };
}

module.exports = { DEFAULTS, amazonAsin, flipkartPid, refFor, fetchAmazon, fetchFlipkart, fetchFlipkartProduct, parseCategoryPath, scrubber };
