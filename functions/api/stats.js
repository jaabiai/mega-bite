/*
 * Anonymous site statistics (Cloudflare Pages only, optional). The page /stats/ shows them.
 *
 *   POST /api/stats { k, ... }   one small event from the browser (src/stats.js): a page view, a product opened,
 *                                a "Buy now" click, a search, ...  Only counters go up; nothing about the visitor is kept.
 *   GET  /api/stats?days=60      (needs the ADMIN_TOKEN password) -> { ok, today, since, rows: [[day, kind, key, n], ...] }
 *
 * Needs one Cloudflare D1 database bound to this project with the variable name STATS
 * (Cloudflare > Storage & Databases > D1 > Create, then Workers & Pages > vcshopy > Settings > Bindings > Add > D1 database).
 * The two tables are created by this file the first time it runs, so nothing has to be typed anywhere.
 * Until the binding exists the function answers 503 and src/stats.js simply stops sending.
 * Reading the numbers needs the same ADMIN_TOKEN Secret that /moderate/ uses.
 *
 * What is counted (per day, India time): kind -> key
 *   pv      page path                     visit   "all"   (a visit = someone arriving from outside the site, or directly)
 *   sec     shop | blog | lyrics          src     where the visit came from (google, youtube, instagram, direct, ...)
 *   dev     iPhone/iPad | Android | Computer | Other
 *   cty     country code                  reg     state (India only)       hr   hour of the day, 00-23
 *   open    product slug                  buy     "slug|store" ("Buy now" clicks)
 *   out     "page|host" (a link in a post that leaves the site)
 *   cart / wish   product slug            q       "scope|search words"
 *
 * Privacy: no cookies, no IDs, no IP address is stored, so there is nothing that points to a person. Visitors whose browser
 * sends Do Not Track or Global Privacy Control are not counted at all. Robots are ignored.
 * Cost: one visit is about 8 small writes, later pages of the same visit 2. The free D1 plan allows 100,000 writes a day.
 */
import { json, sameSite, sha } from './social.js';

const IST = 5.5 * 3600 * 1000;
const BOT_RE = /bot|crawl|spider|slurp|preview|facebookexternalhit|lighthouse|headless|pingdom|uptime|monitor|curl|wget|python|node-fetch/i;
const SECTIONS = new Set(['shop', 'blog', 'lyrics']);
const PATH_RE = /^\/[A-Za-z0-9_\-./]{0,119}$/;
const SLUG_RE = /^[a-z0-9][a-z0-9_-]{0,100}$/i;
const HOST_RE = /^[a-z0-9][a-z0-9.-]{2,59}$/i;
const STORE_RE = /^[a-z0-9][a-z0-9 .&_-]{0,29}$/i;
const SRC_RE = /^[a-z0-9][a-z0-9.-]{0,39}$/;
const KEEP_DAYS = 400;

const istNow = () => new Date(Date.now() + IST);
const dayOf = (offset = 0) => new Date(Date.now() + IST - offset * 86400000).toISOString().slice(0, 10);

let ready = null;
function setup(db) {
  if (!ready) {
    ready = db
      .batch([
        db.prepare('CREATE TABLE IF NOT EXISTS c (d TEXT NOT NULL, k TEXT NOT NULL, x TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (d, k, x))'),
        db.prepare('CREATE TABLE IF NOT EXISTS rl (x TEXT PRIMARY KEY, n INTEGER NOT NULL, t INTEGER NOT NULL)'),
      ])
      .catch((e) => {
        ready = null;
        throw e;
      });
  }
  return ready;
}

const deviceOf = (ua) =>
  /iPhone|iPad|iPod/i.test(ua) ? 'iPhone/iPad' : /Android/i.test(ua) ? 'Android' : /Windows|Macintosh|Linux|CrOS/i.test(ua) ? 'Computer' : 'Other';

const text = (v, max) =>
  String(v ?? '')
    .replace(/[\u0000-\u001F\u007F\u200B-\u200F\u202A-\u202E\u2066-\u2069]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, max);

// what to add for one event: a list of [kind, key]
function increments(b, request) {
  const out = [];
  const add = (k, x) => out.push([k, x]);
  switch (b.k) {
    case 'pv': {
      const p = String(b.p || '');
      if (!PATH_RE.test(p)) return null;
      add('pv', p);
      add('sec', SECTIONS.has(b.s) ? b.s : 'other');
      if (b.v) {
        add('visit', 'all');
        const src = String(b.r || 'direct').toLowerCase();
        add('src', SRC_RE.test(src) ? src : 'other');
        add('dev', deviceOf(request.headers.get('user-agent') || ''));
        const cf = request.cf || {};
        const cc = /^[A-Za-z]{2}$/.test(cf.country || '') ? cf.country.toUpperCase() : 'unknown';
        add('cty', cc);
        if (cc === 'IN' && cf.region) add('reg', text(cf.region, 40));
        add('hr', String(istNow().getUTCHours()).padStart(2, '0'));
      }
      return out;
    }
    case 'open':
    case 'cart':
    case 'wish': {
      const slug = String(b.slug || '');
      if (!SLUG_RE.test(slug)) return null;
      add(b.k, slug);
      return out;
    }
    case 'buy': {
      const slug = String(b.slug || '');
      const store = text(b.store, 30).toLowerCase();
      if (!SLUG_RE.test(slug) || !STORE_RE.test(store)) return null;
      add('buy', `${slug}|${store}`);
      return out;
    }
    case 'out': {
      const p = String(b.p || '');
      const h = String(b.h || '').toLowerCase().replace(/^www\./, '');
      if (!PATH_RE.test(p) || !HOST_RE.test(h)) return null;
      add('out', `${p}|${h}`);
      return out;
    }
    case 'q': {
      const scope = ['shop', 'blog', 'lyrics'].includes(b.sc) ? b.sc : 'shop';
      const t = text(b.t, 40).toLowerCase();
      if (t.length < 2 || /@|https?:|www\./.test(t) || (t.match(/\d/g) || []).length > 5) return null; // nothing that looks personal
      add('q', `${scope}|${t}`);
      return out;
    }
    default:
      return null;
  }
}

async function postHandler({ request, env }) {
  const db = env.STATS;
  if (!db) return json({ ok: false, error: 'not-configured' }, 503);
  if (!sameSite(request)) return json({ ok: false, error: 'forbidden' }, 403);
  if (BOT_RE.test(request.headers.get('user-agent') || '')) return json({ ok: true, counted: false });
  let body;
  try {
    body = JSON.parse(await request.text());
  } catch {
    return json({ ok: false, error: 'bad-request' }, 400);
  }
  const list = body && typeof body === 'object' ? increments(body, request) : null;
  if (!list) return json({ ok: false, error: 'bad-event' }, 400);
  await setup(db);
  const day = dayOf();
  const up = db.prepare('INSERT INTO c (d, k, x, n) VALUES (?1, ?2, ?3, 1) ON CONFLICT (d, k, x) DO UPDATE SET n = n + 1');
  const stmts = list.map(([k, x]) => up.bind(day, k, x));
  if (Math.random() < 0.01) stmts.push(db.prepare('DELETE FROM c WHERE d < ?1').bind(dayOf(KEEP_DAYS)));
  await db.batch(stmts);
  return json({ ok: true, counted: true });
}

function same(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function getHandler({ request, env }) {
  const db = env.STATS;
  if (!db) return json({ ok: false, error: 'not-configured' }, 503);
  const secret = String(env.ADMIN_TOKEN || '');
  if (secret.length < 12) return json({ ok: false, error: 'no-token' }, 503);
  await setup(db);
  const header = request.headers.get('authorization') || '';
  const given = header.startsWith('Bearer ') ? header.slice(7) : '';
  if (!same(given, secret)) {
    // 20 wrong passwords per 15 minutes from the same place, then it is closed for a while
    const who = await sha(`vcshopy-stats|${request.headers.get('cf-connecting-ip') || 'unknown'}`);
    const now = Math.floor(Date.now() / 1000);
    const row = await db.prepare('SELECT n, t FROM rl WHERE x = ?1').bind(who).first();
    const n = row && row.t > now ? row.n : 0;
    if (n >= 20) return json({ ok: false, error: 'slow-down' }, 429);
    await db.prepare('INSERT INTO rl (x, n, t) VALUES (?1, 1, ?2) ON CONFLICT (x) DO UPDATE SET n = ?3, t = ?2').bind(who, now + 900, n + 1).run();
    return json({ ok: false, error: 'wrong-token' }, 401);
  }
  const days = Math.min(Math.max(parseInt(new URL(request.url).searchParams.get('days'), 10) || 60, 1), 120);
  const since = dayOf(days - 1);
  const res = await db.prepare('SELECT d, k, x, n FROM c WHERE d >= ?1 ORDER BY d').bind(since).all();
  const first = await db.prepare('SELECT MIN(d) AS m FROM c').first();
  return json({ ok: true, today: dayOf(), since, first: (first && first.m) || '', rows: (res.results || []).map((r) => [r.d, r.k, r.x, r.n]) });
}

const safe = (fn) => async (ctx) => {
  try {
    return await fn(ctx);
  } catch {
    return json({ ok: false, error: 'storage' }, 503);
  }
};
export const onRequestGet = safe(getHandler);
export const onRequestPost = safe(postHandler);
