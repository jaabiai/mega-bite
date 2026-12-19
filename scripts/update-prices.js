#!/usr/bin/env node
'use strict';
/*
 * Fetches the current Amazon and Flipkart prices and writes them to data/prices.json.
 * build.js then shows them (with the time they were checked).
 *
 *   npm run prices              fetch and save
 *   npm run prices -- --dry-run fetch and print, save nothing
 *
 * Credentials (environment variables; never put them in a file):
 *   AMAZON_CREATORS_CREDENTIAL_ID      Amazon Associates > Tools > Creators API
 *   AMAZON_CREATORS_CREDENTIAL_SECRET
 *   AMAZON_PARTNER_TAG                 optional, defaults to affiliate.amazonTag in data/site.json
 *   FLIPKART_AFFILIATE_ID              Flipkart Affiliate > API > API Token
 *   FLIPKART_AFFILIATE_TOKEN
 *
 * A store without credentials is skipped. A price that cannot be fetched keeps its previous value
 * (and its old time stamp, so build.js stops showing it once it is too old).
 */

const fs = require('node:fs');
const path = require('node:path');
const prices = require('../lib/prices.js');
const history = require('../lib/history.js');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'data/prices.json');
const HIST = path.join(ROOT, 'data/price-history.json');
const DRY = process.argv.includes('--dry-run');

function readJSON(rel, fallback) {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
  } catch (e) {
    if (fallback !== undefined && e.code === 'ENOENT') return fallback;
    console.error(`\n✗ Could not read ${rel}: ${e.message}\n`);
    process.exit(1);
  }
}

const env = (name) => String(process.env[name] || '').trim();
const site = readJSON('data/site.json', {});
const products = readJSON('data/products.json');
if (!Array.isArray(products)) {
  console.error('\n✗ data/products.json must contain a JSON array [ ... ]\n');
  process.exit(1);
}
// Price history is kept for these stores only (data/price-history.json). Amazon is left out on purpose until
// you have checked Amazon's rules on storing prices; add "Amazon" to "prices.historyStores" in data/site.json then.
const histStores = new Set(((site.prices && site.prices.historyStores) || ['Flipkart']).map((s) => String(s).toLowerCase()));
const hist = history.load(HIST);
let histAdded = 0;
const previous = readJSON('data/prices.json', { items: {} });
const before = (previous && previous.items) || {};

/* ---- which offers can be priced automatically? ---- */
const wanted = { amazon: new Set(), flipkart: new Set() };
const unresolved = [];
for (const p of products) {
  for (const o of Array.isArray(p.offers) ? p.offers : []) {
    const ref = prices.refFor(o);
    if (ref) wanted[ref.store].add(ref.id);
    else if (o && o.auto !== false) {
      const link = String(o.link || '');
      const looksAmazon = /amazon\.|amzn\.|a\.co\//i.test(link) || String(o.store || '').toLowerCase() === 'amazon';
      const looksFlipkart = /flipkart|fkrt\./i.test(link) || String(o.store || '').toLowerCase() === 'flipkart';
      if (looksAmazon || looksFlipkart) unresolved.push({ title: p.title, store: looksAmazon ? 'Amazon' : 'Flipkart', link });
    }
  }
}

const creds = {
  amazon: {
    id: env('AMAZON_CREATORS_CREDENTIAL_ID'),
    secret: env('AMAZON_CREATORS_CREDENTIAL_SECRET'),
    partnerTag: env('AMAZON_PARTNER_TAG') || String((site.affiliate && site.affiliate.amazonTag) || '').trim(),
  },
  flipkart: { id: env('FLIPKART_AFFILIATE_ID'), token: env('FLIPKART_AFFILIATE_TOKEN') },
};
const overrides = {
  amazonTokenUrl: env('AMAZON_TOKEN_URL') || undefined,
  amazonApiUrl: env('AMAZON_API_URL') || undefined,
  flipkartApiUrl: env('FLIPKART_API_URL') || undefined,
};
for (const k of Object.keys(overrides)) if (overrides[k] === undefined) delete overrides[k];

(async () => {
  const items = {};
  const now = new Date().toISOString();
  let configured = 0;
  let failedStores = 0;
  const report = [];

  async function run(name, store, ready, why, call) {
    const ids = [...wanted[store]];
    if (!ids.length) return report.push(`${name}: no products with a ${name} link to look up`);
    if (!ready) return report.push(`${name}: skipped (${why}) — ${ids.length} product(s) keep their old price`);
    configured++;
    const r = await call(ids);
    let ok = 0;
    for (const id of ids) {
      const hit = r.found[id];
      if (hit) {
        items[`${store}:${id}`] = { price: hit.price, currency: hit.currency, inStock: hit.inStock, updated: now };
        for (const k of ['title', 'mrp', 'special']) if (hit[k] !== undefined) items[`${store}:${id}`][k] = hit[k];
        if (histStores.has(store) && hit.inStock !== false && history.record(hist, `${store}:${id}`, hit.price, now)) histAdded++;
        if (hit.title) report.push(`   ${id}: ${hit.price === null ? 'no price' : `₹${hit.price}`}${hit.mrp ? ` (MRP ₹${hit.mrp})` : ''}${hit.special ? ` (special ₹${hit.special})` : ''} — ${hit.title}`);
        ok++;
      } else if (before[`${store}:${id}`]) {
        items[`${store}:${id}`] = before[`${store}:${id}`]; // keep the last known value and its old time
      }
    }
    if (ok === 0) failedStores++;
    report.push(`${name}: ${ok} of ${ids.length} price(s) updated${r.errors.length ? `, ${r.errors.length} problem(s)` : ''}`);
    for (const e of r.errors.slice(0, 12)) report.push(`   ! ${e}`);
    if (r.errors.length > 12) report.push(`   ! … and ${r.errors.length - 12} more`);
  }

  await run(
    'Amazon',
    'amazon',
    creds.amazon.id && creds.amazon.secret && creds.amazon.partnerTag,
    'set AMAZON_CREATORS_CREDENTIAL_ID, AMAZON_CREATORS_CREDENTIAL_SECRET and your Amazon tag',
    (ids) => prices.fetchAmazon(ids, creds.amazon, overrides),
  );
  await run(
    'Flipkart',
    'flipkart',
    creds.flipkart.id && creds.flipkart.token,
    'set FLIPKART_AFFILIATE_ID and FLIPKART_AFFILIATE_TOKEN',
    (ids) => prices.fetchFlipkart(ids, creds.flipkart, overrides),
  );

  console.log('\nAutomatic prices');
  for (const line of report) console.log(`  ${line}`);
  if (unresolved.length) {
    console.log(`\n  ${unresolved.length} offer(s) could not be matched to a product id (short links such as amzn.to or fkrt.cc):`);
    for (const x of unresolved.slice(0, 8)) {
      console.log(`   - ${x.title} (${x.store}): add ${x.store === 'Amazon' ? '"asin": "B0XXXXXXXX"' : '"productId": "XXXXXXXXXXXXXXXX"'} to that offer`);
    }
  }

  const changed = Object.keys(items).filter((k) => !before[k] || before[k].price !== items[k].price || before[k].inStock !== items[k].inStock).length;
  console.log(`\n  ${Object.keys(items).length} price(s) in data/prices.json, ${changed} new or changed.`);

  if (histStores.size) console.log(`  Price history: ${histAdded} new point(s) recorded${histAdded ? '' : ' (no price changed and the last point is less than a day old)'}.`);

  if (DRY) console.log('  --dry-run: nothing was saved.\n');
  else if (configured > 0) {
    const file = {
      _note: 'Written automatically by scripts/update-prices.js. Do not edit by hand.',
      updated: now,
      items,
    };
    fs.mkdirSync(path.dirname(OUT), { recursive: true });
    fs.writeFileSync(OUT, `${JSON.stringify(file, null, 2)}\n`);
    if (histAdded) {
      history.trim(hist);
      history.save(HIST, hist);
    }
    console.log(`  Saved data/prices.json${histAdded ? ' and data/price-history.json' : ''}.\n`);
  } else console.log('');

  // Red mark in GitHub Actions when a store we tried failed completely (the others are still saved).
  if (failedStores > 0) {
    console.error(`✗ ${failedStores} store(s) could not be updated at all. Check the credentials and the messages above.\n`);
    process.exit(1);
  }
})().catch((e) => {
  console.error(`\n✗ ${e && e.message ? e.message : e}\n`);
  process.exit(1);
});
