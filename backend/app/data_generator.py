"""Synthetic data generator for the Agent Activity Feed POC.

Generates realistic-looking agent action logs across three
agent domains (Tax Compliance, Payroll, IT Fabric) without using any
real customer data. All employee identifiers are tokenized.
"""

import random
from datetime import datetime, timedelta

from faker import Faker
import numpy as np

fake = Faker()

DOMAINS = ["Compliance", "Payroll", "IT Fabric"]

STATUSES = ["Completed", "Blocked", "Pending", "Escalated"]

RISK_LEVELS = ["Low", "Medium", "High"]

STATES = [
    "CA", "NY", "TX", "FL", "WA", "CO", "IL", "MA", "GA", "NC",
    "AZ", "OR", "NJ", "PA", "VA",
]

AGENCIES = {
    "CA": "CA EDD",
    "NY": "NYS Dept. of Labor",
    "TX": "TX Workforce Commission",
    "FL": "FL Dept. of Revenue",
    "WA": "WA Employment Security Dept.",
    "CO": "CO Dept. of Labor",
    "IL": "IL Dept. of Employment Security",
    "MA": "MA Dept. of Unemployment Assistance",
    "GA": "GA Dept. of Labor",
    "NC": "NC Div. of Employment Security",
    "AZ": "AZ Dept. of Economic Security",
    "OR": "OR Employment Department",
    "NJ": "NJ Dept. of Labor",
    "PA": "PA Dept. of Labor & Industry",
    "VA": "VA Employment Commission",
}

NOTICE_TYPES = [
    "Rate Change Notice",
    "Underpayment Notice",
    "Missing Filing Notice",
    "Account Verification Request",
    "Unemployment Claim Notice",
]

FORMS = ["NYS-45", "DE-9", "Form 941", "Form 940", "RT-6", "UC-018"]

CORE_APPS = ["Google Workspace", "Slack", "GitHub", "Notion", "Zoom", "1Password", "Salesforce", "Figma", "Linear", "AWS"]


def _employee_token():
    return f"EMP-{random.randint(1000, 9999)}"


def _random_timestamp(days_back_max=30):
    days_back = random.randint(0, days_back_max)
    dt = datetime.utcnow() - timedelta(days=days_back, hours=random.randint(0, 23), minutes=random.randint(0, 59))
    return dt


def _gen_state_registration(dt):
    state = random.choice(STATES)
    days_to_complete = random.randint(1, 5)
    return {
        "action_type": "State Registration",
        "domain": "Compliance",
        "state": state,
        "status": random.choices(STATUSES, weights=[0.75, 0, 0.15, 0.1])[0],
        "risk_level": random.choice(["Medium", "High"]),
        "raw_log": f"STATE_REGISTRATION: {state}, agency={AGENCIES[state]}, days_to_complete={days_to_complete}",
        "fields": {"state": state, "agency": AGENCIES[state], "days_to_complete": days_to_complete},
        "time_saved_minutes": random.randint(120, 360),
        "money_protected": 0,
    }


def _gen_tax_notice_resolved(dt):
    state = random.choice(STATES)
    notice_id = f"{state}-{random.randint(100000, 999999)}"
    issue_type = random.choice(NOTICE_TYPES)
    status = random.choices(STATUSES, weights=[0.6, 0, 0.1, 0.3])[0]
    money = random.choice([0, 0, random.randint(400, 3500)])
    return {
        "action_type": "Tax Notice Resolved",
        "domain": "Compliance",
        "state": state,
        "status": status,
        "risk_level": random.choice(RISK_LEVELS),
        "raw_log": f"TAX_NOTICE_RESOLVED: notice_id={notice_id}, state={state}, issue_type={issue_type}, status={status}",
        "fields": {"notice_id": notice_id, "issue_type": issue_type, "resolution": "Filed corrected response with agency" if status == "Completed" else "Under review by compliance team"},
        "time_saved_minutes": random.randint(60, 240),
        "money_protected": money,
    }


def _gen_duplicate_blocked(dt):
    amount = round(random.uniform(500, 12000), 2)
    return {
        "action_type": "Duplicate Blocked",
        "domain": "Payroll",
        "state": None,
        "status": "Blocked",
        "risk_level": "High",
        "raw_log": f"DUPLICATE_PAYMENT_BLOCKED: amount={amount}, employee={_employee_token()}, cycle=current",
        "fields": {"amount": amount, "employee_token": _employee_token(), "cycle": "current pay cycle"},
        "time_saved_minutes": random.randint(15, 45),
        "money_protected": amount,
    }


def _gen_payroll_filed(dt):
    cycle_type = random.choice(["Biweekly", "Semi-monthly", "Monthly"])
    employee_count = random.randint(8, 75)
    states = random.sample(STATES, k=random.randint(1, 4))
    return {
        "action_type": "Payroll Filed",
        "domain": "Payroll",
        "state": ", ".join(states),
        "status": "Completed",
        "risk_level": "Low",
        "raw_log": f"PAYROLL_FILED: cycle={cycle_type}, employees={employee_count}, states={states}",
        "fields": {"cycle_type": cycle_type, "employee_count": employee_count, "states": states},
        "time_saved_minutes": random.randint(90, 180),
        "money_protected": 0,
    }


def _gen_employee_onboarded(dt):
    apps = random.sample(CORE_APPS, k=random.randint(4, 8))
    time_taken = random.randint(3, 12)
    return {
        "action_type": "Employee Onboarded",
        "domain": "IT Fabric",
        "state": None,
        "status": "Completed",
        "risk_level": "Low",
        "raw_log": f"EMPLOYEE_ONBOARDED: employee={_employee_token()}, apps_provisioned={apps}, time_taken_minutes={time_taken}",
        "fields": {"employee_token": _employee_token(), "apps_provisioned": apps, "time_taken_minutes": time_taken},
        "time_saved_minutes": random.randint(60, 120),
        "money_protected": 0,
    }


def _gen_employee_offboarded(dt):
    apps = random.sample(CORE_APPS, k=random.randint(6, 10))
    time_taken = random.randint(2, 8)
    return {
        "action_type": "Employee Offboarded",
        "domain": "IT Fabric",
        "state": None,
        "status": "Completed",
        "risk_level": random.choice(["Medium", "High"]),
        "raw_log": f"EMPLOYEE_OFFBOARDED: employee={_employee_token()}, apps_revoked={apps}, device_status=wiped, time_taken_minutes={time_taken}",
        "fields": {"employee_token": _employee_token(), "apps_revoked": apps, "device_status": "wiped and reassigned", "time_taken_minutes": time_taken},
        "time_saved_minutes": random.randint(30, 60),
        "money_protected": 0,
    }


def _gen_regulation_updated(dt):
    state = random.choice(STATES)
    employees_affected = random.randint(5, 60)
    old_rate = round(random.uniform(1.0, 5.0), 1)
    new_rate = round(old_rate - random.uniform(0.5, 2.0), 1)
    return {
        "action_type": "Regulation Updated",
        "domain": "Compliance",
        "state": state,
        "status": "Completed",
        "risk_level": random.choice(["Medium", "High"]),
        "raw_log": f"WITHHOLDING_ADJUSTED: {state}, SUI {old_rate}%->{new_rate}%, employees_affected={employees_affected}",
        "fields": {"jurisdiction": state, "rule": f"SUI rate {old_rate}% -> {new_rate}%", "employees_affected": employees_affected},
        "time_saved_minutes": random.randint(120, 240),
        "money_protected": round(employees_affected * random.uniform(20, 60), 2),
    }


def _gen_deadline_filed(dt):
    state = random.choice(STATES)
    form = random.choice(FORMS)
    return {
        "action_type": "Deadline Filed",
        "domain": "Compliance",
        "state": state,
        "status": "Completed",
        "risk_level": random.choice(["Medium", "High"]),
        "raw_log": f"DEADLINE_FILED: form={form}, state={state}, filed_on_time=true",
        "fields": {"form": form, "state": state, "due_date": (dt + timedelta(days=random.randint(0, 3))).strftime("%Y-%m-%d")},
        "time_saved_minutes": random.randint(60, 180),
        "money_protected": random.randint(500, 2500),
    }


GENERATORS = [
    _gen_state_registration,
    _gen_tax_notice_resolved,
    _gen_duplicate_blocked,
    _gen_payroll_filed,
    _gen_employee_onboarded,
    _gen_employee_offboarded,
    _gen_regulation_updated,
    _gen_deadline_filed,
]


def generate_actions(count=60, seed=None):
    """Generate a list of synthetic agent action records, sorted newest first."""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    actions = []
    for i in range(count):
        dt = _random_timestamp()
        generator = random.choice(GENERATORS)
        record = generator(dt)
        record["id"] = f"act_{i:04d}"
        record["timestamp"] = dt.isoformat() + "Z"
        actions.append(record)

    actions.sort(key=lambda a: a["timestamp"], reverse=True)
    return actions


UPCOMING_FILINGS = [
    {"form": "Form 941", "name": "Federal Quarterly Payroll Tax Return", "agency": "IRS"},
    {"form": "DE-9", "name": "California Quarterly Wage Report", "agency": "CA EDD"},
    {"form": "NYS-45", "name": "NY Quarterly Combined Withholding Return", "agency": "NYS Dept. of Labor"},
    {"form": "RT-6", "name": "Florida Reemployment Tax Return", "agency": "FL Dept. of Revenue"},
    {"form": "Form 940", "name": "Federal Unemployment (FUTA) Annual Return", "agency": "IRS"},
    {"form": "UC-018", "name": "Texas Unemployment Insurance Report", "agency": "TX Workforce Commission"},
    {"form": "WA Paid Leave", "name": "Washington Paid Family & Medical Leave Report", "agency": "WA Employment Security Dept."},
    {"form": "MA PFML", "name": "Massachusetts Paid Family & Medical Leave Filing", "agency": "MA Dept. of Family & Medical Leave"},
]


def generate_calendar(count=8, seed=None):
    """Generate a list of upcoming compliance deadlines, sorted by due date."""
    if seed is not None:
        random.seed(seed + 1 if seed is not None else None)

    today = datetime.utcnow().date()
    items = []
    chosen = random.sample(UPCOMING_FILINGS, k=min(count, len(UPCOMING_FILINGS)))
    for i, filing in enumerate(chosen):
        days_away = random.randint(2, 60)
        due_date = today + timedelta(days=days_away)
        risk_level = "High" if days_away <= 7 else ("Medium" if days_away <= 21 else "Low")
        items.append({
            "id": f"cal_{i:04d}",
            "form": filing["form"],
            "name": filing["name"],
            "agency": filing["agency"],
            "due_date": due_date.isoformat(),
            "days_away": days_away,
            "status": "Will handle automatically",
            "risk_level": risk_level,
        })

    items.sort(key=lambda x: x["days_away"])
    return items
