# Hybrid Token-Efficient Routing Agent

Built for the AMD Developer Hackathon: ACT II — Hybrid Routing Agent track.

## What this does

This agent decides, per task, whether to answer using a **local model** (free) or escalate to a **remote model via the Fireworks AI API** (costs tokens) — aiming to maximize accuracy while minimizing token spend.

- **Local model**: currently simulated via Fireworks (GLM-5.2) — will be swapped for an AMD Instinct-hosted model via ROCm + vLLM once GPU credits are provisioned.
- **Remote model**: Fireworks AI API (GLM-5.2), used only when the local model appears uncertain.

## How the routing decision works

1. The local model answers the same prompt **twice**, independently.
2. A confidence gate checks whether the two answers substantively **agree** (comparing content words, with filler/hedging language stripped out).
3. If they agree → return the local answer (cost: 0 tokens).
4. If they disagree → escalate to the remote model and return that answer instead.

This is a self-consistency approach: rather than trusting *how confident* an answer sounds, it checks whether the model gives the *same* answer twice. A model that "knows" something answers consistently; a model that's guessing tends to vary.

## What we found while testing this (and why it matters)

Early versions of the confidence gate used simple keyword matching (e.g. checking for phrases like "I don't know"). This failed on hedged-but-uncertain answers like "No one can predict with certainty..." — the phrasing varied too much to catch reliably.

Switching to self-consistency (comparing two independent answers) worked better, but surfaced a second issue: models tend to reuse the same disclaimer/boilerplate language ("I am an AI, not a financial advisor...") across both attempts, which inflated apparent agreement even when the *substance* differed. We fixed this by stripping filler/hedge words before comparing, so agreement is measured on actual content, not shared phrasing.

**Result on a 14-task validation set** (8 factual, 6 subjective/unpredictable):
- Accuracy on graded tasks: 100%
- Escalation rate: ~21%
- Total token cost: ~2,769 tokens

This isn't a perfect gate — occasional false-positive escalations still occur (e.g. simple math questions sometimes escalate unnecessarily due to short answers having little text to compare), and some subjective questions still stay local. We view this as a reasonable, explainable first-pass heuristic rather than a fully solved problem.

## Project structure

```
routing-agent/
├── main.py              # FastAPI app, exposes /solve and /health
├── router.py             # Core routing logic + confidence gate
├── local_model.py        # Local model client (simulated → will point to AMD/ROCm)
├── remote_client.py      # Fireworks API client
├── cost_tracker.py       # Per-task logging + summary stats
├── evaluator.py          # Correctness checking against expected answers
├── validation_set.py     # Hand-built test set (factual + subjective questions)
├── batch_runner.py       # Runs the full validation set through the pipeline
├── Dockerfile
├── requirements.txt
└── .env                  # API keys (not committed — see .env.example)
```

## Running it

### Locally
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Create a .env file with: FIREWORKS_API_KEY=your_key_here
uvicorn main:app --reload
```

### With Docker
```bash
docker build -t routing-agent .
docker run -p 8000:8000 --env-file .env routing-agent
```

### Test the API
```bash
curl -X POST http://127.0.0.1:8000/solve \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of Japan?", "task_id": "test_1", "expected_answer": "Tokyo"}'
```

Interactive API docs available at `http://127.0.0.1:8000/docs` once running.

### Run the validation batch
```bash
python3 batch_runner.py
python3 cost_tracker.py   # prints/saves summary.json
```

## Tech stack

- **FastAPI** — API layer
- **Fireworks AI** — LLM inference (both local-simulation and remote paths currently)
- **AMD Developer Cloud + ROCm + vLLM** — target platform for local model hosting (integration in progress, pending GPU credit provisioning)
- **Docker** — containerized deployment

## Status

Core pipeline, logging, API, and containerization are complete and tested. Local model integration with AMD Instinct GPUs (via ROCm/vLLM) is pending cloud credit approval — the interface (`local_model.py`) is already structured so this is a drop-in swap once available.