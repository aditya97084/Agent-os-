"""Prompt building and optional OpenAI-powered startup analysis."""
from __future__ import annotations
import json
import os
from typing import Any

MODES = {
    "Idea validation": "Evaluate the problem, customer, urgency, alternatives, assumptions, and cheapest demand tests.",
    "Customer discovery": "Define the ideal customer, buying triggers, interview plan, non-leading questions, and outreach.",
    "Business model": "Compare revenue models, pricing hypotheses, cost drivers, and unit-economics experiments.",
    "MVP roadmap": "Define the smallest useful product, user journey, must-have features, milestones, and acceptance criteria.",
    "Go-to-market": "Create positioning, initial niche, channel experiments, first-customer plan, and a 30-day launch sequence.",
    "Startup setup checklist": "Create an operational checklist for customer, product, finance, security, compliance discovery, and launch readiness. Flag legal and tax items for local professional review.",
    "Founder problem solver": "Diagnose the current blocker, separate symptoms from root-cause hypotheses, compare options, and recommend the smallest next action.",
}

OUTPUT_SCHEMA = {
    "executive_summary": "Concise decision-oriented summary",
    "problem_and_customer": ["Problem statement", "Likely customer", "Current alternatives"],
    "evidence_vs_assumptions": [{"item": "claim", "status": "evidence | assumption | unknown", "how_to_verify": "specific method"}],
    "opportunity_score": {"pain": "1-5 with rationale", "frequency": "1-5 with rationale", "willingness_to_pay": "1-5 with rationale", "reachability": "1-5 with rationale", "confidence": "low | medium | high", "note": "Directional hypothesis, not market proof"},
    "customer_discovery": {"ideal_customer_profile": "Specific initial segment", "interview_questions": ["Non-leading question"], "outreach_message": "Short first-contact message"},
    "business_model": {"options": ["Revenue model and why it may fit"], "pricing_hypotheses": ["Testable pricing hypothesis"], "cost_drivers": ["Major cost to measure"]},
    "mvp": {"one_sentence_promise": "Outcome for the first user", "must_have_features": ["Feature"], "not_now": ["Excluded feature"], "success_metric": "Measurable outcome metric"},
    "experiments": [{"name": "Experiment", "hypothesis": "What must be true", "method": "How to run it", "time_days": 7, "success_threshold": "Predefined threshold"}],
    "30_day_plan": [{"week": 1, "focus": "Focus", "tasks": ["Task"], "deliverable": "Evidence or asset"}],
    "risks": [{"risk": "Risk", "severity": "low | medium | high", "mitigation": "Action"}],
    "next_3_actions": ["Specific action"],
    "open_questions": ["Question that materially changes the plan"],
    "disclaimer": "Unverified hypotheses must be tested with real customers."
}


def build_prompt(mode: str, context: dict[str, Any]) -> str:
    """Return a copy-ready prompt, usable without an API connection."""
    objective = MODES.get(mode)
    if not objective:
        raise ValueError(f"Unknown workflow: {mode}")
    payload = json.dumps(context, ensure_ascii=False, indent=2)
    schema = json.dumps(OUTPUT_SCHEMA, ensure_ascii=False, indent=2)
    return f"""You are StartupPilot, a rigorous early-stage startup operator and research analyst.

WORKFLOW: {mode}
OBJECTIVE: {objective}

FOUNDER INPUT (unverified user-provided context):
{payload}

INSTRUCTIONS:
- Be practical, skeptical, specific, and founder-friendly.
- Never invent competitor names, market sizes, customer quotes, regulations, traction, or statistics.
- Mark every material claim as evidence, assumption, or unknown.
- When external research is unavailable, say so and provide a verification method.
- Prioritize low-cost validation before product development or paid marketing.
- Tailor the plan to the stated country, budget, stage, team, and time constraints.
- Never guarantee success, revenue, funding, or product-market fit.
- For legal, tax, incorporation, privacy, or regulatory topics, provide discovery checklists only and recommend qualified local review.
- Include measurable thresholds so the founder can decide whether to continue, change direction, or stop.
- Return valid JSON only, matching this schema:
{schema}
"""


def run_analysis(prompt: str, api_key: str | None = None, model: str | None = None) -> dict[str, Any]:
    """Call the OpenAI API. The key is passed at runtime and never written to disk."""
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("Set OPENAI_API_KEY or enter a key in the app.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("OpenAI package is missing. Run pip install -r requirements.txt.") from exc
    client = OpenAI(api_key=key)
    response = client.chat.completions.create(
        model=model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Return only valid JSON. Never claim unverified research is fact."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    content = response.choices[0].message.content or "{}"
    try:
        result = json.loads(content)
    except json.JSONDecodeError as exc:
        raise RuntimeError("The model returned invalid JSON. Try again or choose another model.") from exc
    if not isinstance(result, dict):
        raise RuntimeError("The model response was not a JSON object.")
    return result


def result_to_markdown(result: dict[str, Any]) -> str:
    """Render the main result fields into a portable Markdown report."""
    fence = chr(96) * 3
    lines = ["# StartupPilot AI — Founder Brief", ""]
    sections = [
        ("Executive summary", "executive_summary"),
        ("Problem and customer", "problem_and_customer"),
        ("Evidence vs assumptions", "evidence_vs_assumptions"),
        ("Opportunity score", "opportunity_score"),
        ("Customer discovery", "customer_discovery"),
        ("Business model", "business_model"),
        ("MVP", "mvp"),
        ("Experiments", "experiments"),
        ("30-day plan", "30_day_plan"),
        ("Risks", "risks"),
        ("Next 3 actions", "next_3_actions"),
        ("Open questions", "open_questions"),
    ]
    for heading, key in sections:
        value = result.get(key)
        if value is not None:
            lines.extend([f"## {heading}", "", f"{fence}json", json.dumps(value, ensure_ascii=False, indent=2), fence, ""])
    if result.get("disclaimer"):
        lines.extend(["---", str(result["disclaimer"]), ""])
    return "\\n".join(lines)
