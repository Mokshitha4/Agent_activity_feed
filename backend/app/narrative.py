"""Plain-English narrative generation for agent actions.

Converts a raw machine-style log line into one founder-friendly
sentence. Tries providers in this order:

1. Anthropic Claude API, if ANTHROPIC_API_KEY is set.
2. GitHub Models (free inference API), if GITHUB_TOKEN is set. Several
   models are tried in sequence since each has its own small daily
   rate limit (~150 requests/day on the free tier).
3. A deterministic template-based fallback, so the demo always works
   with zero configuration.
"""

import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

ANTHROPIC_MODEL = "claude-sonnet-4-5"

# Tried in order. Each model on GitHub Models has its own independent
# free-tier daily rate limit, so falling through to the next model on
# a rate-limit/error effectively multiplies the daily budget.
GITHUB_MODELS_ENDPOINT = "https://models.inference.ai.azure.com"
GITHUB_MODELS_FALLBACK_CHAIN = [
    "gpt-4o-mini",
    "Meta-Llama-3.1-8B-Instruct",
    "Phi-3.5-mini-instruct",
    "Mistral-small",
]

SYSTEM_PROMPT = (
    "You translate raw internal log lines from an HR/payroll/compliance "
    "automation platform into a single short, plain-English sentence for "
    "a non-technical startup founder. Be concrete, confident, and concise "
    "(max 2 sentences). Do not use jargon. Do not mention 'logs' or "
    "'system'. Write in the past tense, as a completed or in-progress action."
)

_anthropic_client = None
if ANTHROPIC_API_KEY:
    try:
        import anthropic
        _anthropic_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    except Exception:
        _anthropic_client = None

_github_client = None
if GITHUB_TOKEN:
    try:
        from openai import OpenAI
        _github_client = OpenAI(base_url=GITHUB_MODELS_ENDPOINT, api_key=GITHUB_TOKEN)
    except Exception:
        _github_client = None


def _call_anthropic(user_content):
    message = _anthropic_client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=120,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()


def _call_github_models(user_content):
    """Try each model in the fallback chain until one succeeds."""
    last_error = None
    for model in GITHUB_MODELS_FALLBACK_CHAIN:
        try:
            response = _github_client.chat.completions.create(
                model=model,
                max_tokens=120,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
            )
            text = (response.choices[0].message.content or "").strip()
            if text:
                return text
        except Exception as exc:
            last_error = exc
            continue
    if last_error is not None:
        raise last_error
    return ""


def _call_llm(user_content):
    """Try Anthropic, then GitHub Models, returning None if neither works."""
    if _anthropic_client is not None:
        try:
            text = _call_anthropic(user_content)
            if text:
                return text
        except Exception:
            pass

    if _github_client is not None:
        try:
            text = _call_github_models(user_content)
            if text:
                return text
        except Exception:
            pass

    return None


def _mock_narrative(action):
    """Template-based fallback narrative, used when no LLM provider is available."""
    a = action["action_type"]
    f = action["fields"]

    if a == "State Registration":
        return f"Registered your business with {f['agency']} in {f['state']}, a process that typically takes {f['days_to_complete']} days."
    if a == "Tax Notice Resolved":
        if action["status"] == "Completed":
            return f"Resolved a {f['issue_type'].lower()} from {action['state']} by filing a corrected response. No action needed from you."
        return f"Received a {f['issue_type'].lower()} from {action['state']} (notice {f['notice_id']}) and is researching it — expect resolution within 24 hours."
    if a == "Duplicate Blocked":
        return f"Caught and blocked a duplicate payment of ${f['amount']:,.2f} before it went out, flagging it for your review."
    if a == "Payroll Filed":
        states = ", ".join(f["states"])
        return f"Ran {f['cycle_type'].lower()} payroll for {f['employee_count']} employees across {states}, filing all required state taxes automatically."
    if a == "Employee Onboarded":
        return f"Onboarded a new employee in {f['time_taken_minutes']} minutes, provisioning {len(f['apps_provisioned'])} apps including {', '.join(f['apps_provisioned'][:3])}."
    if a == "Employee Offboarded":
        return f"Offboarded a departing employee in {f['time_taken_minutes']} minutes — revoking access to {len(f['apps_revoked'])} apps and wiping their device."
    if a == "Regulation Updated":
        return f"Detected a tax rate change in {f['jurisdiction']} ({f['rule']}) and automatically updated payroll for {f['employees_affected']} affected employees."
    if a == "Deadline Filed":
        return f"Filed {f['form']} for {f['state']} ahead of the deadline, keeping you in good standing with the agency."
    return "Completed an automated action on your behalf."


def generate_narrative(action):
    """Return a single plain-English sentence describing this action."""
    user_content = f"Raw log: {action['raw_log']}\nStatus: {action['status']}"
    text = _call_llm(user_content)
    return text or _mock_narrative(action)


def generate_monthly_summary(actions, metrics):
    """Return a single-sentence monthly summary for the dashboard banner."""
    prompt = (
        f"This month's agents completed {metrics['tasks_completed']} tasks, "
        f"saved {metrics['hours_saved']} hours, protected ${metrics['money_protected']:,.0f}, "
        f"and the founder logged into {metrics['portals_avoided']} government portals "
        f"(target is zero). Write one confident, plain-English sentence summarizing "
        f"this for the founder, in the style of a status banner."
    )
    text = _call_llm(prompt)
    return text or _mock_summary(metrics)


def _mock_summary(metrics):
    return (
        f"Handled {metrics['tasks_completed']} tasks this month, saved your team "
        f"{metrics['hours_saved']} hours, and protected ${metrics['money_protected']:,.0f} "
        f"in potential penalties and errors. You logged into {metrics['portals_avoided']} "
        f"government portals."
    )
