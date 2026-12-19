# Data

The pages, render records, vectors and ratings behind every result are too large for git. They ship as one archive, `llm-design-data.tar.gz`, with every screenshot left out.

**Download:** [doi.org/10.5281/zenodo.25366397](https://doi.org/10.5281/zenodo.25366397) (Zenodo, open access: the archive and `MANIFEST.tsv`)

| | |
| --- | --- |
| Archive | `llm-design-data.tar.gz`, 125 MB (716 MB unpacked, 23,711 files) |
| sha256 | `3bd244dc5275abe28de64b027a32f288abf553021b6dd4c6a0a1460dda23432f` |
| Manifest | `MANIFEST.tsv` next to the archive and inside it as `data/MANIFEST.tsv`: path, bytes and sha256 of every file |
| Built by | `.venv/bin/python scripts/pack_data.py OUT_DIR` on 2026-12-18 |

## Unpack and score

From the repo root, after the setup in `README.md`:

```bash
shasum -a 256 llm-design-data.tar.gz
```

```bash
tar xzf llm-design-data.tar.gz
```

```bash
scripts/score_study1.sh out/study1 embeddings color color_roles typography interaction decoration
```

```bash
scripts/score_study3.sh out/study3 embeddings color color_roles interaction decoration typography
```

The archive unpacks into `data/`. The scoring scripts need nothing else: a check on 2026-12-18 unpacked the archive into an empty folder and reproduced the Study 1 layout tables and the Study 3 layout and typography tables byte for byte.

## What is in it

| Folder | Files | Size | What |
| --- | --- | --- | --- |
| `data/outputs/` | 18,951 | 223 MB | every generated page (`<id>.html`), the generation logs (`pages.jsonl`), the rules checks (`final.jsonl`, `violations.jsonl`) and the flagged originals of retried pages, one folder per model and level |
| `data/renders/` | 1,799 | 450 MB | per render folder: `render.jsonl` (render status, blank flag), `style.jsonl` (extracted styles) and the vector files `embeddings.npz`, `color.npz`, `color_roles.npz`, `typography.npz`, `interaction.npz`, `decoration.npz`; per blind rating set: `key.json`, the two raters' files, `verdicts.txt`, `broken.json`; and the combined rating files (`study2_default_broken.json`, `study3_sampling_final_broken.json`) |
| `data/design2code/` | 2,426 | 36 MB | the human reference pages from Design2Code |
| `data/brief_prompts/`, `data/brief_prompts_api/` | 514 | 6 MB | the brief-writing runs (agent sessions and the Opus 5.5 batch run) |
| `data/pages.jsonl`, `data/test_pages/` | 21 | 1 MB | the brief list the pipeline reads, and 10 early test pages kept for the pipeline self-check |

## What is left out

- **Every `.png`** (5.4 GB): the full-page screenshots and wireframes in `data/renders/` and `data/review/`. They are needed only to re-embed layouts or to repeat a rating. To make them again, render a page folder into a new render folder: `src.render` skips pages already listed in the target's `render.jsonl`. The commands are in `REPO_MAP.md`, "Render pages". A new render can differ from ours in small pixel details.
- **`data/review/`**: copies of human pages set up for a quality rating that was never finished (`quality/rater_B.csv` has no labels).
- **`data/verify/`**: output of the pipeline self-check.

## License and attribution

The human pages in `data/design2code/` come from the Design2Code dataset (`SALT-NLP/Design2Code` on Hugging Face), released under the Open Data Commons Attribution License (ODC-By). Credit it when you reuse them:

> Chenglei Si, Yanzhe Zhang, Ryan Li, Zhengyuan Yang, Ruibo Liu, and Diyi Yang. Design2Code: Benchmarking Multimodal Code Generation for Automated Front-End Engineering. arXiv:2403.03163, 2024.

The generated pages come from Claude Sonnet 5.5 (Anthropic API), Qwen2.5-Coder-3B-Instruct and Gemma 3 4B-it. `COST_AND_COMPUTE.md` gives the exact versions and settings.
