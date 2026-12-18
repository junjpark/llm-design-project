#!/bin/zsh
# Study 1 tables: human vs Sonnet, Qwen and Gemma (v5 pages) on the 449 briefs, batches 1 and 2, all pages and broken-free.
# usage: scripts/score_study1.sh OUT_DIR track [track...]   (track = vectors file stem: embeddings color color_roles typography interaction decoration)
# Writes OUT_DIR/b<batch>_<track>_{all,brokenfree}.txt and OUT_DIR/tables.md. Run from the repo root.
O=$1; shift; mkdir -p $O
.venv/bin/python scripts/study1_exclude.py $O || exit 1
ids=$(paste -sd, briefs/study1_ids.txt)
for b in 1 2; do
 for t in "$@"; do
  # color: sigma fixed at the median pair distance of the 449 human pages, so both modes share one scale
  sig=(); [[ $t == color ]] && sig=(--sigma 15.9799)
  sets=(--set human=data/renders/human --set sonnet=data/renders/sonnet_v5_batch$b --set qwen=data/renders/qwen_inst_v5_batch$b --set gemma=data/renders/gemma_it_v5_batch$b)
  { .venv/bin/python -m src.score $sets --ids $ids --vectors $t.npz --boot 2000 $sig > $O/b${b}_${t}_all.txt 2>&1
    .venv/bin/python -m src.score $sets --ids $ids --vectors $t.npz --boot 2000 $sig --exclude $O/study1_exclude_b$b.json > $O/b${b}_${t}_brokenfree.txt 2>&1 } &
 done
done
wait
.venv/bin/python scripts/study1_tables.py $O > $O/tables.md
