"""Agent Activity Feed - FastAPI backend.

A unified visibility layer over three agent systems (Tax
Compliance, Payroll, IT Fabric). Serves synthetic agent action data,
aggregated value metrics, an upcoming compliance calendar, and an
LLM-generated monthly summary.
"""

from collections import Counter, defaultdict
from datetime import datetime

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from . import data_generator, narrative
from .models import ActionsResponse, CalendarItem, MetricsResponse, SummaryResponse

app = FastAPI(title="Agent Activity Feed", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- In-memory data, generated once at startup -----------------------------

ACTIONS = data_generator.generate_actions(count=60, seed=42)
CALENDAR = data_generator.generate_calendar(count=8, seed=42)

# Generate plain-English narratives for the most recent 20 actions.
_NARRATIVE_COUNT = 20
for action in ACTIONS[:_NARRATIVE_COUNT]:
    action["narrative"] = narrative.generate_narrative(action)
for action in ACTIONS[_NARRATIVE_COUNT:]:
    action["narrative"] = narrative._mock_narrative(action)


# --- Helpers -----------------------------------------------------------------

def _compute_metrics():
    hours_saved = sum(a["time_saved_minutes"] for a in ACTIONS) / 60
    money_protected = sum(a["money_protected"] for a in ACTIONS)
    tasks_completed = sum(1 for a in ACTIONS if a["status"] == "Completed")
    high_risk_handled = sum(1 for a in ACTIONS if a["risk_level"] == "High")
    human_actions_required = sum(1 for a in ACTIONS if a["status"] in ("Escalated", "Pending"))

    # Distinct (state, agency)-style government portals touched by compliance actions.
    portals = set()
    for a in ACTIONS:
        if a["domain"] == "Compliance" and a["state"]:
            for s in a["state"].split(", "):
                portals.add(s)
    portals_avoided = len(portals)

    domain_counts = Counter(a["domain"] for a in ACTIONS)
    actions_by_domain = [{"domain": d, "count": c} for d, c in domain_counts.items()]

    # Resolution trend: % of actions completed per day, oldest first.
    by_day = defaultdict(lambda: {"total": 0, "completed": 0})
    for a in ACTIONS:
        day = a["timestamp"][:10]
        by_day[day]["total"] += 1
        if a["status"] == "Completed":
            by_day[day]["completed"] += 1

    resolution_trend = []
    for day in sorted(by_day.keys()):
        stats = by_day[day]
        rate = round(100 * stats["completed"] / stats["total"], 1) if stats["total"] else 0
        resolution_trend.append({"date": day, "resolution_rate": rate})

    return {
        "hours_saved": round(hours_saved, 1),
        "money_protected": round(money_protected, 2),
        "tasks_completed": tasks_completed,
        "high_risk_handled": high_risk_handled,
        "portals_avoided": portals_avoided,
        "human_actions_required": human_actions_required,
        "actions_by_domain": actions_by_domain,
        "resolution_trend": resolution_trend,
    }


# --- Endpoints ----------------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok", "actions": len(ACTIONS)}


@app.get("/actions", response_model=ActionsResponse)
def get_actions(
    domain: str | None = Query(None, description="Filter by domain: Compliance, Payroll, IT Fabric"),
    state: str | None = Query(None, description="Filter by state code, e.g. CA"),
    status: str | None = Query(None, description="Filter by status: Completed, Blocked, Pending, Escalated"),
    risk_level: str | None = Query(None, description="Filter by risk level: Low, Medium, High"),
    start_date: str | None = Query(None, description="ISO date, inclusive lower bound"),
    end_date: str | None = Query(None, description="ISO date, inclusive upper bound"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    items = ACTIONS

    if domain:
        items = [a for a in items if a["domain"] == domain]
    if status:
        items = [a for a in items if a["status"] == status]
    if risk_level:
        items = [a for a in items if a["risk_level"] == risk_level]
    if state:
        items = [a for a in items if a["state"] and state in a["state"]]
    if start_date:
        items = [a for a in items if a["timestamp"][:10] >= start_date]
    if end_date:
        items = [a for a in items if a["timestamp"][:10] <= end_date]

    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    page_items = items[start:end]

    return ActionsResponse(total=total, page=page, page_size=page_size, items=page_items)


@app.get("/metrics", response_model=MetricsResponse)
def get_metrics():
    return _compute_metrics()


@app.get("/calendar", response_model=list[CalendarItem])
def get_calendar():
    return CALENDAR


@app.get("/summary", response_model=SummaryResponse)
def get_summary():
    metrics = _compute_metrics()
    summary = narrative.generate_monthly_summary(ACTIONS, metrics)
    return SummaryResponse(summary=summary)
