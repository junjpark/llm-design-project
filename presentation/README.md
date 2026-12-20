# Project video: script and slides

| File | What it is |
| --- | --- |
| `script.md` | The 3–5 minute video script, split between Julie and Junyoung, one section per slide |
| `slides.pptx` | The 13 slides for presenting (Keynote or PowerPoint): one 1920×1080 picture per slide, with each slide's script lines in the speaker notes |
| `slides.pdf` | The same 13 slides as a PDF |
| `slides/` | The deck's source: `deck.json` (slide order), `deck.css` (shared styles) and one HTML file per slide, with each slide's lines in its `<aside>` speaker notes |

The live, editable deck is a Claude slides artifact. In the slide HTML, the five figure images are referenced by
their uploaded ids (`/_blob/...`). They are the paper's figures, exported from these PDFs:

| Slide | Figure |
| --- | --- |
| Study 1 | `results/study1/study1_examples.pdf` |
| Study 2 | `results/study2/study2_results.pdf` |
| Study 2 examples | `results/study2/study2_examples_two.pdf` |
| Study 3 | `results/study3/study3_results.pdf` |
| Study 3 examples | `results/study3/study3_samples_sonnet.pdf` |

The title slide's model logos are in `slides/logos/` (`claude-color.svg`, `qwen-color.svg`, `gemma-color.svg`), from
LobeHub's icon set (`@lobehub/icons-static-svg` 1.107.0 on npm, MIT license), downloaded 2026-12-20. The logos are
trademarks of Anthropic, Alibaba Cloud and Google, and are used only to name the models we tested.
