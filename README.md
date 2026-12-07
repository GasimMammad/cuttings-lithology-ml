# What can a model learn from photographs of drill cuttings?

[![check](https://github.com/GasimMammad/cuttings-lithology-ml/actions/workflows/check.yml/badge.svg)](https://github.com/GasimMammad/cuttings-lithology-ml/actions/workflows/check.yml)

Code and results for the drill-cuttings part of the MSc dissertation
*Looking for Sinkites* (Gasim Mammadov, The University of Manchester,
2026), and for the tests run after it was submitted, including a blind test
in two wells added after the models were frozen (v11, v12) and the analyses
behind a journal manuscript in preparation (the manuscript itself is not here).

Eleven released Norwegian North Sea wells: 5,038 photographed cuttings
bags, handheld XRF on the same bags, wireline logs, mud logs and well
reports. **The data are not in this repository.**

![Measured and photo-predicted Si/Al in eleven held-out wells](results/v8/fig_v8_overview.png)

*Each well held out in turn: the photographs predict how the Si/Al of the
cuttings moves along the hole, weakly but in all eleven wells.*

## Findings

| Question | Answer | Details |
|---|---|---|
| Can photographs separate sand from clay, with labels from gamma ray? | With three labelled wells, no (at chance). With ten, only at the scale of zones (median held-out AUC 0.73), and no better than depth within the well | [v3](docs/results/V3_RESULTS.md) |
| Can photographs predict the chemistry of the same bag? | **Yes, weakly, in every well.** Si/Al: median rank correlation +0.32 in 11 of 11 held-out wells. Fe, Ca and Ti over Al carry signal beyond Si/Al and mud, mostly through colour | [v7](docs/results/V7_RESULTS.md), [v8 A](docs/results/V8_RESULTS.md) |
| When does it work? | Where the chemistry varies: agreement follows the spread of Si/Al (+0.78 between wells), though this is not separated from measurement noise | [v8 B](docs/results/V8_RESULTS.md) |
| Does the prediction follow the wellsite geologist's sand percentage? | Weakly in the clay-rich Tertiary (+0.13). Below the Cretaceous, +0.50 (five locations; an amended, exploratory test) | [v7](docs/results/V7_RESULTS.md), [v8 D](docs/results/V8_RESULTS.md), [v9](docs/results/V9_RESULTS.md) |
| Does fine-tuning a network help? | No detectable gain over frozen features (three seeds) | [v8 C](docs/results/V8_RESULTS.md) |
| Can a colour or pellet detector find glauconite? | No. The dissertation's colour index is a green-hue index; a new detector fired on 22 % of Lista Formation bags | [corrections](docs/results/GLAUCONITE_CORRECTIONS.md), [v7](docs/results/V7_RESULTS.md) |
| Can photographs place stratigraphic tops in an unseen well? | No. Median error 65 m against 43 m for the nearest offset well | [v10 S](docs/results/V10_RESULTS.md) |
| What is the vertical resolution of cuttings? | Could not be measured with these wells | [v10 R](docs/results/V10_RESULTS.md) |
| Does it hold in wells never used in training? | **Yes, in two new wells of block 34/8.** Frozen models followed Tertiary Si/Al (+0.44 in 34/8-1, +0.41 in 34/8-4 S), where mean colour failed (0.05, 0.00). Below the Cretaceous they followed the machine-transcribed mud-log sand fraction (+0.44, +0.40): label-blinded, but the model was chosen after its Si/Al fit in those wells was seen. Same block, project and laboratory, so transfer elsewhere is untested | [v11](docs/results/V11_RESULTS.md), [v12](docs/results/V12_RESULTS.md) |
| Does a bag hold the sand its well logged? | Usually. In an exploratory audit, 12 of 14 gamma-ray sand candidates gave bags with higher Si/Al than nearby shale; both failures are in 34/7-6, where the bags from a logged 64 m sand hold claystone | [sand audit rule](scripts/first_break/analysis/SAND_AUDIT_RULE.md), `results/first_break/` |
| Do the cuttings bear on the origin of the sands (sinkites)? | No evidence for; limited compositional evidence against a glauconitic Utsira source. The decisive test is age, and no sidewall cores exist | [v6](docs/results/V6_RESULTS.md) |

**Limits that apply throughout.** Eleven wells from two areas, used in every
round, so no result from them is a fresh hold-out; the two new wells of v11
and v12 are. A bag mixes 3 to 10 m of hole and
includes cavings. The photographs also see drilling mud (they predict
barium). The mud-log labels were read by AI models (see
[Use of AI](#use-of-ai)), with no human key: two readers repeating each
other shows that the reading repeats, not that it is right. A blinded check
of 27 tiles by a person is prepared in `results/v12/human_check/` but has not
been read yet. Anyone doing that check should read its plan first and must not
open `results/v12/readers/`, `labels/`, `results/` or `posthoc/` before
reading the tiles.

## How the tests were run

Each test followed the same order, and every step is a commit:

1. A plan fixed the test, the statistic and the pass rule.
2. The plan was reviewed (by AI, not by an independent human reviewer; see
   [Use of AI](#use-of-ai)), and the amendments were committed.
3. The code was committed before the run.
4. The test was run once; any deviation is written into the results file.
5. Every reported number was checked against the saved result files.

From v11 on, the plan, the scoring code and the inputs were also frozen with
SHA-256 before the run. The copies here are byte-identical;
`python scripts/verify_frozen.py` checks them against the records.

Plans, results and notes are indexed in [docs/](docs/README.md).

## Repository layout

```
├── README.md
├── CITATION.cff
├── LICENSE                    MIT, for the code
├── requirements.txt           unpinned dependencies
├── requirements-lock.txt      exact versions used for the results
├── scripts/                   numbered in the order they run
│   ├── config.py              every path and parameter
│   ├── features.py            the 15 fixed colour and texture features
│   ├── 01_ … 24_              dissertation (v1)
│   ├── 25_ … 72_              follow-up (v2 to v10)
│   ├── v11/, v12/             blind test in two new wells (frozen copies)
│   ├── first_break/           analyses, figure code and build tools for the journal manuscript
│   └── verify_frozen.py       checks the frozen copies against their SHA-256 records
├── results/                   tables and figures quoted in the results files
│   ├── v2/ … v12/
│   └── first_break/           sand audit, grouped hold-outs and other checks
└── docs/
    ├── plans/                 one plan per round, written before the run
    ├── results/               one results file per round, with the review
    ├── notes/                 thesis notes, thesis check, conference notes
    └── project_log.md         day-by-day record with commit hashes
```

## Reproducing the results

Python 3.13. On Apple Silicon, PyTorch uses the MPS backend.

```bash
pip install -r requirements-lock.txt
```

Set `SSD_ROOT` (the data drive, only read) and `WORK_DIR` (outputs) at the
top of `scripts/config.py`. Run every script from the repository root.
For the main result:

```bash
python scripts/25_v2_index.py
python scripts/26_v2_tiles.py
python scripts/27_v2_embed.py
python scripts/28_v2_features.py
python scripts/52_v7_photo_to_xrf.py        # photo -> Si/Al, leave one well out
python scripts/63_v8_elements_when.py A     # more elements
python scripts/65_v8_figures.py
```

Scripts write to `WORK_DIR`; the files that the results quote are copied to
`results/`.

| Round | Scripts | Results |
|---|---|---|
| v1, dissertation | `01` to `24` | at the tag [`v1-dissertation`](https://github.com/GasimMammad/cuttings-lithology-ml/tree/v1-dissertation) |
| v2, sand/clay in ten wells | `25` to `32` | `results/v2/` |
| v3, baselines and first XRF test | `33` to `41` | `results/v3/` |
| v4, core photographs (stopped at a reliability gate) | `42` to `49` | `results/v4/` |
| v5, panel adjudication of the core raters | `50` | `results/v5/` |
| v6, glauconite and the sinkite question | `51` | `results/v6/` |
| v7, photo to chemistry; pellet detector; Tertiary mud logs | `52` to `62` | `results/v7/` |
| v8, more elements; where it works; mud logs below the Cretaceous; fine-tuning seeds | `63` to `67`, `59` | `results/v8/` |
| v9, checks that close caveats | `68`, `69` | `results/v9/` |
| v10, stratigraphic tops and step response | `70` to `72` | `results/v10/` |
| v11, frozen models in two new wells, against XRF | `v11/` | `results/v11/` |
| v12, the same wells against mud-log sand and cores | `v12/` | `results/v12/` |
| Checks for the journal manuscript (sand audit, grouped hold-outs, scaling) | `first_break/analysis/` | `results/first_break/` |

Two steps cannot be rerun from code alone: the readings of the mud-log
tiles (see [Use of AI](#use-of-ai)), saved in `results/v7/step3/readers/`,
`results/v8/readers/` and `results/v12/readers/`, and the search of the well reports in
`scripts/69_v9_k1_ocr.py`, which needs PyMuPDF and the macOS text recogniser
in `scripts/ocr.swift`.

The v11 and v12 scripts are the frozen copies as run. They were run from a
working folder outside the repository, so the paths inside them point there
(inputs under `WORK_DIR`), and they are kept unchanged so that their hashes
still match. The manuscript figure scripts in `scripts/first_break/figures/`
read the photographs from the data drive. The tools that build the Word files
and the layout proof are in `scripts/first_break/build/`
([how they work](scripts/first_break/build/README.md)); the manuscript they read
is not in the repository.

## Use of AI

The code, including the analysis, figure and build code for the journal manuscript,
was written with an AI coding assistant (Claude Code). The mud-log
tiles, the core photographs and pages of the well reports were analysed by AI
models, and AI was used to check the plans and every reported number against
the saved result files. AI also helped draft the plans and the documentation,
which I directed and edited. The questions, decisions and interpretation are
mine.

## Licence

- **Code** (`scripts/`, `.github/`): [MIT](LICENSE).
- **Text, figures and result tables** that I made (`docs/`, `results/`, this
  README): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse them
  freely, with a citation.
- **Third-party material is not covered by either licence** and stays with its
  owners. The `sodir_*.csv` tables contain data under the Norwegian licence for
  Open Government data (NLOD) distributed by the Norwegian Offshore Directorate.
  The cuttings photographs, mud logs and well reports behind the derived results
  are released well data from the Norwegian Offshore Directorate; the crops of
  them in `results/v3/`, `results/v7/step3/`, `results/v9/` and
  `results/v12/readers/` are reproduced
  for research, with acknowledgement.

## Citation

See [CITATION.cff](CITATION.cff).

---

Gasim Mammadov · The University of Manchester · Supervisor: Prof. Mads Huuse
