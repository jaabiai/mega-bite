'use strict';

// A tiny, dependency-free Markdown subset used for the articles and legal pages.
// Supported: headings, paragraphs, bullet/numbered lists, blockquotes, hr, tables, ``` code blocks,
// **bold**, *italic*, `code`, [links](url), ![pictures](url "caption") and YouTube videos (@[youtube](VIDEO_ID)).
// A backslash in front of a punctuation mark shows that mark as plain text (\* \[ \# ...); two spaces at the end of a
// line make a line break. Everything else is escaped, so a post can never inject HTML.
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

const BR = '\u0001'; // marks a hard line break inside a paragraph

function inline(text, opts) {
  const escapes = [];
  const codes = [];
  const imgs = [];
  // 1) backslash escapes  2) `code`  3) HTML-escape everything else  4) pictures, **bold**, *italic*, [links](url)
  let s = text.replace(/\\([!-/:-@[-`{-~])/g, (_, ch) => {
    escapes.push(ch);
    return `\u0003${escapes.length - 1}\u0003`;
  });
  s = s.replace(/`([^`]+)`/g, (_, c) => {
    codes.push(c);
    return `\u0000${codes.length - 1}\u0000`;
  });
  s = esc(s);
  s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;(.*?)&quot;)?\)/g, (_, alt, url, title) => {
    const raw = url.replace(/&amp;/g, '&');
    const mapped = opts.mapUrl ? opts.mapUrl(raw) : raw;
    imgs.push(
      `<img src="${esc(safeUrl(mapped))}" alt="${alt}"${title ? ` title="${title}"` : ''} loading="lazy" decoding="async">`,
    );
    return `\u0004${imgs.length - 1}\u0004`;
  });
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, '$1<em>$2</em>');
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, label, url) => {
    const raw = url.replace(/&amp;/g, '&');
    const mapped = opts.mapUrl ? opts.mapUrl(raw) : raw;
    const attrs = opts.linkAttrs ? opts.linkAttrs(raw) : '';
    return `<a href="${esc(safeUrl(mapped))}"${attrs}>${label}</a>`;
  });
  s = s.replace(/\u0004(\d+)\u0004/g, (_, i) => imgs[i]);
  s = s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${esc(codes[i])}</code>`);
  s = s.replace(/\u0003(\d+)\u0003/g, (_, i) => esc(escapes[i]));
  return s.replace(new RegExp(`${BR}\\s*`, 'g'), '<br>');
}

// A paragraph that holds nothing but one picture (possibly inside a link) becomes a figure, with its title as caption.
function figure(html) {
  const m = html.match(/^(<a [^>]*>)?(<img [^>]*>)(<\/a>)?$/);
  if (!m || (m[1] && !m[3]) || (!m[1] && m[3])) return null;
  const cap = m[2].match(/ title="([^"]*)"/);
  const img = cap ? m[2].replace(/ title="[^"]*"/, '') : m[2];
  return `<figure>${m[1] || ''}${img}${m[3] || ''}${cap ? `<figcaption>${cap[1]}</figcaption>` : ''}</figure>`;
}

function splitRow(line) {
  let t = line.trim();
  if (t.startsWith('|')) t = t.slice(1);
  if (t.endsWith('|') && !t.endsWith('\\|')) t = t.slice(0, -1);
  return t.split(/(?<!\\)\|/).map((c) => c.trim());
}

const isSeparator = (line) => /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/.test(line) && line.includes('|');

function markdown(src, opts = {}) {
  const out = [];
  let para = [];
  let list = null;
  let quote = [];

  const flushPara = () => {
    if (para.length) {
      const html = inline(para.join(' ').replace(new RegExp(`${BR}\\s*$`), ''), opts);
      out.push(figure(html) || `<p>${html}</p>`);
    }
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

  const lines = src.replace(/\r\n?/g, '\n').split('\n');
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    let m;
    if (/^\s*```/.test(line)) {
      flush();
      const code = [];
      while (i + 1 < lines.length && !/^\s*```/.test(lines[i + 1])) code.push(lines[++i]);
      i++; // the closing fence
      out.push(`<pre><code>${esc(code.join('\n'))}</code></pre>`);
    } else if (!line.trim()) {
      flush();
    } else if ((m = line.match(/^@\[youtube\]\(([A-Za-z0-9_-]{6,20})\)\s*$/))) {
      flush();
      out.push(
        `<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/${m[1]}" title="YouTube video" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>`,
      );
    } else if ((m = line.match(/^(#{1,3})\s+(.*)$/))) {
      flush();
      const level = m[1].length + 1;
      out.push(`<h${level}>${inline(m[2], opts)}</h${level}>`);
    } else if (/^(-{3,}|\*{3,})\s*$/.test(line)) {
      flush();
      out.push('<hr>');
    } else if (line.trim().startsWith('|') && i + 1 < lines.length && isSeparator(lines[i + 1])) {
      flush();
      const head = splitRow(line);
      const aligns = splitRow(lines[i + 1]).map((c) => (/^:-+:$/.test(c) ? 'center' : /-+:$/.test(c) ? 'right' : ''));
      i++;
      const rows = [];
      while (i + 1 < lines.length && lines[i + 1].trim().startsWith('|')) rows.push(splitRow(lines[++i]));
      const cell = (tag, text, n) => `<${tag}${aligns[n] ? ` style="text-align:${aligns[n]}"` : ''}>${inline(text || '', opts)}</${tag}>`;
      out.push(
        `<div class="table-wrap"><table><thead><tr>${head.map((c, n) => cell('th', c, n)).join('')}</tr></thead>` +
          `<tbody>${rows.map((r) => `<tr>${head.map((_, n) => cell('td', r[n], n)).join('')}</tr>`).join('')}</tbody></table></div>`,
      );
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
      para.push(/ {2,}$/.test(line) ? `${line.trim()}${BR}` : line.trim());
    }
  }
  flush();
  return out.join('\n');
}

module.exports = { markdown, esc };
