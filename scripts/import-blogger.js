#!/usr/bin/env node
'use strict';
/*
 * Copies the posts of a Blogger blog into this site's blog (content/posts/*.md) together with their pictures
 * (public/images/blog/). Nothing is changed or deleted on Blogger.
 *
 *   npm run import-blogger -- https://yourblog.blogspot.com
 *   npm run import-blogger -- https://yourblog.blogspot.com --label "App Review"   only posts with that label
 *   npm run import-blogger -- https://yourblog.blogspot.com --dry-run              show what would happen
 *   npm run import-blogger -- https://yourblog.blogspot.com --overwrite            replace posts imported before
 *
 * In GitHub: Actions > "Import Blogger posts" > Run workflow (the same inputs as environment variables:
 * BLOG_URL, LABEL, OVERWRITE, DRY_RUN, LIMIT).
 *
 * It reads Blogger's public feed, so the blog must be public and Blogger > Settings > "Allow blog feed" must be "Full".
 * Posts that were imported before (same "source:" address) are skipped unless --overwrite is given.
 */

const fs = require('node:fs');
const path = require('node:path');
const { htmlToMarkdown, plainText, slugFromUrl, readEntry } = require('../lib/blogger.js');

const ROOT = path.resolve(__dirname, '..');
const POSTS = path.join(ROOT, 'content/posts');
const IMAGES = path.join(ROOT, 'public/images/blog');
const MAX_IMAGE_BYTES = 8 * 1024 * 1024;
const UA = 'Mozilla/5.0 (compatible; blog-importer)';

/* ---- options ---- */
const argv = process.argv.slice(2);
const flag = (n) => argv.includes(`--${n}`);
const opt = (n) => {
  const i = argv.indexOf(`--${n}`);
  return i >= 0 && argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[i + 1] : '';
};
const truthy = (v) => /^(1|true|yes|on)$/i.test(String(v || '').trim());
const rawUrl = (argv.find((a) => !a.startsWith('--') && a !== opt('label') && a !== opt('limit')) || process.env.BLOG_URL || '').trim();
const LABEL = (opt('label') || process.env.LABEL || '').trim();
const OVERWRITE = flag('overwrite') || truthy(process.env.OVERWRITE);
const DRY = flag('dry-run') || truthy(process.env.DRY_RUN);
const LIMIT = parseInt(opt('limit') || process.env.LIMIT || '0', 10) || 0;
const PAGE = 100;

const summary = [];
const say = (line = '') => {
  console.log(line);
  summary.push(line);
};
const fail = (msg) => {
  console.error(`\n✗ ${msg}\n`);
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `### ✗ ${msg}\n`);
  process.exit(1);
};

if (!rawUrl) fail('Give the address of the Blogger blog, for example: npm run import-blogger -- https://yourblog.blogspot.com');
let origin;
try {
  origin = new URL(/^https?:\/\//i.test(rawUrl) ? rawUrl : `https://${rawUrl}`).origin.replace(/^http:/, 'https:');
} catch {
  fail(`"${rawUrl}" is not a web address.`);
}
const blogHost = new URL(origin).hostname.toLowerCase();
const blogspotName = (h) => (h.match(/^([a-z0-9-]+)\.blogspot\./) || [])[1] || '';

/* ---- network ---- */
async function get(url, tries = 3) {
  let last;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url, { headers: { 'user-agent': UA, accept: '*/*' }, signal: AbortSignal.timeout(40000), redirect: 'follow' });
      if (res.ok) return res;
      last = Object.assign(new Error(`HTTP ${res.status}`), { status: res.status });
      if (res.status === 404 || res.status === 403 || res.status === 410) break;
    } catch (e) {
      last = e;
    }
    await new Promise((r) => setTimeout(r, 1200 * (i + 1)));
  }
  throw last;
}

async function readFeed() {
  const base = `${origin}/feeds/posts/default${LABEL ? `/-/${encodeURIComponent(LABEL)}` : ''}`;
  const out = [];
  let total = Infinity;
  for (let start = 1; start <= total; start += PAGE) {
    let json;
    try {
      json = await (await get(`${base}?alt=json&orderby=published&max-results=${PAGE}&start-index=${start}`)).json();
    } catch (e) {
      if (!out.length) {
        fail(
          `Could not read the blog feed at ${origin} (${e.message}). Check the address, and that the blog is public. ` +
            'On a custom domain use that domain. If the blog is private, make it public while importing.',
        );
      }
      say(`! Stopped early: ${e.message}`);
      break;
    }
    const feed = json.feed || {};
    total = parseInt((feed['openSearch$totalResults'] || {}).$t || '0', 10);
    const entries = feed.entry || [];
    out.push(...entries.map(readEntry));
    if (!entries.length || (LIMIT && out.length >= LIMIT)) break;
  }
  return LIMIT ? out.slice(0, LIMIT) : out;
}

/* ---- existing posts ---- */
function existingPosts() {
  const bySource = new Map();
  const names = new Set();
  if (fs.existsSync(POSTS)) {
    for (const f of fs.readdirSync(POSTS).filter((x) => x.endsWith('.md'))) {
      names.add(f.replace(/\.md$/, ''));
      const head = fs.readFileSync(path.join(POSTS, f), 'utf8').slice(0, 2000);
      const m = head.match(/^source:\s*(.+)$/m);
      if (m) bySource.set(normalizeSource(m[1].trim()), f.replace(/\.md$/, ''));
    }
  }
  return { bySource, names };
}

// the same post can be reached as x.blogspot.com, x.blogspot.in ... and with ?m=1; compare only the path
function normalizeSource(u) {
  try {
    const x = new URL(u);
    return `${blogspotName(x.hostname) || x.hostname.toLowerCase()}${x.pathname.replace(/\/+$/, '')}`;
  } catch {
    return String(u);
  }
}

/* ---- pictures ---- */
const EXT = { 'image/jpeg': 'jpg', 'image/jpg': 'jpg', 'image/png': 'png', 'image/webp': 'webp', 'image/gif': 'gif', 'image/avif': 'avif', 'image/svg+xml': 'svg' };

async function download(url, file) {
  const res = await get(url, 2);
  const type = String(res.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
  const ext = EXT[type];
  if (!ext) throw new Error(`not a picture (${type || 'unknown type'})`);
  const buf = Buffer.from(await res.arrayBuffer());
  if (buf.length > MAX_IMAGE_BYTES) throw new Error(`too big (${(buf.length / 1048576).toFixed(1)} MB)`);
  const name = `${file}.${ext}`;
  fs.mkdirSync(IMAGES, { recursive: true });
  fs.writeFileSync(path.join(IMAGES, name), buf);
  return `/images/blog/${name}`;
}

/* ---- writing ---- */
const oneLine = (s) => String(s || '').replace(/\s+/g, ' ').trim();
const fmValue = (s) => {
  const v = oneLine(s);
  return /^["']|["']$/.test(v) ? `"${v}"` : v; // the site strips one pair of quotes, this keeps a title that starts or ends with one
};

function frontMatter(p) {
  const lines = ['---', `title: ${fmValue(p.title)}`, `date: ${p.date}`];
  if (p.description) lines.push(`description: ${fmValue(p.description)}`);
  if (p.image) lines.push(`image: ${p.image}`);
  if (p.labels.length) lines.push(`labels: ${p.labels.map((l) => oneLine(l).replace(/,/g, ' ')).join(', ')}`);
  lines.push(`source: ${p.source}`, '---');
  return lines.join('\n');
}

/* ---- main ---- */
(async () => {
  say(`Reading ${origin}${LABEL ? ` (label: ${LABEL})` : ''} …`);
  const entries = (await readFeed()).filter((e) => e.url && (e.title || e.html));
  if (!entries.length) fail('The blog feed has no published posts (or none with that label).');
  const short = entries.filter((e) => !e.hasFullContent).length;
  if (short) {
    fail(
      `Blogger only shares a short summary of ${short} post(s). In Blogger open Settings > Site feed > "Allow blog feed" and choose "Full", ` +
        'save, run this again (you can change it back afterwards).',
    );
  }

  const { bySource, names } = existingPosts();
  const used = new Set(names);

  // decide every post's slug first, so links between the posts can point to the new addresses
  const plan = [];
  const pathToSlug = new Map();
  for (const e of entries) {
    const key = normalizeSource(e.url);
    const known = bySource.get(key);
    let slug = known;
    if (!slug) {
      const base = slugFromUrl(e.url, `post-${String(e.id).slice(-6)}`);
      slug = base;
      for (let n = 2; used.has(slug); n++) slug = `${base}-${n}`;
      used.add(slug);
    }
    plan.push({ e, slug, skip: !!known && !OVERWRITE });
    pathToSlug.set(key, slug);
  }
  const rewriteLink = (u) => {
    try {
      const x = new URL(u);
      const same = x.hostname.toLowerCase() === blogHost || (blogspotName(x.hostname) && blogspotName(x.hostname) === blogspotName(blogHost));
      if (!same) return u;
      const hit = pathToSlug.get(normalizeSource(u));
      if (hit) return `/blog/${hit}/`;
      if (x.pathname.replace(/\/+$/, '') === '') return '/blog/';
    } catch {
      /* keep the link as it is */
    }
    return u;
  };

  let written = 0;
  let skipped = 0;
  let pics = 0;
  let picFails = 0;
  for (const { e, slug, skip } of plan) {
    if (skip) {
      skipped++;
      say(`  – ${slug}: already imported, skipped`);
      continue;
    }
    // pass 1 finds the pictures, then they are downloaded, pass 2 writes the final text
    const urls = [];
    const warns = [];
    const opts = { base: e.url, link: rewriteLink, warn: (m) => warns.push(m) };
    htmlToMarkdown(e.html, { ...opts, image: (u) => (urls.includes(u) || urls.push(u), u) });
    const local = new Map();
    const dead = new Set(); // pictures that no longer exist (404/410): left out instead of leaving a broken picture
    let n = 0;
    for (const u of urls) {
      if (DRY) break;
      n++;
      try {
        local.set(u, await download(u, `${slug}-${n}`));
        pics++;
      } catch (err) {
        picFails++;
        if (err.status === 404 || err.status === 410) {
          dead.add(u);
          warns.push(`picture ${n} no longer exists (HTTP ${err.status}), left out: ${u}`);
        } else warns.push(`picture ${n} could not be saved (${err.message}); the post keeps the original link for it: ${u}`);
      }
    }
    const body = htmlToMarkdown(e.html, { ...opts, image: (u) => (dead.has(u) ? null : local.get(u) || u) });
    const cover = urls.map((u) => local.get(u)).find(Boolean) || '';
    const title = oneLine(e.title) || plainText(body, 60) || 'Untitled post';
    const post = {
      title,
      date: e.published.slice(0, 10) || new Date().toISOString().slice(0, 10),
      description: plainText(body, 155),
      image: cover,
      labels: e.labels,
      source: e.url,
    };
    if (!DRY) {
      fs.mkdirSync(POSTS, { recursive: true });
      fs.writeFileSync(path.join(POSTS, `${slug}.md`), `${frontMatter(post)}\n${body}`);
    }
    written++;
    say(`  ✓ ${slug}: "${title}" (${post.date}, ${urls.length} picture(s)${e.labels.length ? `, ${e.labels.join('/')}` : ''})`);
    for (const w of warns) say(`      ! ${w}`);
  }

  say('');
  say(
    `${DRY ? 'Dry run (nothing saved): would import' : 'Imported'} ${written} post(s)` +
      `${skipped ? `, skipped ${skipped} already imported` : ''}${DRY ? '' : `, saved ${pics} picture(s)`}` +
      `${picFails ? `, ${picFails} picture(s) could not be saved` : ''}.`,
  );
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `### Blogger import\n\`\`\`\n${summary.join('\n')}\n\`\`\`\n`);
})().catch((e) => fail(e && e.message ? e.message : String(e)));
