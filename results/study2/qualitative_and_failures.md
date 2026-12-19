# Study 2: qualitative example and failure case (draft text for the paper)

Figures in this folder, both made by scripts that draw at random with a fixed seed, so no example is picked by eye:

| File | Script | What it shows |
| --- | --- | --- |
| `study2_examples.pdf` | `scripts/study2_examples.py results/study2/study2_examples.pdf` (seed 0) | 2 briefs: the human page, then samples 1-3 from each model |
| `study2_examples_two.pdf` | `scripts/study2_examples.py results/study2/study2_examples_two.pdf --ids 1679,3107 --samples 3 --crop 640 --width 5.4` | the paper's Figure 2b: the same 2 briefs, top 640 px of each page |
| `study2_failures.pdf` | `scripts/study2_failures.py results/study2/study2_failures.pdf` (seed 0) | 3 Qwen pages rated broken, with the raters' criteria |

Both scripts render only the pages they show, into `data/renders/study2_examples/` and `data/renders/study2_failures/`
(gitignored), with the same renderer as every scored page (`src/render.py`).

## Qualitative example

**How the briefs were chosen.** Only 16 of the 100 briefs have every page in the figure ok: the human page and samples
1-3 of all three models, each an original page (no retry), not rated broken, rendered ok. Qwen's broken pages cause most
of the loss. Seed 0 drew brief 1679 (a wiki-style page about a mathematician: a list of writings and related entries)
and brief 3107 (an art blog post with a reader comment thread).

**What the figure shows** (checked against the rendered screenshots):

- **Sonnet 5.5** gives each brief its own look. For brief 1679 all three samples are wiki-style pages with a navigation
  sidebar. For brief 3107 all three use a cream background, a script-style title and a centered card with the comments
  below. Its pages agree within a brief and differ across briefs: high W, lower A, so high content sensitivity.
- **Gemma 3 4B** and **Qwen2.5-Coder-3B** make plain white or light-gray pages with small text for both briefs. The
  samples change in small ways (a header bar, a link color), but the art blog does not look different from the wiki
  page. Their pages are about as alike across briefs as within one: A close to W, so low content sensitivity.

**Draft paragraph.**

> Figure X shows two briefs drawn at random from those where every page shown rendered without a defect. Sonnet's three
> samples for the art blog share a cream background, script heading and centered card, while its three samples for the
> wiki page share a sidebar layout: the design follows the content. Gemma's and Qwen's samples are plain light pages for
> both briefs, so a reader could not tell the art blog from the wiki page by its look. This matches Table Y, where
> Sonnet's content sensitivity on color is 0.72 against 0.53 for Gemma and 0.08 for Qwen.

Caveat for the caption or limitations: the 16 eligible briefs are those where Qwen made three working pages in a row, so
they may be easier briefs than average.

## Failure case

**Numbers** (`study2_default_broken.json`, the 100 briefs x 5 samples; criteria from both raters, a page can have several):

| Model | Rated broken (of 500) | Main criteria |
| --- | --- | --- |
| Sonnet 5.5 | 11 (2%) | overlap or cut off 7, empty area 2, section missing 2 |
| Gemma 3 4B | 76 (15%) | overlap or cut off 64, image blown past its slot 36, section missing 9 |
| Qwen2.5-Coder-3B | 189 (38%) | overlap or cut off 155, image blown past its slot 90, section missing 33, promises missing content 9, empty area 8, unstyled HTML 4 |

What follows from it:

1. **Qwen loses data.** Only 15 of 100 briefs have all five Qwen pages ok, and 3 have none
   (`quality/study23_broken_rule.md`). That is why broken-free W and A use 87 briefs and Vendi 83, not 100.
2. **Some Qwen results cannot be told apart from "no link to content".** Its interaction content sensitivity is 0.08
   [-0.02, 0.19], an interval that includes 0, and color is 0.08 [0.01, 0.15], barely above it.
3. **The main finding does not depend on dropping broken pages.** With all pages kept, the order is still Sonnet >
   Gemma > Qwen on every track, and all 18 differences in content sensitivity still have intervals clear of 0
   (`tables.md`, "All pages").

**The three drawn examples** (`study2_failures.pdf`, seed 0 from the 185 broken Qwen pages that are originals):

- brief 3367, sample 3: the green footer bar sits over the end of the "Contact Us" text (overlap or cut off);
- brief 8150, sample 3: the image placeholder fills most of the page width and height (image blown past its slot);
- brief 14923, sample 1: the "Links" list floats right and leaves a large empty block beside it (empty area).

**Draft paragraph.**

> The small open models often produce pages with layout defects. Two blind raters marked 38% of Qwen's Study 2 pages as
> broken, against 15% for Gemma and 2% for Sonnet, most often for blocks that overlap or run off the page and for images
> drawn far larger than their slot (Figure Z). Dropping these pages shrinks the brief set from 100 to 87 for content
> sensitivity, and leaves Qwen's interaction content sensitivity indistinguishable from zero. The ranking of the models
> does not depend on the drop: it is the same, with every difference clear of zero, when broken pages are kept.

## LaTeX for the figures

```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{study2_examples.pdf}
  \caption{Two Study 2 briefs drawn at random (seed 0) from the 16 where every page shown is ok: the human page, then
  samples 1--3 from each model (top 1280$\times$1280 px of each page).}
  \label{fig:study2-examples}
\end{figure*}

\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{study2_failures.pdf}
  \caption{Three Qwen pages rated broken, drawn at random (seed 0), with the raters' criteria.}
  \label{fig:study2-failures}
\end{figure}
```
