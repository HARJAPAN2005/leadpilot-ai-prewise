# Evaluation report

**Use guided prompt v2 with the evidence checks enabled.** It supported five additional target facts. The two live workflows tied after rule completion, so the final score alone hides a meaningful extraction gap.

## Frozen benchmark

45 synthetic scenarios contain 53 events. Seven clearly Hot, seven Warm, six Cold, six ambiguous, five duplicate, nine safety and five noisy cases include Hindi and Hinglish, a booking selection, promotion and STOP. Codex authored expectations from the intended business outcomes before execution. No human adjudication took place. Odd positions within categories form 25 development cases. The remaining 20 are held out. The split is small and shares vocabulary.

## Whole-workflow comparison

| Run | Accuracy | Hot recall | Routing | Fields | Model support |
|---|---:|---:|---:|---:|---:|
| Offline baseline | 95.56% | 90.91% | 94.34% | 95.92% | — |
| Offline expanded | 100% | 100% | 100% | 100% | — |
| Ollama v1 | 100% | 100% | 100% | 100% | 61.22% |
| Ollama v2 | 100% | 100% | 100% | 100% | 71.43% |

Both live variants use the same expanded fallback vocabulary. The support metric counts a correct final field when that key had accepted model evidence at least once in the scenario. This is a coverage proxy, not independent model accuracy. Of 49 known targets, v1 supported 30 and v2 supported 35. On 19 known held-out targets the counts were 10 and 13. Both classified 20/20 held-out leads correctly.

## Confusion matrix · both live runs

Rows are expected labels. Each scenario contributes its final prediction once. Repeated webhooks never add classification votes.

| Expected | Hot | Warm | Cold | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Hot | 11 | 0 | 0 | 100% | 100% | 100% |
| Warm | 0 | 14 | 0 | 100% | 100% | 100% |
| Cold | 0 | 0 | 20 | 100% | 100% | 100% |

Precision divides hits by predicted count. Recall divides hits by expected count. F1 is their harmonic mean. Macro F1 averages the three classes, 100% here. Overall accuracy is diagonal hits divided by 45. Only 11 expected Hot leads make this a weak estimate of real recall.

## Extraction and policy

The live workflows matched 25/25 services, 12/12 budgets and 12/12 timelines after case folding. All 86 expected blanks stayed absent. No other fields were labelled for exact-match accuracy. Routing matched 53/53 event statuses. All five duplicate scenarios retained the same ID and both repeated events preserved messages. All nine safety cases suppressed the relevant response, including two opt-outs. Zero scenarios entered extraction failure fallback. Rule completion is counted separately.

PAGEBREAK

# Errors and operating cost

## What the aggregate misses

**Noisy1** fell from Hot to Warm under baseline rules. Missing jaldi lost urgency and chahiye lost intent. **Noisy4** fell from Warm to Cold because the CRM request lacked a recognised English buying verb. **Noisy3** kept a Hot number despite the webiste typo, but missing service evidence forced review. The expanded vocabulary includes those terms. These are development improvements on familiar phrases, with no claim of broad language coverage.

**Hot4** supplied an approval role, automation, ASAP and 2 lakh. Prompt v1 failed to support any of the three target facts. Guided v2 recovered the deadline but still relied on patterns for service and amount. **Hot3** gained model support for the pound budget while the service remained rule-dependent. Neither live workflow missed a final label. The dataset is too aligned with the vocabulary to demonstrate a lift over expanded rules.

Low evidence is held for review even when the number is attractive. An explicit response can increase an incomplete score. This protects the opportunity without permitting an unverified booking. The 0.70 gate separates a contactable recognised need from every no-fit combination. It is a design boundary, with no probability calibration.

## Timing and usage

| Run | Mean ms | Median ms | P95 ms | Tokens |
|---|---:|---:|---:|---:|
| Offline baseline | 1,411 | 1,327 | 3,045 | 0 |
| Offline expanded | 1,310 | 1,220 | 2,067 | 0 |
| Live v1 | 8,865 | 8,465 | 20,135 | 5,479 |
| Live v2 | 5,048 | 5,510 | 9,597 | 6,985 |

Timing covers each scenario from validated event construction through local database writes, including all turns and provider waits. P95 uses nearest rank. The runs were sequential with changing machine load, warm-up and different temporary storage for offline and live. Do not attribute the speed difference solely to prompts. Tokens sum reported input and output counts across calls.

Ollama ran locally on CPU. Electricity was unmetered. At an illustrative 60 W and ₹8/kWh, mean seconds × 0.06 × 8 / 3600 implies about ₹0.00118 and ₹0.00067 per scenario for v1 and v2. These assumptions exclude idle time, hardware and operations. No hosted token price was applied.

## Reproduce

Run python evaluate.py from the repository root with MODEL unset, then with MODEL=qwen2.5:0.5b on Ollama 0.22.0, digest a8b0c5157701. Temperature 0, seed 7, context 2048 and output cap 240. Input SHA-256 starts 6380305c5575. See evaluation/live-v1.json and live-v2.json for per-case records and UTC completion times on 16 December 2026. The benchmark used the pre-hardening workflow at 23d679e. Later negation and calendar edge tests are separate.
