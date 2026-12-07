"""Build the First Break submission files from the Markdown manuscript.
v12 (7 Dec 2026; same as v11). usage: build_docx_v12.py manuscript.md out_dir
With EMBED=<dir holding Figure1_300.png...>: a READING COPY (<name>_reading_copy_with_figures.docx), not for submission: authors, each figure
   placed at its marker with its caption, and NO separate caption list (so no caption appears twice); no title page is written in this mode.
-> <name>.docx: title (no authors), abstract, text with '[Figure N near here]' indicators (figures are uploaded as separate files),
   references, caption list, Table 1 as an editable Word table on its own page;
-> <name>_title_page.docx: title, authors, affiliation, corresponding author, and the word count of <name>.docx itself, counted as
   Microsoft Word does (whitespace-separated words in every paragraph and table cell, title to the end of Table 1)."""
import sys,re,os
from docx import Document
from docx.shared import Pt,Mm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_LINE_SPACING,WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
src,out=sys.argv[1:3]; FIG=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'figures')
NFIG=9
EMBED=os.environ.get('EMBED')
t=open(src).read(); d=Document(); s=d.sections[0]
s.page_width,s.page_height=Mm(210),Mm(297); s.left_margin=s.right_margin=Mm(22.5); s.top_margin=s.bottom_margin=Mm(25)
st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(12); st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman'); st.paragraph_format.line_spacing=1.5; st.paragraph_format.space_after=Pt(6)
for k,sz in(('Heading 1',14),('Heading 2',12),('Title',16)):
    h=d.styles[k]; h.font.name='Arial'; h.font.size=Pt(sz); h.font.bold=True; h.font.color.rgb=RGBColor(0,0,0); h.element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); h.paragraph_format.space_before=Pt(14 if k!='Title' else 0); h.paragraph_format.space_after=Pt(6)
    h.element.rPr.rFonts.set(qn('w:ascii'),'Arial'); h.element.rPr.rFonts.set(qn('w:hAnsi'),'Arial')
def runs(p,x,size=None):
    for tok in re.split(r'(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~)',x):
        if not tok: continue
        if tok.startswith('**'): r=p.add_run(tok[2:-2]); r.bold=True
        elif tok.startswith('*') and len(tok)>2: r=p.add_run(tok[1:-1]); r.italic=True
        elif tok.startswith('^'): r=p.add_run(tok[1:-1].replace('\\*','*')); r.font.superscript=True
        elif tok.startswith('~'): r=p.add_run(tok[1:-1]); r.font.subscript=True
        else: r=p.add_run(tok.replace('\\*','*'))
        if size: r.font.size=Pt(size)
def para(x,style=None,**k):
    p=d.add_paragraph(style=style); runs(p,x,**k); return p
def brk(): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
title=re.match(r'# (.+)',t).group(1); head,rest=t.split('## Abstract',1)
auth=[l for l in head.split('\n')[1:] if l.strip()]
secs=re.split(r'(?m)^## ','## Abstract'+rest)[1:]; S={x.split('\n',1)[0].strip():x.split('\n',1)[1].strip() for x in secs}
caps={int(m.group(1)):m.group(0) for m in re.finditer(r'\*\*Figure (\d)\*\* .+',S['Figure captions'])}
# title page
p=d.add_paragraph(style='Title'); p.add_run(title)
if EMBED:
    for l in auth: para(l,size=10)   # runs() turns '\\*' into a literal asterisk; replacing it first made it italic markup
    q=para('Reading copy with figures in place. Not the submission file: submit the clean manuscript, the figure files and the supplement.',size=10); q.runs[0].italic=True
d.add_heading('Abstract',1); para(S['Abstract']); brk()
def body(name,txt):
    d.add_heading(name,1)
    for b in re.split(r'\n\s*\n',txt):
        b=b.strip()
        if not b: continue
        m=re.match(r'\*\*\[Figure (\d) near here\]\*\*',b)
        if m:
            n=int(m.group(1)); assert n in caps
            if EMBED:
                d.add_picture(os.path.join(EMBED,f'Figure{n}_300.png'),width=Mm(165)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
                q=para(caps[n],size=9.5); q.paragraph_format.line_spacing=1.15; continue
            q=para(f'[Figure {n} near here]'); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; continue
        if re.match(r'\*\*\[Table 1 near here\]\*\*',b): q=para('[Table 1 near here]'); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; continue
        if b.startswith('### '): d.add_heading(b[4:].strip(),2); continue
        if re.match(r'\d\. ',b):
            for l in re.split(r'\n(?=\d\. )',b): q=para(l); q.paragraph_format.left_indent=Mm(7); q.paragraph_format.first_line_indent=Mm(-7)
            continue
        if b.startswith('- '):
            for l in re.split(r'\n(?=- )',b): para(l[2:],style='List Bullet')
            continue
        para(b.replace('\n',' '))
for n in S:
    if n in('Abstract','References','Figure captions','Table 1'): continue
    body(n,S[n])
d.add_heading('References',1)
for r in re.split(r'\n\s*\n',S['References']):
    q=para(r.strip()); q.paragraph_format.left_indent=Mm(8); q.paragraph_format.first_line_indent=Mm(-8); q.paragraph_format.line_spacing=1.15
if not EMBED:
    brk(); d.add_heading('List of figure captions',1)
    for n in sorted(caps): para(caps[n])
# table sheet, double spaced, horizontal rules only
brk(); lines=S['Table 1'].split('\n'); cap=[l for l in lines if l.startswith('**Table')][0]; rows=[[c.strip() for c in l.strip().strip('|').split('|')] for l in lines if l.startswith('|') and not re.match(r'\|[-| ]+\|$',l)]; foot=[l for l in lines if l and not l.startswith('|') and not l.startswith('**')]
c=para(cap); c.paragraph_format.line_spacing=2.0
T=d.add_table(rows=len(rows),cols=len(rows[0])); T.alignment=WD_TABLE_ALIGNMENT.CENTER
def rule(cell,edges):
    pr=cell._tc.get_or_add_tcPr(); b=OxmlElement('w:tcBorders')
    for e in edges:
        x=OxmlElement(f'w:{e}'); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'8'); x.set(qn('w:color'),'000000'); b.append(x)
    pr.append(b)
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        ce=T.cell(i,j); ce.text=''; runs(ce.paragraphs[0],v,size=10); ce.paragraphs[0].paragraph_format.line_spacing=2.0; ce.paragraphs[0].paragraph_format.space_after=Pt(0)
        if i==0:
            for x in ce.paragraphs[0].runs: x.bold=True
            rule(ce,('top','bottom'))
        if i==len(rows)-1: rule(ce,('bottom',))
for f in foot: q=para(f,size=10); q.paragraph_format.line_spacing=2.0
# page numbers
f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=f.add_run()
for tp,tx in(('begin',None),(None,'PAGE'),('end',None)):
    if tp: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),tp)
    else: e=OxmlElement('w:instrText'); e.text=tx
    r._r.append(e)
import datetime
def props(doc, ttl):   # document properties: today's date and the authors (python-docx's template otherwise says 2013)
    cp = doc.core_properties; now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None)
    cp.author = 'Gasim Mammadov; Mads Huuse'; cp.last_modified_by = 'Gasim Mammadov'; cp.title = ttl; cp.created = now; cp.modified = now
    cp.revision = 1; cp.comments = ''; cp.subject = 'Manuscript for First Break'; cp.keywords = 'drill cuttings; photographs; XRF; machine learning; North Sea'
props(d, title)
os.makedirs(out,exist_ok=True); o=os.path.join(out,os.path.basename(src).replace('.md','_reading_copy_with_figures.docx' if EMBED else '.docx')); d.save(o)
assert sorted(caps)==list(range(1,NFIG+1)) and all(f'[Figure {n} near here]' in t for n in caps)
D=Document(o); WORD=sum(len(x.split()) for x in [p.text for p in D.paragraphs]+[c.text for tb in D.tables for r in tb.rows for c in r.cells])
# WORD_COUNT: the count Microsoft Word itself reports for the submission docx (Review > Word Count), if supplied
WSRC = 'Microsoft Word count' if os.environ.get('WORD_COUNT') else 'whitespace count'; WORD = int(os.environ.get('WORD_COUNT', WORD))
assert EMBED or sum(p.text.count('Figure 1 ') for p in D.paragraphs)>=1
print(o,'Word-style count',WORD)
if EMBED: sys.exit(0)
# separate title page
wc=lambda x: len(re.sub(r'[|*#]|-{3,}',' ',x).split())
tp=Document(); tp.styles['Normal'].font.name='Times New Roman'; tp.styles['Normal'].font.size=Pt(12)
q=tp.add_paragraph(); r=q.add_run(title); r.bold=True; r.font.size=Pt(16)
for l in auth:
    q=tp.add_paragraph(); runs(q,l.strip())
body_wc=WORD
for l in (f"Words: {WORD:,} ({WSRC} of {os.path.basename(o)}: title, abstract, text, Box 1, references, figure captions and Table 1; limit 4500)", f"Abstract: {wc(S['Abstract'])} words", f"Figures: {NFIG} (separate files Figure1.tif to Figure{NFIG}.tif); tables: 1 (in the manuscript, editable)", "Supplementary material: Tables S1–S4"):
    tp.add_paragraph(l)
props(tp, title + ': title page'); o2=os.path.join(out,os.path.basename(src).replace('.md','_title_page.docx')); tp.save(o2); print(o2, body_wc)
