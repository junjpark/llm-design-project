#!/bin/zsh
# Study 2 tables: Sonnet, Qwen and Gemma (v5 pages, 100 briefs x 5 samples) against human, per style track.
# usage: scripts/score_study2.sh OUT_DIR track [track...]   (track = vectors file stem: embeddings color color_roles typography interaction decoration)
# Writes OUT_DIR/study2_<track>.txt, then OUT_DIR/tables.md and OUT_DIR/tables.tex (scripts/study2_tables.py)
# and the figure OUT_DIR/study2_results.pdf (scripts/study2_figure.py, needs matplotlib). Run from the repo root.
O=$1; shift; mkdir -p $O
C="--ids briefs/study23_ids.txt --human data/renders/human --human-broken data/renders/v4_blind_rest/broken_449_human_qwen.json --broken data/renders/study2_default_broken.json"
S="--set sonnet=sonnet_v5:sonnet --set qwen=qwen_inst_v5:qwen --set gemma=gemma_it_v5:gemma --compare sonnet,qwen --compare sonnet,gemma --compare gemma,qwen"
for t in "$@"; do
 .venv/bin/python -m src.score23 ${=C} ${=S} --vectors $t.npz > $O/study2_$t.txt 2>&1 &
done
wait
.venv/bin/python scripts/study2_tables.py $O md > $O/tables.md
.venv/bin/python scripts/study2_tables.py $O tex > $O/tables.tex
.venv/bin/python scripts/study2_figure.py $O $O/study2_results.pdf
