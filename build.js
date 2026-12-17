#!/usr/bin/env node
'use strict';

/*
 * Static site generator for the affiliate storefront.
 *
 *   node build.js                  -> writes ./dist
 *   node build.js --show-ad-slots  -> also draws dashed boxes where AdSense units will go
 *   node build.js --relative       -> relative URLs (for hosting under a sub-path / previews)
 *   OUT_DIR=somewhere node build.js
 *
 * Inputs : data/site.json, data/products.json, content/pages/*.md, content/posts/*.md,
 *          public/ (copied as-is), src/style.css, src/app.js
 * Output : plain HTML/CSS/JS in dist/ (deploy that folder anywhere)
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { markdown, esc } = require('./lib/md');

const ROOT = __dirname;
const DIST = path.resolve(ROOT, process.env.OUT_DIR || 'dist');
const argv = new Set(process.argv.slice(2));
const RELATIVE = argv.has('--relative');
const SHOW_AD_SLOTS = argv.has('--show-ad-slots');

const warnings = [];
const warn = (m) => warnings.push(m);

/* ------------------------------------------------------------------ config */

const UI_DEFAULTS = {
  blocksTitle: 'Find products here 👇',
  searchPlaceholder: 'Search products, collections',
  all: 'All',
  buyNow: 'Buy now',
  watchReel: 'Watch reel',
  viewCollection: 'View collection',
  itemsBadge: '{n} items',
  noResults: 'No products found. Try a different search.',
  affiliateLine:
    'Some links on this site are affiliate links. If you buy through them I may earn a small commission at no extra cost to you.',
  learnMore: 'Learn more',
  shop: 'Shop',
  blog: 'Blog',
  about: 'About',
  contact: 'Contact',
  privacy: 'Privacy Policy',
  disclosure: 'Affiliate Disclosure',
  terms: 'Terms',
  close: 'Close',
  advertisement: 'Advertisement',
  scrollCategories: 'Scroll categories',
  blogIntro: 'Guides, tips and notes about the products I share.',
  noPosts: 'No articles yet.',
  backToShop: '← Back to products',
  allArticles: '← All articles',
  notFoundTitle: 'Page not found',
  notFoundText: 'The page you are looking for does not exist.',
};

const DEFAULT_SITE = {
  name: 'My Store',
  bio: '',
  url: '',
  lang: 'en',
  description: '',
  contactEmail: '',
  cover: '',
  photo: '',
  accent: '#000000',
  social: {},
  categories: [],
  affiliate: { amazonTag: '', disclosure: '' },
  adsense: { publisherId: '', slots: {}, inFeedEvery: 8 },
  ui: UI_DEFAULTS,
};

function merge(base, over) {
  const out = { ...base };
  for (const [k, v] of Object.entries(over || {})) {
    const isObj = v && typeof v === 'object' && !Array.isArray(v);
    out[k] = isObj && base[k] && typeof base[k] === 'object' ? merge(base[k], v) : v;
  }
  return out;
}

function readJSON(file) {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, file), 'utf8'));
  } catch (e) {
    console.error(`\n✗ Could not read ${file}: ${e.message}\n`);
    process.exit(1);
  }
}

const site = merge(DEFAULT_SITE, readJSON('data/site.json'));
const ui = site.ui;
const rawProducts = readJSON('data/products.json');
if (!Array.isArray(rawProducts)) {
  console.error('\n✗ data/products.json must contain a JSON array [ ... ]\n');
  process.exit(1);
}

const BASE = String(site.url || '').trim().replace(/\/+$/, '');
const YEAR = new Date().getFullYear();

const accent = /^#[0-9a-f]{6}$/i.test(site.accent) ? site.accent : (warn('site.json: "accent" must look like #000000'), '#000000');

function inkFor(hex) {
  const n = parseInt(hex.slice(1), 16);
  const [r, g, b] = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => {
    v /= 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.4 ? '#000000' : '#ffffff';
}

/* --------------------------------------------------------------- AdSense */

const adsId = String(site.adsense.publisherId || '').trim();
const adsOn = /^ca-pub-\d{8,20}$/.test(adsId);
if (adsId && !adsOn) warn('site.json: adsense.publisherId must look like "ca-pub-1234567890123456" — AdSense is OFF');

function adUnit(name) {
  const slot = String((site.adsense.slots || {})[name] || '').trim();
  if (adsOn && /^\d{6,}$/.test(slot)) {
    return (
      `<aside class="ad" aria-label="${esc(ui.advertisement)}"><span class="ad-label">${esc(ui.advertisement)}</span>` +
      `<ins class="adsbygoogle" style="display:block" data-ad-client="${adsId}" data-ad-slot="${slot}" ` +
      `data-ad-format="auto" data-full-width-responsive="true"></ins>` +
      `<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside>`
    );
  }
  if (SHOW_AD_SLOTS) {
    return `<aside class="ad" aria-hidden="true"><span class="ad-label">${esc(ui.advertisement)}</span><div class="ad-preview">AdSense slot: ${esc(name)}</div></aside>`;
  }
  return '';
}

/* ----------------------------------------------------------------- stores */

const STORES = [
  [/(^|\.)(amazon\.[a-z.]+|amzn\.(to|in|eu|com)|a\.co)$/i, 'Amazon'],
  [/(^|\.)(flipkart\.com|fkrt\.(it|cc|to))$/i, 'Flipkart'],
  [/(^|\.)shopsy\.in$/i, 'Shopsy'],
  [/(^|\.)meesho\.com$/i, 'Meesho'],
  [/(^|\.)myntra\.com$/i, 'Myntra'],
  [/(^|\.)ajio\.com$/i, 'AJIO'],
  [/(^|\.)nykaa\.com$/i, 'Nykaa'],
];

function hostOf(url) {
  try {
    return new URL(url).hostname;
  } catch {
    return '';
  }
}
const storeOf = (url) => (STORES.find(([re]) => re.test(hostOf(url))) || [])[1] || '';
const isStore = (url) => Boolean(storeOf(url));

function withAmazonTag(url) {
  const tag = String(site.affiliate.amazonTag || '').trim();
  if (!tag) return url;
  try {
    const u = new URL(url);
    if (/(^|\.)amazon\.[a-z.]+$/i.test(u.hostname) && !u.searchParams.has('tag')) {
      u.searchParams.set('tag', tag);
      return u.toString();
    }
  } catch {
    /* leave as is */
  }
  return url;
}

/* ------------------------------------------------------------ url helpers */

let depth = 0; // directory depth of the page being rendered (used by --relative)

function u(p) {
  if (/^([a-z]+:)?\/\//i.test(p) || p.startsWith('#') || p.startsWith('mailto:')) return p;
  const clean = p.replace(/^\//, '');
  if (!RELATIVE) return '/' + clean;
  let q = clean;
  if (q === '' || q.endsWith('/')) q += 'index.html';
  return (depth === 0 ? './' : '../'.repeat(depth)) + q;
}

const absolute = (p) => (/^https?:\/\//i.test(p) ? p : BASE ? `${BASE}/${p.replace(/^\//, '')}` : '');

/* ------------------------------------------------------------- filesystem */

function write(rel, data) {
  const file = path.join(DIST, rel);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, data);
}

function fileHash(rel) {
  return crypto.createHash('md5').update(fs.readFileSync(path.join(ROOT, rel))).digest('hex').slice(0, 8);
}

function prepareDist() {
  if (DIST === ROOT || ROOT.startsWith(DIST + path.sep) || DIST === path.parse(DIST).root) {
    console.error(`\n✗ Refusing to clean "${DIST}".\n`);
    process.exit(1);
  }
  fs.rmSync(DIST, { recursive: true, force: true });
  fs.mkdirSync(DIST, { recursive: true });
  if (fs.existsSync(path.join(ROOT, 'public'))) {
    fs.cpSync(path.join(ROOT, 'public'), DIST, {
      recursive: true,
      filter: (src) => path.basename(src) !== 'README.txt', // notes for you, not for visitors
    });
  }
  fs.copyFileSync(path.join(ROOT, 'src/style.css'), path.join(DIST, 'style.css'));
  fs.copyFileSync(path.join(ROOT, 'src/app.js'), path.join(DIST, 'app.js'));
  for (const [webPath, svg] of placeholders) write(webPath, svg);
}

/* --------------------------------------------------------------- markdown */

function readMd(file) {
  const raw = fs.readFileSync(file, 'utf8').replace(/\r\n?/g, '\n');
  const m = raw.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  const meta = {};
  if (!m) return { meta, body: raw };
  for (const line of m[1].split('\n')) {
    const kv = line.match(/^([A-Za-z_]+):\s*(.*)$/);
    if (kv) meta[kv[1]] = kv[2].replace(/^["']|["']$/g, '').trim();
  }
  return { meta, body: m[2] };
}

const VARS = {
  name: site.name,
  email: site.contactEmail,
  url: BASE,
  year: String(YEAR),
  disclosure: site.affiliate.disclosure,
};

function fill(text, label) {
  return text.replace(/\{\{\s*(\w+)\s*\}\}/g, (m, k) => {
    if (k in VARS) return VARS[k];
    warn(`${label}: unknown placeholder ${m}`);
    return m;
  });
}

function loadMdDir(dir) {
  const full = path.join(ROOT, dir);
  if (!fs.existsSync(full)) return [];
  return fs
    .readdirSync(full)
    .filter((f) => f.endsWith('.md') && !f.startsWith('_'))
    .sort()
    .map((f) => {
      const label = `${dir}/${f}`;
      const { meta, body } = readMd(path.join(full, f));
      const slug = f.replace(/\.md$/, '');
      if (!/^[a-z0-9-]+$/i.test(slug)) warn(`${label}: use only letters, numbers and "-" in file names`);
      const filled = fill(body, label);
      const edits = (filled.match(/\[\[EDIT[^\]]*\]\]/g) || []).length;
      if (edits) warn(`${label}: ${edits} "[[EDIT ...]]" placeholder(s) still need your own words`);
      return {
        slug,
        title: fill(meta.title || slug, label),
        description: fill(meta.description || '', label),
        date: meta.date || '',
        body: filled,
      };
    });
}

const mdOpts = {
  mapUrl: (url) => (url.startsWith('/') && !url.startsWith('//') ? u(url) : url),
  linkAttrs: (url) =>
    isStore(url)
      ? ' target="_blank" rel="sponsored nofollow noopener"'
      : /^https?:/i.test(url)
        ? ' target="_blank" rel="noopener"'
        : '',
};

const PAGE_ORDER = ['about', 'contact', 'privacy', 'disclosure', 'terms'];
const pages = loadMdDir('content/pages').sort((a, b) => PAGE_ORDER.indexOf(a.slug) - PAGE_ORDER.indexOf(b.slug));
const posts = loadMdDir('content/posts').sort((a, b) => (a.date < b.date ? 1 : -1));

/* --------------------------------------------------------------- products */

const AFF_REL = 'sponsored nofollow noopener';

const placeholders = new Map(); // web path -> svg (written after dist/ is cleaned)

function placeholder(title, key) {
  let hue = 0;
  for (const ch of title) hue = (hue * 31 + ch.codePointAt(0)) % 360;
  const letters =
    title
      .replace(/[^\p{L}\p{N} ]/gu, '')
      .split(/\s+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((w) => [...w][0].toUpperCase())
      .join('') || '•';
  const webPath = `/images/ph/${key}.svg`;
  placeholders.set(
    webPath,
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600"><rect width="600" height="600" fill="hsl(${hue} 45% 90%)"/>` +
      `<text x="300" y="345" font-family="Poppins,Arial,sans-serif" font-size="160" font-weight="600" text-anchor="middle" fill="hsl(${hue} 35% 45%)">${esc(letters)}</text></svg>`,
  );
  return webPath;
}

function normItem(x, label, key, fallbackTitle, isSample) {
  const link = String((x && x.link) || '').trim();
  if (!/^https?:\/\//i.test(link)) {
    warn(`${label}: "link" must start with http:// or https:// — item skipped`);
    return null;
  }
  const title = String(x.title || fallbackTitle || '').trim();
  const image = String(x.image || '').trim();
  if (!image && !isSample) warn(`${label}: no "image" — a grey placeholder is shown`);
  return {
    title,
    link: withAmazonTag(link),
    image: image || placeholder(title || key, key),
    store: String(x.store || '').trim() || storeOf(link),
    description: String(x.description || '').trim(),
  };
}

const categories = [];
const products = [];
let sampleCount = 0;

rawProducts.forEach((p, i) => {
  const label = `products.json #${i + 1} (${p.title || 'untitled'})`;
  const id = `c${i + 1}`;
  const title = String(p.title || '').trim();
  if (!title) warn(`${label}: missing "title"`);
  const items = (Array.isArray(p.items) ? p.items : [p])
    .map((it, j) =>
      normItem(it, Array.isArray(p.items) ? `${label} item ${j + 1}` : label, `${id}-${j + 1}`, title, Boolean(p.sample)),
    )
    .filter(Boolean);
  if (!items.length) return;
  if (p.sample) sampleCount++;
  const category = String(p.category || '').trim();
  if (!category) warn(`${label}: no "category" — it will only appear under "All"`);
  if (category && !categories.includes(category)) categories.push(category);
  products.push({
    id,
    title: title || items[0].title,
    category,
    description: items.length === 1 ? items[0].description : String(p.description || '').trim(),
    reel: /^https?:\/\//i.test(String(p.reel || '')) ? String(p.reel).trim() : '',
    image: String(p.image || '').trim() || items[0].image,
    items,
  });
});

if (sampleCount) warn(`${sampleCount} sample product(s) in data/products.json are still there — replace them with your own`);

// Category chips: configured order first (only those in use), then any extra ones.
const chipCategories = [
  ...site.categories.filter((c) => categories.includes(c)),
  ...categories.filter((c) => !site.categories.includes(c)),
];

/* -------------------------------------------------------------- templates */

const ARROW =
  '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></svg>';

function head({ title, description, urlPath, type = 'website', noindex = false, image = '' }) {
  const canonical = BASE ? `${BASE}${urlPath}` : '';
  const fonts =
    'https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&family=Noto+Sans+Malayalam:wght@400;600&display=swap';
  return [
    '<meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    `<title>${esc(title)}</title>`,
    description && `<meta name="description" content="${esc(description)}">`,
    noindex && '<meta name="robots" content="noindex">',
    canonical && `<link rel="canonical" href="${esc(canonical)}">`,
    '<meta name="theme-color" content="#ffffff">',
    `<meta property="og:title" content="${esc(title)}">`,
    description && `<meta property="og:description" content="${esc(description)}">`,
    `<meta property="og:type" content="${type}">`,
    `<meta property="og:site_name" content="${esc(site.name)}">`,
    canonical && `<meta property="og:url" content="${esc(canonical)}">`,
    image && `<meta property="og:image" content="${esc(image)}">`,
    '<meta name="twitter:card" content="summary">',
    `<link rel="icon" href="${u('/favicon.svg')}" type="image/svg+xml">`,
    '<link rel="preconnect" href="https://fonts.googleapis.com">',
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
    `<link rel="stylesheet" href="${fonts}">`,
    `<link rel="stylesheet" href="${u('/style.css')}?v=${fileHash('src/style.css')}">`,
    adsOn && `<meta name="google-adsense-account" content="${adsId}">`,
    adsOn &&
      `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${adsId}" crossorigin="anonymous"></script>`,
  ]
    .filter(Boolean)
    .join('\n');
}

function footerHtml() {
  const links = [
    ['blog', ui.blog],
    ...pages.map((p) => [p.slug, ui[p.slug] || p.title]),
  ];
  return (
    '<footer class="foot">' +
    `<nav aria-label="Footer">${links.map(([s, l]) => `<a href="${u(`/${s}/`)}">${esc(l)}</a>`).join('')}</nav>` +
    (site.affiliate.disclosure ? `<p>${esc(site.affiliate.disclosure)}</p>` : '') +
    `<p>© ${YEAR} ${esc(site.name)}</p></footer>`
  );
}

function shell({ title, description, urlPath, body, wide = false, type, noindex, image, bodyClass = '' }) {
  return `<!DOCTYPE html>
<html lang="${esc(site.lang)}" style="--accent:${accent};--accent-ink:${inkFor(accent)}">
<head>
${head({ title, description, urlPath, type, noindex, image })}
</head>
<body class="${bodyClass}">
<a class="skip" href="#main">Skip to content</a>
<div class="page${wide ? ' page--wide' : ''}">
${body}
${footerHtml()}
</div>
${bodyClass === 'is-home' ? `<script src="${u('/app.js')}?v=${fileHash('src/app.js')}" defer></script>` : ''}
</body>
</html>
`;
}

/* ---- home ---- */

function reelButton(p) {
  return p.reel
    ? `<a class="btn btn-outline btn-reel" href="${esc(p.reel)}" target="_blank" rel="noopener">${esc(ui.watchReel)}</a>`
    : '';
}

function card(p, index) {
  const multi = p.items.length > 1;
  const stores = [...new Set(p.items.map((i) => i.store).filter(Boolean))].join(' · ');
  const search = [p.title, p.category, p.description, stores, ...p.items.map((i) => i.title)].join(' ').toLowerCase();
  const badge = multi ? `<span class="badge">${esc(ui.itemsBadge.replace('{n}', p.items.length))}</span>` : '';
  const img = `<img src="${u(p.image)}" alt="${esc(p.title)}" width="600" height="600" decoding="async"${index > 3 ? ' loading="lazy"' : ''}>${badge}`;
  const first = p.items[0];

  const media = multi
    ? `<button type="button" class="card-media" data-open="${p.id}" aria-label="${esc(`${ui.viewCollection}: ${p.title}`)}">${img}</button>`
    : `<a class="card-media" href="${esc(first.link)}" target="_blank" rel="${AFF_REL}">${img}</a>`;
  const main = multi
    ? `<button type="button" class="btn btn-solid btn-main" data-open="${p.id}">${esc(ui.viewCollection)} ${ARROW}</button>`
    : `<a class="btn btn-solid btn-main" href="${esc(first.link)}" target="_blank" rel="${AFF_REL}">${esc(ui.buyNow)} ${ARROW}</a>`;

  const sheet = multi
    ? `<dialog class="sheet" id="${p.id}" aria-labelledby="${p.id}-t"><div class="sheet-body">` +
      `<div class="sheet-head"><h3 id="${p.id}-t">${esc(p.title)}</h3><button type="button" class="sheet-close" data-close aria-label="${esc(ui.close)}">×</button></div>` +
      `<ul class="sheet-list">${p.items
        .map(
          (it) =>
            `<li class="sheet-item"><img src="${u(it.image)}" alt="" width="72" height="72" loading="lazy">` +
            `<div><p class="sheet-title">${esc(it.title || p.title)}</p>${it.store ? `<p class="store">${esc(it.store)}</p>` : ''}</div>` +
            `<a class="btn btn-solid btn-sm" href="${esc(it.link)}" target="_blank" rel="${AFF_REL}">${esc(ui.buyNow)} ${ARROW}</a></li>`,
        )
        .join('')}</ul></div></dialog>`
    : '';

  return (
    `<article class="card" data-cat="${esc(p.category)}" data-search="${esc(search)}">` +
    media +
    `<h3 class="card-title">${esc(p.title)}</h3>` +
    (stores ? `<p class="store">${esc(stores)}</p>` : '') +
    (p.description ? `<p class="desc">${esc(p.description)}</p>` : '') +
    main +
    reelButton(p) +
    sheet +
    '</article>'
  );
}

function homeBody() {
  const every = Number(site.adsense.inFeedEvery) || 0;
  const cards = [];
  products.forEach((p, i) => {
    cards.push(card(p, i));
    if (every > 0 && (i + 1) % every === 0 && i + 1 < products.length) {
      const ad = adUnit('inFeed');
      if (ad) cards.push(`<div class="grid-ad" data-feed>${ad}</div>`);
    }
  });

  const cover = site.cover
    ? `<div class="cover-img"><img src="${u(site.cover)}" alt="" width="1280" height="720"></div>`
    : '<div class="cover-img"></div>';
  const photo = site.photo
    ? `<div class="photo"><img src="${u(site.photo)}" alt="${esc(site.name)}" width="104" height="104"></div>`
    : '';
  const socials = [
    ['YouTube', site.social.youtube],
    ['Instagram', site.social.instagram],
    ['Facebook', site.social.facebook],
    ['X', site.social.x],
  ].filter(([, url]) => /^https?:\/\//i.test(url || ''));

  const chips = chipCategories.length
    ? `<div class="chips-wrap js-only"><div class="chips" id="chips" role="group" aria-label="Categories">` +
      `<button type="button" class="chip" data-cat="" aria-pressed="true">${esc(ui.all)}</button>` +
      chipCategories
        .map((c) => `<button type="button" class="chip" data-cat="${esc(c)}" aria-pressed="false">${esc(c)}</button>`)
        .join('') +
      `</div><button type="button" class="chips-next" id="chips-next" aria-label="${esc(ui.scrollCategories)}">` +
      '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg></button></div>'
    : '';

  return `<header class="cover">${cover}${photo}</header>
<section class="id${site.photo ? '' : ' no-photo'}">
<h1>${esc(site.name)}</h1>
${site.bio ? `<p class="bio">${esc(site.bio)}</p>` : ''}
<nav class="links" aria-label="Site">
<a href="${u('/blog/')}">${esc(ui.blog)}</a><a href="${u('/about/')}">${esc(ui.about)}</a>${socials
    .map(([n, url]) => `<a href="${esc(url)}" target="_blank" rel="me noopener">${n}</a>`)
    .join('')}
</nav>
</section>
<main id="main">
<h2 class="blocks-title">${esc(ui.blocksTitle)}</h2>
<div class="search js-only">
<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
<input id="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(ui.searchPlaceholder)}" aria-label="${esc(ui.searchPlaceholder)}">
</div>
${chips}
<p class="aff-note">${esc(ui.affiliateLine)} <a href="${u('/disclosure/')}">${esc(ui.learnMore)}</a></p>
<div class="grid" id="grid">
${cards.join('\n')}
</div>
<p class="empty" id="empty" hidden>${esc(ui.noResults)}</p>
${adUnit('bottom')}
</main>
<noscript><style>.js-only{display:none!important}</style></noscript>`;
}

/* ---- inner pages ---- */

function innerBody({ title, meta = '', html, after = '', back = '' }) {
  return `<div class="bar"><a class="bar-brand" href="${u('/')}">${esc(site.name)}</a><a href="${u('/')}">${esc(ui.shop)}</a></div>
<main id="main" class="prose-wrap">
<article class="prose">
<h1>${esc(title)}</h1>
${meta}
${html}
</article>
${after}
${back}
</main>`;
}

const fmtDate = (d) => {
  const t = new Date(d);
  return Number.isNaN(t.getTime())
    ? ''
    : t.toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
};

/* ---------------------------------------------------------------- emitting */

const sitemap = [];

function emit(urlPath, render, { listed = true } = {}) {
  depth = urlPath.split('/').filter((s) => s && !s.endsWith('.html')).length;
  const html = render();
  write(urlPath.endsWith('/') ? `${urlPath}index.html` : urlPath, html);
  if (listed) sitemap.push(urlPath);
}

function build() {
  prepareDist();

  const homeDesc = site.description || `${site.name} — ${site.bio}`.trim();
  const ogImage = site.photo && !/\.svg$/i.test(site.photo) ? absolute(site.photo) : '';

  emit('/', () =>
    shell({
      title: site.bio ? `${site.name} — ${site.bio}` : site.name,
      description: homeDesc,
      urlPath: '/',
      body: homeBody(),
      bodyClass: 'is-home',
      image: ogImage,
    }),
  );

  for (const p of pages) {
    const urlPath = `/${p.slug}/`;
    emit(urlPath, () =>
      shell({
        title: `${p.title} — ${site.name}`,
        description: p.description,
        urlPath,
        wide: true,
        body: innerBody({ title: p.title, html: markdown(p.body, mdOpts) }),
      }),
    );
  }

  emit('/blog/', () => {
    const list = posts.length
      ? `<ul class="post-list">${posts
          .map(
            (post) =>
              `<li class="post-item"><a href="${u(`/blog/${post.slug}/`)}"><h2>${esc(post.title)}</h2>` +
              `${post.date ? `<p class="meta">${esc(fmtDate(post.date))}</p>` : ''}` +
              `${post.description ? `<p>${esc(post.description)}</p>` : ''}</a></li>`,
          )
          .join('')}</ul>`
      : `<p>${esc(ui.noPosts)}</p>`;
    return shell({
      title: `${ui.blog} — ${site.name}`,
      description: ui.blogIntro,
      urlPath: '/blog/',
      wide: true,
      body: innerBody({ title: ui.blog, meta: `<p class="meta">${esc(ui.blogIntro)}</p>`, html: list }),
    });
  });

  for (const post of posts) {
    const urlPath = `/blog/${post.slug}/`;
    emit(urlPath, () => {
      const ad = adUnit('article');
      return shell({
        title: `${post.title} — ${site.name}`,
        description: post.description,
        urlPath,
        type: 'article',
        wide: true,
        body: innerBody({
          title: post.title,
          meta: post.date ? `<p class="meta">${esc(fmtDate(post.date))}</p>` : '',
          html: markdown(post.body, mdOpts),
          after: ad,
          back: `<p class="back"><a href="${u('/blog/')}">${esc(ui.allArticles)}</a> · <a href="${u('/')}">${esc(ui.backToShop)}</a></p>`,
        }),
      });
    });
  }

  emit(
    '/404.html',
    () =>
      shell({
        title: `${ui.notFoundTitle} — ${site.name}`,
        description: '',
        urlPath: '/404.html',
        noindex: true,
        wide: true,
        body: innerBody({
          title: ui.notFoundTitle,
          html: `<p>${esc(ui.notFoundText)}</p><p><a href="${u('/')}">${esc(ui.backToShop)}</a></p>`,
        }),
      }),
    { listed: false },
  );

  /* crawler files */
  const base = BASE || 'https://www.example.com';
  write(
    'sitemap.xml',
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
      sitemap.map((p) => `  <url><loc>${esc(base + p)}</loc></url>`).join('\n') +
      '\n</urlset>\n',
  );
  write('robots.txt', `User-agent: *\nAllow: /\n\nSitemap: ${base}/sitemap.xml\n`);
  if (adsOn) write('ads.txt', `google.com, ${adsId.replace(/^ca-/, '')}, DIRECT, f08c47fec0942fa0\n`);
}

/* ------------------------------------------------------------------ checks */

if (/example\.com/.test(BASE) || !BASE) warn('site.json: set "url" to your real domain (used for canonical links and sitemap)');
if (!site.contactEmail || /example\.com/.test(site.contactEmail)) warn('site.json: set "contactEmail" to your real email (shown on the Contact and Privacy pages)');
if (site.name === 'Your Name') warn('site.json: replace "Your Name" with your real name / brand');
if (!site.affiliate.disclosure) warn('site.json: affiliate.disclosure is empty — most affiliate programs require a disclosure');
if (adsOn && !posts.length) warn('AdSense is on but there are no articles — add original content to content/posts/ (helps approval)');

build();

/* ----------------------------------------------------------------- summary */

const rel = path.relative(process.cwd(), DIST) || '.';
console.log(`\n✓ Built ${products.length} product(s), ${pages.length} page(s), ${posts.length} article(s) → ${rel}/`);
console.log(
  `  AdSense: ${adsOn ? `ON (${adsId}), ads.txt written` : adsId ? 'off (publisherId is not valid, see below)' : 'off (no publisherId in data/site.json yet)'}`,
);
if (warnings.length) {
  console.log(`\n⚠ ${warnings.length} thing(s) to fix before going live:`);
  for (const w of warnings) console.log(`  - ${w}`);
}
console.log('');
