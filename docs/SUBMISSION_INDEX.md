# LeadPilot AI

**Harjapan Singh Bhatia** · Punjab Engineering College, Chandigarh  
Prewise · AI Engineer (AI Workflows) · Agentic AI Lead Automation

[Public repository](https://github.com/HARJAPAN2005/leadpilot-ai-prewise)　 [Watch or download the demo](https://github.com/HARJAPAN2005/leadpilot-ai-prewise/blob/main/submission/06_DEMO_VIDEO.mp4)　 [All submission files](https://github.com/HARJAPAN2005/leadpilot-ai-prewise/tree/main/submission)

## Review order

| File | What to inspect |
|---|---|
| 01 · Workflow diagram | Ownership, branching, recovery and feedback |
| 02 · Prompt pack | Two live prompts and the repair contract |
| 03 · Scoring rubric | Evidence, partial credit and review threshold |
| 04 · Evaluation report | Frozen labels, live comparison and error analysis |
| 05 · Mini PRD | Users, acceptance targets and risks |
| 06 · Demo video | 3 min 50 s with captions and four journeys |
| 07 · Reflection | Lessons, costs and limitations |
| 08 · QA report | Regression evidence and verification bounds |

## Reproduce

Use Python 3.10 and Node 24. From the repository root with a virtual environment active, install and build, then seed the local database.

```
python -m pip install -r requirements.txt
npm ci
node build.mjs
python seed.py
python -m uvicorn main:app --port 8126 --no-access-log
```

Open localhost on port 8126. Run python evaluate.py for offline results. Configure Ollama and MODEL=qwen2.5:0.5b for genuine inference. See the README for Windows commands and the traceability matrix for status.

## Scope and disclosure

Webhooks, delivery and Meet reservations use synthetic inputs and local simulations. Real providers require credentials and operational safeguards. OpenAI Codex generated substantial architecture, code, tests, dataset, evaluation, documents and recording automation. Codex ran the checks. Candidate review and final submission remain outstanding.
