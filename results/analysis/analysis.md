# Error analysis — `results/eval_testset_test.json`

Reference config: **tuned**. n = 201 test sentences. CIs: 10000 bootstrap resamples; p-values: paired sign-flip randomisation test vs the reference.

## 1. Configs with 95% confidence intervals

| config | Top-1 | Top-5 | MRR [95% CI] | ΔMRR vs ref | p |
|---|---|---|---|---|---|
| bm25 | 0.164 | 0.443 | 0.306 [0.260, 0.353] | -0.222 | 0.000 * |
| dense | 0.303 | 0.597 | 0.444 [0.389, 0.499] | -0.084 | 0.001 * |
| hybrid | 0.269 | 0.587 | 0.416 [0.365, 0.469] | -0.112 | 0.000 * |
| hybrid+rerank | 0.299 | 0.602 | 0.438 [0.384, 0.493] | -0.090 | 0.000 * |
| hybrid+rerank+prof | 0.313 | 0.612 | 0.457 [0.404, 0.512] | -0.071 | 0.001 * |
| full (+rewrite) | 0.358 | 0.647 | 0.490 [0.435, 0.545] | -0.038 | 0.050 * |
| full - rerank | 0.343 | 0.662 | 0.480 [0.428, 0.535] | -0.048 | 0.017 * |
| full - profiles | 0.328 | 0.642 | 0.461 [0.405, 0.515] | -0.067 | 0.002 * |
| full, bm25 only | 0.284 | 0.552 | 0.423 [0.370, 0.478] | -0.105 | 0.000 * |
| full, dense only | 0.343 | 0.667 | 0.489 [0.436, 0.544] | -0.039 | 0.053 |
| tuned | 0.398 | 0.667 | 0.528 [0.472, 0.584] | — | — |
| tuned - rewrite | 0.368 | 0.647 | 0.499 [0.444, 0.556] | -0.029 | 0.137 |
| tuned - rerank | 0.403 | 0.652 | 0.531 [0.475, 0.588] | +0.003 | 0.696 |
| tuned - profiles | 0.318 | 0.637 | 0.468 [0.414, 0.521] | -0.060 | 0.000 * |
| tuned, bm25 only | 0.264 | 0.612 | 0.419 [0.369, 0.471] | -0.109 | 0.000 * |
| tuned, dense only | 0.373 | 0.687 | 0.516 [0.461, 0.572] | -0.012 | 0.411 |

\* p < 0.05. Differences without a star are within what random variation in a test set of this size could produce.

## 2. By source of the test sentence

| source | n | Top-1 | Top-5 | MRR |
|---|---|---|---|---|
| llm_draft | 167 | 0.371 | 0.647 | 0.508 |
| manual | 34 | 0.529 | 0.765 | 0.626 |

## 3. Per thinker (by first gold thinker)

`pred/gold` = times predicted #1 ÷ times it is the (first) gold answer: >1 means the system over-predicts this thinker.

| thinker | n | Top-1 | Top-5 | MRR | passages | pred/gold |
|---|---|---|---|---|---|---|
| seneca | 10 | 1.00 | 1.00 | 1.00 | 1420 | 1.90 |
| aristotle | 10 | 0.80 | 1.00 | 0.88 | 638 | 2.20 |
| augustine | 8 | 0.75 | 1.00 | 0.81 | 747 | 1.00 |
| jung | 4 | 0.75 | 1.00 | 0.80 | 1878 | 1.25 |
| montaigne | 9 | 0.67 | 1.00 | 0.80 | 2735 | 1.67 |
| lucretius | 8 | 0.50 | 0.88 | 0.71 | 493 | 0.75 |
| william_james | 4 | 0.50 | 1.00 | 0.71 | 1667 | 4.00 |
| schopenhauer | 8 | 0.50 | 0.88 | 0.65 | 527 | 2.62 |
| epictetus | 4 | 0.50 | 1.00 | 0.63 | 416 | 2.50 |
| freud | 7 | 0.57 | 0.71 | 0.62 | 1278 | 0.71 |
| rousseau | 7 | 0.43 | 0.86 | 0.62 | 688 | 0.57 |
| mill | 6 | 0.33 | 0.83 | 0.57 | 1013 | 3.33 |
| kierkegaard | 4 | 0.25 | 0.75 | 0.52 | 485 | 0.00 |
| spinoza | 7 | 0.43 | 0.57 | 0.52 | 585 | 0.43 |
| marcus_aurelius | 7 | 0.43 | 0.57 | 0.51 | 313 | 1.00 |
| kant | 6 | 0.33 | 0.83 | 0.51 | 205 | 1.00 |
| pascal | 7 | 0.29 | 0.57 | 0.48 | 634 | 0.86 |
| epicurus | 8 | 0.38 | 0.62 | 0.48 | 150 | 0.12 |
| boethius | 10 | 0.20 | 0.70 | 0.40 | 273 | 0.30 |
| nietzsche | 9 | 0.11 | 0.67 | 0.37 | 1592 | 0.67 |
| hume | 5 | 0.20 | 0.40 | 0.34 | 635 | 1.60 |
| confucius | 10 | 0.20 | 0.40 | 0.34 | 200 | 0.20 |
| emerson | 8 | 0.12 | 0.38 | 0.32 | 887 | 0.38 |
| zhuangzi | 10 | 0.20 | 0.20 | 0.26 | 671 | 0.20 |
| socrates_plato | 7 | 0.14 | 0.29 | 0.23 | 1472 | 0.14 |
| buddha | 8 | 0.12 | 0.38 | 0.23 | 81 | 0.12 |
| laozi | 10 | 0.10 | 0.10 | 0.15 | 71 | 0.10 |

Spearman correlation with corpus size (passages): over-prediction ρ = 0.46 (p = 0.017); per-thinker MRR ρ = 0.44 (p = 0.022).

## 4. Most frequent confusions (gold → wrong #1)

| gold | predicted #1 | count |
|---|---|---|
| zhuangzi | william_james | 4 |
| confucius | aristotle | 3 |
| rousseau | mill | 3 |
| socrates_plato | aristotle | 3 |
| boethius | pascal | 2 |
| boethius | william_james | 2 |
| boethius | schopenhauer | 2 |
| buddha | seneca | 2 |
| epicurus | mill | 2 |
| kant | mill | 2 |
| kant | aristotle | 2 |
| kierkegaard | william_james | 2 |
| laozi | epictetus | 2 |
| laozi | seneca | 2 |
| laozi | mill | 2 |

## Figures

![](ablations_ci.png)

![](per_thinker_mrr.png)

![](corpus_size_vs_overprediction.png)

![](confusion.png)
