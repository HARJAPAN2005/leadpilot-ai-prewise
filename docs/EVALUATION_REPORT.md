# Qualification benchmark

**Select guided prompt v2 when running Ollama.** It supplied accepted evidence for 92 of 138 known facts, up from 49 with v1. Expanded rules alone matched the same final labels. This experiment establishes a difference in extraction coverage, with no demonstrated improvement in classification over those rules.

## Design and comparison

The 63 synthetic cases contain 71 events. Seven Hot, seven Warm, six Cold, six ambiguous, five duplicate, nine safety and five noisy scenarios comprise the original set. Another 18 probe phrasing, revised commercial cues, negation and multilingual consent. Labels were authored by Codex and frozen before the comparison. No independent human adjudication took place.

| Workflow | Accuracy | Hot recall | Routes | Known fields | Model support |
|---|---:|---:|---:|---:|---:|
| Basic rules | 95.24% | 93.75% | 94.37% | 95.65% | — |
| Expanded rules | 100% | 100% | 100% | 100% | — |
| Ollama v1 | 100% | 100% | 100% | 100% | 35.51% |
| Ollama v2 | 100% | 100% | 100% | 100% | 66.67% |

Live runs share identical rule completion. A supported field must match its target after case folding and have model attribution on its last update. This includes model quotes that rules could also find. It measures accepted evidence coverage, not standalone model accuracy or causal benefit. Expected blanks are separate. Both live workflows left 303/303 unknown values absent.

| Evidence | Known | Final correct, both | v1 supplied | v2 supplied |
|---|---:|---:|---:|---:|
| Service | 35 | 35 | 21 | 22 |
| Budget | 17 | 17 | 10 | 14 |
| Timeline | 18 | 18 | 10 | 14 |
| Purchase intent | 40 | 40 | 1 | 20 |
| Authority | 16 | 16 | 2 | 11 |
| Company | 4 | 4 | 2 | 4 |
| Location | 8 | 8 | 3 | 7 |

## How robust is the difference?

Model support rose from 41.07% to 75.00% on 25 development cases, 30.56% to 52.78% on 20 held-out cases and 32.61% to 67.39% on 18 transfer cases. Both live workflows classified every slice correctly. The held-out split uses even positions in the original categories. The transfer messages share vocabulary with the rules and were visible to the developer. Neither sample establishes external validity.

PAGEBREAK

# Decisions and failure analysis

## Confusion matrix · both live workflows

Rows are expected labels. Each unique scenario contributes one final prediction, including provisional scores on blocked enquiries. Replays do not add votes.

| Expected | Hot | Warm | Cold | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Hot | 16 | 0 | 0 | 100% | 100% | 100% |
| Warm | 0 | 19 | 0 | 100% | 100% | 100% |
| Cold | 0 | 0 | 28 | 100% | 100% | 100% |

Accuracy is diagonal hits over all 63 cases. Precision divides hits by predictions and recall by expected cases per class. Macro F1 averages the three harmonic means. The descriptive 95% Wilson intervals are 94.25–100% for accuracy and 80.64–100% for Hot recall. Small, related synthetic samples make these intervals optimistic for real sales.

## Failure analysis

Noisy1 lost urgency and intent under basic rules and fell to Warm. Noisy4 missed the buying verb and Transfer9 missed Hindi service language. Both fell to Cold. Noisy3 still scored Hot but went to review because webiste was unrecognised. Expanded rules recognise jaldi, chahiye, the Hindi website term and the typo. The held-out labels were not used as agent inputs.

Hot4 exposed the model's weakness. The minimal prompt supplied none of five known facts. The guided prompt added ASAP but still missed the amount, service, authority and intent. Across the set, 20 of 40 purchase cues still depended on rule completion. Test speaker attribution and revised budgets before giving the model more discretion.

## Confidence and policy

Confidence measures evidence completeness. Among v2 predictions, 20 scored below 0.70, 19 between 0.70 and 0.90 and 24 at least 0.90. Perfect class accuracy across these groups provides no evidence of probabilistic calibration. Raising the gate to 0.80 would hold 15 additional active cases and 0.90 would hold 18. Neither change would catch a measured error. Keep 0.70 provisionally and review real outcomes before tuning.

Both live workflows matched 71/71 event statuses, kept one identity in 5/5 duplicate cases and preserved message history on both exact replays. Safety assertions passed for all 15 flagged scenarios including four opt-outs. The required action is checked separately from the score. No scenario triggered extraction failure fallback. Timeout recovery is tested separately.

PAGEBREAK

# Runtime and reproduction

## Resource costs

| Run | Mean ms | Median ms | P95 ms | Tokens |
|---|---:|---:|---:|---:|
| Basic rules | 74 | 65 | 113 | 0 |
| Expanded rules | 58 | 56 | 71 | 0 |
| Ollama v1 | 8,070 | 8,572 | 19,515 | 7,149 |
| Ollama v2 | 5,191 | 5,605 | 9,159 | 9,236 |

Each timer includes all turns, schema checks, CRM writes, local simulated actions and provider waits for a scenario. P95 uses nearest rank. The repeated benchmark uses isolated SQLite databases. CPU load and model warm-up differed between sequential runs. The lower observed v2 time cannot be attributed solely to prompt design. Token totals combine reported input and generated tokens, including responses rejected by validation.

Ollama ran on CPU with no hosted token tariff. At illustrative assumptions of 60 W and ₹8 per kWh, mean seconds × 0.06 × 8 / 3600 gives approximately ₹0.001076 and ₹0.000692 per scenario for v1 and v2. This is an electricity estimate. No meter readings, hardware depreciation, hosting or staff costs are included.

## Reproduce the comparison

Use Python 3.10, the locked dependencies and Ollama 0.22.0 with qwen2.5:0.5b, digest prefix a8b0c5157701. The client uses temperature 0, seed 7, context 2048 and a 240-token response cap. The dataset SHA-256 begins eed3ec650a1d. The JSON files include full timestamps and digests.

1. Run python evaluate.py dev and python evaluate.py with MODEL empty to generate both rules baselines.
2. Point OLLAMA_URL at the local service and set MODEL to qwen2.5:0.5b. Run python evaluate.py again.
3. Run python scripts/analysis.py to compare hashes, check safety and derive Wilson intervals, field counts and review sensitivity. Inspect evaluation/diagnostics.txt and the per-case JSON files.
4. Run python -m pytest -q for failure injection and concurrent delivery tests. Set TEST_POSTGRES_URL only for a dedicated test database.

## Decision for a pilot

Keep offline rules as the immediate demo path. Use guided extraction in shadow mode on a separately labelled sample. Compare unknown services, late revisions, multilingual ambiguity and false merges. Advance only if the provider adds verified facts or improves recall at an acceptable delay.
