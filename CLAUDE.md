Before working in this repo, read `README.md` (the project and its results), `REPO_MAP.md` (every command, function and data file) and `CURRENT_STATUS.md` (the detailed log and decisions as of 2026-12-18; `HANDOFF.md` no longer exists). The report is `paper/main.tex`; build it with `cd paper && tectonic -X compile main.tex`.

Rules:
- Never print, paste or commit `.env` (it holds `ANTHROPIC_API_KEY`).
- Don't run paid API scripts (`src.generate_claude`, `src.api_briefs`, `scripts/run_sonnet.sh`) or pass `--yes` without the owner's go-ahead.
- Don't edit `paper/acl.sty` or `paper/acl_natbib.bst`. The main text of the paper must stay within 6 pages.
- Commit or push only when asked.
