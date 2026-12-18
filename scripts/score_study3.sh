#!/bin/zsh
# Study 3 tables: one design run (9 sets) and one run per sampling lever (6 sets each), per style track.
# usage: scripts/score_study3.sh OUT_DIR track [track...]   (track = vectors file stem: embeddings color color_roles interaction decoration typography)
# Writes OUT_DIR/design_<track>.txt and OUT_DIR/sampling_{temp,topp}_<track>.txt. Run from the repo root.
O=$1; shift; mkdir -p $O
C="--ids briefs/study23_ids.txt --human data/renders/human --human-broken data/renders/v4_blind_rest/broken_449_human_qwen.json --broken data/renders/study2_default_broken.json"
for t in "$@"; do
.venv/bin/python -m src.score23 ${=C} --broken data/renders/study3_design_sonnet_blind/broken.json --broken data/renders/study3_design_qwen_blind/broken.json --broken data/renders/study3_design_gemma_blind/broken.json \
 --set sonnet_none=sonnet_v5:sonnet --set sonnet_nudge=sonnet_v5_nudge:sonnet_nudge --set sonnet_brainstorm=sonnet_v5_brainstorm:sonnet_brainstorm \
 --set qwen_none=qwen_inst_v5:qwen --set qwen_nudge=qwen_inst_v5_nudge:qwen_nudge --set qwen_brainstorm=qwen_inst_v5_brainstorm:qwen_brainstorm \
 --set gemma_none=gemma_it_v5:gemma --set gemma_nudge=gemma_it_v5_nudge:gemma_nudge --set gemma_brainstorm=gemma_it_v5_brainstorm:gemma_brainstorm \
 --compare sonnet_none,sonnet_nudge --compare sonnet_none,sonnet_brainstorm --compare qwen_none,qwen_nudge --compare qwen_none,qwen_brainstorm --compare gemma_none,gemma_nudge --compare gemma_none,gemma_brainstorm \
 --vectors $t.npz > $O/design_$t.txt 2>&1 &
for lever in temp topp; do
 if [[ $lever == temp ]]; then L1=temp07; L2=temp13; else L1=topp080; L2=topp095; fi
 S=""
 for m in qwen:qwen_inst_v5 gemma:gemma_it_v5; do n=${m%%:*}; st=${m#*:}
  S="$S --set ${n}_none=$st:$n --set ${n}_$L1=${st}_$L1:${st}_$L1 --set ${n}_$L2=${st}_$L2:${st}_$L2 --compare ${n}_none,${n}_$L1 --compare ${n}_none,${n}_$L2"
 done
 .venv/bin/python -m src.score23 ${=C} --broken data/renders/study3_sampling_final_broken.json ${=S} --vectors $t.npz > $O/sampling_${lever}_$t.txt 2>&1 &
done
done
wait
