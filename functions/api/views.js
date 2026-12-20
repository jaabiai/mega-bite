/*
 * "Trending" for the blog (Cloudflare Pages only, optional; uses the same KV binding SOCIAL as social.js).
 *
 *   POST /api/views { slug }   -> counts one visit to that post (the post page sends it once a day per visitor,
 *                                 after the page has been open for a few seconds)
 *   GET  /api/views            -> { ok, top: [{ slug, score }] }  the posts most read over the last 7 days
 *
 * The blog's cover slideshow asks the GET once per visit and swaps the trending posts in (src/app.js).
 * Without the KV binding the answer is 503 and the slideshow simply keeps its stand-ins ("Featured").
 *
 * Nothing about the visitor is stored: only "post X was opened N times on day D". Counts are kept for 9 days.
 *
 * Free-plan safety: KV allows 1,000 writes a day, and likes and comments need some of them too. So counting stops
 * being exact after 500 writes in a day (then only 1 visit in 5 is written, counted five times) and stops
 * completely after 750. For "which post is more popular" that is plenty.
 */
import { json, sameSite, SLUG_RE, postExists } from './social.js';

const FULL_UNTIL = 500;
const STOP_AT = 750;
const SAMPLE = 5;
const KEEP_DAYS = 9;
const WEIGHTS = [1, 0.85, 0.7, 0.55, 0.4, 0.3, 0.2]; // today counts most, a week ago least
const MIN_SCORE = 3; // a post needs a few real visits before it is called trending
const BOT_RE = /bot|crawl|spider|slurp|preview|facebookexternalhit|lighthouse|headless/i;

const dayKey = (offset = 0) => `vw:${new Date(Date.now() - offset * 86400000).toISOString().slice(0, 10)}`;

async function postHandler({ request, env }) {
  const kv = env.SOCIAL;
  if (!kv) return json({ ok: false, error: 'not-configured' }, 503);
  if (!sameSite(request)) return json({ ok: false, error: 'forbidden' }, 403);
  if (BOT_RE.test(request.headers.get('user-agent') || '')) return json({ ok: true, counted: false });
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'bad-request' }, 400);
  }
  const slug = String(body.slug || '');
  if (!SLUG_RE.test(slug)) return json({ ok: false, error: 'bad-slug' }, 400);
  if (!(await postExists(request, env, slug))) return json({ ok: false, error: 'unknown-post' }, 404);

  const key = dayKey();
  const day = (await kv.get(key, 'json')) || { n: 0, p: {} };
  if (day.n >= STOP_AT) return json({ ok: true, counted: false });
  let add = 1;
  if (day.n >= FULL_UNTIL) {
    if (Math.random() * SAMPLE >= 1) return json({ ok: true, counted: false });
    add = SAMPLE;
  }
  day.n += 1; // n counts the writes used today, not the visits
  day.p[slug] = (day.p[slug] || 0) + add;
  await kv.put(key, JSON.stringify(day), { expirationTtl: KEEP_DAYS * 86400 });
  return json({ ok: true, counted: true });
}

async function getHandler({ request, env }) {
  const kv = env.SOCIAL;
  if (!kv) return json({ ok: false, error: 'not-configured' }, 503);
  // the answer is kept for 10 minutes, so a busy day costs only a handful of storage reads
  const cache = typeof caches !== 'undefined' ? caches.default : null;
  const cacheKey = new Request(new URL('/api/views', request.url).toString());
  if (cache) {
    const cached = await cache.match(cacheKey);
    if (cached) return cached;
  }
  const days = await Promise.all(WEIGHTS.map((_, i) => kv.get(dayKey(i), 'json')));
  const score = new Map();
  days.forEach((d, i) => {
    for (const [slug, n] of Object.entries((d && d.p) || {})) score.set(slug, (score.get(slug) || 0) + n * WEIGHTS[i]);
  });
  const top = [...score.entries()]
    .filter(([, v]) => v >= MIN_SCORE)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([slug, v]) => ({ slug, score: Math.round(v * 10) / 10 }));
  const res = new Response(JSON.stringify({ ok: true, top }), {
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=600' },
  });
  if (cache) await cache.put(cacheKey, res.clone());
  return res;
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
