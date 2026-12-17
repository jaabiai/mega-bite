/*
 * Live prices for Cloudflare Pages (optional).
 *
 *   GET /api/prices?ids=amazon:B0XXXXXXXX,flipkart:XXXXXXXXXXXXXXXX
 *   -> { "at": "2026-12-17T10:00:00.000Z", "items": { "amazon:B0XXXXXXXX": { "price": 1199, "inStock": true, "updated": "…" } } }
 *
 * The product page calls this when a visitor opens a product, then shows the price Amazon / Flipkart
 * report at that moment. If this function is not deployed (other hosting, no keys) or fails, the page
 * simply keeps the price that was written into it at build time.
 *
 * Secrets (Cloudflare Pages > Settings > Variables and Secrets, type "Secret"):
 *   AMAZON_CREATORS_CREDENTIAL_ID, AMAZON_CREATORS_CREDENTIAL_SECRET, FLIPKART_AFFILIATE_ID, FLIPKART_AFFILIATE_TOKEN
 * The Amazon tag comes from data/site.json (build.js publishes it in /prices-ids.json).
 *
 * Safety:
 *  - only ids of products that are on the site are answered (list: /prices-ids.json), so nobody can
 *    use this address to burn your Amazon / Flipkart request quota on other products;
 *  - every id is cached for 30 minutes (Amazon allows caching "Offers" for at most 1 hour), so a busy
 *    product costs one API call per 30 minutes, not one per visitor;
 *  - secrets never leave this function.
 */
import prices from '../../lib/prices.js';

const { fetchAmazon, fetchFlipkart } = prices;

const TTL = 1800; // seconds a price is reused
const FAIL_TTL = 120; // seconds before a failed lookup is tried again
const MAX_IDS = 12;
const ID_RE = /^(amazon:[A-Z0-9]{10}|flipkart:[A-Z0-9]{8,40})$/;

let allowed = null; // { amazonTag, ids:Set }
let allowedAt = 0;

async function loadAllowed(request, env) {
  if (allowed && Date.now() - allowedAt < 600000) return allowed;
  const res = await env.ASSETS.fetch(new URL('/prices-ids.json', request.url));
  if (!res.ok) throw new Error('prices-ids.json missing');
  const json = await res.json();
  allowed = { amazonTag: String(json.amazonTag || ''), ids: new Set(json.ids || []) };
  allowedAt = Date.now();
  return allowed;
}

const keyFor = (id) => new Request(`https://prices.cache.invalid/v1/${encodeURIComponent(id)}`);
const json = (body, status = 200, extra = {}) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', ...extra } });

export async function onRequestGet(context) {
  const { request, env } = context;
  const wait = (promise) => context.waitUntil(promise); // keep the context as "this"
  const wanted = [...new Set((new URL(request.url).searchParams.get('ids') || '').split(',').map((s) => s.trim()).filter(Boolean))];
  if (!wanted.length || wanted.length > MAX_IDS || wanted.some((id) => !ID_RE.test(id))) {
    return json({ error: 'bad ids' }, 400);
  }

  let list;
  try {
    list = await loadAllowed(request, env);
  } catch {
    return json({ error: 'not configured' }, 503);
  }
  const ids = wanted.filter((id) => list.ids.has(id));

  const cache = caches.default;
  const items = {};
  const missing = [];
  for (const id of ids) {
    const hit = await cache.match(keyFor(id));
    if (hit) {
      const v = await hit.json();
      if (!v.miss) items[id] = v;
    } else missing.push(id);
  }

  if (missing.length) {
    const options = { retryWaitMs: [800], timeoutMs: 8000, amazonPauseMs: 0, flipkartPauseMs: 0 };
    if (env.AMAZON_TOKEN_URL) options.amazonTokenUrl = env.AMAZON_TOKEN_URL; // for testing only
    if (env.AMAZON_API_URL) options.amazonApiUrl = env.AMAZON_API_URL;
    if (env.FLIPKART_API_URL) options.flipkartApiUrl = env.FLIPKART_API_URL;

    const am = missing.filter((id) => id.startsWith('amazon:')).map((id) => id.slice(7));
    const fk = missing.filter((id) => id.startsWith('flipkart:')).map((id) => id.slice(9));
    const jobs = [];
    if (am.length && env.AMAZON_CREATORS_CREDENTIAL_ID && env.AMAZON_CREATORS_CREDENTIAL_SECRET && list.amazonTag) {
      jobs.push(
        fetchAmazon(am, { id: env.AMAZON_CREATORS_CREDENTIAL_ID, secret: env.AMAZON_CREATORS_CREDENTIAL_SECRET, partnerTag: list.amazonTag }, options).then((r) => ['amazon:', r]),
      );
    }
    if (fk.length && env.FLIPKART_AFFILIATE_ID && env.FLIPKART_AFFILIATE_TOKEN) {
      jobs.push(fetchFlipkart(fk, { id: env.FLIPKART_AFFILIATE_ID, token: env.FLIPKART_AFFILIATE_TOKEN }, options).then((r) => ['flipkart:', r]));
    }
    const now = new Date().toISOString();
    for (const [prefix, r] of await Promise.all(jobs)) {
      for (const e of r.errors) console.log(`prices: ${e}`); // visible in the Cloudflare logs; secrets are already scrubbed
      const asked = (prefix === 'amazon:' ? am : fk).map((x) => prefix + x);
      for (const id of asked) {
        const hit = r.found[id.slice(prefix.length)];
        const body = hit ? { price: hit.price, inStock: hit.inStock, updated: now } : { miss: true };
        if (hit) items[id] = body;
        wait(cache.put(keyFor(id), new Response(JSON.stringify(body), { headers: { 'cache-control': `public, max-age=${hit ? TTL : FAIL_TTL}` } })));
      }
    }
  }

  return json({ at: new Date().toISOString(), items }, 200, { 'cache-control': 'public, max-age=120' });
}

// Every other method (GET is handled above).
export function onRequest() {
  return json({ error: 'method not allowed' }, 405, { allow: 'GET' });
}
