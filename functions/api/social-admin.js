/*
 * Moderation for blog comments (Cloudflare Pages only). Used by the page /moderate/.
 *
 *   GET  /api/social-admin                         -> { ok, pending: [...], recent: [...] }
 *   POST /api/social-admin { action:"approve", id }  -> the comment now shows under the post
 *   POST /api/social-admin { action:"delete", id }   -> removes a waiting or an approved comment
 *
 * Needs the KV binding SOCIAL (see social.js) and a Secret called ADMIN_TOKEN (at least 12 characters, a long
 * password you make up yourself; Cloudflare > Settings > Variables and Secrets > type "Secret").
 * Every request must carry that password. Wrong guesses are limited, and nothing is shown without it.
 */
import { sha, hit, sameSite, MAX_KEPT } from './social.js';

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });

function same(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function guard(request, env) {
  const kv = env.SOCIAL;
  if (!kv) return json({ ok: false, error: 'not-configured' }, 503);
  const secret = String(env.ADMIN_TOKEN || '');
  if (secret.length < 12) return json({ ok: false, error: 'no-token' }, 503);
  const who = await sha(`vcshopy|${request.headers.get('cf-connecting-ip') || 'unknown'}`);
  const header = request.headers.get('authorization') || '';
  const given = header.startsWith('Bearer ') ? header.slice(7) : '';
  if (!same(given, secret)) {
    if (!(await hit(kv, `rl:admin:${who}`, 20, 900))) return json({ ok: false, error: 'slow-down' }, 429);
    return json({ ok: false, error: 'wrong-token' }, 401);
  }
  return null;
}

async function getHandler({ request, env }) {
  const denied = await guard(request, env);
  if (denied) return denied;
  const kv = env.SOCIAL;
  const listed = await kv.list({ prefix: 'cp:', limit: 100 });
  const pending = (
    await Promise.all(
      listed.keys.map(async (k) => {
        const v = await kv.get(k.name, 'json');
        return v ? { id: k.name.slice(3), ...v } : null;
      }),
    )
  ).filter(Boolean);
  const recent = (await kv.get('recent', 'json')) || [];
  return json({ ok: true, pending, recent });
}

async function postHandler({ request, env }) {
  if (!sameSite(request)) return json({ ok: false, error: 'forbidden' }, 403);
  const denied = await guard(request, env);
  if (denied) return denied;
  const kv = env.SOCIAL;
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'bad-request' }, 400);
  }
  const id = String(body.id || '');
  if (!/^[a-z0-9-]{4,40}$/i.test(id)) return json({ ok: false, error: 'bad-id' }, 400);

  if (body.action === 'approve') {
    const c = await kv.get(`cp:${id}`, 'json');
    if (!c) return json({ ok: false, error: 'not-found' }, 404);
    const list = (await kv.get(`ca:${c.slug}`, 'json')) || [];
    list.push({ id, n: c.n, t: c.t, d: c.d });
    await kv.put(`ca:${c.slug}`, JSON.stringify(list.slice(-MAX_KEPT)));
    const recent = (await kv.get('recent', 'json')) || [];
    recent.unshift({ id, slug: c.slug, n: c.n, t: c.t, d: c.d });
    await kv.put('recent', JSON.stringify(recent.slice(0, 60)));
    await kv.delete(`cp:${id}`);
    return json({ ok: true });
  }

  if (body.action === 'delete') {
    if (await kv.get(`cp:${id}`)) {
      await kv.delete(`cp:${id}`);
      return json({ ok: true });
    }
    const recent = (await kv.get('recent', 'json')) || [];
    const hitItem = recent.find((r) => r.id === id);
    if (!hitItem) return json({ ok: false, error: 'not-found' }, 404);
    const list = ((await kv.get(`ca:${hitItem.slug}`, 'json')) || []).filter((c) => c.id !== id);
    await kv.put(`ca:${hitItem.slug}`, JSON.stringify(list));
    await kv.put('recent', JSON.stringify(recent.filter((r) => r.id !== id)));
    return json({ ok: true });
  }

  return json({ ok: false, error: 'bad-request' }, 400);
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
