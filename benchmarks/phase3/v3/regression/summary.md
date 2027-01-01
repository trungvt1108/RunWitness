# Synthetic execution study

Each investigation gets one decision. Recall includes abstained positives in the denominator. Abstained cases are separate from TN and FN. A dash or 0/0 indicates no eligible cases. Earlier methods are execution proxies. Results do not estimate real-world prevalence.

Cases with unexpected CLI behavior across all tasks and splits — **0**. See [failures](failures.json), [per-case measurements](raw.jsonl.gz), [environment](environment.json), [metrics](metrics.json) and [protocol](../../docs/research/experimental-protocol.md).

## Holdout

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 540 | 201 | 76 | 144 | 119 | 0 / 0 | 58.26% | 62.81% | 60.45% | 100.00% | 68/180 |
| B1 / A0 | 540 | 183 | 90 | 130 | 137 | 0 / 0 | 58.47% | 57.19% | 57.82% | 100.00% | 125/180 |
| B2 / A1 | 540 | 255 | 83 | 137 | 65 | 0 / 0 | 65.05% | 79.69% | 71.63% | 100.00% | 125/180 |
| Download | 540 | 255 | 140 | 80 | 65 | 0 / 0 | 76.12% | 79.69% | 77.86% | 100.00% | 125/180 |
| A2 | 540 | 255 | 151 | 69 | 65 | 0 / 0 | 78.70% | 79.69% | 79.19% | 100.00% | 125/180 |
| A3 | 540 | 255 | 200 | 20 | 65 | 0 / 0 | 92.73% | 79.69% | 85.71% | 100.00% | 125/180 |
| A4 | 540 | 255 | 140 | 20 | 0 | 65 / 60 | 92.73% | 79.69% | 85.71% | 76.85% | 0/180 |
| B5 / A5 | 540 | 215 | 140 | 0 | 0 | 105 / 80 | 100.00% | 67.19% | 80.37% | 65.74% | 0/180 |

### B5 by visibility

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 300 | 160 | 140 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| partial | 124 | 55 | 0 | 0 | 0 | 10 / 59 | 100.00% | 84.62% | 91.67% | 44.35% | 0/124 |
| unobservable | 56 | 0 | 0 | 0 | 0 | 55 / 1 | — | 0.00% | — | 0.00% | 0/56 |
| conflicting | 60 | 0 | 0 | 0 | 0 | 40 / 20 | — | 0.00% | — | 0.00% | 0/0 |

### Evidence and verification

| Measure | Count | Proportion and 95% Wilson interval |
|---|---:|---:|
| investigation complete | 300/540 | 55.56% [51.34%, 59.69%] |
| inconclusive | 125/540 | 23.15% [19.79%, 26.89%] |
| linked observable executions | 1041/1041 | 100.00% [99.63%, 100.00%] |
| gaps identified | 180/180 | 100.00% [97.91%, 100.00%] |
| missing attempts identified | 15/15 | 100.00% [79.61%, 100.00%] |
| conflicts identified | 60/60 | 100.00% [93.98%, 100.00%] |
| intact | 600/600 | 100.00% [99.36%, 100.00%] |
| identical | 600/600 | 100.00% [99.36%, 100.00%] |
| trusted changes | 60/60 | 100.00% [93.98%, 100.00%] |
| paired accuracy | 120/120 | 100.00% [96.90%, 100.00%] |
| self check rehashed | 12/12 | 100.00% [75.75%, 100.00%] |

Projected bundles occupied 59,208,655 bytes for 8,044,822 input bytes in the execution task. There were 0 unexpected execution links and 0 API requests recorded by the CLI.

In 0 fully supplied cases, cancelled jobs were the only reason for a scope gap. The generator knows the terminal schedule. The CLI conservatively flags unfinished jobs, even with timestamps. These deviations remain in the failure list.

Fully observable B5 precision was 100.00% [97.66%, 100.00%] and recall was 100.00% [97.66%, 100.00%].

## Pooled

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 900 | 332 | 127 | 243 | 198 | 0 / 0 | 57.74% | 62.64% | 60.09% | 100.00% | 109/300 |
| B1 / A0 | 900 | 285 | 170 | 200 | 245 | 0 / 0 | 58.76% | 53.77% | 56.16% | 100.00% | 228/300 |
| B2 / A1 | 900 | 404 | 156 | 214 | 126 | 0 / 0 | 65.37% | 76.23% | 70.38% | 100.00% | 228/300 |
| Download | 900 | 404 | 236 | 134 | 126 | 0 / 0 | 75.09% | 76.23% | 75.66% | 100.00% | 228/300 |
| A2 | 900 | 404 | 276 | 94 | 126 | 0 / 0 | 81.12% | 76.23% | 78.60% | 100.00% | 228/300 |
| A3 | 900 | 404 | 336 | 34 | 126 | 0 / 0 | 92.24% | 76.23% | 83.47% | 100.00% | 228/300 |
| A4 | 900 | 404 | 234 | 34 | 0 | 126 / 102 | 92.24% | 76.23% | 83.47% | 74.67% | 0/300 |
| B5 / A5 | 900 | 338 | 234 | 0 | 0 | 192 / 136 | 100.00% | 63.77% | 77.88% | 63.56% | 0/300 |

### B5 by visibility

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 500 | 266 | 234 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| partial | 199 | 72 | 0 | 0 | 0 | 33 / 94 | 100.00% | 68.57% | 81.36% | 36.18% | 0/199 |
| unobservable | 101 | 0 | 0 | 0 | 0 | 93 / 8 | — | 0.00% | — | 0.00% | 0/101 |
| conflicting | 100 | 0 | 0 | 0 | 0 | 66 / 34 | — | 0.00% | — | 0.00% | 0/0 |

### Evidence and verification

| Measure | Count | Proportion and 95% Wilson interval |
|---|---:|---:|
| investigation complete | 500/900 | 55.56% [52.29%, 58.77%] |
| inconclusive | 228/900 | 25.33% [22.60%, 28.28%] |
| linked observable executions | 1253/1253 | 100.00% [99.69%, 100.00%] |
| gaps identified | 300/300 | 100.00% [98.74%, 100.00%] |
| missing attempts identified | 25/25 | 100.00% [86.68%, 100.00%] |
| conflicts identified | 100/100 | 100.00% [96.30%, 100.00%] |
| intact | 1000/1000 | 100.00% [99.62%, 100.00%] |
| identical | 1000/1000 | 100.00% [99.62%, 100.00%] |
| trusted changes | 100/100 | 100.00% [96.30%, 100.00%] |
| paired accuracy | 200/200 | 100.00% [98.12%, 100.00%] |
| self check rehashed | 20/20 | 100.00% [83.89%, 100.00%] |

Projected bundles occupied 78,570,541 bytes for 10,267,423 input bytes in the execution task. There were 0 unexpected execution links and 0 API requests recorded by the CLI.

In 0 fully supplied cases, cancelled jobs were the only reason for a scope gap. The generator knows the terminal schedule. The CLI conservatively flags unfinished jobs, even with timestamps. These deviations remain in the failure list.

Fully observable B5 precision was 100.00% [98.58%, 100.00%] and recall was 100.00% [98.58%, 100.00%].

### B5 by scenario

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 100 | 0 | 100 | 0 | 0 | 0 / 0 | — | — | — | 100.00% | 0/0 |
| execution | 100 | 100 | 0 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| skipped | 100 | 0 | 100 | 0 | 0 | 0 / 0 | — | — | — | 100.00% | 0/0 |
| partial_rerun | 100 | 100 | 0 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| multiple_attempts | 100 | 66 | 34 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| missing | 100 | 20 | 0 | 0 | 0 | 46 / 34 | 100.00% | 30.30% | 46.51% | 20.00% | 0/100 |
| expired | 100 | 26 | 0 | 0 | 0 | 40 / 34 | 100.00% | 39.39% | 56.52% | 26.00% | 0/100 |
| denied | 100 | 26 | 0 | 0 | 0 | 40 / 34 | 100.00% | 39.39% | 56.52% | 26.00% | 0/100 |
| conflict | 100 | 0 | 0 | 0 | 0 | 66 / 34 | — | 0.00% | — | 0.00% | 0/0 |

### Wall time and memory by method

| Method | Total ms | Median µs per case | Cases/s | Peak bytes |
|---|---:|---:|---:|---:|
| B0 | 11.08 | 11.60 | 81203.25 | 2071 |
| B1 / A0 | 7.35 | 7.20 | 122427.33 | 2174 |
| B2 / A1 | 6.00 | 5.60 | 149982.50 | 2174 |
| Download | 12.67 | 11.20 | 71038.42 | 5656 |
| A2 | 8.25 | 7.30 | 109146.47 | 2174 |
| A3 | 44.81 | 40.85 | 20085.52 | 6750 |
| A4 | 43.48 | 39.40 | 20699.93 | 6750 |
| B5 / A5 | 124916.37 | 92506.45 | 7.20 | 16486400 |

Python methods use the median of three in-memory runs and peak traced allocations. B5 includes two subprocesses, import and trusted verification, and reports the higher peak Windows working set. Memory and runtime across languages are not directly comparable. The separate replay is excluded from this timing.

Latest-only search missed 100/100 positive partial reruns. All-log search missed 0/100. The download proxy flagged 100/100 skipped cases. These challenge strata deliberately create those conditions.

## Validation

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 180 | 55 | 26 | 49 | 50 | 0 / 0 | 52.88% | 52.38% | 52.63% | 100.00% | 27/60 |
| B1 / A0 | 180 | 59 | 37 | 38 | 46 | 0 / 0 | 60.82% | 56.19% | 58.42% | 100.00% | 43/60 |
| B2 / A1 | 180 | 83 | 34 | 41 | 22 | 0 / 0 | 66.94% | 79.05% | 72.49% | 100.00% | 43/60 |
| Download | 180 | 83 | 48 | 27 | 22 | 0 / 0 | 75.45% | 79.05% | 77.21% | 100.00% | 43/60 |
| A2 | 180 | 83 | 59 | 16 | 22 | 0 / 0 | 83.84% | 79.05% | 81.37% | 100.00% | 43/60 |
| A3 | 180 | 83 | 68 | 7 | 22 | 0 / 0 | 92.22% | 79.05% | 85.13% | 100.00% | 43/60 |
| A4 | 180 | 83 | 47 | 7 | 0 | 22 / 21 | 92.22% | 79.05% | 85.13% | 76.11% | 0/60 |
| B5 / A5 | 180 | 70 | 47 | 0 | 0 | 35 / 28 | 100.00% | 66.67% | 80.00% | 65.00% | 0/60 |

### B5 by visibility

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 100 | 53 | 47 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| partial | 38 | 17 | 0 | 0 | 0 | 3 / 18 | 100.00% | 85.00% | 91.89% | 44.74% | 0/38 |
| unobservable | 22 | 0 | 0 | 0 | 0 | 19 / 3 | — | 0.00% | — | 0.00% | 0/22 |
| conflicting | 20 | 0 | 0 | 0 | 0 | 13 / 7 | — | 0.00% | — | 0.00% | 0/0 |

### Evidence and verification

| Measure | Count | Proportion and 95% Wilson interval |
|---|---:|---:|
| investigation complete | 100/180 | 55.56% [48.26%, 62.62%] |
| inconclusive | 43/180 | 23.89% [18.25%, 30.62%] |
| linked observable executions | 159/159 | 100.00% [97.64%, 100.00%] |
| gaps identified | 60/60 | 100.00% [93.98%, 100.00%] |
| missing attempts identified | 5/5 | 100.00% [56.55%, 100.00%] |
| conflicts identified | 20/20 | 100.00% [83.89%, 100.00%] |
| intact | 200/200 | 100.00% [98.12%, 100.00%] |
| identical | 200/200 | 100.00% [98.12%, 100.00%] |
| trusted changes | 20/20 | 100.00% [83.89%, 100.00%] |
| paired accuracy | 40/40 | 100.00% [91.24%, 100.00%] |
| self check rehashed | 4/4 | 100.00% [51.01%, 100.00%] |

Projected bundles occupied 11,423,443 bytes for 1,226,320 input bytes in the execution task. There were 0 unexpected execution links and 0 API requests recorded by the CLI.

In 0 fully supplied cases, cancelled jobs were the only reason for a scope gap. The generator knows the terminal schedule. The CLI conservatively flags unfinished jobs, even with timestamps. These deviations remain in the failure list.

Fully observable B5 precision was 100.00% [93.24%, 100.00%] and recall was 100.00% [93.24%, 100.00%].

## Development

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 180 | 76 | 25 | 50 | 29 | 0 / 0 | 60.32% | 72.38% | 65.80% | 100.00% | 14/60 |
| B1 / A0 | 180 | 43 | 43 | 32 | 62 | 0 / 0 | 57.33% | 40.95% | 47.78% | 100.00% | 60/60 |
| B2 / A1 | 180 | 66 | 39 | 36 | 39 | 0 / 0 | 64.71% | 62.86% | 63.77% | 100.00% | 60/60 |
| Download | 180 | 66 | 48 | 27 | 39 | 0 / 0 | 70.97% | 62.86% | 66.67% | 100.00% | 60/60 |
| A2 | 180 | 66 | 66 | 9 | 39 | 0 / 0 | 88.00% | 62.86% | 73.33% | 100.00% | 60/60 |
| A3 | 180 | 66 | 68 | 7 | 39 | 0 / 0 | 90.41% | 62.86% | 74.16% | 100.00% | 60/60 |
| A4 | 180 | 66 | 47 | 7 | 0 | 39 / 21 | 90.41% | 62.86% | 74.16% | 66.67% | 0/60 |
| B5 / A5 | 180 | 53 | 47 | 0 | 0 | 52 / 28 | 100.00% | 50.48% | 67.09% | 55.56% | 0/60 |

### B5 by visibility

| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 100 | 53 | 47 | 0 | 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 100.00% | 0/0 |
| partial | 37 | 0 | 0 | 0 | 0 | 20 / 17 | — | 0.00% | — | 0.00% | 0/37 |
| unobservable | 23 | 0 | 0 | 0 | 0 | 19 / 4 | — | 0.00% | — | 0.00% | 0/23 |
| conflicting | 20 | 0 | 0 | 0 | 0 | 13 / 7 | — | 0.00% | — | 0.00% | 0/0 |

### Evidence and verification

| Measure | Count | Proportion and 95% Wilson interval |
|---|---:|---:|
| investigation complete | 100/180 | 55.56% [48.26%, 62.62%] |
| inconclusive | 60/180 | 33.33% [26.86%, 40.50%] |
| linked observable executions | 53/53 | 100.00% [93.24%, 100.00%] |
| gaps identified | 60/60 | 100.00% [93.98%, 100.00%] |
| missing attempts identified | 5/5 | 100.00% [56.55%, 100.00%] |
| conflicts identified | 20/20 | 100.00% [83.89%, 100.00%] |
| intact | 200/200 | 100.00% [98.12%, 100.00%] |
| identical | 200/200 | 100.00% [98.12%, 100.00%] |
| trusted changes | 20/20 | 100.00% [83.89%, 100.00%] |
| paired accuracy | 40/40 | 100.00% [91.24%, 100.00%] |
| self check rehashed | 4/4 | 100.00% [51.01%, 100.00%] |

Projected bundles occupied 7,938,443 bytes for 996,281 input bytes in the execution task. There were 0 unexpected execution links and 0 API requests recorded by the CLI.

In 0 fully supplied cases, cancelled jobs were the only reason for a scope gap. The generator knows the terminal schedule. The CLI conservatively flags unfinished jobs, even with timestamps. These deviations remain in the failure list.

Fully observable B5 precision was 100.00% [93.24%, 100.00%] and recall was 100.00% [93.24%, 100.00%].
