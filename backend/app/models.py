"""Pydantic response models for the Agent Activity Feed API."""

from typing import Any, Optional

from pydantic import BaseModel


class Action(BaseModel):
    id: str
    timestamp: str
    domain: str
    action_type: str
    state: Optional[str] = None
    status: str
    risk_level: str
    narrative: str
    raw_log: str
    fields: dict[str, Any]
    time_saved_minutes: int
    money_protected: float


class ActionsResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[Action]


class MetricsResponse(BaseModel):
    hours_saved: float
    money_protected: float
    tasks_completed: int
    high_risk_handled: int
    portals_avoided: int
    human_actions_required: int
    actions_by_domain: list[dict[str, Any]]
    resolution_trend: list[dict[str, Any]]


class CalendarItem(BaseModel):
    id: str
    form: str
    name: str
    agency: str
    due_date: str
    days_away: int
    status: str
    risk_level: str


class SummaryResponse(BaseModel):
    summary: str
