# Quality assurance

Windows · Python 3.10.11 · Node 24.19 · Chrome · synthetic fixtures

## Regression evidence

| Command or check | Observed result |
|---|---|
| python -m pytest -q --cov=workflow --cov=qualification --cov=main | 36 passed in 9.77 seconds |
| Coverage, three application modules | 374 of 397 statements, 94% rounded |
| npx tsc and node build.mjs | Type check and production bundle succeeded |
| Ruff E4, E7, E9 and F except E741 | Selected checks passed after fixes |
| python -m pip check | Dependency requirements satisfied |
| npm audit | No known vulnerabilities reported by npm |
| docker compose config --quiet | Configuration accepted. Engine unavailable |
| node demo/run.mjs | Chrome journey and six mobile overflow assertions passed |
| node demo/run.mjs --film | Captions recorded over real browser interactions |
| FFmpeg decode and FFprobe | H.264, 1440 × 960, 1,150 frames, 230 seconds |
| python scripts/scan.py | Indexed and historical blobs checked for known credential patterns |

## Failures and fixes

The first browser run reported a favicon 404. Adding the local mark cleared the console. Playwright's bundled video helper did not produce a usable file. Continuous capture into FFmpeg produced the final MP4. Sampled frames show intake, confirmation, Warm promotion, parking, injection, review and evaluation.

A provider pointed at the wrong port entered review. The live comparison was restarted using the correct local URL. Additional tests now hold common negative statements, require the configured webhook key and verify capacity beyond 30 booked dates. The original 31-test suite grew to 36.

## Verification boundaries

The automated journey checks real DOM state, messages, duplicate confirmation, opt-out, review resolution and console errors. Desktop and mobile screenshots were inspected. The first clean GitHub Actions run passed on Ubuntu. Browser coverage is Chrome only. Mobile tables scroll internally.

The Python suite emits two upstream deprecation warnings for telemetry and TestClient. The dependency check is not a Python vulnerability audit. The secret scan is heuristic. There has been no external penetration test, hosted CRM trial, Docker runtime test or live contact delivery. No prospective customer's information was used.
