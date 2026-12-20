'use strict';

/*
 * Turns the HTML of a Blogger post into the small Markdown dialect of lib/md.js (headings, paragraphs, lists, tables,
 * links, pictures with captions, YouTube videos, bold/italic, code). No dependencies.
 *
 *   htmlToMarkdown(html, { image(url, node) -> string|null, link(url) -> string, base })
 *
 * Everything the site cannot show safely (scripts, ads, forms, other iframes) is dropped.
 */

const ENT = {
  amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', hellip: '…', ndash: '–', mdash: '—', lsquo: '‘', rsquo: '’',
  ldquo: '“', rdquo: '”', copy: '©', reg: '®', trade: '™', bull: '•', middot: '·', laquo: '«', raquo: '»', times: '×',
  deg: '°', euro: '€', pound: '£', zwnj: '\u200c', zwj: '\u200d', shy: '',
};

function decode(s) {
  return String(s).replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]*);/gi, (m, e) => {
    if (e[0] === '#') {
      const n = e[1].toLowerCase() === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      try {
        return String.fromCodePoint(n);
      } catch {
        return '';
      }
    }
    const v = ENT[e.toLowerCase()];
    return v === undefined ? m : v;
  });
}

/* ------------------------------------------------------------------ HTML -> tree */

const VOID = new Set(['br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'param', 'track']);
const SKIP = new Set(['script', 'style', 'noscript', 'template', 'head', 'svg', 'form', 'button', 'select', 'textarea', 'object', 'ins', 'amp-ad', 'canvas', 'audio', 'video']);
const HEADINGS = new Set(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']);
const BLOCK = new Set([
  'p', 'div', 'section', 'article', 'header', 'footer', 'main', 'aside', 'nav', 'center', 'blockquote', 'ul', 'ol', 'li', 'table',
  'thead', 'tbody', 'tfoot', 'tr', 'td', 'th', 'pre', 'hr', 'figure', 'figcaption', 'iframe', 'details', 'summary', 'dl', 'dt', 'dd',
  'address', 'fieldset', 'body', 'html', ...HEADINGS,
]);

function parseAttrs(s) {
  const attrs = {};
  const re = /([a-zA-Z_:][-a-zA-Z0-9_:.]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g;
  let m;
  while ((m = re.exec(s))) attrs[m[1].toLowerCase()] = decode(m[2] ?? m[3] ?? m[4] ?? '');
  return attrs;
}

function parse(html) {
  const root = { tag: '#root', attrs: {}, children: [] };
  const stack = [root];
  const top = () => stack[stack.length - 1];
  const closeTo = (tags, stops) => {
    for (let i = stack.length - 1; i > 0; i--) {
      if (stops.has(stack[i].tag)) return;
      if (tags.has(stack[i].tag)) {
        stack.length = i;
        return;
      }
    }
  };
  const re = /<!--[\s\S]*?-->|<(\/?)([a-zA-Z][a-zA-Z0-9:-]*)((?:"[^"]*"|'[^']*'|[^'">])*)>|([^<]+|<)/g;
  let m;
  while ((m = re.exec(html))) {
    if (m[4] !== undefined) {
      top().children.push({ text: decode(m[4]) });
    } else if (m[2]) {
      const tag = m[2].toLowerCase();
      if (m[1]) {
        for (let i = stack.length - 1; i > 0; i--) {
          if (stack[i].tag === tag) {
            stack.length = i;
            break;
          }
        }
      } else {
        // a few implied end tags, enough for the HTML Blogger writes
        if (['p', 'div', 'ul', 'ol', 'table', 'blockquote', 'pre', 'hr', ...HEADINGS].includes(tag) && top().tag === 'p') stack.pop();
        if (tag === 'li') closeTo(new Set(['li']), new Set(['ul', 'ol']));
        if (tag === 'td' || tag === 'th') closeTo(new Set(['td', 'th']), new Set(['tr', 'table']));
        if (tag === 'tr') closeTo(new Set(['tr']), new Set(['table']));
        const node = { tag, attrs: parseAttrs(m[3].replace(/\/\s*$/, '')), children: [] };
        top().children.push(node);
        if (!VOID.has(tag) && !/\/\s*$/.test(m[3])) stack.push(node);
      }
    }
  }
  return root;
}

/* ------------------------------------------------------------------ helpers */

const hasClass = (n, c) => ` ${n.attrs.class || ''} `.includes(` ${c} `);
const collapse = (s) => s.replace(/[ \t\r\n\f\u00a0]+/g, ' ');
const oneLine = (s) => s.replace(/\s*\n\s*/g, ' ').replace(/\s+/g, ' ').trim();
const escText = (s) => s.replace(/\\/g, '\\\\').replace(/\*/g, '\\*').replace(/`/g, '\\`').replace(/\[/g, '\\[').replace(/\]/g, '\\]');
const encUrl = (u) => u.replace(/\s/g, '%20').replace(/\(/g, '%28').replace(/\)/g, '%29');
const isEmpty = (s) => /^[\s\u200b\ufeff]*$/.test(s);

function textOf(n) {
  if (n.text !== undefined) return n.text;
  return (n.children || []).map(textOf).join('');
}

function find(n, test) {
  for (const c of n.children || []) {
    if (c.tag && test(c)) return c;
    const r = c.children && find(c, test);
    if (r) return r;
  }
  return null;
}

const isImageUrl = (u) =>
  /\.(jpe?g|png|gif|webp|avif)(\?|#|$)/i.test(u) ||
  /^https?:\/\/([^/]+\.)?(googleusercontent\.com|bp\.blogspot\.com|ggpht\.com)\//i.test(u);

// Blogger shows small versions (s320, w400-h300 ...) and links to the big one; ask Google for a sharp but sensible size (1200 px).
function bigImage(u) {
  if (!/^https?:\/\/([^/]+\.)?(googleusercontent\.com|bp\.blogspot\.com|ggpht\.com)\//i.test(u)) return u;
  return u
    .replace(/\/(s\d+|w\d+-h\d+|w\d+|h\d+)(-[a-z]+)*\//i, '/s1200/')
    .replace(/=(s\d+|w\d+-h\d+|w\d+|h\d+)(-[a-z]+)*(?=$|[?#])/i, '=s1200');
}

function youtubeId(src) {
  const m =
    src.match(/youtube(?:-nocookie)?\.com\/embed\/([A-Za-z0-9_-]{6,20})/i) ||
    src.match(/youtube\.com\/watch\?(?:[^#]*&)?v=([A-Za-z0-9_-]{6,20})/i) ||
    src.match(/youtu\.be\/([A-Za-z0-9_-]{6,20})/i);
  return m ? m[1] : '';
}

function guardLine(l) {
  if (/^#{1,3}\s/.test(l) || /^>/.test(l) || /^[-*+]\s/.test(l) || /^\|/.test(l) || /^@\[/.test(l) || /^```/.test(l) || /^(-{3,}|\*{3,})\s*$/.test(l)) return `\\${l}`;
  const m = l.match(/^(\d+)([.)])(\s.*)?$/);
  return m ? `${m[1]}\\${m[2]}${m[3] || ''}` : l;
}

// text with "\n" for every <br>  ->  paragraphs (two <br> = new paragraph, one <br> = line break)
function paras(s) {
  const out = [];
  for (const chunk of s.split(/\n(?:[ \t]*\n)+/)) {
    const lines = chunk.split('\n').map((l) => l.trim()).filter((l) => !isEmpty(l));
    if (lines.length) out.push(lines.map(guardLine).join('  \n'));
  }
  return out;
}

/* ------------------------------------------------------------------ tree -> Markdown */

function convert(root, opts) {
  const ctx = {
    image: opts.image || ((u) => u),
    link: opts.link || ((u) => u),
    base: opts.base || '',
    warn: opts.warn || (() => {}),
  };

  const abs = (u) => {
    try {
      return new URL(u, ctx.base || undefined).href;
    } catch {
      return u;
    }
  };

  function emphasis(mark, s) {
    // keep spaces outside the marks, and mark every line separately (a line break ends the emphasis)
    return s
      .split('\n')
      .map((line) => {
        const m = line.match(/^(\s*)([\s\S]*?)(\s*)$/);
        return m[2] ? `${m[1]}${mark}${m[2]}${mark}${m[3]}` : line;
      })
      .join('\n');
  }

  function imageMd(n, srcOverride, caption) {
    const raw = srcOverride || n.attrs.src || n.attrs['data-src'] || '';
    if (!raw || /^data:/i.test(raw)) return '';
    const url = bigImage(abs(raw));
    const final = ctx.image(url, n);
    if (!final) return '';
    const alt = oneLine(n.attrs.alt || '').replace(/[[\]\\*`"]/g, '');
    const cap = caption ? oneLine(caption).replace(/"/g, '”').replace(/[\\*`]/g, '') : '';
    return `![${alt}](${encUrl(final)}${cap ? ` "${cap}"` : ''})`;
  }

  function inl(n) {
    if (n.text !== undefined) return escText(collapse(n.text));
    const t = n.tag;
    if (SKIP.has(t)) return '';
    switch (t) {
      case 'br':
        return '\n';
      case 'wbr':
        return '';
      case 'b':
      case 'strong':
        return emphasis('**', inlineOf(n.children));
      case 'i':
      case 'em':
      case 'cite':
        return emphasis('*', inlineOf(n.children));
      case 'code':
      case 'tt':
      case 'kbd':
      case 'samp': {
        const c = oneLine(textOf(n));
        return c ? `\`${c.replace(/\\/g, '\\\\').replace(/`/g, "'")}\`` : '';
      }
      case 'img':
        return imageMd(n);
      case 'iframe': {
        const id = youtubeId(n.attrs.src || '');
        if (id) return `\n\n@[youtube](${id})\n\n`;
        if (n.attrs.src) ctx.warn(`dropped an embedded iframe: ${n.attrs.src}`);
        return '';
      }
      case 'a': {
        const href = (n.attrs.href || '').trim();
        const kids = n.children.filter((c) => c.text === undefined || c.text.trim());
        const img = kids.length === 1 && kids[0].tag === 'img' ? kids[0] : null;
        if (!href || /^(#|javascript:|mailto:)/i.test(href)) return inlineOf(n.children);
        if (img) {
          if (isImageUrl(abs(href))) return imageMd(img, abs(href)); // link to the big picture: show the big picture
          const im = imageMd(img);
          return im ? `[${im}](${encUrl(ctx.link(abs(href)))})` : '';
        }
        const inner = inlineOf(n.children).replace(/\n+/g, ' ');
        if (isEmpty(inner)) return '';
        const m = inner.match(/^(\s*)([\s\S]*?)(\s*)$/);
        return `${m[1]}[${m[2]}](${encUrl(ctx.link(abs(href)))})${m[3]}`;
      }
      default: {
        const inner = inlineOf(n.children);
        const st = (n.attrs.style || '').toLowerCase();
        let s = inner;
        if (!isEmpty(s) && t !== 'a') {
          if (/font-weight\s*:\s*(bold|[6-9]00)/.test(st)) s = emphasis('**', s);
          if (/font-style\s*:\s*italic/.test(st)) s = emphasis('*', s);
        }
        return BLOCK.has(t) ? `${s} ` : s;
      }
    }
  }

  function inlineOf(nodes) {
    let s = '';
    for (const n of nodes) s += inl(n);
    return s;
  }

  function listMd(n, ordered, out) {
    let i = 1;
    for (const li of n.children.filter((c) => c.tag === 'li')) {
      const own = li.children.filter((c) => c.tag !== 'ul' && c.tag !== 'ol');
      const text = oneLine(inlineOf(own));
      if (text) out.push(ordered ? `${i++}. ${text}` : `- ${text}`);
      for (const sub of li.children.filter((c) => c.tag === 'ul' || c.tag === 'ol')) listMd(sub, sub.tag === 'ol', out);
    }
    return out;
  }

  function rowsOf(n) {
    const rows = [];
    const walk = (x) => {
      for (const c of x.children || []) {
        if (c.tag === 'tr') rows.push(c.children.filter((k) => k.tag === 'td' || k.tag === 'th'));
        else if (c.tag) walk(c);
      }
    };
    walk(n);
    return rows;
  }

  function tableMd(n) {
    if (hasClass(n, 'tr-caption-container')) {
      // Blogger's "picture with caption": a table with the picture in one cell and the caption in another
      const capNode = find(n, (c) => hasClass(c, 'tr-caption'));
      const imgNode = find(n, (c) => c.tag === 'img');
      if (imgNode) {
        const link = find(n, (c) => c.tag === 'a' && find(c, (k) => k === imgNode));
        const href = link && abs((link.attrs.href || '').trim());
        const md = imageMd(imgNode, href && isImageUrl(href) ? href : undefined, capNode ? textOf(capNode) : '');
        if (md) return [md];
      }
    }
    const rows = rowsOf(n);
    if (!rows.length) return [];
    if (rows.every((r) => r.length <= 1)) return blocks(rows.flat().flatMap((c) => c.children)); // a layout table
    const cols = Math.max(...rows.map((r) => r.length));
    const cell = (c) => oneLine(inlineOf(c ? c.children : [])).replace(/\|/g, '\\|');
    const line = (r) => `| ${Array.from({ length: cols }, (_, i) => cell(r[i])).join(' | ')} |`;
    return [[line(rows[0]), `|${' --- |'.repeat(cols)}`, ...rows.slice(1).map(line)].join('\n')];
  }

  function block(n) {
    const t = n.tag;
    if (SKIP.has(t)) return [];
    if (HEADINGS.has(t)) {
      const level = t === 'h1' || t === 'h2' ? 1 : t === 'h3' ? 2 : 3;
      const text = oneLine(inlineOf(n.children));
      return isEmpty(text) ? [] : [`${'#'.repeat(level)} ${text}`];
    }
    switch (t) {
      case 'ul':
      case 'ol': {
        const items = listMd(n, t === 'ol', []);
        return items.length ? [items.join('\n')] : [];
      }
      case 'blockquote': {
        const inner = blocks(n.children);
        return inner.length ? [inner.map((p) => p.split('\n').map((l) => `> ${l.trim()}`).join('\n')).join('\n>\n')] : [];
      }
      case 'table':
        return tableMd(n);
      case 'pre': {
        const code = textOf(n).replace(/\r\n?/g, '\n').replace(/\n+$/, '');
        return code.trim() ? [`\`\`\`\n${code.replace(/```/g, "'''")}\n\`\`\``] : [];
      }
      case 'hr':
        return ['---'];
      case 'iframe': {
        const md = inl(n).trim();
        return md ? [md] : [];
      }
      default:
        return blocks(n.children);
    }
  }

  function blocks(nodes) {
    const out = [];
    let run = [];
    const flush = () => {
      if (run.length) out.push(...paras(inlineOf(run)));
      run = [];
    };
    for (const n of nodes) {
      if (n.text !== undefined || !BLOCK.has(n.tag)) run.push(n);
      else {
        flush();
        out.push(...block(n));
      }
    }
    flush();
    return out;
  }

  return blocks(root.children).join('\n\n');
}

function htmlToMarkdown(html, opts = {}) {
  return `${convert(parse(String(html || '')), opts).replace(/\n{3,}/g, '\n\n').trim()}\n`;
}

/* ------------------------------------------------------------------ small helpers for the importer */

// plain text version of Markdown, for descriptions
function plainText(md, max = 155) {
  const t = md
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
    .replace(/@\[youtube\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/^\s*(#{1,3}\s+|>\s?|[-*]\s+|\d+[.)]\s+|\|.*$)/gm, '')
    .replace(/(?<!\\)[*`]+/g, '')
    .replace(/\\([!-/:-@[-`{-~])/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
  if (t.length <= max) return t;
  const cut = t.slice(0, max);
  const sp = cut.lastIndexOf(' ');
  return `${(sp > max * 0.6 ? cut.slice(0, sp) : cut).replace(/[\s,.;:–—-]+$/, '')}…`;
}

// "https://x.blogspot.com/2026/04/my-post_12.html" -> "my-post-12"
function slugFromUrl(url, fallback) {
  let name = '';
  try {
    name = new URL(url).pathname.split('/').filter(Boolean).pop() || '';
  } catch {
    name = '';
  }
  if (/%/.test(name)) return fallback; // a title in another script: Blogger's own address is not readable, use the fallback
  const s = name
    .replace(/\.html?$/i, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 70)
    .replace(/-+$/g, '');
  return s || fallback;
}

// One entry of Blogger's JSON feed (…/feeds/posts/default?alt=json) -> a plain object.
function readEntry(e) {
  const alt = (e.link || []).find((l) => l.rel === 'alternate');
  const idTail = String((e.id && e.id.$t) || '').split('post-').pop();
  return {
    id: idTail,
    title: decode(String((e.title && e.title.$t) || '')).trim(),
    html: String((e.content && e.content.$t) || (e.summary && e.summary.$t) || ''),
    hasFullContent: !!(e.content && e.content.$t),
    published: String((e.published && e.published.$t) || ''),
    updated: String((e.updated && e.updated.$t) || ''),
    url: alt ? alt.href : '',
    labels: (e.category || []).map((c) => c.term).filter(Boolean),
  };
}

module.exports = { htmlToMarkdown, plainText, slugFromUrl, readEntry, bigImage, decode, isImageUrl };
