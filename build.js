#!/usr/bin/env node
'use strict';

/*
 * Static site generator for the price-comparison affiliate store.
 *
 *   node build.js                  -> writes ./dist
 *   node build.js --show-ad-slots  -> also draws dashed boxes where AdSense units will go
 *   node build.js --relative       -> relative URLs (for hosting under a sub-path / previews)
 *   OUT_DIR=somewhere node build.js
 *
 * Inputs : data/site.json, data/products.json, data/prices.json (automatic prices), content/pages/*.md, content/posts/*.md,
 *          public/ (copied as-is), src/style.css, src/app.js
 * Output : plain HTML/CSS/JS in dist/ (deploy that folder anywhere)
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { markdown, esc } = require('./lib/md');
const { refFor } = require('./lib/prices');
const priceHistory = require('./lib/history');

const ROOT = __dirname;
const DIST = path.resolve(ROOT, process.env.OUT_DIR || 'dist');
const argv = new Set(process.argv.slice(2));
const RELATIVE = argv.has('--relative');
const SHOW_AD_SLOTS = argv.has('--show-ad-slots');

const warnings = [];
const warn = (m) => warnings.push(m);

/* ------------------------------------------------------------------ config */

const UI_DEFAULTS = {
  search: 'Search',
  searchPlaceholder: 'Search products',
  blocksTitle: 'Find your product 👇',
  newArrival: 'New arrival',
  trending: 'Trending',
  priceDrop: 'Price drop',
  offer: 'Offer',
  off: 'OFF',
  offMrp: '{n}% off',
  readTime: '{n} min read',
  updatedOn: 'Updated {date}',
  topOffers: 'Top offers',
  featured: 'Featured',
  wishlist: 'Wishlist',
  addWish: 'Save to wishlist',
  savedWish: 'Saved',
  removeWish: 'Remove from wishlist',
  addCart: 'Add to cart',
  inCart: 'In cart',
  cart: 'Cart',
  yourWishlist: 'Your wishlist',
  recentlyViewed: 'Recently viewed',
  wishEmpty: 'Nothing saved yet. Tap the heart on a product to keep it here.',
  cartEmpty: 'Your cart is empty. Tap "Add to cart" on a product to put it here.',
  cartNote: 'This is your shopping list. You buy each product on the store\'s own website, with the Buy buttons on each item.',
  estTotal: 'Estimated total',
  estNote: 'Lowest price shown for each product, times the quantity. Check the final price on the store.',
  unpriced: 'Not counted, no price yet: {n}.',
  remove: 'Remove',
  clearAll: 'Clear all',
  fromPrice: 'From {price}',
  viewProduct: 'View',
  quantity: 'Quantity',
  loadFail: 'Could not load your list. Please reload the page.',
  size: 'Size',
  sizesCount: '{n} sizes',
  moreSizes: 'Available in {sizes}.',
  chooseSize: 'Choose size',
  slideN: 'Show item {n}',
  prevSlide: 'Previous',
  nextSlide: 'Next',
  prevPhoto: 'Previous photo',
  nextPhoto: 'Next photo',
  playVideo: 'Play video',
  closeVideo: 'Close video',
  videoLabel: 'Video',
  newItems: 'New arrivals',
  all: 'All',
  categories: 'Categories',
  sortBy: 'Sort',
  sortNew: 'Newest first',
  sortLow: 'Price: low to high',
  sortHigh: 'Price: high to low',
  sortOff: 'Biggest discount',
  offersCount: '{n} offers, biggest discount first',
  storeFilter: 'Store',
  allStores: 'All stores',
  productCount: '{n} products',
  productCountOne: '1 product',
  bestPrice: 'Best price',
  scrollCategories: 'Scroll categories',
  chooseStore: 'Choose where to buy',
  saveUpTo: 'Save up to {amount} by choosing the best price',
  close: 'Close',
  shop: 'Shop',
  checkPriceShort: 'Check price',
  outOfStock: 'Out of stock',
  liveChecking: 'Checking the latest prices…',
  checkPriceLong: 'Check price on store',
  buyNow: 'Buy now',
  buyOn: 'Buy on {store}',
  viewDetails: 'View full details',
  moreLikeThis: 'More like this',
  language: 'Language',
  languageNote: 'Pick a language and this page is translated automatically.',
  showOriginal: 'Show original text (no translation)',
  languageFine: 'Translated by Google Translate, so some words may not be perfect. Prices and links do not change. Nothing is sent to Google until you pick a language.',
  moreLikeBar: 'More like this: {type}',
  showAll: 'Show all',
  comparePrices: 'Compare prices',
  watchVideo: 'Watch video',
  watchReel: 'Watch reel',
  aboutProduct: 'About this product',
  highlights: 'Highlights',
  related: 'You may also like',
  home: 'Home',
  priceAsOf: 'Prices as last checked on {date}.',
  histTitle: 'Price history',
  histSub: '{store} price · tracked since {date}',
  histNow: 'Now',
  histLow: 'Lowest',
  histHigh: 'Highest',
  histStarting: 'Tracking has just started. The chart appears here as the price is checked every few hours.',
  histFlat: 'The price has not changed since tracking began.',
  histAtLow: 'This is the lowest price recorded so far.',
  histAtHigh: 'This is the highest price recorded so far.',
  histAboveLow: '{amount} above the lowest recorded price ({date}).',
  histFine: 'Taken from the store\'s own price data and checked every few hours, so it can differ slightly from the store page. History starts on the day tracking began.',
  histPopup: 'Price history: lowest {low} · highest {high}',
  histSee: 'See chart',
  priceNote:
    'Prices and availability change often and are set by the stores. Please confirm the final price on the store before you buy.',
  affiliateLine:
    'Some links on this site are affiliate links. If you buy through them I may earn a small commission at no extra cost to you.',
  learnMore: 'Learn more',
  noResults: 'No products found. Try a different search or filter.',
  blog: 'Blog',
  lyrics: 'Lyrics',
  lyricsIntro: 'Song lyrics to read and sing along.',
  allSongs: '← All songs',
  moreSongs: 'More songs',
  searchSongs: 'Search songs',
  songsFound: '{n} songs found',
  songFoundOne: '1 song found',
  noSongsFound: 'No songs found. Try another word.',
  latestSongs: 'Latest songs',
  songCount: '{n} songs',
  songCountOne: '1 song',
  noSongs: 'No songs yet.',
  about: 'About',
  contact: 'Contact',
  privacy: 'Privacy Policy',
  disclosure: 'Affiliate Disclosure',
  terms: 'Terms',
  explore: 'Explore',
  legal: 'Legal',
  compareAt: 'Stores',
  advertisement: 'Advertisement',
  blogIntro: 'Guides, tips and notes about the products I share.',
  noPosts: 'No articles yet.',
  backToShop: '← Back to products',
  allArticles: '← All articles',
  topics: 'Topics',
  allTopics: 'All',
  allPosts: 'All Posts',
  latestPosts: 'Latest posts',
  searchPosts: 'Search posts',
  postsFound: '{n} posts found',
  postFoundOne: '1 post found',
  noPostsFound: 'No posts found. Try another word.',
  searchFail: 'The search could not be loaded. Please try again.',
  blogMenu: 'Blog menu',
  blogSlides: 'Featured posts',
  articleCountOne: '1 article',
  articleCount: '{n} articles',
  newPost: 'New',
  latest: 'Latest',
  moreToRead: 'More to read',
  share: 'Share',
  shareThis: 'Enjoyed this post? Share it',
  sharePost: 'Share this post',
  shareProduct: 'Share this product',
  shareOn: 'Share on',
  shareMore: 'Share…',
  copyLink: 'Copy link',
  linkCopied: 'Link copied',
  like: 'Like',
  liked: 'Liked',
  comment: 'Comment',
  commentsTitle: 'Comments',
  noComments: 'No comments yet. Be the first!',
  yourName: 'Your name',
  yourComment: 'Your comment',
  postComment: 'Post comment',
  commentNote: 'Please be kind. Links, phone numbers and e-mail addresses are not allowed. Comments that look like spam are checked before they appear.',
  commentThanks: 'Thank you! Your comment will appear once it is approved.',
  commentLive: 'Thank you! Your comment is now on the page.',
  errName: 'Please write your name.',
  errText: 'Please write a comment (3 to 600 characters).',
  errLinks: 'Links are not allowed in comments.',
  errSlow: 'Too many tries. Please wait a little and try again.',
  errFail: 'Sorry, that did not work. Please try again later.',
  postsAbout: 'Posts about {label}',
  newerPosts: '← Newer posts',
  olderPosts: 'Older posts →',
  pageOf: 'Page {n} of {total}',
  sections: 'Sections',
  toTop: 'Back to top',
  switchSection: 'Switch section',
  notFoundTitle: 'Page not found',
  notFoundText: 'The page you are looking for does not exist.',
};

const DEFAULT_SITE = {
  name: 'My Store',
  url: '',
  lang: 'en',
  description: '',
  contactEmail: '',
  tagline: '',
  logo: '',
  banner: '',
  coverSlides: 5,
  // The home-page slideshow picks its products by itself every time the site is built (see pickCoverItems).
  cover: { auto: true, newDays: 14, dropDays: 14, minDrop: 3, minOffer: 10, newSlots: 3, perBrand: 2 },
  // The blog (V Create): its own name and tagline, the posts shown in its cover slideshow (by slug) and the menu (by topic).
  blog: { name: '', tagline: '', logo: '', slides: 6, featured: [], menu: [] },
  // The Lyrics section (third tab next to Shop and Blog): the posts with one of these labels are shown there and not in the blog.
  lyrics: { name: '', tagline: '', logo: '', slides: 6, labels: ['SONG LYRICS', 'ISLAMIC SONG LYRICS'] },
  accent: '#141210',
  accent2: '#8a6b45',
  social: {},
  categories: [],
  affiliate: { amazonTag: '', flipkartId: '', disclosure: '' },
  prices: { show: true, hideFor: [], historyStores: ['Flipkart'], autoOnly: ['Amazon'], autoMaxAgeHours: 24, liveApi: '/api/prices', currency: '₹', maxAgeDays: 7, timezone: 'Asia/Kolkata' },
  // slots: one AdSense ad unit id per place ("article" is used wherever a more specific one is empty).
  // placements: switch a place off with false. slideEvery / slideMax: an ad slide after every N slides, at most M times.
  adsense: { publisherId: '', slots: {}, placements: {}, slideEvery: 2, slideMax: 1 },
  // Google Search Console: the code from "HTML tag" verification (only the content="..." part). Leave empty when the site is verified by DNS.
  googleVerification: '',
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

const accent = /^#[0-9a-f]{6}$/i.test(site.accent)
  ? site.accent
  : (warn('site.json: "accent" must look like #141210'), '#141210');
const accent2 = /^#[0-9a-f]{6}$/i.test(site.accent2)
  ? site.accent2
  : (warn('site.json: "accent2" must look like #8a6b45'), '#8a6b45');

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

// Where an ad may go. Every place is OFF until AdSense is connected AND the place has an ad unit id
// (its own in adsense.slots, or the "article" one), and any place can be switched off in adsense.placements.
const placementOn = (key) => (site.adsense.placements || {})[key] !== false;
function adSlotId(...names) {
  for (const n of names) {
    const v = String((site.adsense.slots || {})[n] || '').trim();
    if (/^\d{6,}$/.test(v)) return v;
  }
  return '';
}

// An ad that is one slide of the cover slideshow (src/app.js shows it for a little longer, hides the dots while it is
// on screen, and asks AdSense for the ad only when the slide is first shown). No fades or movement on the ad itself.
// The slide holds NO <ins class="adsbygoogle"> until then: AdSense fills the first unfilled <ins> in the page for every
// push(), so a hidden one sitting above the other ads would swallow their pushes (and fail, being 0 px wide). src/app.js
// creates the <ins> and pushes in the same moment, so it is always the one that gets filled.
function adSlideHtml(placement) {
  if (!placementOn(placement)) return '';
  const slot = adSlotId('slide', 'article');
  const alt = adSlotId('feed', 'article'); // second try if Google has no ad for the slide unit (see src/app.js, askAd)
  if (adsOn && slot) {
    return (
      `<div class="slide slide--ad" data-ad-slide data-ad-client="${adsId}" data-ad-slot="${slot}"${alt && alt !== slot ? ` data-ad-alt="${alt}"` : ''} aria-hidden="true"><div class="slide-ad"><aside class="ad ad--slide" aria-label="${esc(ui.advertisement)}">` +
      `<span class="ad-label">${esc(ui.advertisement)}</span><div class="ad-box"></div>` +
      `</aside></div></div>`
    );
  }
  if (SHOW_AD_SLOTS) {
    return `<div class="slide slide--ad" data-ad-slide aria-hidden="true"><div class="slide-ad"><aside class="ad ad--slide" aria-hidden="true"><span class="ad-label">${esc(ui.advertisement)}</span><div class="ad-preview">AdSense slot: slide</div></aside></div></div>`;
  }
  return '';
}

// Slides in, ad slide after every "slideEvery" of them (at most "slideMax" ad slides, never as the very last slide).
function withAdSlides(slides, adHtml) {
  if (!adHtml) return slides;
  const every = Math.max(1, Math.floor(Number(site.adsense.slideEvery) || 2));
  const max = Math.max(0, Math.floor(Number(site.adsense.slideMax ?? 1)));
  const out = [];
  let used = 0;
  slides.forEach((html, i) => {
    out.push(html);
    if ((i + 1) % every === 0 && i < slides.length - 1 && used < max) {
      out.push(adHtml);
      used++;
    }
  });
  return out;
}

// A wide ad between cards: product cards on the home page (src/app.js hides it while the list is searched, filtered or
// sorted) or post cards on the blog / lyrics lists (those lists are swapped out whole while searching).
function adFeedHtml(placement = 'shopFeed', { shop = true } = {}) {
  if (!placementOn(placement)) return '';
  const slot = adSlotId('feed', 'article');
  const mark = shop ? ' data-feed-ad' : '';
  if (adsOn && slot) {
    return (
      `<aside class="ad ad--feed"${mark} aria-label="${esc(ui.advertisement)}"><span class="ad-label">${esc(ui.advertisement)}</span>` +
      `<ins class="adsbygoogle" style="display:block" data-ad-client="${adsId}" data-ad-slot="${slot}" data-ad-format="auto" data-full-width-responsive="true"></ins>` +
      `<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside>`
    );
  }
  if (SHOW_AD_SLOTS) {
    return `<aside class="ad ad--feed"${mark} aria-hidden="true"><span class="ad-label">${esc(ui.advertisement)}</span><div class="ad-preview">AdSense slot: feed</div></aside>`;
  }
  return '';
}

// An ad unit in the text. "placement" is the switch in adsense.placements that turns it off; "extra" is an extra CSS class.
function adUnit(name, placement = '', extra = '') {
  if (placement && !placementOn(placement)) return '';
  const slot = String((site.adsense.slots || {})[name] || '').trim();
  if (adsOn && /^\d{6,}$/.test(slot)) {
    return (
      `<aside class="ad${extra ? ` ${extra}` : ''}" aria-label="${esc(ui.advertisement)}"><span class="ad-label">${esc(ui.advertisement)}</span>` +
      `<ins class="adsbygoogle" style="display:block" data-ad-client="${adsId}" data-ad-slot="${slot}" ` +
      `data-ad-format="auto" data-full-width-responsive="true"></ins>` +
      `<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside>`
    );
  }
  if (SHOW_AD_SLOTS) {
    return `<aside class="ad${extra ? ` ${extra}` : ''}" aria-hidden="true"><span class="ad-label">${esc(ui.advertisement)}</span><div class="ad-preview">AdSense slot: ${esc(name)}</div></aside>`;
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

// Flipkart only credits a sale when the link carries your affiliate (tracking) ID as "affid". The
// dl.flipkart.com/dl/... form is the one Flipkart says is also tracked inside its mobile apps.
function withFlipkartId(url) {
  const id = String(site.affiliate.flipkartId || '').trim();
  if (!id) return url;
  try {
    const u = new URL(url);
    if (!/^(www\.|dl\.)?flipkart\.com$/i.test(u.hostname) || u.searchParams.has('affid')) return url;
    // Share links such as dl.flipkart.com/s/AbCd are not product URLs; adding "/dl" would break them.
    if (/^dl\./i.test(u.hostname) && !/^\/dl(\/|$)/.test(u.pathname)) return url;
    u.hostname = 'dl.flipkart.com';
    if (!u.pathname.startsWith('/dl/') && u.pathname !== '/dl') u.pathname = `/dl${u.pathname === '/' ? '/' : u.pathname}`;
    u.searchParams.set('affid', id);
    return u.toString();
  } catch {
    /* leave as is */
  }
  return url;
}

const slugify = (s) =>
  String(s)
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 60);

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

// A product can have one video (YouTube) as the last slide of its photo gallery: "video": "https://www.youtube.com/watch?v=..." (or the 11-letter id)
// and, optionally, "videoPoster": "/images/videos/....webp" (a picture saved on the site, so nothing is loaded from YouTube until the play button is pressed).
function youtubeVideo(p) {
  const raw = String(p.video || '').trim();
  const m = raw.match(/^([\w-]{11})$/) || raw.match(/(?:youtu\.be\/|youtube(?:-nocookie)?\.com\/(?:watch\?(?:.*&)?v=|embed\/|shorts\/|live\/))([\w-]{11})/);
  if (!m) return null;
  const poster = String(p.videoPoster || '').trim();
  return { id: m[1], poster: poster || `https://i.ytimg.com/vi/${m[1]}/hqdefault.jpg`, page: `https://www.youtube.com/watch?v=${m[1]}` };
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

const placeholders = new Map(); // web path -> svg (written after dist/ is cleaned)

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
  fs.copyFileSync(path.join(ROOT, 'src/glass.js'), path.join(DIST, 'glass.js'));
  fs.copyFileSync(path.join(ROOT, 'src/social.js'), path.join(DIST, 'social.js'));
  fs.copyFileSync(path.join(ROOT, 'src/dock.js'), path.join(DIST, 'dock.js'));
  fs.copyFileSync(path.join(ROOT, 'src/lang.js'), path.join(DIST, 'lang.js'));
  fs.copyFileSync(path.join(ROOT, 'src/blogsearch.js'), path.join(DIST, 'blogsearch.js'));
  fs.copyFileSync(path.join(ROOT, 'src/stats.js'), path.join(DIST, 'stats.js'));
  // The glass-bending filters for Chrome-based browsers (see "Liquid glass" in src/style.css). The little pictures
  // inside say how far to push the background near the edge of a shape; made by scripts/make-lens-maps.py.
  {
    const lens = (id, file, scale) => {
      const png = fs.readFileSync(path.join(ROOT, 'src', file)).toString('base64');
      return (
        `<filter id="${id}" x="0" y="0" width="1" height="1" filterUnits="objectBoundingBox" primitiveUnits="objectBoundingBox" color-interpolation-filters="sRGB">` +
        `<feImage color-interpolation-filters="sRGB" href="data:image/png;base64,${png}" x="0" y="0" width="1" height="1" preserveAspectRatio="none" result="m"/>` +
        `<feDisplacementMap color-interpolation-filters="sRGB" in="SourceGraphic" in2="m" scale="${scale}" xChannelSelector="R" yChannelSelector="G"/></filter>`
      );
    };
    fs.writeFileSync(
      path.join(DIST, 'lg.svg'),
      `<svg xmlns="http://www.w3.org/2000/svg"><defs>${lens('lg-pill', 'lens-pill.png', '.14')}${lens('lg-round', 'lens-round.png', '.26')}${lens('lg-card', 'lens-card.png', '.09')}</defs></svg>\n`,
    );
  }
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
        updated: /^\d{4}-\d{2}-\d{2}$/.test(String(meta.updated || '')) ? String(meta.updated) : '', // optional "updated: 2027-01-05" in the post's header
        image: meta.image || '',
        labels: (meta.labels || '').split(',').map((l) => l.trim()).filter(Boolean),
        source: meta.source || '',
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

// Links to apps and websites in a post (a link on its own line, or an app-store link in a list) are shown as buttons.
// The button always says where it goes (Google Play, App Store, Amazon ... or the site's own address), so nobody is
// misled; shop links keep rel="sponsored". Video links and pictures stay as they were.
const DL_SVG = (d) =>
  `<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const DL_ICONS = {
  app: DL_SVG('<path d="M12 3v12"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>'),
  shop: DL_SVG('<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2.5 3.5h3l2.4 11.2a1 1 0 0 0 1 .8h8.9a1 1 0 0 0 1-.8L20.5 8H6.2"/>'),
  web: DL_SVG('<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18z"/>'),
};
function dlInfo(url) {
  const host = hostOf(url).replace(/^www\./, '');
  if (/(^|\.)play\.google\.com$/i.test(host)) return { kind: 'app', hint: 'Google Play' };
  if (/(^|\.)apps\.apple\.com$/i.test(host)) return { kind: 'app', hint: 'App Store' };
  const store = storeOf(url);
  if (store) return { kind: 'shop', hint: store };
  return { kind: 'web', hint: host };
}
const isVideoLink = (url) => /(^|\.)(youtube\.com|youtu\.be)$/i.test(hostOf(url));
function dlButton(a, inline) {
  const m = /^<a ([^>]*)>([\s\S]*?)<\/a>$/.exec(a);
  const attrs = m[1];
  const href = (/href="([^"]*)"/.exec(attrs) || [])[1] || '';
  const url = href.replace(/&amp;/g, '&');
  const { kind, hint } = dlInfo(url);
  const plain = m[2].replace(/<[^>]+>/g, '').toLowerCase(); // no need to repeat "Google Play" under a label that already says it
  return (
    `<a class="btn btn-outline dl-btn${inline ? ' dl-inline' : ''}" ${attrs}>` +
    `<span class="dl-ico">${DL_ICONS[kind]}</span>` +
    `<span class="dl-txt"><span class="dl-main">${m[2]}</span>${plain.includes(hint.toLowerCase()) ? '' : `<small>${esc(hint)}</small>`}</span></a>`
  );
}
function buttonizeLinks(html) {
  const A = /<a\b[^>]*>[\s\S]*?<\/a>/g;
  const external = (a) => /href="https?:/i.test(a) && !/<img\b/i.test(a) && !isVideoLink((/href="([^"]*)"/.exec(a) || [])[1].replace(/&amp;/g, '&'));
  // 1) a paragraph that holds nothing but links: a row of buttons
  html = html.replace(/<p>([\s\S]*?)<\/p>/g, (whole, inner) => {
    const links = inner.match(A);
    if (!links || !links.every(external)) return whole;
    const rest = inner.replace(A, '').replace(/<\/?(strong|em)>|<br\s*\/?>|&nbsp;|[\s·|•,–—-]/g, '');
    if (rest) return whole;
    return `<div class="dl-row">${links.map((a) => dlButton(a, false)).join('')}</div>`;
  });
  // 2) an app-store link at the start of a list item ("- [**App**](store link) · what it does")
  html = html.replace(/<li>(\s*(?:<strong>)?)(<a\b[^>]*>[\s\S]*?<\/a>)/g, (whole, pre, a) => {
    const url = ((/href="([^"]*)"/.exec(a) || [])[1] || '').replace(/&amp;/g, '&');
    if (!external(a) || dlInfo(url).kind !== 'app') return whole;
    return `<li class="dl-item">${pre}${dlButton(a, true)}`;
  });
  return html;
}

const PAGE_ORDER = ['about', 'contact', 'privacy', 'disclosure', 'terms'];
const pages = loadMdDir('content/pages').sort((a, b) => PAGE_ORDER.indexOf(a.slug) - PAGE_ORDER.indexOf(b.slug));
const posts = loadMdDir('content/posts').sort((a, b) => (a.date === b.date ? (a.slug < b.slug ? -1 : 1) : a.date < b.date ? 1 : -1));

// Topics (Blogger labels): /blog/label/<topic>/
// "TIPS & TRICKS" (all capitals, as Blogger often has it) is shown as "Tips & Tricks".
const prettyLabel = (s) =>
  s === s.toUpperCase() && /[A-Z]/.test(s) ? s.toLowerCase().replace(/(^|[\s&(/-])([a-z])/g, (m, a, b) => a + b.toUpperCase()) : s;
const topics = new Map();
for (const post of posts) {
  for (const label of post.labels) {
    const key = label.toLowerCase();
    if (!topics.has(key)) topics.set(key, { label: prettyLabel(label), slug: '', posts: [] });
    topics.get(key).posts.push(post);
  }
}
const topicList = [...topics.values()].sort((a, b) => b.posts.length - a.posts.length || a.label.localeCompare(b.label));
{
  const taken = new Set();
  topicList.forEach((t, i) => {
    const base = slugify(t.label) || `topic-${i + 1}`;
    let slug = base;
    for (let n = 2; taken.has(slug); n++) slug = `${base}-${n}`;
    taken.add(slug);
    t.slug = slug;
  });
}
const topicOf = (label) => topics.get(label.toLowerCase());
const POSTS_PER_PAGE = 12;

// The blog menu: the topics named in data/site.json (blog.menu); without that, the biggest topics.
// Lyrics are their own section (/lyrics/): a post with one of the labels in site.lyrics.labels belongs there, not to the blog.
const lyricLabelSet = new Set((site.lyrics.labels || []).map((l) => String(l).trim().toLowerCase()).filter(Boolean));
const isLyric = (post) => post.labels.some((l) => lyricLabelSet.has(l.toLowerCase()));
const lyricPosts = posts.filter(isLyric);
const blogPosts = posts.filter((x) => !isLyric(x));
const lyricsName = site.lyrics.name || ui.lyrics;
const lyricsTagline = site.lyrics.tagline || ui.lyricsIntro;
const blogName = site.blog.name || ui.blog;
const blogTagline = site.blog.tagline || ui.blogIntro;

/* ---- short links: vcshopy.com/<name> opens a post or a product ----
   data/shortlinks.json keeps one name per page for good: a name that was pasted into a YouTube description must never change.
   Keys: a post's file name ("wifi-calling-malayalam"), or "p/" + a product's page name ("p/pink-heart-print-baby-blanket-...").
   A new post or product without a name gets one made from its name, and the name is added to that file (commit it with the page).
   public/_redirects holds the hand-made ones (anything that is neither a post nor a product). */
const SHORT_FILE = path.join(ROOT, 'data/shortlinks.json');
const manualRedirects = fs.existsSync(path.join(ROOT, 'public/_redirects')) ? fs.readFileSync(path.join(ROOT, 'public/_redirects'), 'utf8') : '';
function makeShortLinks(items) {
  let saved = {};
  try { saved = JSON.parse(fs.readFileSync(SHORT_FILE, 'utf8')); } catch { /* no file yet */ }
  const reserved = new Set(['about', 'contact', 'privacy', 'terms', 'disclosure', 'blog', 'lyrics', 'p', 'api', 'stats', 'moderate', 'images', 'shortlinks', 'search', 'sitemap', 'robots', '404']);
  for (const pg of pages) reserved.add(pg.slug.toLowerCase());
  for (const f of fs.readdirSync(path.join(ROOT, 'public'))) reserved.add(f.replace(/\.[^.]+$/, '').toLowerCase());
  for (const line of manualRedirects.split('\n')) {
    const m = line.trim().match(/^\/([^\s*:]+)\s/);
    if (m) reserved.add(m[1].toLowerCase());
  }
  const valid = (n) => /^[a-z0-9]+(-[a-z0-9]+)*$/.test(n) && n.length <= 30 && !reserved.has(n);
  const used = new Set();
  const out = {};
  for (const it of items) {
    const n = saved[it.key];
    if (n && valid(n) && !used.has(n)) { out[it.key] = n; used.add(n); }
  }
  const STOP = new Set('malayalam lyrics lyric song songs how to a an the for in of and with your you is are what this that on at by from it will can do does best new ultimate complete guide must know now check using use'.split(' '));
  let added = 0;
  for (const it of [...items].sort((x, y) => (x.key < y.key ? -1 : 1))) {
    if (out[it.key]) continue;
    const words = it.slug.split('-').filter((w) => w && !STOP.has(w));
    let base = words.slice(0, 2).join('-');
    if (base.length > 16) base = words[0] || '';
    base = base.slice(0, 16).replace(/-+$/, '') || 'page';
    let n = base;
    for (let i = 2; !valid(n) || used.has(n); i++) n = `${base}-${i}`;
    out[it.key] = n;
    used.add(n);
    added++;
    console.log(`  short link: /${n} -> ${it.key} (new, saved in data/shortlinks.json)`);
  }
  if (added) {
    const all = { ...saved, ...out };
    fs.writeFileSync(SHORT_FILE, `${JSON.stringify(Object.fromEntries(Object.entries(all).sort(([x], [y]) => (x < y ? -1 : 1))), null, 2)}\n`);
  }
  return out;
}
const blogMenuTopics = [];
for (const name of site.blog.menu && site.blog.menu.length ? site.blog.menu : topicList.filter((t) => t.posts.length >= 4).slice(0, 6).map((t) => t.label)) {
  const t = topicOf(String(name));
  if (t && !blogMenuTopics.includes(t) && !lyricLabelSet.has(t.label.toLowerCase())) blogMenuTopics.push(t);
}

/* --------------------------------------------------------------- products */

const AFF_REL = 'sponsored nofollow noopener';
const priceCfg = site.prices;
const hideFor = new Set((priceCfg.hideFor || []).map((s) => String(s).toLowerCase()));

// Prices fetched automatically (npm run prices / GitHub workflow) live in data/prices.json.
const autoOnly = new Set((priceCfg.autoOnly || []).map((s) => String(s).toLowerCase()));
const autoMaxAgeMs = (Number(priceCfg.autoMaxAgeHours) || 24) * 3600000;
let autoItems = {};
try {
  autoItems = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/prices.json'), 'utf8')).items || {};
} catch {
  /* no automatic prices yet */
}
const autoStats = { eligible: 0, used: 0, stale: 0 };

// Price history (data/price-history.json) is shown for these stores only.
const histStores = new Set((priceCfg.historyStores || []).map((s) => String(s).toLowerCase()));
const histData = priceHistory.load(path.join(ROOT, 'data/price-history.json'));

const money = (n) => `${priceCfg.currency}${n.toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;

function parsePrice(v) {
  if (v === undefined || v === null || v === '') return null;
  const n = Number(String(v).replace(/[^\d.]/g, ''));
  return Number.isFinite(n) && n > 0 ? n : null;
}

// "17 December 2026" for a date, "17 December 2026, 3:30 pm IST" when the value has a time.
const fmtStamp = (v) => {
  const t = new Date(v);
  if (Number.isNaN(t.getTime())) return '';
  if (String(v).length <= 10) return fmtDate(v);
  const tz = priceCfg.timezone || 'Asia/Kolkata';
  try {
    const text = t.toLocaleString('en-IN', { day: 'numeric', month: 'long', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true, timeZone: tz });
    return `${text.replace(' at ', ', ')}${tz === 'Asia/Kolkata' ? ' IST' : ''}`;
  } catch {
    return fmtDate(v);
  }
};

const fmtDate = (d) => {
  const t = new Date(d);
  return Number.isNaN(t.getTime())
    ? ''
    : t.toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
};

// "19 Dec 2026" (in the site's time zone) for a history time stamp
const fmtShort = (v) => {
  const t = new Date(v);
  if (Number.isNaN(t.getTime())) return '';
  try {
    return t.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: priceCfg.timezone || 'Asia/Kolkata' });
  } catch {
    return fmtDate(v);
  }
};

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
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600"><rect width="600" height="600" fill="hsl(${hue} 45% 92%)"/>` +
      `<text x="300" y="345" font-family="Inter,Arial,sans-serif" font-size="160" font-weight="600" text-anchor="middle" fill="hsl(${hue} 35% 45%)">${esc(letters)}</text></svg>`,
  );
  return webPath;
}

function coverPlaceholder(title, key) {
  let hue = 0;
  for (const ch of title) hue = (hue * 31 + ch.codePointAt(0)) % 360;
  const words = title.split(/\s+/).filter(Boolean);
  const lines = [''];
  for (const w of words) {
    const last = lines[lines.length - 1];
    if (last && (last + ' ' + w).length > 14 && lines.length < 3) lines.push(w);
    else lines[lines.length - 1] = last ? `${last} ${w}` : w;
  }
  const text = lines
    .map((l, i) => `<tspan x="600" dy="${i === 0 ? 0 : 108}">${esc(l)}</tspan>`)
    .join('');
  const y = 400 - ((lines.length - 1) * 108) / 2 + 34;
  const webPath = `/images/ph/${key}.svg`;
  placeholders.set(
    webPath,
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">` +
      `<stop offset="0" stop-color="hsl(${hue} 70% 82%)"/><stop offset="1" stop-color="hsl(${(hue + 40) % 360} 65% 66%)"/></linearGradient></defs>` +
      `<rect width="1200" height="800" fill="url(#g)"/><circle cx="1010" cy="170" r="260" fill="#fff" fill-opacity=".22"/>` +
      `<circle cx="140" cy="700" r="220" fill="#fff" fill-opacity=".18"/>` +
      `<text x="600" y="${y}" font-family="Poppins,Arial,sans-serif" font-size="100" font-weight="700" text-anchor="middle" fill="hsl(${hue} 45% 24%)">${text}</text></svg>`,
  );
  return webPath;
}

// How far below the store's "maximum retail price" the price is: whole %, rounded DOWN (the stores themselves round down).
const offPercent = (mrp, price) => (mrp && price > 0 && mrp > price ? Math.floor(((mrp - price) / mrp) * 100) : 0);

function normOffer(o, label, defaultUpdated) {
  const link = String((o && o.link) || '').trim();
  if (!/^https?:\/\//i.test(link)) {
    warn(`${label}: an offer's "link" must start with http:// or https:// — that offer was skipped`);
    return null;
  }
  const store = String(o.store || '').trim() || storeOf(link) || hostOf(link).replace(/^www\./, '');
  const hidden = !priceCfg.show || hideFor.has(store.toLowerCase());
  let price = parsePrice(o.price);
  if (o.price !== undefined && o.price !== '' && price === null) warn(`${label}: could not read the price "${o.price}" for ${store}`);
  let updated = String(o.updated || defaultUpdated || '').trim();
  if (updated && !/^\d{4}-\d{2}-\d{2}$/.test(updated)) warn(`${label}: dates must look like 2026-12-31 (got "${updated}")`);

  // An automatic price (from the store's own API) wins over a typed one.
  let auto = false;
  let out = false;
  let mrp = null; // the store's own "maximum retail price", kept only to show how far the price is below it
  const ref = refFor({ ...o, link });
  if (ref && !hidden) {
    autoStats.eligible++;
    const hit = autoItems[ref.key];
    if (hit) {
      if (Date.now() - Date.parse(hit.updated) <= autoMaxAgeMs) {
        auto = true;
        updated = String(hit.updated);
        if (hit.inStock === false || !(Number(hit.price) > 0)) {
          price = null;
          out = hit.inStock === false;
        } else {
          price = Number(hit.price);
          if (Number(hit.mrp) > price) mrp = Number(hit.mrp);
        }
        autoStats.used++;
      } else autoStats.stale++;
    }
  }
  // Some programs (Amazon) only allow prices that come from their API: typed prices are not shown.
  if (!auto && autoOnly.has(store.toLowerCase())) price = null;
  if (hidden) price = null;
  if (price === null || offPercent(mrp, price) < 5) mrp = null; // under 5% is not worth a label
  return { store, key: slugify(store) || 'store', link: withFlipkartId(withAmazonTag(link)), price, mrp, updated, auto, out, ref: ref && !hidden ? ref.key : '' };
}

const products = [];

/* ---- what is "trending": chosen automatically at every build (prices are re-checked every 3 hours) ---- */

const DAY_MS = 86400000;

// How much the price fell in the last few days: today's price against the highest price seen in that window (whole %).
function recentDrop(blocks) {
  const from = Date.now() - Math.max(1, Number(site.cover.dropDays) || 14) * DAY_MS;
  let best = 0;
  for (const b of blocks || []) {
    const pts = (b.points || [])
      .map((pt) => [Date.parse(pt[0]), Number(pt[1])])
      .filter((pt) => pt[0] >= from && pt[1] > 0)
      .sort((a, z) => a[0] - z[0]);
    if (pts.length < 2) continue;
    const now = pts[pts.length - 1][1];
    const before = Math.max(...pts.slice(0, -1).map((pt) => pt[1]));
    if (before > now) best = Math.max(best, Math.round(((before - now) / before) * 100));
  }
  return best;
}

const dayHash = (text) => {
  let h = 2166136261;
  for (const ch of text) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0;
  return h;
};

// Picks the products for the home-page slideshow. A product scores for: pinned by hand ("trending": true),
// a recent price drop, being new, plus a small daily shuffle so equal products take turns.
// At most "perBrand" slides come from the same brand, so one brand cannot fill the whole slideshow.
function pickCoverItems(list, n) {
  const cfg = site.cover;
  if (!cfg.auto) return [...list.filter((p) => p.trending), ...list.filter((p) => !p.trending)].slice(0, n).map((p) => ({ p, why: p.trending ? 'trending' : 'new' }));
  const today = new Date().toISOString().slice(0, 10);
  const newDays = Math.max(1, Number(cfg.newDays) || 14);
  const minDrop = Math.max(1, Number(cfg.minDrop) || 3);
  const minOffer = Math.max(5, Number(cfg.minOffer) || 20);
  const newSlots = Math.max(0, Math.min(n, Number.isFinite(Number(cfg.newSlots)) ? Math.floor(Number(cfg.newSlots)) : 3));
  const scored = list
    .filter((p) => inShop(p) && p.realPhoto && p.offers.some((o) => !o.out))
    .map((p) => {
      const age = p.added ? (Date.now() - Date.parse(`${p.added}T00:00:00Z`)) / DAY_MS : Infinity;
      const isNew = age >= 0 && age <= newDays;
      const isDrop = p.drop >= minDrop;
      let score = (dayHash(`${p.slug}|${today}`) % 1000) / 1000 * 12;
      if (isNew) score += 40 + (newDays - age) * 2;
      if (isDrop) score += 30 + Math.min(p.drop, 40) * 2;
      if (p.offPct >= minOffer) score += 10 + Math.min(p.offPct, 60) * 0.5; // a real discount to show on the slide
      if (p.trending) score += 1000;
      return { p, score, age, isNew, why: p.trending ? 'trending' : isDrop ? 'drop' : isNew ? 'new' : 'featured' };
    })
    .sort((a, z) => z.score - a.score || a.p.order - z.p.order);
  const brandOf = (p) => (p.brand || p.title.split(/\s+/)[0]).toLowerCase();
  const perBrand = Math.max(1, Number(cfg.perBrand) || 2);
  const out = [];
  const room = (c) => out.length < n && !out.includes(c) && out.filter((x) => brandOf(x.p) === brandOf(c.p)).length < perBrand;
  // 1) products pinned by hand, 2) the newest products (they always get a place, so a new product reaches the cover by itself),
  // 3) the best of the rest (price drops, big discounts, a little daily shuffle)
  for (const c of scored) if (c.p.trending && room(c)) out.push(c);
  const fresh = scored.filter((c) => c.isNew && !c.p.trending).sort((a, z) => a.age - z.age || a.p.order - z.p.order);
  let taken = 0;
  for (const c of fresh) if (taken < newSlots && room(c)) { out.push(c); taken++; }
  for (const c of scored) if (room(c)) out.push(c);
  for (const c of scored) if (out.length < n && !out.includes(c)) out.push(c);
  return out;
}
const usedSlugs = new Set();
const sampleTitles = [];
const noDescription = [];
const missingDate = [];
const stale = [];

const pendingTitles = [];
rawProducts.forEach((p, i) => {
  // "pending": true = the product is written but still waits for its photo (the "Add Flipkart products" action completes it)
  if (p && p.pending) {
    pendingTitles.push(String(p.title || '').trim() || `#${i + 1}`);
    return;
  }
  const title = String(p.title || '').trim();
  const label = `products.json #${i + 1} (${title || 'untitled'})`;
  if (!title) {
    warn(`${label}: missing "title" — skipped`);
    return;
  }
  const rawOffers = Array.isArray(p.offers) ? p.offers : p.link ? [{ link: p.link, price: p.price, store: p.store }] : [];
  const seen = new Set();
  const offers = rawOffers
    .map((o) => normOffer(o, label, String(p.priceUpdated || '').trim()))
    .filter(Boolean)
    .filter((o) => {
      if (seen.has(o.key)) {
        warn(`${label}: store "${o.store}" is listed twice — the duplicate was ignored`);
        return false;
      }
      seen.add(o.key);
      return true;
    });
  if (!offers.length) {
    warn(`${label}: no valid store links under "offers" — skipped`);
    return;
  }

  // cheapest first; offers without a price keep their order at the end
  const priced = offers.filter((o) => o.price !== null).sort((a, b) => a.price - b.price);
  const sorted = [...priced, ...offers.filter((o) => o.price === null)];
  const min = priced.length ? priced[0].price : null;
  const showBest = priced.length >= 2 && priced[priced.length - 1].price > min;
  sorted.forEach((o) => {
    o.best = showBest && o.price === min;
  });

  const historyBlocks = sorted
    .filter((o) => o.ref && histStores.has(o.ref.split(':')[0]))
    .map((o) => {
      const points = histData.series[o.ref];
      const st = priceHistory.stats(points);
      return st ? { store: o.store, points, stats: st } : null;
    })
    .filter(Boolean);

  let slug = slugify(p.slug || title) || `product-${i + 1}`;
  for (let n = 2; usedSlugs.has(slug); n++) slug = `${slugify(p.slug || title) || 'product'}-${n}`;
  usedSlugs.add(slug);

  const images = [].concat(p.images || p.image || []).map((s) => String(s).trim()).filter(Boolean);
  const description = String(p.description || '').trim();
  const isSample = Boolean(p.sample);
  if (isSample) sampleTitles.push(title);
  else {
    if (!images.length) warn(`${label}: no "image" — a grey placeholder is shown`);
    if (!p.category) warn(`${label}: no "category" — it will only appear under "All"`);
    if (description.split(/\s+/).filter(Boolean).length < 40) noDescription.push(title);
    for (const o of priced.filter((x) => !x.auto)) {
      if (!o.updated) missingDate.push(title);
      else if ((Date.now() - Date.parse(`${o.updated}T00:00:00Z`)) / 86400000 > Number(priceCfg.maxAgeDays || 7)) stale.push(title);
    }
  }

  const dates = offers.filter((o) => (o.price !== null || o.out) && o.updated).map((o) => o.updated).sort((a, b) => Date.parse(a) - Date.parse(b));
  const maxPrice = priced.length ? priced[priced.length - 1].price : null;
  products.push({
    order: products.length,
    id: `c${products.length + 1}`,
    saving: showBest ? maxPrice - min : 0,
    slug,
    url: `/p/${slug}/`,
    title,
    category: String(p.category || '').trim(),
    brand: String(p.brand || '').trim(),
    summary: String(p.summary || '').trim(),
    description,
    highlights: (Array.isArray(p.highlights) ? p.highlights : []).map((h) => String(h).trim()).filter(Boolean),
    tags: (Array.isArray(p.tags) ? p.tags : []).map((t) => String(t).trim()).filter(Boolean),
    reel: /^https?:\/\//i.test(String(p.reel || '')) ? String(p.reel).trim() : '',
    video: youtubeVideo(p),
    images: images.length ? images : [placeholder(title, `p${i + 1}`)],
    trending: Boolean(p.trending),
    added: /^\d{4}-\d{2}-\d{2}$/.test(String(p.added || '')) ? String(p.added) : '',
    type: String(p.type || '').trim(),
    family: String(p.family || '').trim(),
    variant: String(p.variant || '').trim(),
    familyLead: Boolean(p.familyLead),
    drop: recentDrop(historyBlocks),
    // the biggest "% below the store's MRP" among the offers (Flipkart); shown as an "Offer" seal on the cover
    offPct: Math.max(0, ...sorted.map((o) => offPercent(o.mrp, o.price))),
    // cover: wide picture for the home-page slideshow. Without one we use the product photo
    // (shown whole on a blurred copy of itself) or, for sample products, a generated wide picture.
    cover: String(p.cover || '').trim() || (images.length ? '' : coverPlaceholder(title, `c${i + 1}`)),
    realPhoto: images.length > 0,
    offers: sorted,
    history: historyBlocks,
    lowest: min,
    priceCount: priced.length,
    updated: dates.length ? dates[dates.length - 1] : '',
  });
});

const uniq = (list) => [...new Set(list)];

// A "family" is one product sold in several versions, e.g. a filter in many sizes ("family" and "variant" in products.json).
// The shop lists the first one only (or the one with "familyLead": true); the others are reached with the size buttons on its page,
// and they are kept out of search engines because their text is almost the same.
const sizeNum = (p) => parseFloat(String(p.variant).replace(/[^\d.]/g, '')) || 0;
const families = new Map();
for (const p of products) if (p.family) families.set(p.family, [...(families.get(p.family) || []), p]);
for (const members of families.values()) {
  const lead = members.find((m) => m.familyLead) || members.slice().sort((a, z) => a.order - z.order)[0];
  const sizes = members.slice().sort((a, z) => sizeNum(a) - sizeNum(z) || a.order - z.order);
  members.forEach((m) => {
    m.sizes = sizes;
    m.isLead = m === lead;
  });
}
const inShop = (p) => !p.family || p.isLead;
const shopProducts = products.filter(inShop);
// short names for every post and every product (see makeShortLinks)
const shortOf = makeShortLinks([...posts.map((x) => ({ key: x.slug, slug: x.slug })), ...products.map((p) => ({ key: `p/${p.slug}`, slug: p.slug }))]);
const shortAbs = (key) => (shortOf[key] ? absolute(`/${shortOf[key]}`) || u(`/${shortOf[key]}`) : '');
// "More like this": products of the same kind ("type" in data/products.json, e.g. "Baby bottles"). A product gets the
// button when at least one other product in the shop has the same type.
const typeCount = new Map();
for (const p of products) p.typeSlug = p.type ? slugify(p.type) : '';
for (const p of shopProducts) if (p.typeSlug) typeCount.set(p.typeSlug, (typeCount.get(p.typeSlug) || 0) + 1);
for (const p of products) p.hasMore = Boolean(p.typeSlug) && (typeCount.get(p.typeSlug) || 0) >= 2;
if (pendingTitles.length) console.log(`  ℹ ${pendingTitles.length} product(s) are not shown yet, waiting for their photo ("pending": true): ${pendingTitles.join('; ')}`);
if (sampleTitles.length) warn(`${sampleTitles.length} sample product(s) in data/products.json are still there — replace them with your own`);
if (noDescription.length) warn(`${noDescription.length} product(s) have no real "description" (under 40 words): add your own text, it helps AdSense approval — e.g. ${uniq(noDescription).slice(0, 3).join(', ')}`);
if (missingDate.length) warn(`${uniq(missingDate).length} product(s) show prices but have no "priceUpdated" date — e.g. ${uniq(missingDate).slice(0, 3).join(', ')}`);
if (stale.length) warn(`${uniq(stale).length} product(s) have prices older than ${priceCfg.maxAgeDays} days — update them or remove the price: ${uniq(stale).slice(0, 3).join(', ')}`);

// Live prices: the page asks /api/prices (functions/api/prices.js on Cloudflare Pages) when a product is opened.
// Off for --relative preview builds, when prices are hidden, or when "prices.liveApi" is "".
const liveIds = uniq(products.flatMap((p) => p.offers.map((o) => o.ref).filter(Boolean)));
const LIVE = Boolean(priceCfg.show && priceCfg.liveApi && !RELATIVE && liveIds.length);
// Anonymous counters (src/stats.js -> functions/api/stats.js -> the private page /stats/). Off with "stats": false in site.json.
const STATS_ON = site.stats !== false && !RELATIVE;
const liveUi = {
  cur: priceCfg.currency,
  tz: priceCfg.timezone || 'Asia/Kolkata',
  best: ui.bestPrice,
  save: ui.saveUpTo,
  out: ui.outOfStock,
  checking: ui.liveChecking,
  asof: ui.priceAsOf,
  off: ui.offMrp,
};
const hasLive = (p) => LIVE && p.offers.some((o) => o.ref);

const categories = uniq(products.map((p) => p.category).filter(Boolean));
const chipCategories = [
  ...site.categories.filter((c) => categories.includes(c)),
  ...categories.filter((c) => !site.categories.includes(c)),
];
const storeNames = uniq(products.flatMap((p) => p.offers.map((o) => o.store)));

/* -------------------------------------------------------------- templates */

const ARROW =
  '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></svg>';
const SEARCH_ICON =
  '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>';
const HEART_ICON =
  '<svg class="i-heart" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21.2l7.8-7.7 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>';
const CART_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>';
const CHEVRON =
  '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>';

const dot = (o) => `<span class="dot s-${o.key}" aria-hidden="true">${esc([...o.store][0].toUpperCase())}</span>`;
const fill2 = (tpl, vars) => tpl.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));

function head({ title, description, urlPath, type = 'website', noindex = false, image = '', jsonLd = null }) {
  const canonical = BASE ? `${BASE}${urlPath}` : '';
  // pages without their own picture share the site picture (public/og-image.png), when the site URL is known
  const ogImage = image || (BASE && fs.existsSync(path.join(ROOT, 'public', 'og-image.png')) ? `${BASE}/og-image.png` : '');
  const fonts =
    'https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Noto+Sans+Malayalam:wght@400;600&display=swap';
  return [
    '<meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    `<title>${esc(title)}</title>`,
    description && `<meta name="description" content="${esc(description)}">`,
    noindex && '<meta name="robots" content="noindex">',
    site.googleVerification && `<meta name="google-site-verification" content="${esc(site.googleVerification)}">`,
    canonical && `<link rel="canonical" href="${esc(canonical)}">`,
    `<meta name="theme-color" content="${accent}">`,
    `<meta property="og:title" content="${esc(title)}">`,
    description && `<meta property="og:description" content="${esc(description)}">`,
    `<meta property="og:type" content="${type}">`,
    `<meta property="og:site_name" content="${esc(site.name)}">`,
    canonical && `<meta property="og:url" content="${esc(canonical)}">`,
    ogImage && `<meta property="og:image" content="${esc(ogImage)}">`,
    '<meta name="twitter:card" content="summary">',
    `<link rel="icon" href="${u('/favicon.png')}" type="image/png" sizes="64x64">`,
    `<link rel="apple-touch-icon" href="${u('/apple-touch-icon.png')}">`,
    `<link rel="manifest" href="${u('/manifest.webmanifest')}">`,
    '<link rel="preconnect" href="https://fonts.googleapis.com">',
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
    // Chrome-based browsers on a phone or computer that can take it get the glass-bending filters (class "lg-refract")
    `<script>(function(d,n){if(/(Chrome|Edg|OPR)\\//.test(n.userAgent)&&(n.deviceMemory||8)>=4&&(n.hardwareConcurrency||8)>=4&&!matchMedia("(prefers-reduced-transparency: reduce)").matches)d.documentElement.classList.add("lg-refract")})(document,navigator)</script>`,
    `<link rel="stylesheet" href="${fonts}">`,
    `<link rel="stylesheet" href="${u('/style.css')}?v=${fileHash('src/style.css')}">`,
    jsonLd && `<script type="application/ld+json">${JSON.stringify(jsonLd).replace(/</g, '\\u003c')}</script>`,
    adsOn && `<meta name="google-adsense-account" content="${adsId}">`,
    adsOn &&
      `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${adsId}" crossorigin="anonymous"></script>`,
  ]
    .filter(Boolean)
    .join('\n');
}

const YT_ICON =
  '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><rect x="1.5" y="4.5" width="21" height="15" rx="4.5" fill="#e1251b"/><path d="M10 9l5.5 3L10 15z" fill="#fff"/></svg>';
// The "who is behind this" card, first thing in the footer of every shop, blog and lyrics page (words and photo: "author" in data/site.json)
function authorHtml(section) {
  const a = site.author || {};
  const t = a[section];
  if (!a.name || !t || !t.text) return '';
  const yt = t.youtube || (site.social && site.social.youtube) || '';
  // small, like a review card: round photo and name in one line, the words below
  return (
    `<section class="author" aria-label="${esc(a.name)}"><div class="author-head">` +
    (a.photo ? `<img class="author-photo" src="${u(a.photo)}" alt="${esc(a.name)}" width="60" height="60" loading="lazy" decoding="async">` : '') +
    `<div class="author-who"><h2 class="author-name">${a.hi ? `<span class="author-hi">${esc(a.hi)}</span> ` : ''}<span translate="no">${esc(a.name)}</span></h2>` +
    (t.role ? `<p class="author-role" translate="no">${esc(t.role)}</p>` : '') +
    `</div></div>` +
    `<p class="author-bio">${esc(t.text)}</p>` +
    (t.note ? `<p class="author-note">${esc(t.note)}</p>` : '') +
    (yt
      ? `<p class="author-links"><a class="author-yt" href="${esc(yt)}" target="_blank" rel="noopener">${YT_ICON}<span>${esc(t.youtubeLabel || a.youtubeLabel || 'YouTube')}</span></a></p>`
      : '') +
    `</section>`
  );
}

function footerHtml(section, withAuthor) {
  // The blog is reached only through the Shop | Blog switch at the top, not from the shop pages.
  const links = pages.map((p) => [p.slug, ui[p.slug] || p.title]);
  return (
    '<footer class="foot">' +
    (withAuthor ? authorHtml(section) : '') +
    `<nav aria-label="Footer">${links.map(([s, l]) => `<a href="${u(`/${s}/`)}">${esc(l)}</a>`).join('')}</nav>` +
    (storeNames.length ? `<p>${esc(ui.compareAt)}: ${esc(storeNames.join(' · '))}</p>` : '') +
    (site.affiliate.disclosure ? `<p>${esc(site.affiliate.disclosure)}</p>` : '') +
    `<p>© ${YEAR} ${esc(site.name)}</p></footer>`
  );
}

// Words inside glass buttons are shown through a small "barrel lens" (middle a little bigger, the two ends squeezed),
// so they look wrapped around a drop of water. It is a normal SVG filter on the text itself, so it also works on
// iPhone / Safari, which cannot bend the picture *behind* the glass. See src/lens-text.png and src/style.css (.lt).
const lt = (html) => `<span class="lt">${html}</span>`;
const LENS_DEFS =
  `<svg class="lg-defs" aria-hidden="true" focusable="false" width="0" height="0" style="position:absolute">` +
  `<filter id="lg-lens" x="0" y="0" width="1" height="1" primitiveUnits="objectBoundingBox" color-interpolation-filters="sRGB">` +
  `<feImage href="data:image/png;base64,${fs.readFileSync(path.join(ROOT, 'src/lens-text.png')).toString('base64')}" x="0" y="0" width="1" height="1" preserveAspectRatio="none" result="m"/>` +
  `<feDisplacementMap in="SourceGraphic" in2="m" scale=".1" xChannelSelector="R" yChannelSelector="G"/></filter></svg>`;

/* ------------------------------------------------------------- share / like / comments on blog posts */

const SHARE_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="m16 6-4-4-4 4"/><path d="M12 2v14"/></svg>';
const GLOBE_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18z"/></svg>';
const GRID_ICON =
  '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>';
const COMMENT_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';

// Real brand marks (Simple Icons, CC0): WhatsApp, Telegram, Facebook, X. Each one sits in a round badge.
// "full" marks are a coloured disc with the symbol cut out, so they sit on a white badge and fill all of it.
const BRAND_PATH = {
  whatsapp:
    'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z',
  telegram:
    'M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z',
  facebook:
    'M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z',
  x: 'M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z',
};
const strokeIcon = (inner) =>
  `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;
const fillIcon = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="currentColor"><path d="${d}"/></svg>`;
const MAIL_ICON = strokeIcon('<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="m22 7-10 6L2 7"/>');
const LINK_ICON = strokeIcon('<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>');
const MORE_ICON = strokeIcon('<circle cx="5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="19" cy="12" r="1.2"/>');

// the round badge with a platform's own mark
const badge = ({ svg, bg, fg = '#fff', full = false }) =>
  `<span class="sicon${full ? ' is-full' : ''}" style="background-color:${bg};color:${fg}" aria-hidden="true">${svg}</span>`;
const BADGE = {
  copy: badge({ svg: LINK_ICON, bg: '#2b2723' }),
  more: badge({ svg: MORE_ICON, bg: '#8a7a5c' }),
};

// Share always works: these are plain links to each app's own share page (no scripts, no tracking).
function shareTargets(title, url) {
  const e = encodeURIComponent;
  return [
    { label: 'WhatsApp', badge: badge({ svg: fillIcon(BRAND_PATH.whatsapp), bg: '#25d366' }), href: `https://wa.me/?text=${e(`${title}\n${url}`)}` },
    { label: 'Telegram', badge: badge({ svg: fillIcon(BRAND_PATH.telegram), bg: '#fff', fg: '#26a5e4', full: true }), href: `https://t.me/share/url?url=${e(url)}&text=${e(title)}` },
    { label: 'Facebook', badge: badge({ svg: fillIcon(BRAND_PATH.facebook), bg: '#fff', fg: '#0866ff', full: true }), href: `https://www.facebook.com/sharer/sharer.php?u=${e(url)}` },
    { label: 'X', badge: badge({ svg: fillIcon(BRAND_PATH.x), bg: '#111' }), href: `https://twitter.com/intent/tweet?text=${e(title)}&url=${e(url)}` },
    { label: 'Email', badge: badge({ svg: MAIL_ICON, bg: '#5b6b7f' }), href: `mailto:?subject=${e(title)}&body=${e(`${title}\n${url}`)}`, mail: true },
  ];
}

// small "Share" button under the post title (opens the share popup)
function topShareHtml() {
  return `<p class="top-share"><a class="btn btn-outline btn-sm" href="#share" data-share-open>${SHARE_ICON}${lt(esc(ui.share))}</a></p>`;
}

// the floating Share button: stays in the corner while reading. It starts hidden (is-away) and src/social.js shows it only
// while no ad, comment form or the bottom share bar is on screen, so it can never sit over an ad.
function shareFabHtml() {
  return `<a class="share-fab is-away" href="#share" data-share-open aria-label="${esc(ui.share)}">${SHARE_ICON}</a>`;
}

// the share popup: every platform as a big icon
function shareSheetHtml(post, url, heading = ui.sharePost, extraAttrs = '') {
  return (
    `<dialog class="sheet panel share-sheet" id="share-sheet" aria-labelledby="share-sheet-t"${extraAttrs}><div class="sheet-body">` +
    `<div class="sheet-head"><div class="sheet-ttl" tabindex="-1" autofocus><h3 id="share-sheet-t">${esc(heading)}</h3><p>${esc(post.title)}</p></div>` +
    `<button type="button" class="sheet-close" data-close aria-label="${esc(ui.close)}">×</button></div>` +
    `<div class="sheet-scroll"><ul class="share-grid">` +
    shareTargets(post.title, url)
      .map(
        (t, i) =>
          `<li><a class="share-item" href="${esc(t.href)}" data-tpl="${esc(shareTargets('{T}', '{U}')[i].href)}"${t.mail ? '' : ' target="_blank" rel="noopener noreferrer"'}>${t.badge}<span>${esc(t.label)}</span></a></li>`,
      )
      .join('') +
    `<li><button type="button" class="share-item" data-copy hidden>${BADGE.copy}<span>${esc(ui.copyLink)}</span></button></li>` +
    `<li><button type="button" class="share-item" data-share-native hidden>${BADGE.more}<span>${esc(ui.shareMore)}</span></button></li>` +
    `</ul><p class="social-msg" role="status" aria-live="polite" data-social-msg></p></div></div></dialog>`
  );
}

// the bar after the article: Like · Comment · Share, then the share buttons, then the floating button and the popup
function socialHtml(post, urlPath) {
  const url = shortAbs(post.slug) || absolute(urlPath) || u(urlPath); // the short link is what people copy and share
  const text = {
    copied: ui.linkCopied, liked: ui.liked, thanks: ui.commentThanks, live: ui.commentLive, name: ui.errName, text: ui.errText,
    links: ui.errLinks, slow: ui.errSlow, fail: ui.errFail, none: ui.noComments, comments: ui.commentsTitle,
  };
  return (
    `<section class="social" id="share" data-social data-slug="${esc(post.slug)}" data-api="${esc(u('/api/social'))}" data-views="${esc(u('/api/views'))}" ` +
    `data-title="${esc(post.title)}" data-url="${esc(url)}" data-ui="${esc(JSON.stringify(text))}">` +
    `<h2>${esc(ui.shareThis)}</h2>` +
    `<div class="social-actions">` +
    `<button type="button" class="btn btn-outline" data-like aria-pressed="false" hidden>${HEART_ICON}${lt(esc(ui.like))}<span class="count" data-like-count></span></button>` +
    `<a class="btn btn-outline" href="#comments" data-comment-jump hidden>${COMMENT_ICON}${lt(esc(ui.comment))}<span class="count" data-comment-count></span></a>` +
    `</div>` +
    `<ul class="share-list" aria-label="${esc(ui.shareOn)}">` +
    shareTargets(post.title, url)
      .map(
        (t) =>
          `<li><a class="btn btn-outline" href="${esc(t.href)}"${t.mail ? '' : ' target="_blank" rel="noopener noreferrer"'}>` +
          `${t.badge}${lt(esc(t.label))}</a></li>`,
      )
      .join('') +
    `<li><button type="button" class="btn btn-outline" data-copy hidden>${BADGE.copy}${lt(esc(ui.copyLink))}</button></li>` +
    `</ul><p class="social-msg" role="status" aria-live="polite" data-social-msg></p></section>` +
    shareFabHtml() +
    shareSheetHtml(post, url)
  );
}

// Share on a product page: the same popup as on blog posts, opened from a round button on the photo and from the button row.
// The link that is shared is the product page itself (never a store link), so it is the one to paste into a video or a bio.
// One popup per page. Every Share button names the product it is for (data-share-*), and src/social.js points the popup at it.
const productUrlAbs = (p) => shortAbs(`p/${p.slug}`) || absolute(p.url) || u(p.url);
const shareAttrs = (p) => `data-share-product data-share-title="${esc(p.title)}" data-share-url="${esc(productUrlAbs(p))}" aria-haspopup="dialog"`;
function productShareSheetHtml(p) {
  const text = { copied: ui.linkCopied };
  return shareSheetHtml(p, productUrlAbs(p), ui.shareProduct, ` data-title="${esc(p.title)}" data-url="${esc(productUrlAbs(p))}" data-ui="${esc(JSON.stringify(text))}"`);
}
// the same popup on the home page, where it is opened from the "Choose where to buy" popup of each product
function homeShareSheetHtml() {
  const url = absolute('/') || u('/');
  return shareSheetHtml({ title: site.name }, url, ui.shareProduct, ` data-title="${esc(site.name)}" data-url="${esc(url)}" data-ui="${esc(JSON.stringify({ copied: ui.linkCopied }))}"`);
}
function productSharePin(p) {
  return `<button type="button" class="fav share-pin js-only" ${shareAttrs(p)} aria-label="${esc(ui.shareProduct)}" title="${esc(ui.shareProduct)}">${SHARE_ICON}</button>`;
}

// comments: hidden until the visitor's browser confirms that the comment storage is connected
function commentsHtml() {
  return (
    `<section class="comments" id="comments" data-comments hidden>` +
    `<h2>${esc(ui.commentsTitle)} <span class="count" data-comment-total></span></h2>` +
    `<ul class="comment-list" data-comment-list></ul>` +
    `<p class="panel-empty" data-no-comments>${esc(ui.noComments)}</p>` +
    `<form class="comment-form" data-comment-form novalidate>` +
    `<label>${esc(ui.yourName)}<input name="name" maxlength="40" autocomplete="nickname" required></label>` +
    `<label>${esc(ui.yourComment)}<textarea name="text" maxlength="600" rows="4" required></textarea></label>` +
    `<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">` +
    `<p class="form-note">${esc(ui.commentNote)}</p>` +
    `<button type="submit" class="btn btn-solid">${lt(esc(ui.postComment))}</button>` +
    `<p class="form-msg" role="status" aria-live="polite" data-form-msg></p></form></section>`
  );
}

// section = 'shop' | 'blog' | 'lyrics': each has its own light shade of colour behind the glass (data-sec, see style.css)
function shell({ title, description, urlPath, body, type, noindex, image, jsonLd, bodyClass = '', slug = '', section = 'shop' }) {
  const needsJs = bodyClass === 'is-home' || bodyClass === 'is-product';
  const statsOn = STATS_ON && ['is-home', 'is-product', 'is-post', 'is-blog'].includes(bodyClass); // anonymous counters, see src/stats.js
  const wide = bodyClass !== 'is-home'; // home keeps the narrow app-style column; every other page is a bit wider
  return `<!DOCTYPE html>
<html lang="${esc(site.lang)}" data-sec="${section}" style="--accent:${accent};--accent2:${accent2};--accent-ink:${inkFor(accent)}">
<head>
${head({ title, description, urlPath, type, noindex, image, jsonLd })}
</head>
<body class="${bodyClass}"${statsOn ? ` data-stats="${esc(u('/api/stats'))}"` : ''}${needsJs && LIVE ? ` data-live-api="${esc(priceCfg.liveApi)}" data-live-ui="${esc(JSON.stringify(liveUi))}"` : ''}${needsJs ? ` data-catalog="${esc(u('/catalog.json'))}" data-list-ui="${esc(JSON.stringify(listUi))}"${slug ? ` data-slug="${esc(slug)}"` : ''}` : ''}>
${LENS_DEFS}
<a class="skip" href="#main">Skip to content</a>
<div class="page${wide ? ' page--wide' : ''}">
${body}
${footerHtml(section, ['is-home', 'is-product', 'is-blog', 'is-post'].includes(bodyClass))}
</div>
${['is-home', 'is-product', 'is-blog', 'is-post'].includes(bodyClass) ? dockHtml(section) : ''}
${languageSheetHtml()}
<script src="${u('/glass.js')}?v=${fileHash('src/glass.js')}" defer></script>
<script src="${u('/lang.js')}?v=${fileHash('src/lang.js')}" defer></script>
${['is-home', 'is-product', 'is-blog', 'is-post'].includes(bodyClass) ? `<script src="${u('/dock.js')}?v=${fileHash('src/dock.js')}" defer></script>` : ''}
${bodyClass === 'is-post' || bodyClass === 'is-product' || bodyClass === 'is-home' ? `<script src="${u('/social.js')}?v=${fileHash('src/social.js')}" defer></script>` : ''}
${bodyClass === 'is-blog' ? `<script src="${u('/blogsearch.js')}?v=${fileHash('src/blogsearch.js')}" defer></script>` : ''}
${needsJs || bodyClass === 'is-blog' ? `<script src="${u('/app.js')}?v=${fileHash('src/app.js')}" defer></script>` : ''}
${statsOn ? `<script src="${u('/stats.js')}?v=${fileHash('src/stats.js')}" defer></script>` : ''}
</body>
</html>
`;
}

/* ---- price history box (chart + lowest / highest) ---- */

function histVerdict(st) {
  if (st.count < 2) return ui.histStarting;
  if (st.highest.price === st.lowest.price) return ui.histFlat;
  if (st.current <= st.lowest.price) return ui.histAtLow;
  if (st.current >= st.highest.price) return ui.histAtHigh;
  return fill2(ui.histAboveLow, { amount: money(st.current - st.lowest.price), date: fmtShort(st.lowest.at) });
}

// A step chart (the price stays the same until the next point). Plain SVG made at build time, no JavaScript.
function historyChart(block) {
  const pts = block.points.filter((q) => Number(q[1]) > 0);
  const W = 480;
  const H = 230;
  const L = 60;
  const R = 16;
  const T = 18;
  const B = 34;
  const DAY = 86400000;
  const t0 = Date.parse(pts[0][0]);
  const span = Math.max(Math.max(Date.parse(pts[pts.length - 1][0]), Date.now()) - t0, DAY);
  const prices = pts.map((q) => q[1]);
  const lo = Math.min(...prices);
  const hi = Math.max(...prices);
  const pad = hi === lo ? Math.max(hi * 0.08, 1) : (hi - lo) * 0.2;
  const yMin = Math.max(0, lo - pad);
  const yMax = hi + pad;
  const x = (t) => L + ((t - t0) / span) * (W - L - R);
  const y = (v) => T + ((yMax - v) / (yMax - yMin)) * (H - T - B);
  const f = (n) => Math.round(n * 10) / 10;

  let d = `M${f(x(t0))} ${f(y(pts[0][1]))}`;
  for (let i = 1; i < pts.length; i++) d += `H${f(x(Date.parse(pts[i][0])))}V${f(y(pts[i][1]))}`;
  d += `H${f(x(t0 + span))}`;
  const area = `${d}V${H - B}H${f(x(t0))}Z`;

  const rows = hi === lo ? [hi] : [hi, lo];
  const grid = rows
    .map((v) => `<line class="hc-grid" x1="${L}" x2="${W - R}" y1="${f(y(v))}" y2="${f(y(v))}"/><text class="hc-txt" x="${L - 8}" y="${f(y(v)) + 5}" text-anchor="end">${esc(money(v))}</text>`)
    .join('');
  const first = fmtShort(t0);
  const lastLabel = fmtShort(t0 + span);
  const axis =
    `<text class="hc-txt" x="${L}" y="${H - 10}" text-anchor="start">${esc(first)}</text>` +
    (lastLabel !== first ? `<text class="hc-txt" x="${W - R}" y="${H - 10}" text-anchor="end">${esc(lastLabel)}</text>` : '');

  const st = block.stats;
  const dots = [];
  if (hi !== lo) {
    dots.push(`<circle class="hc-dot hc-low" cx="${f(x(Date.parse(st.lowest.at)))}" cy="${f(y(st.lowest.price))}" r="5"/>`);
    dots.push(`<circle class="hc-dot hc-high" cx="${f(x(Date.parse(st.highest.at)))}" cy="${f(y(st.highest.price))}" r="5"/>`);
  }
  dots.push(`<circle class="hc-dot hc-now" cx="${f(x(t0 + span))}" cy="${f(y(st.current))}" r="5"/>`);

  const label = `${block.store}: ${fmtShort(st.firstAt)} to ${lastLabel}, ${ui.histLow.toLowerCase()} ${money(st.lowest.price)}, ${ui.histHigh.toLowerCase()} ${money(st.highest.price)}, ${ui.histNow.toLowerCase()} ${money(st.current)}`;
  return (
    `<svg class="hist-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" preserveAspectRatio="xMidYMid meet">` +
    `${grid}<path class="hc-area" d="${area}"/><path class="hc-line" d="${d}"/>${dots.join('')}${axis}</svg>`
  );
}

function historyBlockHtml(b, multi) {
  const st = b.stats;
  const tile = (cls, name, price, at) =>
    `<div class="${cls}"><dt>${esc(name)}</dt><dd>${esc(money(price))}</dd>${at ? `<small>${esc(fmtShort(at))}</small>` : '<small>&nbsp;</small>'}</div>`;
  const showDates = st.count >= 2 && st.highest.price !== st.lowest.price;
  return (
    `<div class="hist-block">` +
    (multi ? `<h3 class="hist-store">${esc(b.store)}</h3>` : '') +
    `<p class="hist-sub">${esc(fill2(ui.histSub, { store: b.store, date: fmtShort(st.firstAt) }))}</p>` +
    `<dl class="hist-stats">` +
    tile('hs-now', ui.histNow, st.current, '') +
    tile('hs-low', ui.histLow, st.lowest.price, showDates ? st.lowest.at : '') +
    tile('hs-high', ui.histHigh, st.highest.price, showDates ? st.highest.at : '') +
    `</dl><p class="hist-verdict">${esc(histVerdict(st))}</p>` +
    (st.count >= 2 ? `<figure class="hist-chart">${historyChart(b)}</figure>` : '') +
    `</div>`
  );
}

function historyHtml(p) {
  if (!p.history.length) return '';
  return (
    `<section class="history" id="price-history" aria-labelledby="price-history-h">` +
    `<h2 class="compare-h" id="price-history-h">${esc(ui.histTitle)}</h2>` +
    p.history.map((b) => historyBlockHtml(b, p.history.length > 1)).join('') +
    `<p class="fine">${esc(ui.histFine)}</p></section>`
  );
}

/* ---- wishlist, cart and recently viewed (kept in the visitor's own browser, see app.js) ---- */

const listUi = {
  cur: priceCfg.currency,
  wish: ui.wishlist,
  addWish: ui.addWish,
  savedWish: ui.savedWish,
  removeWish: ui.removeWish,
  addCart: ui.addCart,
  inCart: ui.inCart,
  cart: ui.cart,
  wishEmpty: ui.wishEmpty,
  cartEmpty: ui.cartEmpty,
  cartNote: ui.cartNote,
  estTotal: ui.estTotal,
  estNote: ui.estNote,
  unpriced: ui.unpriced,
  remove: ui.remove,
  clearAll: ui.clearAll,
  from: ui.fromPrice,
  view: ui.viewProduct,
  qty: ui.quantity,
  buyOn: ui.buyOn,
  fail: ui.loadFail,
};

// "Wishlist" and "Add to cart" buttons for one product (popup and product page)
function listActions(p, size, withShare = false) {
  const cls = size === 'sm' ? 'btn btn-outline btn-sm' : 'btn btn-outline';
  return (
    `<div class="p-actions js-only">` +
    `<button type="button" class="${cls}" data-fav="${esc(p.slug)}" aria-pressed="false">${HEART_ICON}<span class="lt" data-fav-text>${esc(ui.addWish)}</span></button>` +
    `<button type="button" class="${cls}" data-cart="${esc(p.slug)}">${CART_ICON}<span class="lt" data-cart-text>${esc(ui.addCart)}</span></button>` +
    (withShare ? `<button type="button" class="${cls}" ${shareAttrs(p)}>${SHARE_ICON}<span class="lt">${esc(ui.share)}</span></button>` : '') +
    `</div>`
  );
}

// Languages in the picker: the name in its own script, then Google's code. English is the original text.
const LANGS = [
  ['en', 'English'], ['ml', 'മലയാളം'], ['hi', 'हिन्दी'], ['ta', 'தமிழ்'], ['te', 'తెలుగు'], ['kn', 'ಕನ್ನಡ'], ['mr', 'मराठी'],
  ['bn', 'বাংলা'], ['gu', 'ગુજરાતી'], ['pa', 'ਪੰਜਾਬੀ'], ['ur', 'اردو'], ['or', 'ଓଡ଼ିଆ'], ['ar', 'العربية'],
];

function languageSheetHtml() {
  return (
    `<dialog class="sheet panel lang-sheet js-only" id="lang-sheet" aria-labelledby="lang-sheet-t"><div class="sheet-body">` +
    `<div class="sheet-head"><div class="sheet-ttl" tabindex="-1" autofocus><h3 id="lang-sheet-t">${esc(ui.language)}</h3><p>${esc(ui.languageNote)}</p></div>` +
    `<button type="button" class="sheet-close" data-close aria-label="${esc(ui.close)}">×</button></div>` +
    `<div class="sheet-scroll"><ul class="lang-grid" translate="no">` +
    LANGS.map(([code, name]) => `<li><button type="button" class="btn btn-outline btn-sm" data-lang="${code}" lang="${code}">${lt(esc(name))}</button></li>`).join('') +
    `</ul><button type="button" class="btn btn-outline btn-sm lang-orig" data-lang-orig hidden>${esc(ui.showOriginal)}</button><p class="sheet-fine">${esc(ui.languageFine)}</p></div></div></dialog>`
  );
}

// the round language button (every page)
const langButton = () =>
  `<button type="button" class="q-btn" data-lang-open aria-haspopup="dialog" aria-label="${esc(ui.language)}" title="${esc(ui.language)}">${GLOBE_ICON}</button>`;

// the round buttons (language, wishlist, cart) with their counters; wishlist and cart are on shop pages only
function quickHtml(shop = true) {
  if (!shop) return `<div class="quick js-only">${langButton()}</div>`;
  const btn = (id, icon, label, kind) =>
    `<button type="button" class="q-btn" data-open="${id}" aria-haspopup="dialog" aria-label="${esc(label)}" title="${esc(label)}">${icon}<span class="q-count" data-count="${kind}" hidden>0</span></button>`;
  return `<div class="quick js-only">${langButton()}${btn('panel-wish', HEART_ICON, ui.wishlist, 'wish')}${btn('panel-cart', CART_ICON, ui.cart, 'cart')}</div>`;
}

function panelsHtml() {
  const panel = (kind, title, extra = '') =>
    `<dialog class="sheet panel" id="panel-${kind}" aria-labelledby="panel-${kind}-t"><div class="sheet-body">` +
    `<div class="sheet-head"><div class="sheet-ttl" tabindex="-1" autofocus><h3 id="panel-${kind}-t">${esc(title)}</h3></div>` +
    `<button type="button" class="sheet-close" data-close aria-label="${esc(ui.close)}">×</button></div>` +
    `<div class="sheet-scroll" data-panel="${kind}">${extra}</div></div></dialog>`;
  return `<div class="panels js-only">${panel('wish', ui.wishlist)}${panel('cart', ui.cart)}</div>`;
}

function stripsHtml() {
  const strip = (kind, title, clear) =>
    `<section class="strip js-only" data-strip="${kind}" hidden><div class="strip-head"><h2>${esc(title)}</h2>` +
    (clear ? `<button type="button" class="strip-clear" data-clear="${kind}">${esc(ui.clearAll)}</button>` : '') +
    `</div><div class="strip-row"></div></section>`;
  return `<div class="strips">${strip('wish', ui.yourWishlist, false)}${strip('recent', ui.recentlyViewed, true)}</div>`;
}

// every product, short, for the lists above (so any page can show them): /catalog.json
function catalogJson() {
  return JSON.stringify(
    products.map((p) => ({
      s: p.slug,
      t: p.title,
      i: p.images[0],
      u: p.url,
      p: p.lowest,
      o: p.offers.map((o) => ({ n: o.store, l: o.link, p: o.price, x: o.out ? 1 : 0 })),
    })),
  );
}

/* ---- product card + "where to buy" popup ---- */

function sizesLine(p) {
  if (!p.family || !p.isLead || p.sizes.length < 2) return '';
  return `<p class="sheet-sizes">${esc(fill2(ui.moreSizes, { sizes: p.sizes.map((q) => q.variant || q.title).join(', ') }))} <a href="${u(p.url)}#sizes">${esc(ui.chooseSize)} →</a></p>`;
}

// the size buttons on a product page (all versions of the same product)
function sizesHtml(p) {
  if (!p.family || p.sizes.length < 2) return '';
  const chips = p.sizes
    .map(
      (q) =>
        `<a class="size-chip" href="${u(q.url)}"${q === p ? ' aria-current="page"' : ''}>${lt(esc(q.variant || q.title))}${q.lowest !== null ? `<small>${esc(money(q.lowest))}</small>` : ''}</a>`,
    )
    .join('');
  return `<div class="sizes" id="sizes"><h2 class="compare-h">${esc(ui.size)}</h2><div class="size-row">${chips}</div></div>`;
}

// "More like this": opens the shop with only the products of the same type (the home page filters in place, other pages go there)
function moreLikeHtml(p) {
  if (!p.hasMore) return '';
  return `<a class="btn btn-outline btn-block more-like" href="${u('/')}?type=${esc(p.typeSlug)}" data-more="${esc(p.typeSlug)}" data-label="${esc(p.type)}">${GRID_ICON}${lt(esc(ui.moreLikeThis))}</a>`;
}

// "₹2,799  85% off": the store's MRP struck through and the percentage below it (kept in step with live prices by app.js)
const offHtml = (o) =>
  o.price !== null && o.mrp ? `<span class="s-off"><s>${esc(money(o.mrp))}</s> <b>${esc(fill2(ui.offMrp, { n: offPercent(o.mrp, o.price) }))}</b></span>` : '';

function sheetHtml(p) {
  const rows = p.offers
    .map((o) => {
      const aria = fill2(ui.buyOn, { store: o.store }) + (o.price !== null ? ` — ${money(o.price)}` : '');
      return (
        `<li class="sheet-row${o.best ? ' is-best' : ''}" data-price="${o.price ?? ''}"${o.mrp ? ` data-mrp="${o.mrp}"` : ''}${LIVE && o.ref ? ` data-ref="${esc(o.ref)}"` : ''}>` +
        `<div class="s-store">${dot(o)}<div class="s-txt"><span class="s-name" translate="no">${esc(o.store)}</span>${
          o.best ? `<span class="tag-best">${esc(ui.bestPrice)}</span>` : ''
        }</div></div>` +
        `<div class="s-price">${o.price !== null ? esc(money(o.price)) + offHtml(o) : `<span class="muted">${esc(o.out ? ui.outOfStock : ui.checkPriceShort)}</span>`}</div>` +
        `<a class="btn btn-solid btn-sm" href="${esc(o.link)}" target="_blank" rel="${AFF_REL}" data-store="${esc(o.key)}" aria-label="${esc(aria)}">${lt(esc(ui.buyNow))} ${ARROW}</a></li>`
      );
    })
    .join('');
  const save = `<p class="sheet-save" data-save${p.saving > 0 ? '' : ' hidden'}>${p.saving > 0 ? esc(fill2(ui.saveUpTo, { amount: money(p.saving) })) : ''}</p>`;
  const asOf = p.priceCount && p.updated ? `${fill2(ui.priceAsOf, { date: fmtStamp(p.updated) })} ` : '';
  const reel = p.reel
    ? `<a class="btn btn-outline btn-block" href="${esc(p.reel)}" target="_blank" rel="noopener">${lt(esc(ui.watchReel))} ${ARROW}</a>`
    : '';
  const hb = p.history.find((b) => b.stats.count >= 2 && b.stats.highest.price > b.stats.lowest.price);
  const histLine = hb
    ? `<p class="sheet-hist">${esc(fill2(ui.histPopup, { low: money(hb.stats.lowest.price), high: money(hb.stats.highest.price) }))} <a href="${u(`${p.url}#price-history`)}">${esc(ui.histSee)} →</a></p>`
    : '';
  // The popup is the whole product: pictures and details first, then where to buy (as before), then the long text.
  const gal =
    `<div class="sheet-gal"><div class="sheet-main">${galTrackHtml(p)}${galNavHtml(slideCount(p))}</div>` +
    (slideCount(p) > 1
      ? `<div class="sheet-thumbs js-only">${p.images
          .map(
            (src, i) =>
              `<button type="button" class="sg-thumb" data-src="${esc(u(src))}" aria-label="Image ${i + 1}" aria-current="${i === 0}"><img src="${u(src)}" alt="" width="56" height="56" loading="lazy" decoding="async"></button>`,
          )
          .join('')}${galVideoThumb(p, 'sg-thumb', 56)}</div>`
      : '') +
    '</div>';
  const info =
    p.summary || p.highlights.length
      ? `<div class="sheet-info">${p.summary ? `<p class="sheet-summary">${esc(p.summary)}</p>` : ''}${
          p.highlights.length ? `<ul class="sheet-points">${p.highlights.map((h) => `<li>${esc(h)}</li>`).join('')}</ul>` : ''
        }</div>`
      : '';
  const about = p.description ? `<div class="sheet-about prose"><h4 class="sheet-h">${esc(ui.aboutProduct)}</h4>${markdown(p.description, mdOpts)}</div>` : '';
  return (
    `<dialog class="sheet sheet--pdp" id="${p.id}" data-slug="${esc(p.slug)}" aria-labelledby="${p.id}-t"${hasLive(p) ? ' data-live' : ''}><div class="sheet-body">` +
    `<div class="sheet-head">` +
    `<div class="sheet-ttl" tabindex="-1" autofocus><h3 id="${p.id}-t">${esc(p.title)}</h3>${p.brand ? `<p>${esc(p.brand)}</p>` : ''}</div>` +
    `<button type="button" class="sheet-close sheet-share js-only" ${shareAttrs(p)} aria-label="${esc(ui.shareProduct)}" title="${esc(ui.shareProduct)}">${SHARE_ICON}</button>` +
    `<button type="button" class="sheet-close" data-close aria-label="${esc(ui.close)}">×</button></div>` +
    `<div class="sheet-scroll">${gal}${info}<h4 class="sheet-h sheet-h--buy">${esc(ui.chooseStore)}</h4>` +
    `${listActions(p, 'sm')}<p class="sheet-live" data-live-note hidden></p>${save}<ul class="sheet-list">${rows}</ul>${histLine}${reel}` +
    `<p class="sheet-fine"><span data-asof>${esc(asOf)}</span>${priceCfg.show && p.priceCount ? `${esc(ui.priceNote)} ` : ''}${esc(ui.affiliateLine)} <a href="${u('/disclosure/')}">${esc(ui.learnMore)}</a></p>` +
    sizesLine(p) +
    about +
    moreLikeHtml(p) +
    `<a class="btn btn-outline btn-block sheet-more" href="${u(p.url)}">${lt(esc(ui.viewDetails))} ${ARROW}</a></div>` +
    // always in view while the details scroll: one tap to a store
    `<div class="sheet-bar" role="group" aria-label="${esc(ui.chooseStore)}">${p.offers
      .map(
        (o) =>
          `<a class="btn btn-solid sheet-buy" href="${esc(o.link)}" target="_blank" rel="${AFF_REL}" data-store="${esc(o.key)}" aria-label="${esc(fill2(ui.buyOn, { store: o.store }))}"><span class="sb-store" translate="no">${esc(o.store)}</span><small>${lt(esc(ui.buyNow))} ${ARROW}</small></a>`,
      )
      .join('')}</div></div></dialog>`
  );
}

// The shop grid shows a small copy of the first photo (public/images/products/thumbs/, made by scripts/make-thumbs.py);
// a product without a thumbnail yet simply uses the full photo.
const OFFER_MIN = Math.max(5, Number(site.cover && site.cover.minOffer) || 10);
const thumbOf = (src) => {
  const m = /^\/images\/products\/([^/]+)\.(?:jpe?g|png|webp)$/i.exec(String(src || ''));
  return m && fs.existsSync(path.join(ROOT, 'public/images/products/thumbs', `${m[1]}.webp`)) ? `/images/products/thumbs/${m[1]}.webp` : src;
};

// The writer of a post for Google: the person from "author" in data/site.json (else the site itself)
function authorJsonLd() {
  const a = site.author || {};
  if (!a.name) return { '@type': 'Organization', name: site.name };
  return {
    '@type': 'Person',
    name: a.name,
    ...(BASE ? { url: `${BASE}/about/` } : {}),
    ...(a.photo && BASE ? { image: absolute(a.photo) } : {}),
    ...(site.social && site.social.youtube ? { sameAs: [site.social.youtube] } : {}),
  };
}

// Structured data for a product page: what it is and, when a store price is shown on the page, the lowest and highest of them
function productJsonLd(p, desc) {
  const prices = p.offers.map((o) => o.price).filter((x) => typeof x === 'number' && x > 0);
  const images = p.images.filter((s) => !/\.svg$/i.test(s)).slice(0, 6).map(absolute).filter(Boolean);
  return {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: p.title,
    description: desc,
    ...(images.length ? { image: images } : {}),
    ...(p.brand ? { brand: { '@type': 'Brand', name: p.brand } } : {}),
    ...(prices.length
      ? { offers: { '@type': 'AggregateOffer', priceCurrency: 'INR', lowPrice: Math.min(...prices), highPrice: Math.max(...prices), offerCount: prices.length } }
      : {}),
  };
}

function card(p, index) {
  const sizeText = p.family && p.isLead ? p.sizes.flatMap((q) => [q.title, q.variant]) : [];
  const search = [p.title, p.category, p.type, p.brand, p.summary, ...p.tags, ...p.offers.map((o) => o.store), ...sizeText].join(' ').toLowerCase();
  const badge = p.family && p.isLead && p.sizes.length > 1 ? `<span class="card-badge">${esc(fill2(ui.sizesCount, { n: p.sizes.length }))}</span>` : '';
  // "52% off": how far the store's price is below its MRP (shown from "cover.minOffer" % up, see offPct)
  const off = p.offPct >= OFFER_MIN ? p.offPct : 0;
  const offChip = off ? `<span class="card-off" role="img" aria-label="${esc(fill2(ui.offMrp, { n: off }))}"><b>${off}<sup>%</sup></b><i>${esc(ui.off)}</i></span>` : '';
  // Plain card: picture + name only. Prices, store buttons and the reel live in the popup.
  // It is a real link, so it still works (and can be opened in a new tab) without JavaScript.
  return (
    `<article class="card" data-cat="${esc(p.category)}" data-type="${esc(p.typeSlug)}" data-type-label="${esc(p.type)}" data-search="${esc(search)}" data-price="${p.lowest ?? ''}" ` +
    `data-stores="${esc(p.offers.map((o) => o.key).join(' '))}" data-order="${p.order}" data-off="${off}">` +
    `<a class="card-open" href="${u(p.url)}" data-open="${p.id}" data-slug="${esc(p.slug)}" aria-haspopup="dialog">` +
    `<span class="card-media"><img src="${u(thumbOf(p.images[0]))}" alt="" width="480" height="480" decoding="async"${index > 3 ? ' loading="lazy"' : ''}>${badge}${offChip}</span>` +
    `<span class="card-title">${esc(p.title)}</span></a>` +
    `<button type="button" class="fav js-only" data-fav="${esc(p.slug)}" aria-pressed="false" aria-label="${esc(ui.addWish)}" title="${esc(ui.addWish)}">${HEART_ICON}</button>` +
    '</article>'
  );
}

const sheets = (list) => `<div class="sheets">${list.map(sheetHtml).join('')}</div>`;

/* ---- home ---- */

// The price drop badge on the shop cover: a big scalloped seal ("28% OFF"), like the stickers on a shop brochure.
const BURST_SVG = (() => {
  const pts = [];
  for (let i = 0; i < 44; i++) {
    const a = (Math.PI * i) / 22 - Math.PI / 2;
    const r = i % 2 ? 44.5 : 50;
    pts.push(`${(50 + r * Math.cos(a)).toFixed(1)},${(50 + r * Math.sin(a)).toFixed(1)}`);
  }
  return `<svg class="burst-bg" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><polygon points="${pts.join(' ')}"/><circle cx="50" cy="50" r="38"/></svg>`;
})();
const dropBadge = (p) =>
  `<span class="slide-tag is-drop">${BURST_SVG}<span class="burst-txt"><small>${lt(esc(ui.priceDrop))}</small><b>${p.drop}<sup>%</sup></b><i>${lt(esc(ui.off))}</i></span></span>`;
// the same seal for "x% below the store's MRP" (a real price drop wins when a product has both)
const offerBadge = (p) =>
  `<span class="slide-tag is-drop is-offer">${BURST_SVG}<span class="burst-txt"><small>${lt(esc(ui.offer))}</small><b>${p.offPct}<sup>%</sup></b><i>${lt(esc(ui.off))}</i></span></span>`;

// Round glass "previous / next" buttons on the cover slideshow (the slides also change by themselves and by swiping).
const chevron = (d) =>
  `<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
const slideNavHtml = (count) =>
  count > 1
    ? `<button type="button" class="slide-nav slide-nav--prev js-only" aria-label="${esc(ui.prevSlide)}">${chevron('M15 5l-7 7 7 7')}</button>` +
      `<button type="button" class="slide-nav slide-nav--next js-only" aria-label="${esc(ui.nextSlide)}">${chevron('M9 5l7 7-7 7')}</button>`
    : '';

// The photos of a product sit side by side in one row that can be swiped (native scroll-snap, so it works even without JS);
// the arrows (mouse), the counter and the thumbnails are added on top and follow the row (see app.js).
function galTrackHtml(p, eager) {
  const n = p.images.length;
  const imgs = p.images
    .map(
      (src, i) =>
        `<img src="${u(src)}" alt="${esc(n > 1 ? `${p.title} (${i + 1}/${n})` : p.title)}" width="800" height="800"${eager && i === 0 ? '' : ' loading="lazy"'} decoding="async">`,
    )
    .join('');
  const v = p.video
    ? `<div class="gal-video" data-yt="${esc(p.video.id)}" data-title="${esc(p.title)}" data-closelabel="${esc(ui.closeVideo)}">` +
      `<img class="gv-poster" src="${u(p.video.poster)}" alt="${esc(`${ui.videoLabel}: ${p.title}`)}" width="1280" height="720" loading="lazy" decoding="async">` +
      `<span class="gv-chip">${esc(ui.videoLabel)}</span>` +
      `<a class="gv-play" href="${esc(p.video.page)}" target="_blank" rel="noopener" aria-label="${esc(ui.playVideo)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z"/></svg></a>` +
      `</div>`
    : '';
  return `<div class="gal-track">${imgs}${v}</div>`;
}
const slideCount = (p) => p.images.length + (p.video ? 1 : 0);
const galVideoThumb = (p, cls, size) =>
  p.video
    ? `<button type="button" class="${cls} thumb--video" data-src="" aria-label="${esc(ui.videoLabel)}" aria-current="false"><img src="${u(p.video.poster)}" alt="" width="${size}" height="${size}" loading="lazy" decoding="async"></button>`
    : '';
const galNavHtml = (count) =>
  count > 1
    ? `<button type="button" class="slide-nav gal-nav slide-nav--prev js-only" aria-label="${esc(ui.prevPhoto)}" disabled>${chevron('M15 5l-7 7 7 7')}</button>` +
      `<button type="button" class="slide-nav gal-nav slide-nav--next js-only" aria-label="${esc(ui.nextPhoto)}">${chevron('M9 5l7 7-7 7')}</button>` +
      `<span class="gal-count js-only" aria-hidden="true">1 / ${count}</span>`
    : '';

// Big screens only (hidden below 1000px by CSS): next to the whole product photo the shop cover shows the name, the price and a button,
// so the wide cover is not an empty frame around a square photo.
function slideInfo(pick) {
  const p = pick.p;
  const tag =
    pick.why === 'trending' ? ui.trending : pick.why === 'drop' ? `${ui.priceDrop} −${p.drop}%` : pick.why === 'new' ? ui.newArrival : ui.featured;
  const mrp = (p.offers.find((o) => o.price === p.lowest && o.mrp > o.price) || {}).mrp;
  const price =
    p.lowest > 0
      ? `<span class="si-price"><b>${esc(money(p.lowest))}</b>${mrp ? ` <s>${esc(money(mrp))}</s>` : ''}</span>`
      : '';
  return (
    `<span class="slide-info" aria-hidden="true"><span class="si-tag${pick.why === 'trending' ? ' is-trending' : ''}">${lt(esc(tag))}</span>` +
    `<span class="si-name">${esc(p.title)}</span>${p.summary ? `<span class="si-sum">${esc(p.summary)}</span>` : ''}${price}<span class="si-cta">${lt(esc(ui.viewProduct))} ${ARROW}</span></span>`
  );
}

function coverHtml() {
  // Full-width slideshow, "coverSlides" long. The products are chosen automatically (pickCoverItems).
  const n = Math.max(0, Math.min(10, Math.floor(Number(site.coverSlides) || 0)));
  const picks = pickCoverItems(products, n);
  const items = picks.map((c) => c.p);
  const minOffer = Math.max(5, Number(site.cover.minOffer) || 20);
  const tagOf = ({ p, why }) =>
    why === 'trending' ? ui.trending : why === 'drop' ? `${ui.priceDrop} −${p.drop}%` : why === 'new' ? ui.newArrival : ui.featured;
  const slideList = picks
    .map((pick, i) => {
      const p = pick.p;
      const wide = Boolean(p.cover);
      const src = u(wide ? p.cover : p.images[0]);
      const img = `<img src="${src}" alt="" width="${wide ? 1200 : 600}" height="${wide ? 800 : 600}" decoding="async"${i === 0 ? ' fetchpriority="high"' : ''}>`;
      const offerSeal = pick.why !== 'drop' && p.offPct >= minOffer;
      return (
        `<a class="slide${wide ? ' slide--wide' : ''}${offerSeal ? ' has-seal' : ''}${i === 0 ? ' is-active' : ''}" href="${u(p.url)}" data-open="${p.id}" data-slug="${esc(p.slug)}" aria-haspopup="dialog" aria-label="${esc(p.title)}"${i === 0 ? '' : ' tabindex="-1" aria-hidden="true"'}>` +
        `<span class="slide-fg">${img}</span>` +
        slideInfo(pick) +
        (offerSeal ? offerBadge(p) : '') +
        (pick.why === 'drop' ? dropBadge(p) : `<span class="slide-tag${pick.why === 'trending' ? ' is-trending' : ''}">${lt(esc(tagOf(pick)))}</span>`) +
        `</a>`
      );
    });
  const slides = withAdSlides(slideList, adSlideHtml('shopSlides')).join('');
  const dots =
    items.length > 1
      ? `<div class="slide-dots js-only${items.length > 5 ? ' slide-dots--many' : ''}" role="group" aria-label="${esc(ui.newItems)}">${items
          .map((_, i) => `<button type="button" class="slide-dot" aria-label="${esc(fill2(ui.slideN, { n: i + 1 }))}" aria-current="${i === 0}"></button>`)
          .join('')}</div>`
      : '';
  const bg = !items.length && site.banner ? ` has-img" style="--cover-img:url('${esc(u(site.banner))}')` : '';
  const photo = site.logo
    ? `<div class="photo"><img src="${u(site.logo)}" alt="${esc(site.name)}" width="104" height="104"></div>`
    : `<div class="photo"><span class="photo-mark" aria-hidden="true">${esc([...site.name][0].toUpperCase())}</span></div>`;
  return (
    `<header class="cover"><div class="cover-img banner${bg}">` +
    (items.length ? `<div class="slides" id="slides" role="region" aria-roledescription="carousel" aria-label="${esc(ui.newItems)}">${slides}</div>${dots}${slideNavHtml(items.length)}` : '') +
    `</div>${photo}${quickHtml()}</header>`
  );
}

function homeBody() {
  // Ads on the home page: an ad slide in the slideshow and wide ad blocks between products. All of them stay off until AdSense is set up.
  const cards = shopProducts.map((p, i) => card(p, i));
  // wide ads between the products: after the 6th, then after every "shopEvery" (12) products, all the way down
  // (only when 2+ products still follow, so one never ends the list)
  const feedAd = adFeedHtml();
  if (feedAd) {
    const every = Math.max(4, Math.floor(Number(site.adsense.shopEvery) || 12));
    const spots = [];
    for (let at = 6; at + 2 <= cards.length; at += every) spots.push(at);
    for (const at of spots.reverse()) cards.splice(at, 0, feedAd);
  }

  const socials = [
    ['YouTube', site.social.youtube],
    ['Instagram', site.social.instagram],
    ['Facebook', site.social.facebook],
    ['X', site.social.x],
  ].filter(([, url]) => /^https?:\/\//i.test(url || ''));

  const chips = chipCategories.length
    ? `<div class="chips-wrap js-only"><div class="chips" id="chips" role="group" aria-label="${esc(ui.categories)}">` +
      `<button type="button" class="chip" data-cat="" aria-pressed="true">${lt(esc(ui.all))}</button>` +
      (shopProducts.some((p) => p.offPct >= OFFER_MIN) ? `<button type="button" class="chip chip--offers" data-cat="" data-offers aria-pressed="false">${lt(esc(ui.topOffers))}</button>` : '') +
      chipCategories.map((c) => `<button type="button" class="chip" data-cat="${esc(c)}" aria-pressed="false">${lt(esc(c))}</button>`).join('') +
      `</div><button type="button" class="chips-next" id="chips-next" aria-label="${esc(ui.scrollCategories)}">${CHEVRON}</button></div>`
    : '';

  const storeOptions = storeNames.map((s) => `<option value="${esc(slugify(s))}">${esc(s)}</option>`).join('');

  return `${coverHtml()}
<section class="id">
<h1 translate="no">${esc(site.name)}</h1>
${site.tagline ? `<p class="bio">${esc(site.tagline)}</p>` : ''}
${blogPosts.length || lyricPosts.length ? tabsHtml('shop') : ''}
<nav class="links" aria-label="Site">
<a href="${u('/about/')}">${esc(ui.about)}</a>${socials
    .map(([n, url]) => `<a href="${esc(url)}" target="_blank" rel="me noopener">${n}</a>`)
    .join('')}
</nav>
</section>
<main id="main">
<h2 class="blocks-title">${esc(ui.blocksTitle)}</h2>
<div class="search js-only">
${SEARCH_ICON}
<input id="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(ui.searchPlaceholder)}" aria-label="${esc(ui.searchPlaceholder)}">
</div>
${chips}
<div class="kindbar js-only" id="kindbar" data-tpl="${esc(ui.moreLikeBar)}" hidden><p class="kindbar-text" id="kindbar-text"></p><button type="button" class="btn btn-outline btn-sm" id="kindbar-clear">${lt(esc(ui.showAll))}</button></div>
<div class="toolbar">
<p class="count" id="count" data-one="${esc(ui.productCountOne)}" data-many="${esc(ui.productCount)}" data-offers="${esc(ui.offersCount)}">${esc(shopProducts.length === 1 ? ui.productCountOne : fill2(ui.productCount, { n: shopProducts.length }))}</p>
<div class="tools js-only">
<select id="store" aria-label="${esc(ui.storeFilter)}"><option value="">${esc(ui.allStores)}</option>${storeOptions}</select>
<select id="sort" aria-label="${esc(ui.sortBy)}"><option value="new">${esc(ui.sortNew)}</option><option value="low">${esc(ui.sortLow)}</option><option value="high">${esc(ui.sortHigh)}</option><option value="off">${esc(ui.sortOff)}</option></select>
</div>
</div>
<div class="grid" id="grid">
${cards.join('\n')}
</div>
<p class="empty" id="empty" hidden>${esc(ui.noResults)}</p>
<p class="aff-note">${esc(ui.affiliateLine)} <a href="${u('/disclosure/')}">${esc(ui.learnMore)}</a></p>
${stripsHtml()}
${sheets(shopProducts)}
${homeShareSheetHtml()}
${panelsHtml()}
</main>
<noscript><style>.js-only{display:none!important}</style></noscript>`;
}

/* ---- product page ---- */

function plainText(md, max) {
  const t = md
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/[*#`>_]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  return t.length > max ? `${t.slice(0, max - 1).trim()}…` : t;
}

// "Shop | Blog": the two halves of the site
function tabsHtml(active, cls = 'tabs', label = ui.sections) {
  const tab = (id, href, label) => `<a href="${href}"${active === id ? ' aria-current="page"' : ''}>${lt(esc(label))}</a>`;
  return `<nav class="${cls}" aria-label="${esc(label)}">${tab('shop', u('/'), ui.shop)}${blogPosts.length ? tab('blog', u('/blog/'), ui.blog) : ''}${lyricPosts.length ? tab('lyrics', u('/lyrics/'), ui.lyrics) : ''}</nav>`;
}

// The switch that floats at the bottom of the screen once a visitor has scrolled (src/dock.js): Shop | Blog | Lyrics and "back to top"
function dockHtml(active) {
  return (
    `<div class="dock is-away js-only" id="dock">${tabsHtml(active, 'bar-nav dock-tabs', ui.switchSection)}` +
    `<button type="button" class="dock-up" aria-label="${esc(ui.toTop)}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button></div>`
  );
}

function topBar(active = '', menuActive = '') {
  const brand = active === 'blog' ? [blogName, '/blog/'] : active === 'lyrics' ? [lyricsName, '/lyrics/'] : [site.name, '/'];
  return (
    `<div class="bar"><a class="bar-brand" translate="no" href="${u(brand[1])}">${esc(brand[0])}</a>${tabsHtml(active, 'bar-nav')}${quickHtml(active === 'shop')}</div>` +
    (active === 'blog' ? blogMenu(menuActive) : '')
  );
}

function productBody(p) {
  const catLink = p.category ? `${u('/')}?cat=${encodeURIComponent(p.category)}` : '';
  const crumbs = `<nav class="crumbs" aria-label="Breadcrumb"><a href="${u('/')}">${esc(ui.home)}</a>${
    p.category ? ` <span>›</span> <a href="${esc(catLink)}">${esc(p.category)}</a>` : ''
  } <span>›</span> <span aria-current="page">${esc(p.title)}</span></nav>`;

  const gallery =
    `<div class="gallery"><div class="gallery-main">${galTrackHtml(p, true)}${galNavHtml(slideCount(p))}${productSharePin(p)}</div>` +
    (slideCount(p) > 1
      ? `<div class="thumbs">${p.images
          .map(
            (src, i) =>
              `<button type="button" class="thumb" data-src="${esc(u(src))}" aria-label="Image ${i + 1}" aria-current="${i === 0}"><img src="${u(src)}" alt="" width="64" height="64" loading="lazy"></button>`,
          )
          .join('')}${galVideoThumb(p, 'thumb', 64)}</div>`
      : '') +
    '</div>';

  const best = p.offers.find((o) => o.best);
  const bestLine = best
    ? `<p class="best-line">${esc(ui.bestPrice)}: <strong>${esc(money(best.price))}</strong> · ${esc(best.store)}</p>`
    : p.lowest !== null && p.priceCount === 1
      ? `<p class="best-line"><strong>${esc(money(p.lowest))}</strong></p>`
      : '';

  const rows = p.offers
    .map(
      (o) =>
        `<li class="compare-row${o.best ? ' is-best' : ''}" data-price="${o.price ?? ''}"${o.mrp ? ` data-mrp="${o.mrp}"` : ''}${LIVE && o.ref ? ` data-ref="${esc(o.ref)}"` : ''}>` +
        `<div class="c-store">${dot(o)}<span translate="no">${esc(o.store)}</span>${o.best ? `<span class="tag-best">${esc(ui.bestPrice)}</span>` : ''}</div>` +
        `<div class="c-price">${o.price !== null ? esc(money(o.price)) + offHtml(o) : `<span class="muted">${esc(o.out ? ui.outOfStock : ui.checkPriceLong)}</span>`}</div>` +
        `<a class="btn btn-solid" href="${esc(o.link)}" target="_blank" rel="${AFF_REL}" data-store="${esc(o.key)}">${lt(esc(fill2(ui.buyOn, { store: o.store })))} ${ARROW}</a></li>`,
    )
    .join('');

  const asOf = p.priceCount && p.updated ? `${fill2(ui.priceAsOf, { date: fmtStamp(p.updated) })} ` : '';
  const reel = p.reel
    ? `<a class="btn btn-outline" href="${esc(p.reel)}" target="_blank" rel="noopener">${lt(esc(ui.watchVideo))} ${ARROW}</a>`
    : '';

  const text =
    p.description || p.highlights.length
      ? `<section class="prose pdp-text">` +
        (p.description ? `<h2>${esc(ui.aboutProduct)}</h2>${markdown(p.description, mdOpts)}` : '') +
        (p.highlights.length ? `<h2>${esc(ui.highlights)}</h2><ul>${p.highlights.map((h) => `<li>${esc(h)}</li>`).join('')}</ul>` : '') +
        '</section>'
      : '';

  const related = products.filter((q) => q !== p && inShop(q) && (!p.family || q.family !== p.family) && p.category && q.category === p.category)
    .sort((a, z) => Number(Boolean(p.typeSlug) && z.typeSlug === p.typeSlug) - Number(Boolean(p.typeSlug) && a.typeSlug === p.typeSlug))
    .slice(0, 3);
  const relatedHtml = related.length
    ? `<section class="related"><h2>${esc(ui.related)}</h2><div class="grid">${related.map((q, i) => card(q, i + 4)).join('')}</div></section>`
    : '';

  return `${topBar('shop')}
<main id="main" class="product">
${crumbs}
<div class="pdp">
${gallery}
<div class="pdp-side">
<div class="buy-box"${hasLive(p) ? ' data-live' : ''}>
${p.brand ? `<p class="brand-line">${esc(p.brand)}</p>` : ''}
<h1>${esc(p.title)}</h1>
${p.summary ? `<p class="summary">${esc(p.summary)}</p>` : ''}
${bestLine}
${sizesHtml(p)}
${listActions(p, 'lg', true)}
<h2 class="compare-h">${esc(ui.comparePrices)}</h2>
<ul class="compare">${rows}</ul>
<p class="sheet-live" data-live-note hidden></p>
<p class="fine"><span data-asof>${esc(asOf)}</span>${esc(ui.priceNote)} <a href="${u('/disclosure/')}">${esc(ui.learnMore)}</a></p>
${reel}
${moreLikeHtml(p)}
</div>
${historyHtml(p)}
</div>
</div>
${adUnit('article', 'productMid')}
${text}
${relatedHtml}
${adUnit('article', 'footer', 'ad--foot')}
${stripsHtml()}
${related.length ? sheets(related) : ''}
${panelsHtml()}
${productShareSheetHtml(p)}
</main>`;
}

/* ---- blog ---- */

const imgSrc = (p) => (/^https?:\/\//i.test(p) ? p : u(p));

// "Jabir Varikkodan" with a small round photo, first in the line under a post's title (name and photo: "author" in data/site.json)
function bylineHtml() {
  const a = site.author || {};
  if (!a.name) return '';
  return `<span class="by">${a.photo ? `<img src="${u(a.photo)}" alt="" width="24" height="24" loading="lazy" decoding="async">` : ''}<span translate="no">${esc(a.name)}</span></span>`;
}

function postMeta(post, withTopics) {
  const bits = [];
  if (withTopics && bylineHtml()) bits.push(bylineHtml());
  if (post.date && fmtDate(post.date)) bits.push(esc(fmtDate(post.date)));
  if (withTopics && post.updated && post.updated > post.date && fmtDate(post.updated)) bits.push(esc(fill2(ui.updatedOn, { date: fmtDate(post.updated) })));
  if (withTopics && !isLyric(post)) {
    const words = post.body.replace(/!?\[[^\]]*\]\([^)]*\)|@\[[^\]]*\]\([^)]*\)|<[^>]+>|[#*_`>|]/g, ' ').split(/\s+/).filter(Boolean).length;
    bits.push(esc(fill2(ui.readTime, { n: Math.max(1, Math.round(words / 160)) })));
  }
  if (withTopics) {
    for (const l of post.labels) {
      const t = topicOf(l);
      if (t) bits.push(`<a href="${u(lyricLabelSet.has(l.toLowerCase()) ? '/lyrics/' : `/blog/label/${t.slug}/`)}">${esc(t.label)}</a>`);
    }
  } else if (post.labels[0]) bits.push(esc((topicOf(post.labels[0]) || { label: post.labels[0] }).label));
  return bits.length ? `<p class="meta">${bits.join(' · ')}</p>` : '';
}

function postCard(post) {
  return (
    `<li class="post-item"><a class="post-link" href="${u(`/blog/${post.slug}/`)}">` +
    (post.image ? `<span class="post-thumb"><img src="${esc(imgSrc(post.image))}" alt="" loading="lazy" decoding="async"></span>` : '') +
    `<div class="post-text"><h2>${esc(post.title)}</h2>${postMeta(post, false)}` +
    `${post.description ? `<p class="post-desc">${esc(post.description)}</p>` : ''}</div></a></li>`
  );
}

// The blog menu (like a normal website): All Posts + the main topics. active = '' (none), 'all' or a topic slug.
function blogMenu(active = '') {
  const item = (href, label, on) => `<a href="${href}"${on ? ' aria-current="page"' : ''}>${lt(esc(label))}</a>`;
  return (
    `<nav class="blog-menu" aria-label="${esc(ui.blogMenu)}"><div class="blog-menu-in">` +
    item(u('/blog/'), ui.allPosts, active === 'all') +
    blogMenuTopics.map((t) => item(u(`/blog/label/${t.slug}/`), t.label, t.slug === active)).join('') +
    // keeps the open menu item in view on a phone, where the menu scrolls sideways
    `</div></nav><script>document.querySelectorAll('.blog-menu [aria-current]').forEach(function(a){var m=a.parentNode;m.scrollLeft=a.offsetLeft-(m.clientWidth-a.offsetWidth)/2})</script>`
  );
}

// One card in the blog grid: picture, topic, title, short text, date.
function postTile(post, i) {
  const t = post.labels[0] ? topicOf(post.labels[0]) : null;
  const pic = post.image
    ? `<img src="${esc(imgSrc(post.image))}" alt="" width="1200" height="675"${i < 3 ? '' : ' loading="lazy"'} decoding="async">`
    : `<span class="tile-ph" aria-hidden="true">${site.blog.logo || site.logo ? `<img src="${u(site.blog.logo || site.logo)}" alt="" width="72" height="72">` : ''}</span>`;
  return (
    `<li class="tile"><a class="tile-link" href="${u(`/blog/${post.slug}/`)}"><span class="tile-img">${pic}</span>` +
    `<span class="tile-body">${t ? `<span class="tile-tag">${esc(t.label)}</span>` : ''}` +
    `<h2>${esc(post.title)}</h2>${post.description ? `<span class="tile-desc">${esc(post.description)}</span>` : ''}` +
    `${post.date && fmtDate(post.date) ? `<span class="tile-date">${esc(fmtDate(post.date))}</span>` : ''}</span></a></li>`
  );
}

// Blog slideshow, chosen automatically at every build:
//   - half of the slides are the LATEST posts (newest first; a new post appears here by itself);
//   - the other half are TRENDING posts. What is trending is only known in the visitor's browser (it comes from the
//     view counts, functions/api/views.js), so the page is built with a stand-in for each of them (a post from
//     blog.featured, or else the next newest) and src/app.js swaps in the real trending posts as soon as there are any.
// Slides go: latest, trending, latest, trending ... and an ad slide after the first two (only once AdSense is set up).
function pickBlogSlides() {
  const n = Math.max(0, Math.min(10, Math.floor(Number(site.blog.slides) || 0)));
  const withPic = blogPosts.filter((x) => x.image);
  const nTrend = Math.floor(n / 2);
  const latest = withPic.slice(0, n - nTrend).map((post) => ({ post, kind: 'latest', tag: ui.latest }));
  const used = new Set(latest.map((k) => k.post));
  const stand = [];
  const take = (post, tag) => post && post.image && stand.length < nTrend && !used.has(post) && !stand.some((k) => k.post === post) && stand.push({ post, kind: 'trend', tag });
  for (const slug of site.blog.featured || []) take(blogPosts.find((x) => x.slug === slug), ui.featured);
  for (const post of withPic) take(post, ui.latest);
  const picks = [];
  for (let i = 0; i < Math.max(latest.length, stand.length); i++) {
    if (latest[i]) picks.push(latest[i]);
    if (stand[i]) picks.push(stand[i]);
  }
  return picks;
}

// the list the browser uses to turn "trending slugs" into slides: /blog-index.json
// the slides of the Lyrics cover: simply the newest songs that have a picture (no trending swap there)
function pickLyricSlides() {
  const n = Math.max(0, Math.min(10, Math.floor(Number(site.lyrics.slides) || 0)));
  return lyricPosts.filter((x) => x.image).slice(0, n).map((post) => ({ post, kind: 'latest', tag: ui.latest }));
}

// names for the private statistics page /stats/ ("which page is this path?"): { path: [title, section] }
function statsMapJson() {
  const m = { '/': [site.name, 'shop'], '/blog/': [blogName, 'blog'], '/lyrics/': [lyricsName, 'lyrics'] };
  for (const p of products) m[p.url] = [p.title, 'shop'];
  for (const x of [...blogPosts, ...lyricPosts]) m[`/blog/${x.slug}/`] = [x.title, isLyric(x) ? 'lyrics' : 'blog'];
  return JSON.stringify(m);
}

function blogIndexJson() {
  return JSON.stringify(blogPosts.filter((x) => x.image).map((x) => ({ s: x.slug, t: x.title, i: imgSrc(x.image) })));
}

// every post, short, for the search box on the blog pages: /blog-search.json (only loaded when someone starts typing)
function searchJson(list) {
  return JSON.stringify(
    list.map((x) => ({
      s: x.slug,
      t: x.title,
      d: x.description || '',
      l: x.labels[0] && topicOf(x.labels[0]) ? topicOf(x.labels[0]).label : '',
      dt: x.date && fmtDate(x.date) ? fmtDate(x.date) : '',
      i: x.image ? imgSrc(x.image) : '',
      x: plainText(x.body, 300),
    })),
  );
}

// Cover of the blog pages: same look as the shop home (slideshow + round logo in the middle).
function blogCoverHtml({ lyrics = false } = {}) {
  const picks = lyrics ? pickLyricSlides() : pickBlogSlides();
  const coverName = lyrics ? lyricsName : blogName;
  const slideList = picks.map(({ post, kind, tag }, i) => {
    const src = esc(imgSrc(post.image));
    const img = `<img src="${src}" alt="" width="1200" height="675" decoding="async"${i === 0 ? ' fetchpriority="high"' : ' loading="lazy"'}>`;
    return (
      `<a class="slide${i === 0 ? ' is-active' : ''}" href="${u(`/blog/${post.slug}/`)}" data-slug="${esc(post.slug)}" data-kind="${kind}"${kind === 'trend' ? ' data-swap' : ''} aria-label="${esc(post.title)}"${i === 0 ? '' : ' tabindex="-1" aria-hidden="true"'}>` +
      `<span class="slide-fg">${img}</span>` +
      `<span class="slide-tag${kind === 'trend' && tag === ui.featured ? ' is-trending' : ''}">${lt(esc(tag))}</span></a>`
    );
  });
  const slides = withAdSlides(slideList, adSlideHtml('blogSlides')).join('');
  const dots =
    picks.length > 1
      ? `<div class="slide-dots js-only" role="group" aria-label="${esc(lyrics ? ui.latestSongs : ui.blogSlides)}">${picks
          .map((_, i) => `<button type="button" class="slide-dot" aria-label="${esc(fill2(ui.slideN, { n: i + 1 }))}" aria-current="${i === 0}"></button>`)
          .join('')}</div>`
      : '';
  const logo = (lyrics ? site.lyrics.logo : site.blog.logo) || site.logo;
  const photo = logo
    ? `<div class="photo"><img src="${u(logo)}" alt="${esc(coverName)}" width="104" height="104"></div>`
    : `<div class="photo"><span class="photo-mark" aria-hidden="true">${esc([...coverName][0].toUpperCase())}</span></div>`;
  const trend = lyrics ? '' : ` data-trend-api="${esc(u('/api/views'))}" data-trend-index="${esc(u('/blog-index.json'))}" data-trend-label="${esc(ui.trending)}" data-trend-base="${esc(u('/blog/'))}"`;
  return (
    `<header class="cover cover--blog"><div class="cover-img banner">` +
    (picks.length ? `<div class="slides" id="slides" role="region" aria-roledescription="carousel" aria-label="${esc(lyrics ? ui.latestSongs : ui.blogSlides)}"${trend}>${slides}</div>${dots}${slideNavHtml(picks.length)}` : '') +
    `</div>${photo}${quickHtml(false)}</header>`
  );
}

// Top of every blog list page: slideshow, logo, name, Shop | Blog switch, menu.
function blogHeader({ home, active }) {
  return `${blogCoverHtml()}
<section class="id id--blog">
${home ? `<h1>${esc(blogName)}</h1>` : `<p class="id-name"><a href="${u('/blog/')}">${esc(blogName)}</a></p>`}
<p class="bio">${esc(blogTagline)}</p>
${tabsHtml('blog')}
</section>
${blogMenu(active)}`;
}

// Ads inside a post (articles and songs alike). The text is cut into its top-level blocks (paragraph, list, heading,
// video ...), so an ad can never land inside a list, quote or video, and goes in front of a section heading, never between
// a heading and its text: one ad about halfway in shorter posts, two (at about 1/3 and 2/3) in long ones. Not in the first
// 4 or the last 4 blocks, and at least 6 blocks apart. The ad under the share buttons comes on top of these.
const AD_BLOCK_TAGS = new Set(['p', 'ul', 'ol', 'blockquote', 'table', 'pre', 'div', 'figure', 'details', 'section', 'aside', 'iframe', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'dl', 'nav', 'video']);
function topBlocks(html) {
  const out = [];
  let depth = 0;
  let start = 0;
  for (const m of html.matchAll(/<(\/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(\/?)>/g)) {
    if (m[3] || !AD_BLOCK_TAGS.has(m[2].toLowerCase())) continue;
    if (!m[1]) depth++;
    else {
      depth--;
      if (depth < 0) return null;
      if (depth === 0) {
        out.push(html.slice(start, m.index + m[0].length));
        start = m.index + m[0].length;
      }
    }
  }
  if (depth !== 0) return null;
  if (html.slice(start)) out.push(html.slice(start));
  return out;
}

function withPostAds(html) {
  if (!placementOn('articleMid')) return html;
  const ad = adUnit('article');
  if (!ad) return html;
  const blocks = topBlocks(html);
  if (!blocks || blocks.length < 10) return html;
  const n = blocks.length;
  const head = (b) => /^\s*<h[23][\s>]/i.test(b);
  const spots = [];
  for (const goal of n >= 28 ? [Math.round(n / 3), Math.round((n * 2) / 3)] : [Math.round(n / 2)]) {
    let best = -1;
    let bestScore = Infinity;
    for (let i = 4; i <= n - 4; i++) {
      if (spots.some((x) => Math.abs(x - i) < 6)) continue;
      // in front of a section heading; only when the post has none in reach, after a paragraph
      const score = head(blocks[i]) ? Math.abs(i - goal) : /^\s*<p[\s>]/i.test(blocks[i - 1]) && !head(blocks[i]) ? 1000 + Math.abs(i - goal) : Infinity;
      if (score < bestScore) { best = i; bestScore = score; }
    }
    if (best >= 0) spots.push(best);
  }
  spots.sort((a, b) => b - a).forEach((i) => blocks.splice(i, 0, ad));
  return blocks.join('');
}

// "More to read": other posts on the same topic first, then the newest ones
function moreToReadHtml(post) {
  const picks = [];
  const lyric = isLyric(post);
  const pool = lyric ? lyricPosts : blogPosts;
  const add = (q) => q !== post && pool.includes(q) && !picks.includes(q) && picks.length < 3 && picks.push(q);
  for (const l of post.labels) (topicOf(l) ? topicOf(l).posts : []).forEach(add);
  pool.forEach(add);
  if (!picks.length) return '';
  return `<section class="more-posts"><h2>${esc(lyric ? ui.moreSongs : ui.moreToRead)}</h2><ul class="post-list">${picks.map(postCard).join('')}</ul></section>`;
}

// The post cards of one list page, with a wide ad after every "blogEvery" (3) posts (only when 2+ posts still follow, so
// one never ends the list).
function postTilesWithAd(slice) {
  const tiles = slice.map(postTile);
  const ad = adFeedHtml('blogFeed', { shop: false });
  if (ad) {
    const every = Math.max(2, Math.floor(Number(site.adsense.blogEvery) || 3));
    const spots = [];
    for (let at = every; at + 2 <= tiles.length; at += every) spots.push(at);
    for (const at of spots.reverse()) tiles.splice(at, 0, `<li class="post-ad">${ad}</li>`);
  }
  return tiles.join('');
}

function emitPostList({ list, base, heading, intro, titleBase, activeTopic }) {
  const total = Math.max(1, Math.ceil(list.length / POSTS_PER_PAGE));
  const inMenu = blogMenuTopics.some((t) => t.slug === activeTopic);
  for (let n = 1; n <= total; n++) {
    const urlPath = n === 1 ? base : `${base}page/${n}/`;
    const href = (k) => u(k === 1 ? base : `${base}page/${k}/`);
    emit(
      urlPath,
      () => {
        const slice = list.slice((n - 1) * POSTS_PER_PAGE, n * POSTS_PER_PAGE);
        const pager =
          total > 1
            ? `<nav class="pager" aria-label="Pages">${n > 1 ? `<a rel="prev" href="${href(n - 1)}">${lt(esc(ui.newerPosts))}</a>` : '<span></span>'}` +
              `<span>${esc(fill2(ui.pageOf, { n, total }))}</span>` +
              `${n < total ? `<a rel="next" href="${href(n + 1)}">${lt(esc(ui.olderPosts))}</a>` : '<span></span>'}</nav>`
            : '';
        const home = !activeTopic;
        const count = list.length === 1 ? ui.articleCountOne : fill2(ui.articleCount, { n: list.length });
        const head = home
          ? `<h2>${esc(ui.latestPosts)}</h2>`
          : `<h1>${esc(heading)}</h1>`;
        const grid = list.length ? `<ul class="post-grid">${postTilesWithAd(slice)}</ul>${pager}` : `<p>${esc(ui.noPosts)}</p>`;
        return shell({
          title: home && n === 1 ? `${blogName} — ${blogTagline}` : `${titleBase}${n > 1 ? ` (${fill2(ui.pageOf, { n, total })})` : ''} — ${home ? blogName : `${blogName} · ${site.name}`}`,
          description: intro,
          urlPath,
          // the menu topics are proper sections of the site and may be found in Google; other topic lists and later pages stay out
          noindex: n > 1 || (!!activeTopic && !inMenu),
          bodyClass: 'is-blog',
          section: 'blog',
          body: `${blogHeader({ home: !activeTopic, active: activeTopic || 'all' })}
<main id="main" class="blog-main">
<div class="blog-search js-only" role="search"><div class="search">${SEARCH_ICON}<input id="bq" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(ui.searchPosts)}" aria-label="${esc(ui.searchPosts)}" data-src="${esc(u('/blog-search.json'))}" data-one="${esc(ui.postFoundOne)}" data-many="${esc(ui.postsFound)}" data-none="${esc(ui.noPostsFound)}" data-fail="${esc(ui.searchFail)}"></div></div>
<div id="bresults" hidden><p class="meta" id="bcount" role="status" aria-live="polite"></p><ul class="post-grid" id="bgrid"></ul></div>
<div id="blist">
<div class="blog-head">${head}<p class="meta">${esc(count)}</p></div>
${grid}
</div>
</main>`,
        });
      },
      { listed: (!activeTopic || inMenu) && n === 1 },
    );
  }
}

// /lyrics/ (and /lyrics/page/2/ ...): the songs, newest first, with a search box. The song pages stay at /blog/<name>/.
function emitLyricsList() {
  if (!lyricPosts.length) return;
  const base = '/lyrics/';
  const total = Math.max(1, Math.ceil(lyricPosts.length / POSTS_PER_PAGE));
  for (let n = 1; n <= total; n++) {
    const urlPath = n === 1 ? base : `${base}page/${n}/`;
    const href = (k) => u(k === 1 ? base : `${base}page/${k}/`);
    emit(
      urlPath,
      () => {
        const slice = lyricPosts.slice((n - 1) * POSTS_PER_PAGE, n * POSTS_PER_PAGE);
        const pager =
          total > 1
            ? `<nav class="pager" aria-label="Pages">${n > 1 ? `<a rel="prev" href="${href(n - 1)}">${lt(esc(ui.newerPosts))}</a>` : '<span></span>'}` +
              `<span>${esc(fill2(ui.pageOf, { n, total }))}</span>` +
              `${n < total ? `<a rel="next" href="${href(n + 1)}">${lt(esc(ui.olderPosts))}</a>` : '<span></span>'}</nav>`
            : '';
        const count = lyricPosts.length === 1 ? ui.songCountOne : fill2(ui.songCount, { n: lyricPosts.length });
        return shell({
          title: `${lyricsName}${n > 1 ? ` (${fill2(ui.pageOf, { n, total })})` : ''} — ${n === 1 ? lyricsTagline : site.name}`,
          description: lyricsTagline,
          urlPath,
          noindex: n > 1,
          bodyClass: 'is-blog',
          section: 'lyrics',
          body: `${blogCoverHtml({ lyrics: true })}
<section class="id id--blog">
${n === 1 ? `<h1>${esc(lyricsName)}</h1>` : `<p class="id-name"><a href="${u(base)}">${esc(lyricsName)}</a></p>`}
<p class="bio">${esc(lyricsTagline)}</p>
${tabsHtml('lyrics')}
</section>
<main id="main" class="blog-main">
<div class="blog-search js-only" role="search"><div class="search">${SEARCH_ICON}<input id="bq" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(ui.searchSongs)}" aria-label="${esc(ui.searchSongs)}" data-src="${esc(u('/lyrics-search.json'))}" data-one="${esc(ui.songFoundOne)}" data-many="${esc(ui.songsFound)}" data-none="${esc(ui.noSongsFound)}" data-fail="${esc(ui.searchFail)}"></div></div>
<div id="bresults" hidden><p class="meta" id="bcount" role="status" aria-live="polite"></p><ul class="post-grid" id="bgrid"></ul></div>
<div id="blist">
<div class="blog-head"><h2>${esc(ui.latestSongs)}</h2><p class="meta">${esc(count)}</p></div>
<ul class="post-grid">${postTilesWithAd(slice)}</ul>${pager}
</div>
</main>`,
        });
      },
      { listed: n === 1 },
    );
  }
}

/* ---- inner pages ---- */

// Malayalam / Arabic text is marked with its own language (lang="ml" on the article, lang="ar" dir="rtl" on a purely Arabic
// paragraph), so screen readers, search engines and the phone's text-to-speech know which language they are reading.
const letterCount = (s, re) => (s.match(re) || []).length;
const ML = /[\u0D00-\u0D7F]/g;
const AR = /[\u0600-\u06FF\u0750-\u077F]/g;
const langOf = (text) => {
  const letters = letterCount(text, /\p{L}/gu);
  return letters && letterCount(text, ML) / letters > 0.3 ? 'ml' : '';
};
const markArabic = (html) =>
  html.replace(/<p>([^]*?)<\/p>/g, (all, inner) => {
    const text = inner.replace(/<[^>]+>/g, '');
    const letters = letterCount(text, /\p{L}/gu);
    return letters && letterCount(text, AR) / letters > 0.7 ? `<p lang="ar" dir="rtl">${inner}</p>` : all;
  });

// /shortlinks/ (not linked anywhere, hidden from Google): every post with its short link and a Copy button, for YouTube descriptions
function shortLinksHtml() {
  const host = (BASE || '').replace(/^https?:\/\//, '');
  const row = (post) => {
    const key = post.url && /^\/p\//.test(post.url) ? `p/${post.slug}` : post.slug;
    const full = `${BASE}/${shortOf[key]}`;
    return (
      `<li data-s="${esc(`${post.title} ${shortOf[key]}`.toLowerCase())}"><a class="sl-title" href="${u(post.url && /^\/p\//.test(post.url) ? post.url : `/blog/${post.slug}/`)}">${esc(post.title)}</a>` +
      `<span class="sl-row"><code>${esc(`${host}/${shortOf[key]}`)}</code><button type="button" class="btn btn-outline btn-sm" data-copy="${esc(full)}">Copy</button></span></li>`
    );
  };
  const block = (name, list) => (list.length ? `<h2>${esc(name)} (${list.length})</h2><ul class="sl">${list.map(row).join('')}</ul>` : '');
  return (
    `<p>ഒരു ലിങ്കിന്റെ Copy അമർത്തി YouTube ഡിസ്ക്രിപ്ഷനിൽ പേസ്റ്റ് ചെയ്യുക. ഈ പേരുകൾ ഒരിക്കലും മാറില്ല.</p>` +
    `<div class="search"><input id="sl-q" type="search" autocomplete="off" placeholder="Search…" aria-label="Search"></div>` +
    block('Blog', blogPosts) +
    block('Lyrics', lyricPosts) +
    block('Products', [...products].sort((x, y) => (x.title < y.title ? -1 : 1))) +
    `<script>(function(){var q=document.getElementById('sl-q');var items=[].slice.call(document.querySelectorAll('.sl li'));` +
    `q.addEventListener('input',function(){var t=q.value.trim().toLowerCase();items.forEach(function(li){li.hidden=!!t&&li.dataset.s.indexOf(t)<0;});});` +
    `document.addEventListener('click',function(e){var b=e.target.closest('[data-copy]');if(!b)return;var v=b.dataset.copy;` +
    `function done(){var o=b.textContent;b.textContent='Copied ✓';setTimeout(function(){b.textContent=o;},1500);}` +
    `if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(v).then(done,function(){fb();});}else{fb();}` +
    `function fb(){var a=document.createElement('textarea');a.value=v;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');}catch(x){}document.body.removeChild(a);done();}});})();</script>`
  );
}

function innerBody({ title, meta = '', html, after = '', back = '', section = '', menuActive = '', lang = '' }) {
  return `${topBar(section, menuActive)}
<main id="main" class="prose-wrap">
<article class="prose"${lang ? ` lang="${lang}"` : ''}>
<h1>${esc(title)}</h1>
${meta}
${html}
</article>
${after}
${back}
</main>`;
}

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

  emit('/', () =>
    shell({
      title: site.tagline ? `${site.name} — ${site.tagline}` : site.name,
      description: site.description || site.tagline || site.name,
      urlPath: '/',
      body: homeBody(),
      bodyClass: 'is-home',
      jsonLd: BASE
        ? {
            '@context': 'https://schema.org',
            '@type': 'WebSite',
            name: site.name,
            url: `${BASE}/`,
            inLanguage: 'en',
            potentialAction: { '@type': 'SearchAction', target: `${BASE}/?q={search_term_string}`, 'query-input': 'required name=search_term_string' },
          }
        : null,
    }),
  );

  for (const p of products) {
    const hidden = Boolean(p.family) && !p.isLead; // see "families" above
    emit(p.url, () => {
      const stores = p.offers.map((o) => o.store).join(', ');
      const desc =
        p.summary ||
        (p.description ? plainText(p.description, 155) : `${ui.comparePrices}: ${p.title} — ${stores}.`);
      const img = p.images[0] && !/\.svg$/i.test(p.images[0]) ? absolute(p.images[0]) : '';
      return shell({
        title: `${p.title} — ${ui.comparePrices} | ${site.name}`,
        description: desc,
        urlPath: p.url,
        body: productBody(p),
        bodyClass: 'is-product',
        slug: p.slug,
        noindex: hidden,
        image: img,
        jsonLd: BASE ? productJsonLd(p, desc) : null,
      });
    }, { listed: !hidden });
  }

  for (const p of pages) {
    const urlPath = `/${p.slug}/`;
    emit(urlPath, () =>
      shell({
        title: `${p.title} — ${site.name}`,
        description: p.description,
        urlPath,
        body: innerBody({ title: p.title, html: markdown(p.body, mdOpts) }),
      }),
    );
  }

  // /blog/ (with pages) and one list per topic
  emitPostList({ list: blogPosts, base: '/blog/', heading: ui.allPosts, intro: ui.blogIntro, titleBase: ui.allPosts, activeTopic: '' });
  for (const t of topicList) {
    emitPostList({
      list: t.posts,
      base: `/blog/label/${t.slug}/`,
      heading: t.label,
      intro: fill2(ui.postsAbout, { label: t.label }),
      titleBase: t.label,
      activeTopic: t.slug,
    });
  }

  emitLyricsList();

  for (const post of posts) {
    const urlPath = `/blog/${post.slug}/`;
    const cover = post.image ? absolute(post.image) : '';
    emit(urlPath, () =>
      shell({
        title: `${post.title} — ${site.name}`,
        description: post.description,
        urlPath,
        type: 'article',
        bodyClass: 'is-post',
        section: isLyric(post) ? 'lyrics' : 'blog',
        image: cover,
        jsonLd: BASE
          ? {
              '@context': 'https://schema.org',
              '@type': 'BlogPosting',
              headline: post.title,
              ...(post.date ? { datePublished: post.date } : {}),
              ...(post.updated ? { dateModified: post.updated } : {}),
              ...(cover ? { image: [cover] } : {}),
              author: authorJsonLd(),
              publisher: { '@type': 'Organization', name: site.name },
              mainEntityOfPage: `${BASE}${urlPath}`,
            }
          : null,
        body: innerBody({
          section: isLyric(post) ? 'lyrics' : 'blog',
          menuActive: isLyric(post) ? '' : (blogMenuTopics.find((t) => post.labels.some((l) => l.toLowerCase() === t.label.toLowerCase())) || {}).slug || '',
          title: post.title,
          meta: postMeta(post, true) + topShareHtml(),
          lang: langOf(`${post.title} ${post.body}`),
          html: withPostAds(markArabic(buttonizeLinks(markdown(post.body, mdOpts)))),
          after: socialHtml(post, urlPath) + commentsHtml() + moreToReadHtml(post) + adUnit('article', 'footer', 'ad--foot'),
          back: isLyric(post)
            ? `<p class="back"><a href="${u('/lyrics/')}">${esc(ui.allSongs)}</a> · <a href="${u('/')}">${esc(ui.backToShop)}</a></p>`
            : `<p class="back"><a href="${u('/blog/')}">${esc(ui.allArticles)}</a> · <a href="${u('/')}">${esc(ui.backToShop)}</a></p>`,
        }),
      }),
    );
  }

  emit(
    '/shortlinks/',
    () =>
      shell({
        title: `Short links — ${site.name}`,
        description: '',
        urlPath: '/shortlinks/',
        noindex: true,
        section: 'blog',
        body: innerBody({ title: 'Short links', html: shortLinksHtml(), section: 'blog' }),
      }),
    { listed: false },
  );

  emit(
    '/404.html',
    () =>
      shell({
        title: `${ui.notFoundTitle} — ${site.name}`,
        description: '',
        urlPath: '/404.html',
        noindex: true,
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
  // one 302 per post: /<short name> -> the post (302: the long address stays the main one for Google)
  write(
    '_redirects',
    `${manualRedirects.trimEnd()}\n\n# Short links for every post (made by build.js from data/shortlinks.json)\n` +
      posts.map((p) => `/${shortOf[p.slug]}  /blog/${p.slug}/  302`).join('\n') +
      '\n\n# Short links for every product\n' +
      products.map((p) => `/${shortOf[`p/${p.slug}`]}  ${p.url}  302`).join('\n') +
      '\n',
  );
  write('catalog.json', catalogJson());
  if (blogPosts.length) write('blog-index.json', blogIndexJson());
  if (blogPosts.length) write('blog-search.json', searchJson(blogPosts));
  if (lyricPosts.length) write('lyrics-search.json', searchJson(lyricPosts));
  write('stats-map.json', statsMapJson());
  write('robots.txt', `User-agent: *\nAllow: /\nDisallow: /moderate/\nDisallow: /stats/\nDisallow: /api/\n\nSitemap: ${base}/sitemap.xml\n`);
  if (LIVE) write('prices-ids.json', `${JSON.stringify({ amazonTag: String(site.affiliate.amazonTag || '').trim(), ids: liveIds })}\n`);
  if (adsOn) write('ads.txt', `google.com, ${adsId.replace(/^ca-/, '')}, DIRECT, f08c47fec0942fa0\n`);
}

/* ------------------------------------------------------------------ checks */

if (/example\.com/.test(BASE) || !BASE) warn('site.json: set "url" to your real domain (used for canonical links and sitemap)');
if (!site.contactEmail || /example\.com/.test(site.contactEmail)) warn('site.json: set "contactEmail" to your real email (shown on the Contact and Privacy pages)');
if (site.name === 'Your Store Name') warn('site.json: replace "Your Store Name" with your real store / brand name');
if (!site.affiliate.disclosure) warn('site.json: affiliate.disclosure is empty — most affiliate programs require a disclosure');
if (adsOn && !posts.length) warn('AdSense is on but there are no articles — add original content to content/posts/ (helps approval)');

build();

/* ----------------------------------------------------------------- summary */

const rel = path.relative(process.cwd(), DIST) || '.';
console.log(`\n✓ Built ${products.length} product(s), ${pages.length} page(s), ${posts.length} article(s) → ${rel}/`);
console.log(
  `  AdSense: ${adsOn ? `ON (${adsId}), ads.txt written` : adsId ? 'off (publisherId is not valid, see below)' : 'off (no publisherId in data/site.json yet)'}`,
);
if (autoStats.eligible) {
  console.log(`  Automatic prices: ${autoStats.used} of ${autoStats.eligible} Amazon/Flipkart offer(s) have a fresh price from data/prices.json`);
  if (autoStats.stale) warn(`${autoStats.stale} automatic price(s) are older than ${priceCfg.autoMaxAgeHours} hours and were ignored — is the price update (npm run prices / GitHub workflow) running?`);
  if (!autoStats.used && !autoStats.stale) console.log('    (none yet: run "npm run prices" once, or set up the GitHub workflow — see README)');
}
if (LIVE) console.log(`  Live prices: ON for ${liveIds.length} Amazon/Flipkart offer(s) (needs the Cloudflare Pages function, see README 4B)`);
const shownFor = uniq(products.flatMap((p) => p.offers.filter((o) => o.price !== null).map((o) => o.store)));
if (shownFor.length) {
  console.log(`  Prices are shown for: ${shownFor.join(', ')}`);
  console.log('  ℹ Check each affiliate program\'s rules on showing prices. Stores in "prices.autoOnly" (Amazon by');
  console.log('    default) only show prices fetched from their API; typed prices for them are not shown.');
  console.log('    To hide a store\'s prices completely, add it to "prices.hideFor" in data/site.json.');
}
if (warnings.length) {
  console.log(`\n⚠ ${warnings.length} thing(s) to fix before going live:`);
  for (const w of warnings) console.log(`  - ${w}`);
}
console.log('');
