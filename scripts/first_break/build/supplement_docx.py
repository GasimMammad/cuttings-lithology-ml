"""Supplementary material Markdown -> clean .docx (python-docx; no pandoc). Handles #/##/### headings, paragraphs with **bold** and *italic*,
'- ' bullets (two-space nesting), and pipe tables. usage: supplement_docx.py supplement.md out.docx"""
import re, sys
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
src, out = sys.argv[1:3]
d = Document()
st = d.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10)

def runs(p, text, size=None):
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        if size:
            r.font.size = Pt(size)

lines = open(src).read().splitlines()
i, ntab, nbul = 0, 0, 0
while i < len(lines):
    l = lines[i]
    if not l.strip():
        i += 1; continue
    m = re.match(r"(#{1,3}) (.*)", l)
    if m:
        d.add_heading(m.group(2), level=len(m.group(1)) - 1 if len(m.group(1)) > 1 else 0); i += 1; continue
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|[\s\-|:]+\|$", lines[i]):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        t = d.add_table(rows=len(rows), cols=max(len(r) for r in rows)); t.style = "Table Grid"
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                p = t.cell(r, c).paragraphs[0]; runs(p, f"**{v}**" if r == 0 and v and not v.startswith("**") else v, size=8.5)
        ntab += 1; d.add_paragraph(); continue
    m = re.match(r"( *)- (.*)", l)
    if m:
        lvl = len(m.group(1)) // 2
        p = d.add_paragraph(style="List Bullet" if lvl == 0 else "List Bullet 2"); runs(p, m.group(2)); nbul += 1; i += 1; continue
    p = d.add_paragraph(); runs(p, l); i += 1
import datetime   # document properties: today's date and the authors (python-docx's template otherwise says 2013)
cp = d.core_properties; now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None)
cp.author = 'Gasim Mammadov; Mads Huuse'; cp.last_modified_by = 'Gasim Mammadov'; cp.created = now; cp.modified = now; cp.revision = 1
cp.title = 'Supplementary material: Tables S1–S4'; cp.comments = ''
d.save(out)
print(out, "tables", ntab, "bullets", nbul)
