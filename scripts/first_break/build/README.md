# Manuscript build tools

These scripts turn the manuscript and supplement, written in Markdown, into the
submission files and a two-column layout proof. The manuscript and supplement
themselves are not in this repository; the scripts are here so that the way the
files were made can be checked and reused.

| Script | What it makes |
|---|---|
| `build_docx_v12.py` | The submission Word file (figure callouts, one caption list, Table 1), a separate title page, and, with `EMBED=<figure folder>`, a reading copy with the figures in place. With `WORD_COUNT=<n>`, the title page reports the count Microsoft Word gives for the submission file. |
| `supplement_docx.py` | The supplementary tables as a Word file. |
| `layout_v12.py` | An A4 two-column layout proof, through headless Google Chrome. Not a journal template. |
| `check_columns.py` | Checks the proof: in every band of two-column text, both columns must start on the same line and, on full pages, end on the same line. |
| `page_turns.py` | Lists the text on each side of every page turn, for a reading check. |

## The layout proof

`layout_v12.py` typesets page by page in the page's own script:

- Figures, Table 1 and Box 1 are floats, kept in order. Each goes at the top or
  the foot of the first page on which it is cited, at most two to a page, while
  the page keeps a band of text. The smallest band, from 45 mm down to 15 mm, is
  searched so that no figure is left alone after the end of the text.
- Body text sits on a 12.7 pt baseline grid, and headings take whole lines, so
  both columns of a full page end on the same line. A heading at the top of a
  column has its capitals level with the other column's first line.
- A paragraph that would leave a single line at the top or foot of a column is
  respaced slightly (tighter, looser, or without hyphenation), along with up to
  two paragraphs before it.
- At a page turn the break never falls just before a number or after a small
  word such as "and". Instrument names and numbers with their units stay
  together, and URLs break only before a slash, a dot or a hyphen.

Requirements: Python 3.13 with `python-docx` and `pymupdf`, and Google Chrome.

```bash
python build_docx_v12.py manuscript.md out/                       # submission file and title page
EMBED=figures/ python build_docx_v12.py manuscript.md out/        # reading copy with figures
python supplement_docx.py supplement.md out/Supplementary_Tables.docx
python layout_v12.py manuscript.md figures/ proof.pdf             # figures/ holds Figure1_300.png …
python check_columns.py proof.pdf
python page_turns.py proof.pdf
```
