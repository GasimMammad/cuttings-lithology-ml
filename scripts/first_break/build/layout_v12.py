"""Magazine-style layout proof (A4, two columns) from the Markdown manuscript via headless Chrome. Reading copy only; not the
submission file, not a journal template.
v12: a small page-by-page typesetter in the page's own script. Figures, Table 1 and Box 1 are floats placed at the top of the
next page after their marker, or at the bottom of the marker's page when they fit; the text fills both columns to the foot of
every page and is balanced on the last page. Paragraphs split between pages; a heading never ends a page.
usage: layout_v12.py manuscript.md figdir out.pdf   (figdir holds Figure1_300.png ...)"""
import re, sys, html, os, subprocess, tempfile, json, struct
src, figd, out = sys.argv[1:4]; t = open(src).read()
def inl(s):
    s = html.escape(s.replace('\\*', '*'), quote=False); s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s); s = re.sub(r'\*(?!\^)(.+?)\*', r'<i>\1</i>', s)
    s = re.sub(r'(\d) (m|mm|cm|km|µm)(?=[\s,.;:)]|$)', '\\1\u202f\\2', s); s = re.sub(r'(\d) (API)\b', '\\1\u00a0\\2', s); s = re.sub(r'\b(Figures?|Table|Box) (?=\d)', '\\1\u00a0', s); s = re.sub(r' (=|&lt;|&gt;) (?=[\d−])', '\u202f\\1\u202f', s)
    s = s.replace('Niton XL3T GOLDD+', 'Niton\u00a0XL3T\u00a0GOLDD+')
    s = re.sub(r'\^(.+?)\^', r'<sup>\1</sup>', s); s = re.sub(r'~(.+?)~', r'<sub>\1</sub>', s)
    # URLs break only before a single slash or a dot, or before a hyphen in a long segment (Chicago style); no hyphen is added
    return re.sub(r'https?://\S+?(?=[.,;)]?(?:\s|$))', lambda m: '<a class="url">' + '<wbr>'.join(f'<span>{y}</span>' for x in re.split(r'(?<!/)(?=/(?!/))|(?=\.)', m.group(0)) if x for y in (re.split(r'(?=-)', x) if len(x) > 25 else [x]) if y) + '</a>', s)
title = re.match(r'# (.+)', t).group(1).replace('held-out', 'held‑out'); pre, rest = t.split('## Abstract', 1); abstract, rest = rest.split('## Introduction', 1)
body = '## Introduction' + rest; body, tail = body.split('## Figure captions', 1)
caps = dict((int(a), b) for a, b in re.findall(r'\*\*Figure (\d)\*\* (.+)', tail)); tab = tail[tail.index('## Table 1'):]
main, refs = body.split('## References', 1)
def png_size(p):
    with open(p, 'rb') as f: h = f.read(24)
    return struct.unpack('>II', h[16:24])
def figure(n):
    p = os.path.abspath(f'{figd}/Figure{n}_300.png'); w, h = png_size(p)
    return f'<figure class="wide"><img src="file://{p}" width="{w}" height="{h}"/><figcaption><b>Figure {n}</b> {inl(caps.get(n, ""))}</figcaption></figure>'
def table():
    L = [l for l in tab.split('\n') if l.startswith('|') and not re.match(r'\|[-| ]+\|$', l)]; h = '<table>'
    for i, l in enumerate(L): h += '<tr>' + ''.join((f'<th>{inl(c.strip())}</th>' if i == 0 else f'<td>{inl(c.strip())}</td>') for c in l.strip().strip('|').split('|')) + '</tr>'
    cap = [l for l in tab.split('\n') if l.startswith('**Table')][0]
    return f'<figure class="wide tab"><figcaption>{inl(cap)}</figcaption>{h}</table><p class="note">{inl(tab.strip().split(chr(10))[-1])}</p></figure>'
B, box, first = [], None, True        # blocks: {k:'t', tag, cls, html} text; {k:'f', html} float, at its marker
for b in re.split(r'\n\s*\n', main):
    b = b.strip(); m = re.match(r'\*\*\[Figure (\d)', b)
    if not b: continue
    if box is not None and not re.match(r'\d\. ', b): B.append({'k': 'f', 'html': box + '</aside>'}); box = None
    if m: B.append({'k': 'f', 'html': figure(int(m.group(1)))})
    elif b.startswith('**[Table'): B.append({'k': 'f', 'html': table()})
    elif b.startswith('### Box'): box = f'<aside class="box"><h4>{inl(b[4:])}</h4>'
    elif box is not None: box += '<ol>' + ''.join(f'<li>{inl(x)}</li>' for x in re.split(r'(?:^|\n)\d\. ', b) if x) + '</ol>'
    elif b.startswith('### '): B.append({'k': 't', 'tag': 'h3', 'cls': '', 'html': inl(b[4:])})
    elif b.startswith('## '): B.append({'k': 't', 'tag': 'h2', 'cls': '', 'html': inl(b[3:])})
    elif re.match(r'\d\. ', b): B.append({'k': 't', 'tag': 'ol', 'cls': '', 'html': ''.join(f'<li>{inl(x)}</li>' for x in re.split(r'(?:^|\n)\d\. ', b) if x)})
    elif b.startswith('- '): B.append({'k': 't', 'tag': 'ul', 'cls': '', 'html': ''.join(f'<li>{inl(x)}</li>' for x in re.split(r'(?:^|\n)- ', b) if x)})
    else: B.append({'k': 't', 'tag': 'p', 'cls': 'first' if first else '', 'html': inl(b)}); first = False
if box is not None: B.append({'k': 'f', 'html': box + '</aside>'})
B.append({'k': 't', 'tag': 'h2', 'cls': 'refh', 'html': 'References'})
B += [{'k': 't', 'tag': 'p', 'cls': 'ref', 'html': inl(r.strip())} for r in re.split(r'\n\s*\n', refs) if r.strip()]
assert sum(x['k'] == 'f' for x in B) == 11, sum(x['k'] == 'f' for x in B)   # 9 figures, Table 1, Box 1
def first_cite(name):
    for j, x in enumerate(B):
        if x['k'] != 't': continue
        txt = re.sub(r'<[^>]+>', '', x['html'])
        if name.startswith('Figure'):
            n = name.split()[1]
            for m in re.finditer(r'Figures?\s((?:\d+[a-z]*(?:,\s|\sand\s|–)?)+)', txt):
                if n in re.findall(r'\d+', m.group(1)): return j
        elif name in txt: return j
    return None
for j, x in enumerate(B):
    if x['k'] != 'f': continue
    m = re.search(r'<b>(Figure \d|Table 1)</b>', x['html'])
    name = m.group(1) if m else 'Box 1'
    c = first_cite(name) if name != 'Box 1' else None
    x['e'] = min(j, c) if c is not None else j
    x['name'] = name
print('eligible from block:', {x['name']: x['e'] for x in B if x['k'] == 'f'})
auth = [inl(l) for l in pre.split('\n')[1:] if l.strip()]
HEAD = (f'<div class="kick">Technical article &nbsp;·&nbsp; cuttings, machine learning, North Sea</div><h1>{inl(title)}</h1><p class="auth">{auth[0]}</p>'
        + ''.join(f'<p class="aff">{a}</p>' for a in auth[1:]) + f'<div class="abs"><b class="h">Abstract</b>{inl(abstract.strip())}</div>')
TPT, NPT = float(os.environ.get('TABLE_PT', '8.1')), float(os.environ.get('NOTE_PT', '8.0'))   # Table 1 body and footnote sizes
CSS = '''@page{size:A4;margin:17mm 18mm 18mm 18mm;@bottom-left{content:"Mammadov and Huuse";font:7.6pt Helvetica Neue,Arial;color:#7a7f85}@bottom-right{content:counter(page);font:8pt Helvetica Neue,Arial;color:#333}}
*{box-sizing:border-box}html{font:9.35pt/12.7pt Charter,"Iowan Old Style",Georgia,serif;color:#16181a}sup,sub{line-height:0}body{margin:0;width:174mm}
.page{width:174mm;height:261.5mm;display:flex;flex-direction:column;overflow:hidden;break-after:page}.page:last-child{break-after:auto}.page.spread{justify-content:space-between}
.head{flex:none}h1{font:700 25pt/1.12 "Helvetica Neue",Arial;letter-spacing:-.4pt;margin:0 0 5mm;color:#111}.auth{font:10.5pt/1.3 "Helvetica Neue",Arial;margin:0 0 1mm;text-indent:0}.aff{font:7.8pt/1.35 "Helvetica Neue",Arial;color:#5a6068;margin:0;text-indent:0}
.kick{font:700 8pt "Helvetica Neue",Arial;letter-spacing:1.4pt;text-transform:uppercase;color:#A84A00;border-top:2.2pt solid #A84A00;padding-top:2.2mm;margin:0 0 4mm}
.abs{background:#F4F1EA;padding:4.2mm 5mm 4mm;margin:5mm 0 6mm;font:9.6pt/1.42 Charter,Georgia,serif;text-align:justify;hyphens:auto}.abs b.h{font:700 9pt "Helvetica Neue",Arial;color:#A84A00;display:block;margin-bottom:1mm}
.cols{flex:none;column-count:2;column-gap:7mm;column-fill:auto;text-align:justify;hyphens:auto}.cols.last{column-fill:balance}
p{margin:0;text-indent:4mm}.cols{orphans:1;widows:1}p.split{text-align-last:justify}p.split.ragged{text-align-last:left}.t1{word-spacing:-.4px}.t2{word-spacing:-.8px;letter-spacing:-.05px}.t3{word-spacing:.8px}.t4{word-spacing:1.5px}.t5{hyphens:manual}.t6{hyphens:manual;word-spacing:-.6px}.t7{hyphens:manual;word-spacing:.8px}h2+p,h3+p,p.first,p.cont,ol+p,.cols>p:first-child{text-indent:0}.cols>:first-child{margin-top:0}
p.first::first-letter{font:700 33pt/0.82 "Helvetica Neue",Arial;float:left;color:#A84A00;padding:1.2mm 1.6mm 0 0}
h2{font:700 12.6pt/12.7pt "Helvetica Neue",Arial;margin:12.7pt 0 0;padding-bottom:12.7pt;position:relative;top:3.2pt;break-after:avoid;color:#111;text-align:left}h3{font:700 9.9pt/12.7pt "Helvetica Neue",Arial;margin:12.7pt 0 0;position:relative;top:-1.6pt;break-after:avoid;color:#A84A00;text-align:left}
a.url{color:inherit;text-decoration:none;hyphens:none}.cols p:has(a.url){text-align:left}a.url span{white-space:nowrap}
.fl{flex:none}.fl.top>*{margin:0 0 5mm}.fl.bot>*{margin:5mm 0 0}.fl>*+*{margin-top:4mm!important}
figure{margin:0;break-inside:avoid}figure img{width:100%;height:auto;display:block}figcaption{font:7.9pt/1.36 "Helvetica Neue",Arial;margin-top:2mm;color:#2a2e33;border-top:.5pt solid #b9bec4;padding-top:1.5mm;text-align:left}
.tab figcaption{border:0;margin:0 0 1.5mm;font-size:8.6pt}table{width:100%;border-collapse:collapse;font:TPTpt/1.3 "Helvetica Neue",Arial;border-top:1.2pt solid #111;border-bottom:1.2pt solid #111}th{text-align:left;padding:1.4mm 2mm;border-bottom:.8pt solid #111}td{text-align:left;hyphens:none;padding:1.25mm 2mm;border-bottom:.3pt solid #d5d8db;vertical-align:top}td:last-child{font-weight:700;color:#A84A00}.note{font:NPTpt/1.38 "Helvetica Neue",Arial;text-indent:0;color:#555;margin-top:1.4mm}
.box{background:#EAF0F3;border-left:2.4pt solid #0072B2;padding:3.2mm 4mm 2.6mm;font:8.5pt/1.36 "Helvetica Neue",Arial;text-align:left}.box,.box *{hyphens:manual}.box h4{margin:0 0 1.4mm;font:700 9.6pt "Helvetica Neue",Arial;color:#0b5a88}
ol,ul{margin:0;padding-left:4.6mm}.box ol{column-count:2;column-gap:7mm;margin-bottom:0}.box ol{margin-top:1mm}.box li{break-inside:avoid;margin-bottom:.9mm}
h2.refh{margin-top:12.7pt}.cols>p.ref:first-child{text-indent:-3.5mm}p.ref{font:7.6pt/1.34 Charter,Georgia,serif;text-indent:-3.5mm;padding-left:3.5mm;margin-bottom:1mm;text-align:left;break-inside:avoid}'''
CSS = CSS.replace('TPTpt', f'{TPT}pt').replace('NPTpt', f'{NPT}pt')
JS = r'''
const B = JSON.parse(document.getElementById('blocks').textContent), HEAD = document.getElementById('headsrc').innerHTML;
const PX = 96 / 25.4, MAXF = 2; let MINTEXT = 45 * PX;   // text a page keeps when floats share it (searched below); at most two floats a page
function tokens(h) { return h.match(/<[^>]+>|[ \t\n\r]+|[^< \t\n\r]+/g) || []; }   // no-break spaces stay inside words
function splitHtml(tok, j) {   // split at whitespace token j, closing and reopening inline tags
  const st = [];
  for (let i = 0; i < j; i++) { const x = tok[i]; if (x[0] !== '<' || /^<wbr/i.test(x)) continue;
    if (x[1] === '/') st.pop(); else st.push(x); }
  const close = st.slice().reverse().map(x => '</' + x.match(/^<(\w+)/)[1] + '>').join('');
  return [tok.slice(0, j).join('') + close, st.join('') + tok.slice(j + 1).join('')];
}
function el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; return e; }
function fits(c) {
  const k = c.lastElementChild; if (!k) return true;
  const cr = c.getBoundingClientRect(), rs = k.getClientRects(); if (!rs.length) return true;
  const r = rs[rs.length - 1]; return r.right <= cr.right + 0.5 && r.bottom <= cr.bottom + 0.5;
}
function nlines(e) { const lh = parseFloat(getComputedStyle(e).lineHeight); let h = 0; for (const r of e.getClientRects()) h += r.height; return Math.round(h / lh); }
function measure(cls, html) {   // height inside a page (flex item: child margins included)
  const pg = el('div', 'page', ''), p = el('div', cls, html); pg.appendChild(p); document.body.appendChild(pg); const h = p.getBoundingClientRect().height; pg.remove(); return h; }
const PAGEH = (() => { const pg = el('div', 'page', ''); document.body.appendChild(pg); const h = pg.getBoundingClientRect().height; pg.remove(); return h; })();
// lay out one page from state {i, rest}; returns the page, the end state, and the floats whose markers it passed
function buildPage(state, head, top, bot) {
  const pg = el('div', 'page', ''); document.body.appendChild(pg);
  if (head) pg.appendChild(el('div', 'head', HEAD));
  const ft = el('div', 'fl top', ''), c = el('div', 'cols', ''), fb = el('div', 'fl bot', '');
  top.forEach(i => ft.insertAdjacentHTML('beforeend', B[i].html)); bot.forEach(i => fb.insertAdjacentHTML('beforeend', B[i].html));
  if (top.length) pg.appendChild(ft); pg.appendChild(c); if (bot.length) pg.appendChild(fb);
  let used = 0;
  for (const x of pg.children) if (x !== c) used += x.getBoundingClientRect().height;
  const H = pg.getBoundingClientRect().height - used; c.style.height = Math.max(0, Math.floor(H)) + 'px';
  let i = state.i, rest = state.rest, seen = [];
  while (i < B.length) {
    const b = B[i];
    if (b.k === 'f') { seen.push(i); i++; continue; }
    const html = rest !== null ? rest : b.html, cont = rest !== null;
    const e = el(b.tag, (cont ? 'cont' : (b.cls || '')) + (b.tight ? ' t' + b.tight : ''), html); e.dataset.i = i;
    c.appendChild(e);
    if (fits(c)) { i++; rest = null; continue; }
    // does not fit whole: split a paragraph after the last word that fits; its last line on this page stays justified
    let done = false;
    if (b.tag === 'p' && b.cls !== 'ref') {
      const tok = tokens(html), ws = []; tok.forEach((x, k) => { if (/^[ \t\n\r]+$/.test(x)) ws.push(k); });
      let lo = 0, hi = ws.length - 1, best = -1;
      while (lo <= hi) { const m = (lo + hi) >> 1; e.innerHTML = splitHtml(tok, ws[m])[0]; if (fits(c)) { best = m; lo = m + 1; } else hi = m - 1; }
      // at the page turn, move the break back by one short word (at most 7 characters, so the justified line is not
      // over-stretched) only to fix a real fault: a number cut from its sentence, or a small word such as 'and' left dangling
      if (best >= 0) {
        const strip = x => x.replace(/<[^>]+>/g, ''), word = (k, dir) => { for (let j = ws[k] + dir; j >= 0 && j < tok.length; j += dir) if (tok[j][0] !== '<' && !/^[ \t\n\r]+$/.test(tok[j])) return strip(tok[j]); return ''; };
        const SMALL = new Set(['a', 'an', 'and', 'the', 'of', 'to', 'in', 'its', 'with', 'at', 'on', 'by', 'for', 'or', 'from', 'than', 'that', 'is', 'are', 'was', 'were', 'but', 'not']);
        const score = k => { const p = word(k, -1), n = word(k, 1); let v = 0; if (/[.;:]$/.test(p)) v += 3; else if (/[,)]$/.test(p)) v += 2;
          if (/^[\d−]/.test(n)) v -= 3; if (SMALL.has(p.toLowerCase())) v -= 1; return v; };
        e.innerHTML = splitHtml(tok, ws[best])[0]; const n0 = nlines(e); let pick = best, sc = score(best);
        for (let k = best - 1; k >= 0 && k >= best - 4; k--) {
          if (strip(tok.slice(ws[k] + 1, ws[best]).join('')).length > 7) break;
          e.innerHTML = splitHtml(tok, ws[k])[0]; if (nlines(e) !== n0 || !fits(c)) break;
          const v = score(k); if (v >= score(best) + 2 && v > sc) { sc = v; pick = k; }
        }
        const [a, r] = splitHtml(tok, ws[pick]); e.innerHTML = a; e.classList.add('split'); rest = r; done = true;
        // a heading keeps at least two lines under it on its page; otherwise heading and paragraph go to the next page
        if (nlines(e) < 2 && e.previousElementSibling && /^H[23]$/.test(e.previousElementSibling.tagName)) done = false, rest = null;
        // a last line that would be stretched to less than 80% of its natural fill is left unjustified
        else { const rs = [...e.getClientRects()], last = rs[rs.length - 1]; e.style.textAlignLast = 'left'; const rg = document.createRange();
          rg.selectNodeContents(e); rg.collapse(false); const x = rg.getClientRects()[0] || rg.getBoundingClientRect(); e.style.textAlignLast = '';
          if ((x.left - last.left) / last.width < 0.8) e.classList.add('ragged'); }
      }
    }
    if (!done) {
      e.remove();
      const prev = c.lastElementChild;   // a heading never ends a page
      if (prev && /^H[23]$/.test(prev.tagName)) { prev.remove(); let j = i - 1; while (B[j].k === 'f') { seen.pop(); j--; } i = j; }
    }
    break;
  }
  if (i >= B.length && rest === null) { c.classList.add('last'); c.style.height = 'auto'; }
  // a page that ends at a block boundary (a heading or list could not start at its foot): balance its columns, so both
  // end on the same line, and share the spare space between the text and the floats
  else if (rest === null && c.children.length) { c.classList.add('last'); c.style.height = 'auto'; pg.classList.add('spread'); }
  // a heading at the top of a column is not shifted, so its capitals line up with the first line of the other column
  const ct = c.getBoundingClientRect().top;
  c.querySelectorAll('h2,h3').forEach(h => { h.style.top = '0'; const t = h.getBoundingClientRect().top; h.style.top = ''; if (Math.abs(t - ct) < 2) h.style.top = h.tagName === 'H2' ? '1.2pt' : '0'; });   // cap tops level with the other column
  return {pg, end: {i, rest}, seen, empty: !c.children.length};
}
// a paragraph that leaves a single line at the top or foot of a column (or of a page): its block index, else -1
function flaw(r) {
  const c = r.pg.querySelector('.cols'), LH = 12.7 * 96 / 72, mid = c.getBoundingClientRect().left + c.getBoundingClientRect().width / 2;
  for (const p of c.querySelectorAll('p')) {
    if (p.classList.contains('ref')) continue;
    const rs = [...p.getClientRects()]; if (!rs.length) continue;
    const L = rs.filter(x => x.right < mid), R = rs.filter(x => x.left > mid), fr = [L, R].filter(x => x.length).map(x => x.reduce((a, y) => a + y.height, 0));
    const split = p.classList.contains('split'), cont = p.classList.contains('cont');
    if ((fr.length > 1 || split || cont) && fr.some(h => h < 1.5 * LH)) return +p.dataset.i;
  }
  for (const h of c.querySelectorAll('h2,h3')) {   // a heading with a single line under it at the foot of a column
    const p = h.nextElementSibling; if (!p || p.tagName !== 'P') continue; const rs = [...p.getClientRects()];
    if (rs.length > 1 && rs[0].height < 1.5 * LH) return +p.dataset.i;
  }
  if (r.end.rest !== null) {   // the part carried to the next page
    const w = c.getBoundingClientRect().width / 2 - 13, pr = el('p', 'cont', r.end.rest); pr.style.width = w + 'px'; pr.style.textAlign = 'justify';
    document.body.appendChild(pr); const one = pr.getBoundingClientRect().height < 1.5 * LH; pr.remove(); if (one) return r.end.i;
  }
  return -1;
}
function layout1() {
  // floats keep their order; each may go on the first page on which it is cited (Box 1: where its section places it),
  // at the top or the foot, at most two a page, while the page keeps MINTEXT of text
  const FL = B.map((b, i) => b.k === 'f' ? i : -1).filter(i => i >= 0); let q = 0;
  const done = r => r.end.i >= B.length && r.end.rest === null;
  const cited = (f, r) => B[f].e < r.end.i || (B[f].e === r.end.i && r.end.rest !== null) || done(r);
  const textH = r => r.pg.querySelector('.cols').getBoundingClientRect().height;
  const fitsPage = r => { let h = 0; for (const x of r.pg.children) h += x.getBoundingClientRect().height; return h <= PAGEH + 0.5; };
  const build0 = (st, head, cfg) => cfg.length === 2 ? buildPage(st, head, [cfg[0]], [cfg[1]]) : head ? buildPage(st, head, [], cfg) : buildPage(st, head, cfg, []);
  // respace (tighter, tighter, looser, looser) a paragraph that leaves a single line at a column edge, then rebuild the page
  // (each paragraph tries each spacing once, then without hyphenation; if none helps it goes back to natural spacing)
  // the faulty paragraph first, then up to two paragraphs before it on the same page
  const build = (st, head, cfg) => { for (let k = 0; ; k++) { const r = build0(st, head, cfg), f = flaw(r);
    if (f < 0 || k >= 45) return r;
    const F = B[f];
    if (!F.cands) { F.cands = [f]; F.ci = 0; for (let j = f - 1; j >= 0 && F.cands.length < 3; j--) if (B[j].tag === 'p' && r.pg.querySelector('[data-i="' + j + '"]')) F.cands.push(j); }
    if (F.ci >= F.cands.length) return r;
    r.pg.remove(); const b = B[F.cands[F.ci]], t = (b.tight || 0) + 1; if (t > 7) { b.tight = 0; F.ci++; } else b.tight = t; } };
  B.forEach(b => { delete b.tight; delete b.cands; delete b.ci; });
  let st = {i: 0, rest: null}, head = true, guard = 0;
  while ((st.i < B.length || st.rest !== null) && guard++ < 60) {
    let placed = [], r = build(st, head, []);
    while (placed.length < MAXF && q < FL.length && cited(FL[q], r)) {
      const f = FL[q], r2 = build(st, head, placed.concat([f]));
      if (cited(f, r2) && fitsPage(r2) && (textH(r2) >= MINTEXT || done(r2))) { r.pg.remove(); r = r2; placed.push(f); q++; }
      else { r2.pg.remove(); break; }
    }
    st = r.end; head = false;
  }
  // floats left when the text ends: below the last page's balanced text if they fit, else on pages of their own, packed
  const pages = document.querySelectorAll('.page'), lastPg = pages[pages.length - 1];
  let pending = FL.slice(q);
  const fb = lastPg.appendChild(el('div', 'fl bot', ''));
  while (pending.length) {
    fb.insertAdjacentHTML('beforeend', B[pending[0]].html);
    let h = 0; for (const x of lastPg.children) h += x.getBoundingClientRect().height;
    if (h <= PAGEH + 0.5) pending.shift(); else { fb.lastElementChild.remove(); break; }
  }
  if (!fb.children.length) fb.remove();
  while (pending.length) {
    const pg = el('div', 'page', ''), ft = el('div', 'fl top', ''); pg.appendChild(ft); document.body.appendChild(pg);
    while (pending.length) { ft.insertAdjacentHTML('beforeend', B[pending[0]].html); if (ft.getBoundingClientRect().height <= PAGEH + 0.5 || ft.children.length === 1) pending.shift(); else { ft.lastElementChild.remove(); break; } }
  }
  const alone = [...document.querySelectorAll('.page')].filter(p => !p.querySelector('.cols')).length;
  return {pages: document.querySelectorAll('.page').length, alone, trailing: FL.length - q};
  return; document.body.setAttribute('data-fh', FL.map(f => B[f].name + ' ' + Math.round(measure('fl top', B[f].html) / PX)).join('; '));
}
// the most generous text band that leaves no page of figures alone after the text, then the fewest pages
function layout() {
  const FL = B.map((b, i) => b.k === 'f' ? i : -1).filter(i => i >= 0), tried = [];
  for (const mm of [45, 40, 35, 30, 25, 20, 15]) {
    MINTEXT = mm * PX; document.querySelectorAll('.page').forEach(p => p.remove());
    const r = layout1(); r.mm = mm; tried.push(r);
  }
  const best = tried.slice().sort((a, b) => (a.alone - b.alone) || (a.pages - b.pages) || (b.mm - a.mm))[0];
  MINTEXT = best.mm * PX; document.querySelectorAll('.page').forEach(p => p.remove()); const r = layout1();
  // final report: single lines left at a column edge (within a page, or carried between pages)
  const LH = 12.7 * 96 / 72, left = [];
  document.querySelectorAll('.page').forEach((pg, n) => { const c = pg.querySelector('.cols'); if (!c) return;
    const mid = c.getBoundingClientRect().left + c.getBoundingClientRect().width / 2;
    c.querySelectorAll('p:not(.ref)').forEach(p => { const rs = [...p.getClientRects()], L = rs.filter(x => x.right < mid), R = rs.filter(x => x.left > mid);
      const fr = [L, R].filter(x => x.length).map(x => x.reduce((a, y) => a + y.height, 0));
      if ((fr.length > 1 || p.classList.contains('split') || p.classList.contains('cont')) && fr.some(h => h < 1.5 * LH)) left.push('p' + (n + 1) + ': ' + p.textContent.slice(0, 40)); }); });
  document.body.setAttribute('data-single', left.join(' | ') || 'none');
  document.body.setAttribute('data-tight', B.map((b, i) => b.tight ? i + ':t' + b.tight : '').filter(Boolean).join(' '));
  document.body.setAttribute('data-pages', r.pages); document.body.setAttribute('data-trailing', r.alone);
  document.body.setAttribute('data-fh', 'min text ' + best.mm + ' mm; tried ' + tried.map(t => t.mm + 'mm: ' + t.pages + 'p/' + t.alone + ' float-only').join(', ') + ' | ' + FL.map(f => B[f].name + ' ' + Math.round(measure('fl top', B[f].html) / PX)).join('; '));
}
window.addEventListener('load', () => document.fonts.ready.then(layout));
'''
blocks = json.dumps(B).replace('</', '<\\/')
doc = (f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>'
       f'<template id="headsrc">{HEAD}</template><script type="application/json" id="blocks">{blocks}</script>'
       f'<script>{JS}</script></body></html>')
tmp = tempfile.mkdtemp(); f = os.path.join(tmp, 'p.html'); open(f, 'w').write(doc)
chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
common = ['--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/prof', '--allow-file-access-from-files', '--virtual-time-budget=20000', '--window-size=1400,2000']
dom = subprocess.run([chrome, *common, '--dump-dom', 'file://' + f], capture_output=True, text=True, timeout=150).stdout
npg = int(re.search(r'data-pages="(\d+)"', dom).group(1)); print('float heights (mm, with 5 mm gap):', re.search(r'data-fh="([^"]*)"', dom).group(1)); print('single lines at a column edge:', re.search(r'data-single="([^"]*)"', dom).group(1)); print('respaced blocks:', re.search(r'data-tight="([^"]*)"', dom).group(1)); print('float-only pages:', re.search(r'data-trailing="(\d+)"', dom).group(1))
subprocess.run([chrome, *common, '--no-pdf-header-footer', f'--print-to-pdf={os.path.abspath(out)}', 'file://' + f], check=True, timeout=150, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
import pymupdf, datetime; P = pymupdf.open(out); n = len(P); print(out, n, 'pages; typeset pages', npg); assert n == npg, 'a page overflowed'
now = datetime.datetime.now(datetime.timezone.utc).strftime("D:%Y%m%d%H%M%S+00'00'")
P.set_metadata({'title': title.replace('\u2011', '-'), 'author': 'Gasim Mammadov and Mads Huuse', 'subject': 'Layout proof (reading copy, not the submission file)',
                'keywords': 'drill cuttings; photographs; XRF; machine learning; North Sea', 'creator': 'layout_v12.py', 'producer': P.metadata.get('producer', ''),
                'creationDate': now, 'modDate': now})
P.save(out + '.tmp', garbage=0); P.close(); os.replace(out + '.tmp', out)
