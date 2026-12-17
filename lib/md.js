'use strict';

// A tiny, dependency-free Markdown subset used for the articles and legal pages.
// Supported: headings, paragraphs, bullet/numbered lists, blockquotes, hr,
// **bold**, *italic*, `code` and [links](url). Everything else is escaped.
//
// Heading levels are shifted by one so the page title can own the <h1>:
//   "# x" -> <h2>,  "## x" -> <h3>,  "### x" -> <h4>

const esc = (s) =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

const safeUrl = (u) => (/^\s*(javascript|data|vbscript):/i.test(u) ? '#' : u);

function inline(text, opts) {
  let s = esc(text);
  const codes = [];
  s = s.replace(/`([^`]+)`/g, (_, c) => {
    codes.push(c);
    return `\u0000${codes.length - 1}\u0000`;
  });
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, '$1<em>$2</em>');
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, label, url) => {
    const raw = url.replace(/&amp;/g, '&');
    const mapped = opts.mapUrl ? opts.mapUrl(raw) : raw;
    const attrs = opts.linkAttrs ? opts.linkAttrs(raw) : '';
    return `<a href="${esc(safeUrl(mapped))}"${attrs}>${label}</a>`;
  });
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codes[i]}</code>`);
}

function markdown(src, opts = {}) {
  const out = [];
  let para = [];
  let list = null;
  let quote = [];

  const flushPara = () => {
    if (para.length) out.push(`<p>${inline(para.join(' '), opts)}</p>`);
    para = [];
  };
  const flushList = () => {
    if (list) {
      const items = list.items.map((i) => `<li>${inline(i, opts)}</li>`).join('');
      out.push(`<${list.tag}>${items}</${list.tag}>`);
    }
    list = null;
  };
  const flushQuote = () => {
    if (quote.length) out.push(`<blockquote><p>${inline(quote.join(' '), opts)}</p></blockquote>`);
    quote = [];
  };
  const flush = () => {
    flushPara();
    flushList();
    flushQuote();
  };
  const addItem = (tag, text) => {
    flushPara();
    flushQuote();
    if (!list || list.tag !== tag) {
      flushList();
      list = { tag, items: [] };
    }
    list.items.push(text);
  };

  for (const line of src.replace(/\r\n?/g, '\n').split('\n')) {
    let m;
    if (!line.trim()) {
      flush();
    } else if ((m = line.match(/^(#{1,3})\s+(.*)$/))) {
      flush();
      const level = m[1].length + 1;
      out.push(`<h${level}>${inline(m[2], opts)}</h${level}>`);
    } else if (/^(-{3,}|\*{3,})\s*$/.test(line)) {
      flush();
      out.push('<hr>');
    } else if ((m = line.match(/^>\s?(.*)$/))) {
      flushPara();
      flushList();
      quote.push(m[1]);
    } else if ((m = line.match(/^\s*[-*]\s+(.*)$/))) {
      addItem('ul', m[1]);
    } else if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) {
      addItem('ol', m[1]);
    } else {
      flushList();
      flushQuote();
      para.push(line.trim());
    }
  }
  flush();
  return out.join('\n');
}

module.exports = { markdown, esc };
