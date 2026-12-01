# Benchmark results

25 questions · generator = MODEL_STRONG (`gpt-5.4-mini`) · judge = same model, judge cost excluded

prices (USD per 1M tokens in / out, as recorded per row): strong 0.75 / 4.5 · fast 0.2 / 1.25

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 38% | 0% | 1.65 | 1.0 | 51 / 86 | 0.0004 | 0 |
| flat | 98% | 93% | 1.22 | 1.0 | 999 / 59 | 0.0010 | 0 |
| agentic | 94% | 92% | 3.02 | 2.4 | 2231 / 133 | 0.0013 | 0 |
| wiki | 84% | 94% | 1.14 | 1.0 | 1783 / 50 | 0.0016 | 0 |
| graph | 84% | 96% | 1.27 | 1.0 | 2444 / 56 | 0.0021 | 0 |
| hybrid | 84% | 100% | 1.25 | 1.0 | 2519 / 61 | 0.0022 | 0 |

## Accuracy by question type

| type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|
| aggregation (n=2) | 50% | 100% | 75% | 50% | 25% | 25% |
| conflict (n=1) | 50% | 50% | 50% | 100% | 0% | 50% |
| cross_component (n=3) | 17% | 100% | 100% | 100% | 100% | 83% |
| multi_hop (n=4) | 50% | 100% | 88% | 88% | 88% | 100% |
| single_hop (n=13) | 35% | 100% | 100% | 81% | 92% | 88% |
| unanswerable (n=2) | 50% | 100% | 100% | 100% | 100% | 100% |

## One-off indexing cost

| index | LLM calls | tokens in / out | LLM time (s) | cost (USD) |
|---|---|---|---|---|
| wiki | 132 | 195547 / 55755 | 439.6 | 0.2337 |
| graph | 110 | 138321 / 63220 | 375.4 | 0.3882 |

## Per-question scores

| id | type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|---|
| q01 | single_hop | 0.0 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q02 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q03 | single_hop | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 |
| q04 | single_hop | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q05 | single_hop | 0.5 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q06 | multi_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q07 | aggregation | 0.0 | 1.0 | 0.5 | 1.0 | 0.5 | 0.5 |
| q08 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q09 | cross_component | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q10 | cross_component | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q11 | conflict | 0.5 | 0.5 | 0.5 | 1.0 | 0.0 | 0.5 |
| q12 | single_hop | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q13 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q14 | cross_component | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 0.5 |
| q15 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q16 | single_hop | 1.0 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q17 | multi_hop | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q18 | multi_hop | 1.0 | 1.0 | 0.5 | 1.0 | 0.5 | 1.0 |
| q19 | single_hop | 0.5 | 1.0 | 1.0 | 0.5 | 1.0 | 0.5 |
| q20 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q21 | aggregation | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 |
| q22 | single_hop | 0.0 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q23 | multi_hop | 0.0 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q24 | unanswerable | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q25 | unanswerable | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

Prices come from PRICE_* in .env at run time (placeholders unless you set them); indexing cost is priced when the index is built. Latency = max(wall time, recorded LLM time): cache hits replay the original call latency.
