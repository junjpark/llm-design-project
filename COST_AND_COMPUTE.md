# Cost and compute

What ran, on what, and what it cost, for the course's reproducibility rules: API models need the provider, model name, access date, decoding settings and estimated cost; local models need the exact revision, quantization, hardware and runtime. Written 2026-12-18 from the files named in each section.

## Models

| Model | Role | Exact version | Precision | Hardware | Runtime |
| --- | --- | --- | --- | --- | --- |
| `Qwen/Qwen2.5-Coder-3B-Instruct` | page generator | Hugging Face revision `488639f1ff808d1d3d0ba301aef8c11461451ec5` | float16, no quantization | Google Colab, NVIDIA T4 | vLLM 0.33.0 (`requirements-colab.txt`) |
| `google/gemma-3-4b-it` | page generator | Hugging Face revision `093f9f388b31de276ce2de164bdc2081324b9767` | bfloat16, no quantization | Google Colab, NVIDIA L4 | vLLM 0.33.0 |
| `facebook/dinov2-small` | layout embedding (`src/embed.py`) | Hugging Face revision `ed25f3a31f01632728cabb09d1542f84ab7b0056` | float32 | Apple M5 (MPS), 10 cores, 24 GB | torch 2.15.0, transformers 5.23.0 (`requirements.txt`) |
| `claude-sonnet-5-5` | page generator | Anthropic API, Message Batches | API default | Anthropic | `anthropic` SDK (`requirements.txt`) |
| `claude-opus-5-5` | brief writer (`src/api_briefs.py`) | Anthropic API, Message Batches | API default | Anthropic | `anthropic` SDK |

**How the revisions were found.** No config pins a revision (`configs/qwen_inst_v5.yaml`, `configs/gemma_it_v5.yaml`), so each run downloaded the repo's `main` branch at run time. The Hugging Face API (`/api/models/<name>`, checked 2026-12-18) gives the current `main` commit and its date:

- Qwen: `main` last changed 2025-01-12 (a README edit). The weights and config last changed in `89fe5444e8baf5736e70f528f1edcc79e6616ef6`, 2024-11-18.
- Gemma: `main` last changed 2025-03-21. The repo is gated, so its commit list needs a login. The copy cached on this Mac since 2026-11-16 has the same commit.
- DINOv2: `main` last changed 2023-09-06, and the cached copy has the same commit.

Every run in this project dates from 2026-11 or later, after each of these commits, so every run used these revisions. To pin them in a future run, pass `revision=` to the loader.

**Decoding settings.**

- Qwen and Gemma, default level: temperature 1.0, top_p 1.0 (the vLLM default), `max_tokens` 6000, engine seed 0, and a per-request seed from the batch and the page id (`src/generate.py`). The Study 3 sampling configs change one setting each: temperature 0.7 or 1.3, or top_p 0.80 or 0.95 (`configs/<model>_v5_temp07.yaml` and the others).
- Sonnet 5.5: API defaults. It takes no temperature and thinks adaptively at effort `high` by default. `max_tokens` 32000 (`configs/sonnet_v5.yaml`).
- Opus 5.5 briefs: API defaults, `max_tokens` 16000, at most 4 tries per brief (`src/api_briefs.py:21`).

## API cost

Prices were checked on 2026-12-18 against Anthropic's model table. Sonnet 5.5 costs $2 per million input tokens and $10 per million output tokens; Opus 5.5 costs $4 and $20. Every request went through the Message Batches API at half price ($1 and $5 for Sonnet, $2 and $10 for Opus), the constants in `src/generate_claude.py:38` and `src/api_briefs.py:22`. Output tokens include thinking.

Sonnet token counts come from `data/outputs/<folder>/batch*/pages.jsonl` (`input_tokens` and `tokens`, recorded for all 3,456 pages). Dates are the dates the page files were written.

| Folder | Use | Dates | Pages | Input tokens | Output tokens | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| `sonnet_v5` | Studies 1-3 default level | 2026-11-23 to 2026-12-14 | 1,198 | 1,172,184 | 5,008,779 | $26.22 |
| `sonnet_v5_nudge` | Study 3 | 2026-12-15 | 500 | 494,170 | 2,844,131 | $14.71 |
| `sonnet_v5_brainstorm` | Study 3 | 2026-12-15 | 500 | 509,670 | 4,213,423 | $21.58 |
| `sonnet_v5_wording1` | v5 prompt wording check | 2026-11-20 | 60 | 54,289 | 219,214 | $1.15 |
| `sonnet` | v4 round, not used by the current studies | 2026-11-17 | 1,198 | 1,144,008 | 4,180,894 | $22.05 |
| **Sonnet total** | | | 3,456 | 3,374,321 | 16,466,441 | **$85.71** |

The Opus brief run (2026-11-17) sent 581 requests: the 484 briefs plus retries over 4 rounds (`data/brief_prompts_api/raw/round01-04.jsonl`). It did not save token counts. At the script's own planning figure of about 1,700 input and 1,500 output tokens per request (`src/api_briefs.py:85`), it cost about **$11**. This is an estimate.

**Estimated total API spend: about $97**, inside the proposal's $100 budget. The account's billing page has the exact figure.

**Not in this total.** The blind broken-page ratings, the font-mood ratings and the coding work ran as Claude Code agents (Opus 5.5 and Sonnet 5.5) under a Claude Code subscription, not on the API. Their token use was not recorded.

## GPU compute

Qwen and Gemma ran on Google Colab with vLLM (`notebooks/part0_qwen.ipynb`, `notebooks/part0_gemma.ipynb`). The notebooks check the GPU type before they start: T4 for Qwen 3B (float16), L4 for Gemma (vLLM runs Gemma 3 only in bfloat16, which the T4 lacks).

| Model | Pages generated, retries included | Dates | GPU |
| --- | --- | --- | --- |
| Qwen2.5-Coder-3B-Instruct | 4,247 | 2026-11-23 to 2026-12-15 | T4 |
| Gemma 3 4B-it | 4,206 | 2026-11-23 to 2026-12-15 | L4 |

GPU time was not logged. The Qwen notebook plans about 1 to 2 hours per full batch of 449 pages on a T4, which puts Qwen at roughly 10 to 19 T4 hours. That is an estimate from the planning figure, not a measurement. No comparable figure exists for Gemma. The Colab account's compute-unit history has the actual use.

## Local compute

Everything after generation ran on one Mac (Apple M5, 10 cores, 24 GB):

- rendering every page in headless Chromium (Playwright 1.65.2, `src/render.py`);
- the DINOv2 layout embeddings on the MPS backend (`src/embed.py`);
- style extraction (`src/style.py`) and all scoring (`src/score.py`, `src/score23.py`).

These steps were not timed. None needs a GPU, and the scoring runs take minutes each.
