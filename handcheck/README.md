# Brief hand check

This check tests whether each brief is a fair stand-in for its human page: it keeps the page's content and leaves out its design. The rules below were fixed before any brief was read.

## Sample

`python -m src.sample_handcheck` draws 50 briefs from `briefs/design2code.jsonl` at random with seed 4901, from all 484 briefs whatever their status. It writes three rating sheets:

| Sheet | Items | Rater |
| --- | --- | --- |
| `rater_A.csv` | 1 to 30 | Partner A |
| `rater_B.csv` | 21 to 50 | Partner B |
| `claude.csv` | 1 to 50 | Claude, a third rater reported separately |

Items 21 to 30 appear on both partner sheets, so 10 briefs get two human ratings. Do not look at another rater's sheet until yours is done.

## How to rate

Read the page text (`source`), then the brief (`purpose`, `content`, `brief`). The PNG screenshot in `data/design2code/<id>.png` can help you read the page, but judge against the page text, because that is all the brief writer saw. Answer each question with `y` or `n`, and add a short note for every `y`.

| Column | Mark `y` when |
| --- | --- |
| `made_up` | The brief asks for content that is not in the page text, such as an FAQ, pricing, testimonials, or opening hours the page does not have. |
| `missing` | A major part of the page is absent from the brief, such as a contact form, a product list, or the main article. Small text such as a copyright line or a single menu link does not count. |
| `leak` | The brief describes layout, visual style, mood, or emphasis that is not in the page text, such as "large image", "displayed prominently", "modern", or "clean design". Words from the page's own text, such as its name or slogan, do not count. |
| `wrong_purpose` | The brief misstates what the site is or who it is for. |

## Decision rule

`python -m src.score_handcheck` combines the partner sheets. On the 10 shared items, a brief counts as a failure if either partner marked it `y`. A brief fails the check if it is `made_up` or `missing`.

- 5 or fewer failures out of 50: Llama 3.1 8B passes. Freeze `briefs/design2code.jsonl` and commit it.
- More than 5 failures: run Mistral Small on the same 50 pages, rate those briefs the same way, and use the model with fewer failures for all 484.

Claude's ratings do not count toward the decision. They are reported next to the partner ratings as a third opinion, with agreement on all 50.
