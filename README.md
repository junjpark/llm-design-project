# How Diverse Are LLM-Generated Web Designs? Measuring, Explaining and Narrowing the Gap to Human Pages

Code for our HKUST COMP 4901B final project (Julie Baguio and Junyoung Park). The report is [`paper/main.pdf`](paper/main.pdf) (source: `paper/main.tex`).

**Question:** Do LLMs produce less diverse web designs than humans, given the same content?

Three studies build on one pipeline: **is there a gap (Study 1), why (Study 2), and do user settings narrow it (Study 3)?**

## Pipeline

```
449 Design2Code pages ─> content-only briefs ─┬─> human pages ──┐
                                              └─> LLM pages ────┴─> render ─> 6 design tracks ─> Vendi score, content sensitivity
```

1. **Human pages:** 484 Design2Code pages, minus 33 status or error pages and 2 that failed the brief audit: **449 pages**.
2. **Briefs:** for each page, a content-only brief (its text, listed unordered, with no design information), written by Claude Opus 5.5 and audited for design words by Opus and Sonnet.
3. **Generation:** every model gets the same fixed template (`prompts/instruct_v5.txt`) with the brief inside. Models: Claude Sonnet 5.5 (Anthropic Message Batches API), Qwen2.5-Coder-3B-Instruct and Gemma 3 4B (vLLM on Colab).
4. **Rendering:** Playwright at a fixed viewport; images are replaced by the same placeholder on human and LLM pages.
5. **Broken pages:** Opus 5.5 and Sonnet 5.5 agents rate every page from its screenshot, blind to its source, with a manual check when they disagree. Broken pages add false diversity, so every score is reported without them (`quality/study23_broken_rule.md`).
6. **Design tracks**, each scored on its own: layout (DINOv2 embedding of a wireframe), color (CIELAB pixel distribution), color roles, typography, interaction (hover, focus, motion and screen-size rules) and decoration.
7. **Measures:**
   - **Relative diversity (RD):** a model's Vendi score as a percentage of the human pages' score for the same briefs, with 95% intervals that resample briefs.
   - **Content sensitivity (CS):** (W − A) / (1 − A), where W is how alike a brief's own pages are and A is how alike pages for different briefs are. 0 means the design ignores the brief; 1 means the brief fixes it.

## Studies and results

| Study | Pages | Result |
| --- | --- | --- |
| **1. Is there a gap?** | 449 briefs × 1 page × 3 models, in two batches | All three models are less diverse than humans in layout (86–90% of human diversity), typography and interaction; Qwen and Gemma also in color. |
| **2. Why?** | 100 briefs × 5 samples × 3 models | Qwen largely reuses one template; Sonnet and Gemma adapt each design to its brief, but within a narrow range. |
| **3. Do user settings narrow it?** | the Study 2 briefs × 5 samples at each level | A design instruction (a nudge, or brainstorm five directions and build one) raises diversity, for Sonnet to or above the human level in layout and color, but weakens the link between page and brief. Temperature (0.7, 1.3) and top-p (0.80, 0.95), tested on Qwen and Gemma, change little. |

The exact numbers are in the paper's tables and in `results/`.

## Setup

Python 3.12. From the repo root:

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/playwright install chromium
```

Run modules from the repo root as `.venv/bin/python -m src.<module>`. Generating Sonnet pages needs `ANTHROPIC_API_KEY` in a local `.env` (gitignored, never committed). The open models run in the Colab notebooks in `notebooks/` (`requirements-colab.txt`).

## Reproducing the results

The pages, render records, design vectors and ratings are too large for git. [`DATA.md`](DATA.md) links the Zenodo archive ([doi.org/10.5281/zenodo.25366397](https://doi.org/10.5281/zenodo.25366397)), lists what it holds, and gives the commands that rescore every study from it without any API calls (`scripts/score_study1.sh`, `score_study2.sh`, `score_study3.sh`).

The paper's figures and tables come from the scripts in `scripts/` (`study*_figure.py`, `study*_examples.py`, `study3_samples.py`, `study2_tables.py`, `study3_sampling_table.py`) and are written to `results/study{1,2,3}/`; `REPO_MAP.md` gives each one's exact command. Build the paper with:

```bash
cd paper && tectonic -X compile main.tex
```

## Repo

| Path | What's in it |
| --- | --- |
| `paper/` | the report (`main.tex`, `main.pdf`, `custom.bib`, `pipeline_diagram.tex` for the Appendix A pipeline figure, ACL style files) |
| `presentation/` | the video script (`script.md`) and slides (`slides.pdf`, with their source in `slides/`) |
| `src/` | the pipeline: briefs, generation, rendering, design tracks, scoring |
| `scripts/` | scoring runs, figures, tables, data packaging |
| `results/` | the tables and figures behind the paper, one folder per study |
| `briefs/` | the content-only briefs and their audits |
| `configs/`, `prompts/` | model settings and the generation template |
| `notebooks/` | Colab runners for Qwen and Gemma |
| `quality/`, `handcheck/` | rater rubrics, the broken-page rule, audits and design notes |
| `tests/` | checks, run as `.venv/bin/python -m tests.test_<name>` |

More detail:
- [`REPO_MAP.md`](REPO_MAP.md): every command, module and data file.
- [`DATA.md`](DATA.md): the data archive and how to rescore from it.
- [`COST_AND_COMPUTE.md`](COST_AND_COMPUTE.md): model revisions, hardware and API cost.
- [`CURRENT_STATUS.md`](CURRENT_STATUS.md): the detailed project log and decisions as of 2026-12-18, before the report was written.
