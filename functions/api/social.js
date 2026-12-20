/*
 * Likes and comments for blog posts (Cloudflare Pages only, optional).
 *
 *   GET  /api/social?slug=48-mp            -> { ok, likes, comments: [{ n, t, d }] }   (approved comments only)
 *   POST /api/social  { type:"like", slug }
 *   POST /api/social  { type:"comment", slug, name, text, hp }   -> shown at once if it looks clean, otherwise
 *                                                                    held in the moderation list (/moderate/)
 *
 * Needs one Cloudflare "KV namespace" bound to this project with the variable name SOCIAL
 * (Cloudflare > Workers & Pages > vcshopy > Settings > Bindings > Add > KV namespace). Until that exists the
 * function answers 503 and the blog pages simply do not show the Like / Comment parts (Share always works).
 * Comments that look clean are published straight away; anything suspicious (phone numbers, e-mail addresses,
 * shouting, spam words, ...) waits for you at /moderate/ (see functions/api/social-admin.js), where you can also
 * delete any comment later. To read EVERY comment before it appears, add a plain (non-secret) variable
 * COMMENTS_MODE = manual in Cloudflare. To hold more words, add HOLD_WORDS = word1,word2 (comma separated).
 *
 * Safety:
 *  - only posts that exist on the site can get likes or comments;
 *  - links in comments are refused, suspicious comments are held for you, text is shown as plain text;
 *  - limits per visitor (by a one-way hash of the IP address that is kept for at most an hour): 30 likes and
 *    5 comments per hour; a hidden form field catches most spam robots;
 *  - requests must come from this site itself (Origin check).
 */

export const SLUG_RE = /^[a-z0-9][a-z0-9_-]{0,150}$/i;
const MAX_NAME = 40;
const MAX_TEXT = 600;
const MAX_KEPT = 200; // approved comments kept per post
const PENDING_DAYS = 30;
const LINK_RE = /https?:|www\.|\.(com|net|org|in|xyz|ru|top|info|link|click)\b/i;

// Looks like spam, a scam or shouting? Such comments are held for you instead of being published at once.
const HOLD_RE = /\b(casino|betting|bet365|loan|loans|porn|sex|xxx|viagra|crypto|bitcoin|forex|investment|earn money|work from home|whatsapp me|dm me|telegram me|click here|free gift|lottery)\b/i;
export function looksSuspicious(name, text, extraWords = '') {
  const all = `${name}\n${text}`;
  if (/@/.test(all)) return true; // e-mail addresses and handles
  if (/(\d[\s.()-]?){7,}/.test(all)) return true; // phone numbers
  if (/(.)\1{7,}/u.test(all)) return true; // "aaaaaaaa", "!!!!!!!!"
  if (HOLD_RE.test(all)) return true;
  const letters = text.replace(/[^A-Za-z]/g, '');
  if (letters.length >= 20 && letters.replace(/[^A-Z]/g, '').length / letters.length > 0.7) return true; // SHOUTING
  const lower = all.toLowerCase();
  return String(extraWords)
    .split(',')
    .map((w) => w.trim().toLowerCase())
    .filter((w) => w.length >= 2)
    .some((w) => lower.includes(w));
}

// put a comment on the page (used for clean comments, and by /moderate/ when you approve one)
export async function publish(kv, c) {
  const list = (await kv.get(`ca:${c.slug}`, 'json')) || [];
  list.push({ id: c.id, n: c.n, t: c.t, d: c.d });
  await kv.put(`ca:${c.slug}`, JSON.stringify(list.slice(-MAX_KEPT)));
  const recent = (await kv.get('recent', 'json')) || [];
  recent.unshift({ id: c.id, slug: c.slug, n: c.n, t: c.t, d: c.d });
  await kv.put('recent', JSON.stringify(recent.slice(0, 60)));
}

export const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });

export async function sha(text) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(bytes)].slice(0, 12).map((b) => b.toString(16).padStart(2, '0')).join('');
}

// allow `limit` hits per `ttl` seconds for this key
export async function hit(kv, key, limit, ttl) {
  const n = Number(await kv.get(key)) || 0;
  if (n >= limit) return false;
  await kv.put(key, String(n + 1), { expirationTtl: Math.max(60, ttl) });
  return true;
}

export const sameSite = (request) => {
  const origin = request.headers.get('origin');
  try {
    return !!origin && new URL(origin).host === new URL(request.url).host;
  } catch {
    return false;
  }
};

const clean = (v) =>
  String(v ?? '')
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F\u200B-\u200F\u202A-\u202E\u2066-\u2069]/g, '')
    .replace(/\r\n?/g, '\n')
    .replace(/[ \t]+/g, ' ')
    .replace(/\n{3,}/g, '\n\n')
    .trim();

const seenPosts = new Set();
export async function postExists(request, env, slug) {
  if (!env.ASSETS || seenPosts.has(slug)) return true;
  const res = await env.ASSETS.fetch(new URL(`/blog/${slug}/`, request.url));
  if (res.ok) seenPosts.add(slug);
  return res.ok;
}

async function getHandler({ request, env }) {
  const kv = env.SOCIAL;
  if (!kv) return json({ ok: false, error: 'not-configured' }, 503);
  const slug = new URL(request.url).searchParams.get('slug') || '';
  if (!SLUG_RE.test(slug)) return json({ ok: false, error: 'bad-slug' }, 400);
  const [likes, list] = await Promise.all([kv.get(`likes:${slug}`), kv.get(`ca:${slug}`, 'json')]);
  return json({
    ok: true,
    likes: Number(likes) || 0,
    comments: (Array.isArray(list) ? list : []).map(({ n, t, d }) => ({ n, t, d })),
  });
}

async function postHandler({ request, env }) {
  const kv = env.SOCIAL;
  if (!kv) return json({ ok: false, error: 'not-configured' }, 503);
  if (!sameSite(request)) return json({ ok: false, error: 'forbidden' }, 403);
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'bad-request' }, 400);
  }
  const slug = String(body.slug || '');
  if (!SLUG_RE.test(slug)) return json({ ok: false, error: 'bad-slug' }, 400);
  if (!(await postExists(request, env, slug))) return json({ ok: false, error: 'unknown-post' }, 404);
  const who = await sha(`vcshopy|${request.headers.get('cf-connecting-ip') || 'unknown'}`);

  if (body.type === 'like') {
    if (!(await hit(kv, `rl:like:${who}`, 30, 3600))) return json({ ok: false, error: 'slow-down' }, 429);
    const likes = (Number(await kv.get(`likes:${slug}`)) || 0) + 1;
    await kv.put(`likes:${slug}`, String(likes));
    return json({ ok: true, likes });
  }

  if (body.type === 'comment') {
    if (body.hp) return json({ ok: true, pending: true }); // a robot filled the hidden field: pretend it worked
    const name = clean(body.name).replace(/\n/g, ' ');
    const text = clean(body.text);
    if (name.length < 1 || name.length > MAX_NAME) return json({ ok: false, error: 'name' }, 400);
    if (text.length < 3 || text.length > MAX_TEXT) return json({ ok: false, error: 'text' }, 400);
    if (LINK_RE.test(name) || LINK_RE.test(text)) return json({ ok: false, error: 'links' }, 400);
    if (!(await hit(kv, `rl:c:${who}`, 5, 3600))) return json({ ok: false, error: 'slow-down' }, 429);
    const dupKey = `dup:${await sha(`${slug}|${text}`)}`;
    if (await kv.get(dupKey)) return json({ ok: true, pending: true });
    await kv.put(dupKey, '1', { expirationTtl: 86400 });
    const id = `${Date.now().toString(36)}-${crypto.randomUUID().slice(0, 6)}`;
    const c = { slug, n: name, t: text, d: new Date().toISOString().slice(0, 10) };
    const manual = String(env.COMMENTS_MODE || '').toLowerCase() === 'manual';
    if (!manual && !looksSuspicious(name, text, env.HOLD_WORDS)) {
      await publish(kv, { id, ...c });
      return json({ ok: true, pending: false });
    }
    await kv.put(`cp:${id}`, JSON.stringify(c), { expirationTtl: PENDING_DAYS * 86400 });
    return json({ ok: true, pending: true });
  }

  return json({ ok: false, error: 'bad-request' }, 400);
}

// if the storage itself fails (for example the free daily limit is used up), answer with a clean message instead of a crash
const safe = (fn) => async (ctx) => {
  try {
    return await fn(ctx);
  } catch {
    return json({ ok: false, error: 'storage' }, 503);
  }
};
export const onRequestGet = safe(getHandler);
export const onRequestPost = safe(postHandler);
export { MAX_KEPT };
