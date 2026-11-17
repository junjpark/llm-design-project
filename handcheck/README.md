# Brief check

This check tests whether each brief is a fair stand-in for its human page: it keeps the page's content and leaves out its design.

## What replaced the hand check

The original plan was a 50-brief hand check by the two partners. Instead, two independent Claude raters rate all 484 briefs, and Claude verifies their flags. That covers every brief instead of a sample. The partners decided this on 2026-11-16, after the first audit of the Llama briefs. The partner sheets (`rater_A.csv`, `rater_B.csv`), Claude's 50 ratings (`claude.csv`), and `sample.json` stay as a record of the abandoned hand check.

The raters are language models judging another language model's output. The report says so.

## How the audit works

1. Two raters each rate all 484 briefs on their own. Neither sees the other's ratings.
2. Every `y` needs evidence a script can check: for `made_up` and `leak`, the exact words from the brief; for `missing`, the exact part of the page text the brief leaves out. A checker rejects any quote that is not really there.
3. A flag both raters raise is kept. A flag only one rater raises is kept only if Claude, reading the page text, agrees.
4. The result is one row per brief, with each rater's flags, the kept flags, and the evidence.

The scripts are in `audit/`. Run them from the repo root. `AUDIT=v1` selects the first brief set; the default is `v2`.

| Script | What it does |
| --- | --- |
| `show.py START END` | Prints briefs with their page text for a rater. |
| `check.py FILE` | Checks a rater file: every brief rated once, and every quote really in the brief or page text. |
| `agreed.py`, `disagree.py START END` | Print the flags both raters raised, or only one raised, for verification. |
| `merge.py` | Combines both raters and the verdicts file into the audit CSV. |

`audit/v1_*` and `audit/v2_*` hold the rater files for the two Llama 3.1 8B brief sets. `audit/v3_*` holds them for the Opus 5.5 set. `audit/trial*` is the blind writer trial that chose Opus.

## Results

| Brief set | Writer | Failures (of 484) | Outcome |
| --- | --- | --- | --- |
| `briefs/design2code.jsonl` (v1) | Llama 3.1 8B | 98 | failed |
| `briefs/design2code_v2.jsonl` (v2) | Llama 3.1 8B, revised prompt | at least 85 (both raters agree) | failed; one-rater flags not verified |
| `briefs/design2code_v3.jsonl` (v3) | Claude Opus 5.5 (Claude Code agents) | 0 | **passed, frozen** |

After v2 failed, a blind trial on 30 hard pages compared four writers with the same prompt. Two raters who did not know the writer scored them: Opus 5.5 failed 0 of 30, Qwen2.5 14B and Gemma 3 12B 5 each, Llama 3.1 8B 18. Phi-4 crashed in Ollama 0.40.16. Run `python handcheck/audit/score_trial.py` to reproduce the scores.

v3 caveats for the report:

- The raters are Claude models judging a Claude writer. A check that uses no model found no number in any v3 brief that is not in its page text, apart from a date reformatted from "29/09/08" and two counts.
- The agents shared a scratch folder. One agent used another's helper script and wrote three replies into the wrong batch file. They were identical to the copies in the right file, so no brief changed.
- 17 pages first failed the word filter, all on ordinary uses of listed words ("inviting" as a verb, "double spacing" in an APA guide). They were retried with the same prompt, like the seed retries in `src/write_briefs.py`, and every page has a clean reply.
- Seven briefs keep a minor interface or emphasis word ("tabs", "featured", "slides"). Leaks do not fail a brief.

## How to rate

Read the page text (`source`), then the brief. Judge against the page text, because that is all the brief writer saw. Answer each question with `y` or `n`, and add a short note for every `y`.

| Column | Mark `y` when |
| --- | --- |
| `made_up` | The brief asks for content that is not in the page text, such as an FAQ, pricing, testimonials, or opening hours the page does not have. Promising content the page says is missing ("no properties found") counts, and so does describing a menu link as a section the page shows. |
| `missing` | A major part of the page is absent from the brief, such as a contact form, a product list, or the main article. On a page about one item (a post, product, record, or thread), the brief must name that item. Small text such as a copyright line or a single menu link does not count. |
| `leak` | The brief describes layout, visual style, mood, emphasis, or ease of use that is not in the page text, such as "large image", "highlight", "easy to navigate", "modern", or "clean design". Words from the page's own text, such as its name or slogan, do not count. A sentence from the page that the brief turns into an instruction ("should include a footer") does count. |
| `wrong_purpose` | The brief misstates what the page is or who it is for. A wrong `page_type` counts too, because it decides which pages are left out: a normal page labelled `"error or status notice"` would be dropped, and an error or status page with any other label would be kept. Start the note with `page type:` when the type is the problem. |

## Decision rule

A brief fails if it is `made_up` or `missing` after verification.

- 48 or fewer failures out of 484 (10%): the brief writer passes. Freeze the brief set and commit it.
- More than 48 failures: fix the prompt, rerun all 484, and audit them again.

## Which pages get AI versions

Only designed pages. These are left out of Part 0 on both sides, human and AI:

- every brief that fails the check, and
- every page the brief writer labels `"error or status notice"` (not found, access denied, closed, parked, no results, and so on). These are not designed pages, so there is nothing comparable to generate.

The report gives how many pages were left out for each reason. For v3, the `status_page` and `in_part0` columns of `briefs/design2code_v3_audit.csv` hold the result: 31 status pages left out and 0 failures, so 453 pages go into Part 0. Both raters flagged page 11 (a Sothink "giveaway is over" page that still offers two products with a coupon) as wrongly labelled a status page, so it stays in.
