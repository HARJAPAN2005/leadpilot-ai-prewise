# Quality assurance

Windows · Python 3.10.11 · Node 24.19 · Chrome · synthetic fixtures

## Regression evidence

| Command or check | Observed result |
|---|---|
| Pytest with coverage (see CI) | 43 passed on SQLite and 43 on PostgreSQL 17 |
| Coverage, application modules | SQLite 548/593 (92%) and PostgreSQL 571/614 (93%) |
| npx tsc and node build.mjs | Type check and production bundle succeeded |
| Ruff E4, E7, E9 and F except E741 | Selected checks passed after fixes |
| python -m pip check | Dependency requirements satisfied |
| npm audit | No known vulnerabilities reported by npm |
| docker compose config --quiet | Configuration accepted. GitHub Linux built, started and seeded the container |
| node demo/run.mjs | Chrome journey and six mobile page checks passed |
| node demo/run.mjs --film | Captions recorded over real browser interactions |
| FFmpeg and FFprobe | H.264, 1440 × 960, 1,228 frames, 245.6 seconds |
| python scripts/scan.py | Indexed and historical blobs checked for known credential patterns |

The additional node demo/controls.mjs run tested exports, channel merging, chart filters, history and keyboard navigation, plus 30 page-width assertions across five viewports.

## Failures and fixes

A missing favicon caused a browser 404. Adding a local mark cleared the console. In the first recording the sidebar obscured captions. The new capture places captions above it. A failed provider port caused review, and the live benchmark was restarted on the correct service. The first Docker probe ran too early. Bounded readiness retries passed on Ubuntu.

## Verification boundaries

Both databases passed concurrent STOP, retry and replay tests. Chrome screenshots and sampled video frames were inspected. The Linux job built the image, started the API and verified 28 seeded leads. Signed Instagram, calendar, feedback and trace paths use synthetic fixtures. No real event, hosted CRM or account authorisation was tested.

Two upstream deprecation warnings remain for telemetry and TestClient. The dependency and pattern checks are limited. No penetration test or Python vulnerability audit was conducted.
