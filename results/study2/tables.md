# Study 2 results

Made by `scripts/score_study2.sh` and `scripts/study2_tables.py` from the `study2_<track>.txt` files in this folder.
Briefs: `briefs/study23_ids.txt` (100), 5 samples per model. Broken rule: `quality/study23_broken_rule.md`.
Pages: Sonnet 5.5 489 ok of 500 (11 rated broken), Qwen2.5-Coder-3B 311 ok of 500 (189 rated broken), Gemma 3 4B 424 ok of 500 (76 rated broken).

CS = content sensitivity = (W - A) / (1 - A): 1 means pages change fully with the brief, 0 means they look as alike
across briefs as within one. Vendi % of human uses one random page per brief (mean of 200 draws). Brackets are 95%
intervals: bootstrap over briefs for CS, half-samples for Vendi.

## Broken-free (main)

W, A and CS on 87 briefs; Vendi on 83 briefs.

### Content sensitivity and Vendi % of human

| Track | CS Sonnet 5.5 | CS Gemma 3 4B | CS Qwen2.5-Coder-3B | Vendi % Sonnet 5.5 | Vendi % Gemma 3 4B | Vendi % Qwen2.5-Coder-3B |
|---|---|---|---|---|---|---|
| Layout | 0.754 [0.721, 0.788] | 0.563 [0.511, 0.610] | 0.294 [0.224, 0.363] | 91.8 [85.8, 97.4] | 88.8 [82.2, 94.8] | 95.0 [87.5, 101.6] |
| Color | 0.724 [0.656, 0.786] | 0.531 [0.443, 0.621] | 0.083 [0.009, 0.155] | 87.9 [61.9, 109.3] | 50.4 [31.4, 64.7] | 53.5 [33.7, 69.3] |
| Color roles | 0.580 [0.529, 0.628] | 0.489 [0.441, 0.540] | 0.188 [0.119, 0.258] | 85.0 [66.9, 101.6] | 44.0 [35.1, 51.4] | 45.5 [35.7, 54.0] |
| Typography | 0.692 [0.646, 0.738] | 0.608 [0.525, 0.684] | 0.133 [0.042, 0.228] | 82.4 [74.7, 89.9] | 48.2 [43.9, 52.2] | 52.8 [46.7, 58.2] |
| Interaction | 0.644 [0.556, 0.725] | 0.257 [0.146, 0.369] | 0.082 [-0.023, 0.187] | 67.3 [56.4, 76.8] | 53.9 [44.5, 61.6] | 60.8 [49.9, 69.9] |
| Decoration | 0.722 [0.673, 0.768] | 0.580 [0.502, 0.654] | 0.201 [0.091, 0.305] | 96.9 [91.8, 101.1] | 102.5 [96.1, 108.5] | 100.5 [93.0, 106.4] |

### W (same brief) and A (different briefs)

| Track | W Sonnet 5.5 | A Sonnet 5.5 | W Gemma 3 4B | A Gemma 3 4B | W Qwen2.5-Coder-3B | A Qwen2.5-Coder-3B |
|---|---|---|---|---|---|---|
| Layout | 0.980 | 0.918 | 0.967 | 0.925 | 0.935 | 0.908 |
| Color | 0.875 | 0.546 | 0.871 | 0.725 | 0.736 | 0.712 |
| Color roles | 0.792 | 0.504 | 0.795 | 0.600 | 0.664 | 0.586 |
| Typography | 0.952 | 0.845 | 0.975 | 0.936 | 0.929 | 0.919 |
| Interaction | 0.929 | 0.800 | 0.908 | 0.876 | 0.852 | 0.839 |
| Decoration | 0.989 | 0.962 | 0.976 | 0.944 | 0.960 | 0.950 |

### Differences between models (first model minus second)

| Track | Pair | CS diff [95%] | Interval clear of 0 | Vendi % diff [95%] | Interval clear of 0 |
|---|---|---|---|---|---|
| Layout | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.460 [-0.523, -0.398] | yes | +3.3 [-3.6, +10.1] | no |
| Layout | Gemma 3 4B - Sonnet 5.5 | -0.191 [-0.243, -0.144] | yes | -3.0 [-9.7, +3.7] | no |
| Layout | Qwen2.5-Coder-3B - Gemma 3 4B | -0.269 [-0.336, -0.205] | yes | +6.2 [-0.9, +12.7] | no |
| Color | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.641 [-0.736, -0.549] | yes | -34.4 [-53.1, -14.0] | yes |
| Color | Gemma 3 4B - Sonnet 5.5 | -0.193 [-0.287, -0.108] | yes | -37.5 [-54.4, -18.7] | yes |
| Color | Qwen2.5-Coder-3B - Gemma 3 4B | -0.448 [-0.559, -0.344] | yes | +3.1 [-12.8, +18.6] | no |
| Color roles | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.392 [-0.475, -0.304] | yes | -39.5 [-54.9, -23.2] | yes |
| Color roles | Gemma 3 4B - Sonnet 5.5 | -0.091 [-0.151, -0.031] | yes | -41.0 [-55.1, -25.8] | yes |
| Color roles | Qwen2.5-Coder-3B - Gemma 3 4B | -0.301 [-0.379, -0.226] | yes | +1.5 [-7.9, +10.6] | no |
| Typography | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.559 [-0.654, -0.465] | yes | -29.6 [-36.3, -22.7] | yes |
| Typography | Gemma 3 4B - Sonnet 5.5 | -0.085 [-0.167, -0.008] | yes | -34.1 [-40.4, -28.1] | yes |
| Typography | Qwen2.5-Coder-3B - Gemma 3 4B | -0.474 [-0.582, -0.360] | yes | +4.6 [-0.8, +9.4] | no |
| Interaction | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.561 [-0.690, -0.429] | yes | -6.5 [-17.3, +4.2] | no |
| Interaction | Gemma 3 4B - Sonnet 5.5 | -0.387 [-0.522, -0.241] | yes | -13.4 [-23.7, -3.5] | yes |
| Interaction | Qwen2.5-Coder-3B - Gemma 3 4B | -0.174 [-0.335, -0.025] | yes | +6.9 [-3.6, +16.7] | no |
| Decoration | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.521 [-0.628, -0.416] | yes | +3.6 [-2.2, +8.8] | no |
| Decoration | Gemma 3 4B - Sonnet 5.5 | -0.142 [-0.225, -0.063] | yes | +5.6 [+0.5, +10.8] | yes |
| Decoration | Qwen2.5-Coder-3B - Gemma 3 4B | -0.379 [-0.482, -0.278] | yes | -2.0 [-8.9, +4.1] | no |

## All pages

W, A and CS on 100 briefs; Vendi on 100 briefs.

### Content sensitivity and Vendi % of human

| Track | CS Sonnet 5.5 | CS Gemma 3 4B | CS Qwen2.5-Coder-3B | Vendi % Sonnet 5.5 | Vendi % Gemma 3 4B | Vendi % Qwen2.5-Coder-3B |
|---|---|---|---|---|---|---|
| Layout | 0.759 [0.728, 0.789] | 0.525 [0.475, 0.573] | 0.219 [0.162, 0.270] | 91.2 [85.6, 96.6] | 90.5 [84.5, 96.4] | 99.7 [91.8, 107.2] |
| Color | 0.737 [0.681, 0.788] | 0.532 [0.464, 0.600] | 0.077 [0.035, 0.120] | 93.9 [67.1, 116.3] | 58.3 [39.2, 74.3] | 67.2 [43.3, 86.6] |
| Color roles | 0.580 [0.535, 0.629] | 0.488 [0.440, 0.533] | 0.203 [0.158, 0.245] | 87.8 [70.3, 102.9] | 43.7 [36.2, 50.5] | 44.6 [35.3, 52.6] |
| Typography | 0.702 [0.659, 0.743] | 0.590 [0.517, 0.656] | 0.149 [0.089, 0.209] | 83.0 [76.2, 89.7] | 48.3 [44.5, 51.8] | 52.4 [46.8, 57.1] |
| Interaction | 0.634 [0.551, 0.711] | 0.239 [0.166, 0.315] | 0.061 [0.007, 0.124] | 70.4 [60.1, 79.1] | 54.8 [45.9, 62.4] | 63.0 [52.1, 72.2] |
| Decoration | 0.742 [0.697, 0.792] | 0.566 [0.495, 0.633] | 0.179 [0.104, 0.258] | 96.6 [92.4, 100.5] | 102.4 [96.6, 107.8] | 100.7 [94.4, 106.5] |

### W (same brief) and A (different briefs)

| Track | W Sonnet 5.5 | A Sonnet 5.5 | W Gemma 3 4B | A Gemma 3 4B | W Qwen2.5-Coder-3B | A Qwen2.5-Coder-3B |
|---|---|---|---|---|---|---|
| Layout | 0.980 | 0.917 | 0.959 | 0.914 | 0.920 | 0.898 |
| Color | 0.880 | 0.543 | 0.860 | 0.701 | 0.701 | 0.676 |
| Color roles | 0.791 | 0.503 | 0.795 | 0.599 | 0.669 | 0.585 |
| Typography | 0.954 | 0.844 | 0.974 | 0.937 | 0.932 | 0.920 |
| Interaction | 0.925 | 0.795 | 0.907 | 0.878 | 0.843 | 0.833 |
| Decoration | 0.990 | 0.961 | 0.975 | 0.943 | 0.958 | 0.949 |

### Differences between models (first model minus second)

| Track | Pair | CS diff [95%] | Interval clear of 0 | Vendi % diff [95%] | Interval clear of 0 |
|---|---|---|---|---|---|
| Layout | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.541 [-0.591, -0.497] | yes | +8.5 [+1.1, +16.1] | yes |
| Layout | Gemma 3 4B - Sonnet 5.5 | -0.234 [-0.285, -0.184] | yes | -0.7 [-6.7, +5.6] | no |
| Layout | Qwen2.5-Coder-3B - Gemma 3 4B | -0.307 [-0.368, -0.249] | yes | +9.2 [+1.6, +16.6] | yes |
| Color | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.660 [-0.728, -0.591] | yes | -26.7 [-48.1, -3.9] | yes |
| Color | Gemma 3 4B - Sonnet 5.5 | -0.205 [-0.283, -0.133] | yes | -35.6 [-54.1, -15.7] | yes |
| Color | Qwen2.5-Coder-3B - Gemma 3 4B | -0.455 [-0.535, -0.381] | yes | +8.9 [-9.9, +27.3] | no |
| Color roles | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.376 [-0.447, -0.311] | yes | -43.2 [-58.0, -26.5] | yes |
| Color roles | Gemma 3 4B - Sonnet 5.5 | -0.092 [-0.149, -0.039] | yes | -44.1 [-57.6, -28.9] | yes |
| Color roles | Qwen2.5-Coder-3B - Gemma 3 4B | -0.284 [-0.334, -0.231] | yes | +0.9 [-8.0, +9.2] | no |
| Typography | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.553 [-0.619, -0.489] | yes | -30.7 [-37.4, -24.2] | yes |
| Typography | Gemma 3 4B - Sonnet 5.5 | -0.111 [-0.186, -0.043] | yes | -34.7 [-40.0, -29.2] | yes |
| Typography | Qwen2.5-Coder-3B - Gemma 3 4B | -0.442 [-0.513, -0.364] | yes | +4.0 [-0.9, +8.5] | no |
| Interaction | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.573 [-0.670, -0.472] | yes | -7.4 [-18.2, +2.7] | no |
| Interaction | Gemma 3 4B - Sonnet 5.5 | -0.396 [-0.507, -0.277] | yes | -15.5 [-25.4, -6.1] | yes |
| Interaction | Qwen2.5-Coder-3B - Gemma 3 4B | -0.178 [-0.268, -0.085] | yes | +8.2 [-2.0, +17.9] | no |
| Decoration | Qwen2.5-Coder-3B - Sonnet 5.5 | -0.563 [-0.639, -0.491] | yes | +4.1 [-1.6, +9.3] | no |
| Decoration | Gemma 3 4B - Sonnet 5.5 | -0.177 [-0.256, -0.100] | yes | +5.8 [+1.1, +10.3] | yes |
| Decoration | Qwen2.5-Coder-3B - Gemma 3 4B | -0.387 [-0.461, -0.316] | yes | -1.7 [-7.7, +4.0] | no |

