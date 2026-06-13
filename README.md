# Agent Activity Feed

> A unified visibility layer that shows founders exactly what agents did, in plain English, with measurable impact.

## The Problem

Assuming there are three independent agent systems — Tax Compliance, Payroll, and IT Fabric — but none of them talk to each other visually. 
*"What did the application actually do for me this month?"*

## Demo

![Demo](gif.gif)


## What It Shows

- **Agent Activity Feed** — a real-time, filterable feed of every autonomous action across Compliance, Payroll, and IT Fabric, each translated from a raw internal log into one plain-English sentence.
- **Value Dashboard** — quantifies the invisible work: hours saved, money protected, tasks completed autonomously, high-risk situations handled, and an LLM-generated monthly summary.
- **Compliance Calendar** — every upcoming filing deadline, each marked "Will handle automatically," so the founder sees they have nothing to do.

## Why It Matters

- The **"portals never logged into"** card is the exact anti-metric, made visible.
- The **summary banner** ("handled 47 tasks this month, saved 31 hours, protected $14,200, and you logged into 0 government portals") is the single sentence every founder wants to read.
- The **LLM narrative layer** addresses real UX gap: agents speak machine, founders speak business outcomes. Every raw log line (`WITHHOLDING_ADJUSTED: CA, SUI 3.4%->1.5%, employees_affected=33`) is translated into a sentence a non-technical founder immediately understands.

## Tech Stack

| Layer | Choice |
|---|---|
| Backend | FastAPI + Python |
| Data | Synthetic generator (Faker + NumPy) |
| AI layer | Anthropic Claude API, with a GitHub Models (gpt-4o-mini → Llama 3.1 → Phi-3.5 → Mistral-small) fallback chain, and a deterministic template fallback if no key is configured |
| Frontend | React + Vite + Tailwind CSS v4 |
| Charts | Recharts |
| State | React `useState` / `useEffect` |

## How to Run Locally

### Backend

```bash
cd backend
python -m venv venv
./venv/Scripts/activate   # on Windows; use `source venv/bin/activate` on macOS/Linux
pip install -r requirements.txt

# Optional: enable real LLM narratives by copying .env.example to .env
# and setting ANTHROPIC_API_KEY and/or GITHUB_TOKEN. With neither set,
# the app falls back to template-based narratives automatically.
cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Then open the printed local URL (typically `http://localhost:5173`). The frontend talks to the backend at `http://localhost:8000` by default (override with `VITE_API_BASE`).

## API Surface

```
GET /actions    -> paginated, filterable agent action feed
GET /metrics    -> value dashboard numbers and chart data
GET /calendar   -> upcoming compliance deadlines
GET /summary    -> LLM-generated monthly summary sentence
GET /health     -> basic health check
```

## Data & Privacy

All data is synthetically generated and mirrors agent action types (state registrations, tax notice resolutions, duplicate payment blocks, payroll filings, employee on/offboarding, regulation updates, deadline filings). All employee identifiers are tokenized (e.g. `EMP-4421`) — no real names, no PII, anywhere in the demo.

