# Repo map: "How Diverse Are LLM-Generated Web Designs?"

Every command, function, config, and data file in this repo: what it does, what it reads and writes, and whether it is current. For people and agents. Status lives in `HANDOFF.md`; this file is the reference. The status snapshot at the end is dated, everything above it is structure.

## 0. Ground rules

- Run everything from the repo root as `.venv/bin/python -m src.<module>`. Running a file directly fails with "No module named src".
- Set `HF_HUB_OFFLINE=1` for anything that loads DINOv2 (`src.embed`), so it uses the local cache.
- `data/` is gitignored and lives in the shared Google Drive. Nothing in it can be restored from git.
- `.env` holds `ANTHROPIC_API_KEY`. Never print, paste, or commit it.
- Anything that sends to the Anthropic API costs money: `src.generate_claude`, `src.api_briefs`, `scripts/run_sonnet.sh`. Each prints an estimate and asks first; do not pass `--yes` without the owner's go-ahead.
- Tests are scripts with asserts, not pytest: `.venv/bin/python -m tests.test_<name>`. All 15 pass.

## 1. The pipeline in one picture

```
Design2Code (484 human pages)
  └─ src.get_design2code ──> data/design2code/*.html|png, data/pages.jsonl (visible text)
       └─ brief writer (v4: src.api_briefs) ──> briefs/design2code_v4.jsonl
            └─ two-rater audit (handcheck/audit/) ──> briefs/design2code_v4_audit.csv (in_part0 = 449 pages)
                 └─ generators: src.generate (Qwen, Gemma on Colab) / src.generate_claude (Sonnet, Batch API)
                      ──> data/outputs/<model>/batch<N>/<id>.html + pages.jsonl
                           └─ src.render ──> data/renders/<set>/<id>.png, <id>_wf.png, render.jsonl
                                └─ src.embed ──> embeddings.npz (DINOv2 of the wireframes)
                                     └─ src.score ──> Vendi + mean pair distance, paired tests vs human
                                     └─ src.score23 ──> Studies 2-3: W, A, content sensitivity, Vendi % of human (5 pages per brief)
                                └─ src.style ──> style.jsonl, <track>.npz (color, color_roles, typography, interaction, decoration) ──> src.score --vectors
  side tracks:
  - broken rating of rendered pages: src.blind_rating (build, check, merge) ──> broken.json ──> src.score --exclude
  - human quality rating: src.make_quality_review ──> data/review/, quality/rater_A.csv, rater_B.csv
  - eyeball checks: src.contact_sheet
```

## 2. "I want to..." (task to command)

| I want to | Command | Notes |
| --- | --- | --- |
| Generate Path 2 pages | `notebooks/path2_base.ipynb` on Colab, `CONFIG` = `qwen_base`, `qwen_inst_baseprompt` (T4) or `gemma_pt`, `gemma_it_baseprompt` (L4) | Trial stages 5, 20, 50, 150, then the two full batches. Output goes to Drive `outputs/<config>/batch<N>/`. Needs the repo changes pushed to GitHub (Colab clones it). |
| See which ids are in a trial stage | `.venv/bin/python -m src.generate --config configs/qwen_inst.yaml --sample 150 --print-ids` | No GPU needed. Same order for every model. |
| Generate Sonnet pages | `scripts/run_sonnet.sh 50 \| 150 \| full` | Costs money, asks first. Writes `data/outputs/sonnet/batch<N>/`. `CONFIG=configs/sonnet_v5.yaml scripts/run_sonnet.sh 60` runs the v5 pilot (batch 1, 60 briefs) into `data/outputs/sonnet_v5/`. |
| Generate Qwen or Gemma pages | `notebooks/part0_qwen.ipynb` (T4; L4 for the 7B) or `part0_gemma.ipynb` (L4) on Colab | Cell 7 runs a stage, 8b batch 2 at stage 150, 9 and 10 the full batches, 11 batches 3 to 5 on the 100 Studies 2–3 briefs (v5 configs only), 12 the Study 3 sampling check stage (20 briefs at each new temperature and top_p), 13 its full runs (100 briefs, batches 1 to 5), 14 the Study 3 design instruction check stage (20 briefs at nudge and brainstorm, then `src.design_gates`), 15 its full runs (100 briefs, batches 1 to 5). Output goes to Drive `MyDrive/llm-design/outputs/<model>/batch<N>/`; copy it into `data/outputs/` by hand. Set `CONFIG` in cell 1 for Qwen (`qwen_inst`, `qwen_inst_v5` or `qwen_inst7b_v5`), cell 2 for Gemma (`gemma_it`, `gemma_it_v5`) to pick the Part 0 or the v5 round. |
| Check v5 pages for loads that break the self-contained rule | `.venv/bin/python -m src.violations check --pages data/outputs/sonnet_v5/batch1` | Writes `violations.jsonl`. Then `retry --pages DIR --config configs/sonnet_v5.yaml` (writes `retry_audit.csv`, `retry.yaml`, prints the generator command; for a Qwen or Gemma config it writes `DIR/colab_retry/<name>_b<N>_retry_audit.csv` and `<name>_b<N>_retry.yaml` for Drive and prints the Colab steps) and, after generating and checking the retry folder, `merge --pages DIR --retry RETRYDIR` (writes `final.jsonl`). |
| Render pages | `.venv/bin/python -m src.render --pages data/outputs/sonnet/batch1 --out data/renders/sonnet_batch1 [--part0 \| --ids a,b,c]` | Skips pages already in `render.jsonl`, so reruns are safe. |
| Render the human pages | `.venv/bin/python -m src.render --pages data/design2code --out data/renders/human --part0` | |
| Embed a render folder | `HF_HUB_OFFLINE=1 .venv/bin/python -m src.embed --renders data/renders/sonnet_batch1` | Writes `embeddings.npz` in that folder. |
| Extract the style tracks | `.venv/bin/python -m src.style --pages data/design2code --renders data/renders/human` | After `src.render`. Resumable; rebuilds every `<track>.npz` from `style.jsonl`. Typography waits until every identifiable font has shape scores and mood scores (`configs/font_shape_extra.csv`, `configs/font_moods.csv`, from `src.font_moods merge`). |
| Score a style track | `.venv/bin/python -m src.score --vectors color.npz --set human=... --set ... --ids <ids> [--sigma S]` | Color is Euclidean (RBF Vendi at sigma, 0.5 and 2 sigma); pin sigma from the 449 human pages. |
| Score sets against human | `.venv/bin/python -m src.score --set human=data/renders/human --set sonnet_b1=data/renders/sonnet_batch1 --ids <ids>` | First `--set` is the reference. Always pass `--ids`: `human` holds extra pages. |
| Write every Study 1 table | `scripts/score_study1.sh OUT_DIR embeddings color color_roles typography interaction decoration` | Human vs Sonnet, Qwen and Gemma v5 pages on `briefs/study1_ids.txt`, batches 1 and 2, all pages and broken-free (exclude files from `scripts/study1_exclude.py`), color at sigma 15.9799. Writes `OUT_DIR/b<batch>_<track>_{all,brokenfree}.txt` and `OUT_DIR/tables.md`. |
| Check the Study 3 design instruction gates | `.venv/bin/python -m src.design_gates data/outputs/sonnet_v5_nudge/batch1 data/outputs/sonnet_v5_brainstorm/batch1` | After the check stage (Colab cell 14 runs it for Qwen and Gemma; its saved outputs were empty, so the results were recomputed into `quality/study3_design_instruction.md`). Reads every page in the folder and scales the limits to its size, so a full batch works too. |
| Check the Path 2 trial gates | `.venv/bin/python -m src.path2_gates --stage 20` | After rendering each arm into `data/renders/<arm>_batch1`. |
| See validity next to diversity per set | `.venv/bin/python -m src.validity > data/renders/v4_validity.txt` | Render failures, cut-offs, refusals, broken rate, on-brief (link coverage) and Vendi per set, on 150 and 449 briefs. |
| Score without broken pages | add `--exclude data/renders/v4_blind/exclude_sonnet_b1.json` | Drops each listed brief from every set. |
| Score a Studies 2-3 table | `.venv/bin/python -m src.score23 --ids briefs/study23_ids.txt --human data/renders/human --human-broken data/renders/v4_blind_rest/broken_449_human_qwen.json --set qwen_none=qwen_inst_v5:qwen --set qwen_nudge=qwen_inst_v5_nudge:qwen_nudge --broken data/renders/study2_default_broken.json --broken data/renders/study3_design_qwen_blind/broken.json --compare qwen_none,qwen_nudge [--vectors color.npz]` | Every number with all pages and broken-free (`quality/study23_broken_rule.md`). `--set NAME=STEM:RATING` reads `data/renders/STEM_batch1..5`, `data/outputs/STEM/batchB/final.jsonl` and the broken entries named `RATING_bB`. Sampling sets (`--set qwen_temp07=qwen_inst_v5_temp07:qwen_inst_v5_temp07`) take `--broken data/renders/study3_sampling_final_broken.json`: the sampling ratings with the 20 rendered retry pages rated on their own (`study3_sampling_retry_blind`). `study2_default_broken.json` is the v5 and batch 3-5 ratings with the 10 default-level retry pages re-rated; pass it in place of `v5_blind/broken.json` and `study2_b345_blind/broken.json`. Score one lever per run: the common brief set is per lever table (rule 7), so sampling is temperature (none, temp07, temp13) and top_p (none, topp080, topp095), never all 10 sets together. |
| Write every Study 2 table | `scripts/score_study2.sh OUT_DIR embeddings color color_roles typography interaction decoration` | Sonnet, Qwen and Gemma v5 pages (100 briefs × 5 samples) against human, with `study2_default_broken.json`, plus the three model-to-model comparisons. Writes `OUT_DIR/study2_<track>.txt`, `OUT_DIR/tables.md`, `OUT_DIR/tables.tex` and the figure `OUT_DIR/study2_results.pdf`. The committed run is `results/study2/`. |
| Write every Study 3 table | `scripts/score_study3.sh OUT_DIR embeddings color color_roles interaction decoration typography` | One design run (9 sets) and one run per sampling lever (6 sets) per track, with the rating files above. Writes `OUT_DIR/design_<track>.txt` and `sampling_{temp,topp}_<track>.txt`. The run behind the paper is `results/study3/` (2026-12-19). |
| Look at pages side by side | `.venv/bin/python -m src.contact_sheet --out sheet.png --col "Human=data/renders/human/{id}_wf.png" --col "Sonnet=data/renders/sonnet_batch1/{id}_wf.png" --ids a,b` | One row per id. |
| Set up a blind broken rating | `.venv/bin/python -m src.blind_rating build --out DIR --ids <ids> --set human=data/renders/human --set sonnet_b1=...` | Same ids for every set. Writes `pages/NNN.png`, `key.json`, `RUBRIC.md`, `chunks.json`. |
| Check a rater file | `.venv/bin/python -m src.blind_rating check DIR/rater1.jsonl` | Format check, lists unrated pages. |
| Merge the ratings | `.venv/bin/python -m src.blind_rating merge DIR` | Needs `rater1.jsonl`, `rater2.jsonl`, `verdicts.txt`. Writes `broken.json`. A `drop` line for a page both raters flagged also removes it (a reviewed screenshot artifact). |
| Audit briefs (show, check, merge) | `python handcheck/audit/show.py 1 20`, `check.py FILE`, `disagree.py A B`, `agreed.py A B`, `merge.py` | `AUDIT=v1\|v2\|v3\|trial\|trial3` picks an older set; default v4. |
| Check the pipeline still works | `.claude/skills/verify-pipeline/verify.sh doctor`, then `verify.sh run` | 3 pages into `data/verify/<run>/`. `verify.sh clean` removes runs. |
| Rebuild the human quality-rating folders | `.venv/bin/python -m src.make_quality_review` | Skips sheets that already exist, so it never wipes labels. |

## 3. Code reference: every module and function

### Data prep

**`src/get_design2code.py`**: download Design2Code and pull each page's visible text for the brief writer. CLI `python -m src.get_design2code`. Writes `data/design2code/` and `data/pages.jsonl`.
- `clean(text)`: normalise whitespace in extracted text.
- `extract_text(page, html_path)`: Playwright: load a page, run `EXTRACT_JS`, return its visible text.
- `main()`.
- Constants: `DATA`, `OUT`, `VIEWPORT` (1280 × 720), `MAX_CHARS` (12,000, a cap for Llama's context; marked `shortcut:`), `EXTRACT_JS`.

**`src/make_quality_review.py`**: set up the human-page quality rating. CLI `python -m src.make_quality_review`. Writes `data/review/<order>_<id>/` and `quality/rater_A.csv`, `rater_B.csv`.
- `assign(ids)`: shuffle with `SEED` 4902; the first `SHARED` (30) go to both raters, the rest alternate A, B.
- `main()`.

### Briefs

**`src/write_briefs.py`**: v1 and v2 brief writer (Llama 3.1 8B via Ollama). Superseded as a writer, but its helpers are imported by the newer writers and the audit trial, so it stays. CLI `--config --source page|idea --input --out`.
- `layout_regex(words)`: one regex for the banned layout and style words.
- `leaks(rx, text, allowed)`: banned words in a brief, minus those that also appear in the page text.
- `ask(cfg, prompt, temperature, seed, schema)`: one Ollama call with forced JSON; `None` if cut off.
- `described(out)`: all brief text the page builder sees, for the leak check.
- `write_brief(cfg, rx, template, source, mode)`: one brief with retries.
- `main()`.
- Constants: `PAGE_SCHEMA`, `IDEA_SCHEMA`, `SCHEMAS`, `PAGE_TYPES`.

**`src/agent_briefs.py`**: v3 writer (Claude Code agent sessions). Superseded, but `api_briefs` imports `choose()`. CLI `prompts|import --config --input --dir [--out --model --keep --allow-missing]`.
- `valid(out)`: schema and field check of one reply.
- `choose(replies, rx, source)`: first valid, leak-free reply for a page, or `None`.
- `main()`.

**`src/api_briefs.py`**: **current v4 writer**, Opus 5.5 through the Message Batches API, one request per page. Costs money. CLI `--dir [--prompts data/brief_prompts --input data/pages.jsonl --config configs/briefs_llama.yaml --only --yes]`.
- `schema()`: `PAGE_SCHEMA` in structured-output form.
- `request(n, prompt)`: one batch request.
- `reply_of(result)`: the parsed brief, or `None` if errored, cut off, or refused.
- `to_send(d, rows, rx, only)`: pages still needing a clean reply, under the try limit.
- `main()`.

**`src/sample_handcheck.py`** and **`src/score_handcheck.py`**: the abandoned 50-brief hand check of v1 (replaced by the two-LLM audit on 2026-11-16). Record only.
- `sample_handcheck`: `draw(ids)`, `main()`. Wrote `handcheck/rater_A.csv`, `rater_B.csv`, `claude.csv`, `sample.json` for the abandoned v1 hand check (sheets removed 2026-12-18).
- `score_handcheck`: `load(path)`, `agreement(a, b)`, `main()`. Reads those sheets.

**`handcheck/audit/`** (scripts, run as `python handcheck/audit/<x>.py` from the root):
- `common.py`: paths for the chosen `AUDIT` version (`BRIEFS`, `CSV`, `RATER`, `KEY`, `VERDICTS`), `raters()`, `described(r)`, `show(n, limit)`.
- `show.py START END`: print briefs with page text, for rating.
- `check.py FILE`: validate a rater's jsonl.
- `disagree.py START END`: briefs where exactly one rater flagged.
- `agreed.py START END`: briefs where both raters flagged.
- `merge.py`: raters plus `<v>_verdicts.txt` into `briefs/design2code_<v>_audit.csv`.
- `trial.py MODEL`, `import_agent_trial.py NAME LABEL`, `blind.py`, `score_trial.py`: the brief-writer trial (record only).

### Generation

**`src/generate.py`**: open models through vLLM (Colab GPU). CLI `--config [--batch N --out DIR --sample N --print-ids]`. Writes `OUT/<name>/batch<N>/<id>.html` and `pages.jsonl` (`id, seed, finish_reason, tokens, reply`). Resumes.
- `load_briefs(cfg)`: briefs with `in_part0 = y` in the audit, in file order.
- `brief_text(b)`: the brief as the prompt shows it.
- `trial_order(briefs)`: the fixed stage order (the 20 pilot briefs first).
- `seed_for(batch, pid)`: per-request seed from batch and page id.
- `direction_for(batch, pid)`: the brainstorm level's direction k; a brief's batches 1 to 5 take directions 1 to 5 once each, in an order fixed by the id.
- `fill_prompt(template, b, batch)`: fills `{k}` then `{brief}`; both generators build prompts with it.
- `sampling(cfg)`: the vLLM sampling settings of a config (temperature, top_p with default 1.0, min_p, max_tokens).
- `extract_html(reply)`: the HTML document without fences or chatter.
- `page_of(cfg, prompt, reply)`: the saved page. Instruct: `extract_html(reply)`. Base (`chat: false`): prompt plus continuation, since the prompt is the start of the file; base runs also stop at the first `</html>`.
- `main()`.

**`src/violations.py`**: violation check for the v5 pages (`STYLE_METHODS.md`, "Violation check"). CLI `python -m src.violations check|retry|merge`, standard library only, no network. `check --pages DIR` writes `DIR/violations.jsonl` (`id, ok, loads`; a load is `{kind, url}` with kind `link-stylesheet`, `@import` or `script-src`; font-service CSS is allowed) and prints counts by kind and host. `retry --pages DIR --config C` writes `DIR/retry_audit.csv` (`in_part0 = y` only for flagged ids) and `DIR/retry.yaml` (`name` `<name>_retry`), and prints the unchanged generator's command (retry batch = 10 + N); for a vLLM config (Colab only) it writes `DIR/colab_retry/<name>_b<N>_retry_audit.csv` and `<name>_b<N>_retry.yaml` instead, with `audit` set to the Drive path (constant `DRIVE`), and prints the upload/run/download steps. `merge --pages DIR --retry RETRYDIR` writes `DIR/final.jsonl` (`id, source`: original, retry, or broken); copies no page.
- `allowed_font_css(url)`: the URL is a stylesheet on a `FONT_CSS` host and path.
- `imports(css)`, `loads_of(html)`: the `@import` URLs of a CSS text; the disallowed loads of a page. `jsonl(path)`, `check(a)`, `retry(a)`, `merge(a)`, `main()`.
- Constants: `FONT_CSS` (the allowed font services and paths), `IMPORT`.

**`src/generate_claude.py`**: Claude through the Message Batches API. Costs money. CLI `--config --batch --out [--sample --yes]`. Writes `pages.jsonl` (`id, finish_reason, tokens, input_tokens, api_batch, reply`) and `api_batches.jsonl` (so a dropped run resumes instead of paying twice).
- `load_key()`: `ANTHROPIC_API_KEY` from `.env`.
- `requests_for(cfg, briefs, batch)`: batch requests.
- `rows_in(log)`: rows already written.
- `estimate(rows, n)`: dollar estimate for `n` more pages.
- `record(result, api_batch)`: the `pages.jsonl` line, or `None` to retry.
- `main()`.

### Evaluation

**`src/render.py`**: screenshot and wireframe per page. CLI `--pages --out [--ids | --part0]`. Per page: `<id>.png` (top 1280 × 2048), `<id>_wf.png` (CSS-injected gray boxes), and a `render.jsonl` line (`id, ok, error, height, text_chars, js_errors, blank, fixed_bars_moved`). Resumes.
- `serve_locally(route)`: only local files load; any `rick.jpg` gets the Design2Code placeholder.
- `shot(page, height)`: crop or pad the screenshot to exactly 1280 × 2048.
- `render(browser, html_path, out, pid)`: one page.
- `main()`.
- Constants: `WIDTH, HEIGHT`, `VIEWPORT` (1280 × 720), `PLACEHOLDER`, `TIMEOUT_MS`, `WIREFRAME_JS`, `SETTLE_JS`.

**`src/embed.py`**: DINOv2-small over `<id>_wf.png` for the ok pages. CLI `--renders DIR`. Writes `DIR/embeddings.npz` (`ids`, `vecs` N × 384, unit rows).
- `device()`, `load_model()`, `pixels(path)`, `embed_paths(model, paths, batch)`, `main()`.

**`src/style.py`**: style tracks (`STYLE_METHODS.md`, design in `../style_design.md`). CLI `--pages DIR --renders RDIR`. One extra browser pass per ok page in `render.jsonl` (clock and `Math.random` frozen), never touches `render.py` outputs. Writes `style.jsonl` (raw facts per page, `error` for a page that cannot load, `errors[section]` for one failed section), `<id>_mask.png` (masked pixels magenta), and `color.npz` (Euclidean), `color_roles.npz`, `typography.npz`, `interaction.npz`, `decoration.npz` (cosine, unit rows), each with `ids`, `vecs`, `metric`.
- `extract(browser, html_path, mask_path)`: one page; color screenshots A and B around the `rick.jpg` swap, then the underline rule and the style read.
- `color_quantiles(...)`: mask (A != B inside swapped boxes, plus iframe and video) and CIELAB quantiles along 64 fixed directions.
- Typography is two font blocks of equal weight, each an area-weighted share per family plus a "no font set" bin. Shape: `font_tags()` reads `TAG_FILES` (`configs/font_tags.csv`, `font_tags_extra.csv`, `font_shape_extra.csv`, 4 columns, the later file overrides a family; missing file adds nothing) keeping only `SHAPE_GROUPS` (Sans, Serif, Slab, Script, Monospace, Theme). Mood: `font_moods()` reads `MOODS_FILE` (`configs/font_moods.csv`, header `family,<mood>,...`, scores 0-100; missing file = none; bad row raises `ValueError` with file:line). A family with all-zero scores lacks that block. `write_vectors` does not write `typography.npz` while an identifiable font lacks either, and prints which, with page counts.
- `family(raw)`, `font_tags()`, `font_moods()`, `block(w)`, `join(*blocks)`, `typography_vector(rec, shape, moods, unknown)`, `<other track>_vector(rec)`, `write_vectors(folder, records)`, `main()`.

**`src/font_moods.py`**: merges two raters' font scores. CLI `merge --r1 DIR --r2 DIR --meta FILE [--out-moods configs/font_moods.csv --out-shape configs/font_shape_extra.csv]`. Each DIR has `moods.csv` (`family,confidence,<20 moods>`, integers 0-100) and `shape.csv` (`family,tag,score`); `--meta` is JSON with `moods`, `anchors`, `shape_tags`. Exits with a clear error unless both raters have the same families, all moods, integers 0-100. Drops a mood whose raters' Spearman rho is below 0.5, keeps the mean of the two (1 decimal); reports n and rho of each rater against Google's plain Expressive scores (`GOOGLE_FILE`, anchors left out) and the median, never dropping on it; averages shape tags over the two raters into 4-column rows. Prints one summary table. A second round (2026-12-18, 104 families from Study 3 and the default batches 3-5, same prompt and calibration set) was merged with `--out-moods`/`--out-shape` pointing outside the repo and its rows appended to `configs/font_moods.csv` and `configs/font_shape_extra.csv`. A merge with the default paths rewrites `configs/font_moods.csv` from the two rater folders alone, and the Study 1 rater folders are deleted, so never run it that way.
- `ranks(v)`, `spearman(x, y)` (numpy only, ties get average ranks), `read_rater(dir, moods)`, `read_google(path, moods)`, `merge(...)`, `main()`.

**`src/score.py`**: diversity of sets. CLI `--set name=folder` (repeat; first is the reference) `[--ids --exclude broken.json --boot 2000 --seed 0 --vectors embeddings.npz --sigma S]`. The metric comes from each file's `metric` key (none = cosine).
- `distances(x, euclidean)`: pair distance matrix.
- `vendi(x, sigma=None)`: Vendi score; cosine kernel on unit rows, or RBF on Euclidean distance with a fixed sigma (main measure).
- `pair_distance(x, euclidean=False)`: mean pair distance (check measure).
- `layout_correlation(x, layout, euclidean)`: Spearman correlation of a track's pair distances with layout's.
- `load(folder, ids, vectors)`: vectors for the ids.
- `half_interval(est, draws)`: 95% interval from half-sample draws (half the briefs, no repeats), centred on the estimate (`quality/vendi_interval_sim.md`).
- `compare(ref, other, boot, rng, score)`: difference with a paired half-sample interval and a paired permutation p.
- `main()`.

**`src/score23.py`**: Studies 2-3 scoring of sets with 5 pages per brief, on top of `src.score` (`vendi`, `distances`, `load`). Applies `quality/study23_broken_rule.md`: a page is ok unless rated broken, rules-broken in `final.jsonl`, or a retry that was never rendered (a rendered retry, `STEM_retry_batch{10+B}`, replaces its page). A page whose `render.jsonl` row is not ok or blank is dropped from both modes ("render failed"), so every track scores the same pages. If some set has no brief with enough pages, that block prints "nothing to score". Prints all-pages and broken-free tables: W, A and content sensitivity (W - A) / (1 - A) on the briefs with 2 or more pages in every set; Vendi as a % of human from one random page per brief averaged over `--draws` (200); 95% intervals resample briefs (bootstrap for content sensitivity, half-samples for Vendi); `--compare A,B` prints B - A; brief sets under 50 are marked too few. The similarity is the Vendi kernel (cosine, or RBF with sigma from the human pages).
- `kernel(x, sigma)`, `brief_blocks(groups, sigma)` (per-brief W and the brief-pair mean matrix), `wa(w, b, weight=None)` (W, A, content sensitivity; weight = a bootstrap draw's brief counts), `pages(stem, rating, ids, broken, vectors)`, `main()`.

**`src/validity.py`**: validity next to diversity per v4 set (the plan's "never report diversity without validity"). CLI `python -m src.validity`, prints a markdown table for the first 150 briefs (all seven sets rated) and all 449 (human and Qwen rated). Reads `render.jsonl`, the generators' `pages.jsonl`, both blind ratings' `key.json` and `broken.json`, `embeddings.npz`.
- `jsonl(path)`, `broken_count(name, ids, rated, broken, refused)` (None when some pages were never rated), `main()`.
- `link_coverage(page, links)`: on-topic check, the share of a brief's link labels in the page's visible text (comments, head, style, script excluded). Path 2 trial gate 3 and the "On brief" column; reported, never used to drop pages (brokenness is layout only).

**`src/design_gates.py`**: check-stage gates for the Study 3 design instruction lever (`quality/study3_design_instruction.md`). CLI `python -m src.design_gates DIR...`, one batch folder each: cut off at max_tokens (at most 1 in 10), no HTML document (at most 1 in 20) and, for a `_brainstorm` config, 5 numbered directions before the HTML (at least 9 in 10). Prints pass or FAIL per gate. Reads `pages.jsonl` only.

**`src/path2_gates.py`**: Path 2 trial gates 1 to 3 (`quality/path2_criteria.md`) for the four base-prompt arms at one stage. CLI `python -m src.path2_gates --stage N [--batch 1]`; render each arm first. Never computes diversity.
- `mechanics_ok(prompt, page, finish)`: gate 1 for one page. `jsonl(path)`, `main()`.

**`src/contact_sheet.py`**: tile images, one row per id, one column per `--col "Label=path/{id}.png"`. CLI `--out --col [--ids]`. `main()`.

### Broken rating

**`src/blind_rating.py`**: blind broken rating of rendered pages. `RUBRIC` (the rater instructions), `CRITERIA` (6 labels), `SEED`.
- `build(a)`: pool every (set, id), shuffle, write `pages/NNN.png` at 640 × 1024, `key.json`, `RUBRIC.md`, `chunks.json` (default 75 per chunk).
- `read(path)`: parse a rater jsonl.
- `check(a)`: format check and unrated pages.
- `merge(a)`: both-rater flags plus `verdicts.txt` "keep" lines into `broken.json`.
- `main()`.
- Not built yet (HANDOFF step 2): per-set id files, reusing v3 human verdicts, adding refused pages automatically.

**`src/calibrate_raters.py`**: the Sonnet-vs-Opus rater check. `python -m src.calibrate_raters build | compare`. Works on `data/renders/v3briefs/calib_sonnet/`.
- `load(d)`, `build()`, `row(name, ps, opus, son)`, `compare()`, `handcheck(son, opus)`. Write-up: `quality/rater_calibration.md`.

### Tests (`tests/`)

| File | Tests |
| --- | --- |
| `test_get_design2code.py` | `src.get_design2code` (Playwright) |
| `test_write_briefs.py`, `test_agent_briefs.py`, `test_api_briefs.py` | the three brief writers |
| `test_generate.py` | `src.generate`: 449 pages, pages 9656 and 9948 out |
| `test_generate_claude.py` | `src.generate_claude` |
| `test_render.py` | `src.render` (Playwright) |
| `test_score.py` | `src.score` |
| `test_score23.py` | `src.score23`: W and A against brute force, bootstrap weights, the page rules |
| `test_style.py` | `src.style` (Playwright, inline fixture pages; shape and mood blocks, missing-score gate) |
| `test_font_moods.py` | `src.font_moods`: kept and dropped moods, means, shape averaging, validation errors |
| `test_blind_rating.py` | `src.blind_rating` |
| `test_validity.py` | `src.validity` broken count and link coverage |
| `test_violations.py` | `src.violations`: allowed font links, flagged loads, retry files, merge |
| `test_design_gates.py` | `src.design_gates`: direction-list and HTML checks, gate limits |
| `test_path2_gates.py` | `src.path2_gates` gate 1 page check |
| `sample_ideas.jsonl`, `sample_pages.jsonl` | fixtures nothing references |

No tests: `embed`, `contact_sheet`, `make_quality_review`, `sample_handcheck`, `score_handcheck`, `calibrate_raters`.

## 4. Configs, prompts, notebooks, scripts

| File | What | Used by | Status |
| --- | --- | --- | --- |
| `configs/sonnet.yaml` | `claude-sonnet-5-5`, max_tokens 32000, API defaults | `src.generate_claude`, `run_sonnet.sh` | Current |
| `configs/qwen_inst.yaml` | Qwen2.5-Coder-3B-Instruct, fp16, temp 1.0, min-p 0, 6000 tokens | `src.generate`, Qwen notebook | Current (Part 0 and Path 2 instruct arm) |
| `configs/gemma_it.yaml` | Gemma 3 4B-it, bf16 (L4), same sampling | `src.generate`, Gemma notebook | Current |
| `configs/sonnet_v5.yaml`, `qwen_inst_v5.yaml`, `gemma_it_v5.yaml` | The v5 round: copies of the three Part 0 configs, same v4 briefs, `prompts/instruct_v5.txt`. Pages land in `outputs/<name>/batch<N>/` | `src.generate_claude`, `src.generate`, `run_sonnet.sh` (`CONFIG`), the notebooks (`CONFIG`) | Ready, not run yet |
| `configs/qwen_inst7b_v5.yaml` | `qwen_inst_v5` with Qwen2.5-Coder-7B-Instruct, bf16 on an L4. Rule in `quality/qwen7b_pilot.md` | `src.generate`, `part0_qwen.ipynb` (`CONFIG`) | Pilot run 2026-12-13: 12 of 50 broken, failed the rule; not used |
| `configs/<model>_v5_temp07.yaml`, `_temp13.yaml`, `_topp080.yaml`, `_topp095.yaml` (qwen_inst, gemma_it) | Study 3 temperature and top_p levers: the `_v5` config with one setting moved; nothing else differs | `src.generate`, notebook cells 12 and 13 | Check stage passed 2026-12-14 (`quality/study3_sampling.md`); full runs done, rendered and rated |
| `configs/<model>_v5_nudge.yaml`, `<model>_v5_brainstorm.yaml` (sonnet, qwen_inst, gemma_it) | Study 3 design instruction lever: the `_v5` config with `prompts/instruct_v5_nudge.txt` or `instruct_v5_brainstorm.txt`; nothing else differs | `src.generate`, `src.generate_claude`, the notebooks (`CONFIG`) | Draft, not run yet |
| `configs/qwen_base.yaml`, `gemma_pt.yaml` | Path 2 base arm, `chat: false`, all 449 Part 0 briefs | `src.generate`, `path2_base` notebook | Ready, not run yet |
| `configs/qwen_inst_baseprompt.yaml`, `gemma_it_baseprompt.yaml` | Path 2 format control: instruct model, base prompt, `chat: false` | `src.generate`, `path2_base` notebook | Ready, not run yet |
| `configs/briefs_llama.yaml` | Llama writer config and the banned `layout_words` list | all brief writers (for the word list), tests | Current as the word list |
| `prompts/instruct.txt` | page-generation prompt of Part 0: no outside fonts, stylesheets, scripts, or images (restored to its text before commit 6057805) | Part 0 configs, Path 2 instruct arm | Current, frozen |
| `prompts/instruct_v5.txt` | the same prompt with "You may use any fonts you like." (`STYLE_METHODS.md`) | the three `_v5` configs | Current |
| `prompts/instruct_v5_nudge.txt`, `instruct_v5_brainstorm.txt` | v5 plus one paragraph: a request for a distinctive design, or for 5 directions and then direction `{k}` | the `_nudge` and `_brainstorm` configs | Draft (`quality/study3_design_instruction.md`) |
| `prompts/brief_from_page.txt` | brief prompt from page text | brief writers | Current |
| `prompts/brief_from_idea.txt` | brief prompt from a WebSight idea | Path 3 | Not used yet |
| `prompts/base.txt` | base-model prompt: `<!DOCTYPE html>`, the brief and the instruct prompt's rules in an HTML comment, then `<html>` for the model to continue | Path 2 base configs | Current (reviewed 2026-11-18) |
| `notebooks/part0_qwen.ipynb`, `part0_gemma.ipynb` | Colab runners | you | Current. `CONFIG` picks the config: cell 1 in the Qwen notebook (`qwen_inst`, `qwen_inst_v5`, `qwen_inst7b_v5`), cell 2 in the Gemma one |
| `notebooks/path2_base.ipynb` | Colab runner for the Path 2 base and format-control arms, one notebook for all four configs (`CONFIG` in cell 1) | you | Current |
| `scripts/run_sonnet.sh` | Sonnet stages 50, 60 (the v5 pilot), 150, full; `CONFIG` env var picks the config (default `configs/sonnet.yaml`) | you | Current |
| `scripts/combine_sampling_ratings.py` | rebuilds `data/renders/study3_sampling_final_broken.json` from the sampling b1, b2345 and check-stage ratings (the check stage's `qwen_temp07`-style names renamed), minus the 20 retried pages, plus the retry verdicts; optional `[OUT]` | you | Current |
| `scripts/combine_default_ratings.py` | writes `data/renders/study2_default_broken.json` (and `study2_retry_broken_fix.json`) from `v5_blind`, `study2_b345_blind` and the re-rated default-level retry pages in `study2_retry_blind`; optional `[BLIND_DIR] [OUT_DIR]` | you | Current |
| `scripts/score_study2.sh` | every Study 2 table: `OUT_DIR track...` | you | Current |
| `scripts/study2_figure.py` | Study 2 figure (broken-free content sensitivity and Vendi % of human per track, with intervals) as a vector PDF: `DIR OUT.pdf [OUT.png]` | `score_study2.sh` | Current |
| `scripts/study1_examples.py` | Study 1 qualitative figure (`results/study1/study1_examples.pdf`): briefs drawn at random (seed) from the batch 1 broken-free briefs, human and each model's batch 1 page, rendered into `data/renders/study1_examples/`: `OUT.pdf [--briefs 6] [--seed 0] [--crop 960] [--ids ...]` | you | Current |
| `scripts/study3_figure.py` | Study 3 figure (`results/study3/study3_results.pdf`): design instruction, broken-free, content sensitivity and Vendi % of human per track, an arrow per model from no instruction to brainstorm, faded when the change's interval includes 0: `DIR OUT.pdf [OUT.png]` | you | Current |
| `scripts/study3_sampling_table.py` | Study 3 sampling table (`results/study3/sampling_table.tex`): Gemma and Qwen, broken-free, change from the default at each temperature and top_p setting in Vendi % of human and content sensitivity, bold when the interval excludes 0: `DIR > DIR/sampling_table.tex` | you | Current |
| `scripts/study3_examples.py` | Study 3 qualitative figures (`results/study3/study3_examples_{design,temp,topp}.pdf`): for one lever, the human page and each model's batch 1 page at every level, briefs drawn at random (seed) from those where every shown page is ok, rendered into `data/renders/study3_examples/`: `{design,temp,topp} OUT.pdf [--briefs 2] [--seed 0] [--crop 960] [--width 6.3] [--ids ...]` | you | Current |
| `scripts/study2_examples.py` | Study 2 qualitative figure: briefs drawn at random (seed) from those where the human page and samples 1-3 of every model are ok, rendered into `data/renders/study2_examples/`: `OUT.pdf [--briefs 2] [--samples 3] [--seed 0] [--ids ...] [--crop 1280] [--width 6.3]`. The paper's Figure 2b is `results/study2/study2_examples_two.pdf`, from `--ids 1679,3107 --samples 3 --crop 640 --width 5.4` | you | Current |
| `scripts/study3_samples.py` | Study 3 figure of one model's samples (`results/study3/study3_samples_sonnet.pdf`, the paper's Figure 3b): the human page centered over samples 1..N of each brief, one row per design instruction (none, nudge, brainstorm); briefs drawn at random (seed) from those where the human page and every shown sample are ok, rendered into `data/renders/study3_samples/`: `OUT.pdf [--model sonnet] [--briefs 2] [--samples 2] [--seed 0] [--crop 960] [--width 2.0] [--ids ...]`. The paper's figure uses `--samples 3 --crop 640 --width 5.4` (seed 0 drew briefs 9610 and 3107) | you | Current |
| `scripts/study2_failures.py` | Study 2 failure figure: broken pages of one model drawn at random (seed), with the raters' criteria; prints broken counts and criteria per model: `OUT.pdf [--model qwen] [--n 3] [--seed 0]` | you | Current |
| `scripts/study2_tables.py` | Study 2 Markdown tables and the paper's LaTeX table from the `src.score23` outputs: `DIR md\|tex` | `score_study2.sh` | Current |
| `scripts/score_study3.sh` | every Study 3 table: `OUT_DIR track...` | you | Current |
| `scripts/score_study1.sh` | every Study 1 table: `OUT_DIR track...` | you | Current |
| `scripts/pack_data.py` | the public data package: `data/` without PNGs, `data/review/` and `data/verify/`, as `OUT_DIR/llm-design-data.tar.gz` plus `MANIFEST.tsv` (see `DATA.md`) | you | Current |
| `scripts/study1_exclude.py` | Study 1 broken-free exclude files from the v4 human ratings and the v5 ratings: `OUT_DIR` | `score_study1.sh` | Current |
| `scripts/study1_tables.py` | Study 1 markdown tables from the `src.score` outputs: `DIR` | `score_study1.sh` | Current |
| `scripts/vendi_interval_sim.py` | coverage simulation of Vendi intervals on the Study 1 pages (`TRACK [S] [B]`, from the repo root) | you | Record: picked half-samples (`quality/vendi_interval_sim.md`) |
| `.claude/skills/verify-pipeline/` | `verify.sh doctor\|run\|clean`, `features/*.md` recipes | agents | Current, gitignored |
| `requirements.txt`, `requirements-colab.txt` | local pins; Colab `vllm` + PyYAML | | Current |

## 5. Data reference

Formats used across the data:
- **Brief** (`briefs/*_v4.jsonl`): `id, source, page_type, purpose, main_item, content, links, brief, model, mode, seed, attempt, status`.
- **Audit CSV** (`briefs/*_audit.csv`): `n, id`, per question (`made_up, missing, leak, wrong_purpose`) a verdict and `_raters` column, `missing_kind, fails, status_page, in_part0, evidence`. **`in_part0` is the source of truth for the 449 pages.**
- **Brief-audit rater line** (`handcheck/audit/v*_rater*.jsonl`): `n, id, made_up, made_up_quote, missing, missing_quote, leak, leak_quote, wrong_purpose, note`.
- **Broken-rating rater line** (`rater1.jsonl`, `rater2.jsonl`): `n, broken (y/n), criteria [..], where, note`.
- **`key.json`**: `{"n": [set, id]}`. Unblinds a rating; raters must never open it.
- **`verdicts.txt`**: one line per one-rater flag, `n keep|drop reason`.
- **`broken.json` and `exclude_*.json`**: `{"broken": [[set, id], ...]}`. `src.score --exclude` drops each id from every set.

### `briefs/` (git-tracked)

| File | Set | Status |
| --- | --- | --- |
| `design2code_v4.jsonl`, `design2code_v4_audit.csv` | v4, Opus 5.5 Batch API | **Current**: 2 fail, 33 status pages, 449 in Part 0 |
| `study1_ids.txt` | the 449 Study 1 briefs (`in_part0 = y` in `design2code_v4_audit.csv`), one id per line | **Current** |
| `study23_ids.txt` | the 100 Studies 2–3 briefs: the first 100 of `trial_order`, one id per line (`--sample 100` runs exactly these). Page-type mix against all 449: single item 70% vs 68%, home page 12% vs 12%, list or index 6% vs 10%, other 12% vs 10% (chi-square p ≈ 0.5) | **Current**, drawn 2026-12-14 |
| `design2code_v3.jsonl`, `design2code_v3_audit.csv` | v3, Opus agent sessions | Record (house style) |
| `design2code_v2.jsonl` | v2, Llama revised | Record (failed audit, no CSV) |
| `design2code.jsonl`, `design2code_audit.csv` | v1, Llama | Record (failed; no "v1" in the name) |

### `data/` (Drive only)

| Path | What | Written by | Read by |
| --- | --- | --- | --- |
| `pages.jsonl` | 484 rows: `id, source, chars, truncated` | `get_design2code` | brief writers |
| `design2code/` | 484 human `.html` + `.png`, `rick.jpg` | `get_design2code` | `render`, `make_quality_review` |
| `brief_prompts/` | `N.txt` filled prompts, `schema.json`, `raw/` (v3 agent replies) | `agent_briefs prompts` | `agent_briefs import`, `api_briefs` |
| `brief_prompts_api/` | `api_batches.jsonl`, `raw/round*.jsonl`, `filter_verdicts.txt` | `api_briefs` | `api_briefs` |
| `review/<order>_<id>/` | 484 folders for human quality rating | `make_quality_review` | the two raters (via Drive) |
| `outputs/<model>/batch<N>/` | v4 AI pages: `<id>.html`, `pages.jsonl` (Sonnet adds `api_batches.jsonl`) | generators | `render` |
| `outputs/<model>/v4briefs_batch{1,2}_150`, `v4briefs_batch1_50` | Qwen and Gemma stage pages (local names; the `_50` folders copy the first 50 of `_150`) | notebooks | `render` |
| `outputs/<model>/v3briefs_*` | v3 side-experiment pages | generators | record |
| `renders/human/` | human renders, 452 pages (449 Part 0 + v3-only); always pass `--ids` | `render` | `embed`, `score` |
| `renders/<model>_batch<N>/` | v4 renders + `embeddings.npz` | `render`, `embed` | `score` |
| `renders/v4_*_scores.txt` | v4 score outputs (stage 50, stage 150, Sonnet full, stage 150 broken-free, full run of all six sets with repeat checks) | `score` | progress report |
| `renders/v4_validity.txt` | validity summary per set (render failures, cut-offs, refusals, broken, Vendi) | `validity` | progress report |
| `renders/exclude_refused.json` | Sonnet's refused page 2293 | by hand | `score --exclude` |
| `renders/v4_blind/` | v4 broken rating: `pages/`, `key.json`, `RUBRIC.md`, `chunks.json`, `ids.txt`, `raters.txt`, `rater{1,2}.jsonl` (+ `_cNN` chunks), `verdict_pack/`, `verdicts.txt`, `broken.json`, `exclude_<set>.json` | `blind_rating`, rater agents | `score --exclude` |
| `renders/v4_blind_rest/` | broken rating of human and both Qwen batches on the other 299 briefs: same files as `v4_blind/`, plus `broken_449_human_qwen.json` (both ratings joined) and `exclude449_qwen_b{1,2}.json` | `blind_rating`, rater agents | `score --exclude` |
| `renders/v3briefs/` | v3 renders, `analysis.txt`, `sample_sheet.png`, `exclude_2293.json`, `blind/` (v3 rating), `calib_sonnet/` (calibration + `handcheck/sheet.csv`) | various | record |
| `renders/sheets/` | test contact sheets | `contact_sheet` | eyes |
| `test_pages/sonnet/`, `test_pages/prompts/` | 10 test Sonnet pages | early test | **`verify-pipeline` skill** (keep) |
| `verify/<run>/` | verify-pipeline runs | `verify.sh run` | `verify.sh clean` removes |
| `renders/pilot_blind/`, `renders/test_sonnet/`, `renders/v3briefs_*_batch1/` | pilot leftovers | early runs | nothing |

### `handcheck/` and `quality/`

| Path | What | Status |
| --- | --- | --- |
| `handcheck/README.md` | brief rubric, v1 to v3 results | Missing v4 and the house-style finding; says the audit default is v2 (it is v4) |
| `handcheck/audit/v4_rater{1,2}.jsonl`, `v4_verdicts.txt` | v4 brief audit | Current, merged into the v4 audit CSV |
| `handcheck/audit/v{1,2,3}_*` | older audits | Record (v2 never got verdicts) |
| `handcheck/audit/trial*`, `trial_prompts/`, `trial_set.json` | brief-writer trial | Record |
| `quality/README.md` | human-page rubric: professional, dated, broken; refusal rule | Example fields still "(to fill in)" |
| `quality/rater_A.csv`, `rater_B.csv` | `order, id, folder, shared, label, notes`, 257 rows each, 30 shared | A done, B blank |
| `quality/rater_calibration.md` | Sonnet-vs-Opus rater calibration write-up | Current |
| `quality/study3_design_instruction.md` | Study 3 design instruction lever: levels, exact wording, direction rule, check-stage gates | Draft 2026-12-14, fixed when both partners approve |
| `quality/study3_sampling.md` | Study 3 temperature and top_p levers: values, why, check-stage gates (including the projected common brief set), full runs | Draft 2026-12-14, fixed when both partners approve |
| `quality/study23_broken_rule.md` | Studies 2–3 broken-page rule: drop pages not briefs, common brief sets (87 for W and A, 83 for Vendi in Study 2), 50-brief minimum, with the per-model counts | Approved by both partners 2026-12-19 |
| `quality/qwen7b_pilot.md` | Qwen 7B pilot: switching rule (switch if at most 10 of 50 pilot pages are broken), written before any 7B page, and its outcome (failed, Qwen stays 3B) | Fixed 2026-12-13 |
| `quality/vendi_interval_sim.md` | why Vendi intervals use half-samples, not the bootstrap: the copy bias, coverage table from `scripts/vendi_interval_sim.py` | Decided 2026-12-18 |
| `quality/path2_criteria.md` | Path 2 pre-registration: arms, trial gates, broken-rating scope, decision rules, outcomes | Fixed 2026-11-18; changes only as dated notes |

## 6. Gotchas

- `data/renders/human` has more pages than Part 0. Scoring without `--ids` compares different page sets.
- `src.blind_rating merge` reads `verdicts.txt`; the verdict pack is a CSV. Convert keep/drop rows to `n keep|drop reason` lines first.
- The Qwen and Gemma stage pages locally are `v4briefs_*`, but the notebooks resume from Drive `outputs/<model>/batch<N>/`. If Drive lacks the stage pages, the full run regenerates them.
- Page 2293 (Sonnet refusal) has empty HTML; it counts as broken (`quality/README.md`).
- Cut off at the 6,000-token cap (`finish_reason` `length`): Gemma batch 1 page 8368 (inside stage 150) and Qwen batch 1 page 4300 (outside stage 150; a repetition loop, "cookies" about 5,500 times). Find more with `grep '"finish_reason": "length"' data/outputs/*/batch*/pages.jsonl`.
- `.claude/worktrees/` holds stale agent worktrees with old copies of `configs/` and `src/`. Do not read them as current.

## 7. Status snapshot (2026-11-18)

This part goes stale. Check the folders before trusting it.

- Briefs v4: done. All six v4 AI sets (Sonnet, Qwen, Gemma, batches 1 and 2, 449 pages each) generated, rendered, embedded and scored on 449 briefs: `renders/v4_full_scores.txt`.
- Broken rating: stage 150 for all seven sets in `renders/v4_blind/`; the other 299 briefs for human and both Qwen batches in `renders/v4_blind_rest/` (`broken_449_human_qwen.json` joins both). Broken-free scores: `renders/v4_stage150_brokenfree.txt`, `renders/v4_full_qwen_brokenfree.txt`.
- Rater calibration done: `quality/rater_calibration.md`.
- Human quality rating: rater A done, rater B not started.
- Validity summary per set: `renders/v4_validity.txt` (2026-11-18).
- Path 2 base arm: `prompts/base.txt` written, `generate.py` handles base pages; Colab notebook `notebooks/path2_base.ipynb` ready; no base pages yet (2026-11-18).
- Not started: brief-checklist check, Path 1, Path 3.
