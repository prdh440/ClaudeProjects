"""
AI-powered resolution generator.
Takes the problem statement + top fuzzy-matched candidates and returns
a structured resolution using Claude.

If no API key is configured, falls back to the best fuzzy match.
"""
from __future__ import annotations
import json
from backend.config import settings
from backend.models.db_models import KnownError, Incident


def _format_candidate(c: dict) -> str:
    rec = c["record"]
    if isinstance(rec, KnownError):
        return f"""
[KNOWN ERROR: {rec.error_code}]
Title: {rec.title}
Symptoms: {rec.symptoms}
Root Cause: {rec.root_cause}
Workaround: {rec.workaround}
Permanent Fix: {rec.permanent_fix}
Category: {rec.category} | Severity: {rec.severity}
Match Score: {c['fuzzy_score']:.0f}/100
"""
    if isinstance(rec, Incident):
        return f"""
[PAST INCIDENT: {rec.incident_id}]
Title: {rec.title}
Description: {rec.description}
Symptoms: {rec.symptoms}
Root Cause: {rec.root_cause}
Resolution: {rec.resolution}
Category: {rec.category} | Resolution Time: {rec.resolution_time_mins} mins
Match Score: {c['fuzzy_score']:.0f}/100
"""
    return ""


def _fallback_resolution(query: str, candidates: list[dict]) -> dict:
    """Used when no API key is set — returns best fuzzy match directly."""
    if not candidates:
        return {
            "resolution":    "No matching records found in the KEDB or incident history for this problem statement.",
            "confidence":    0.0,
            "primary_source": "none",
            "workaround":    None,
            "permanent_fix": None,
        }

    best = candidates[0]
    rec  = best["record"]
    conf = round(best["fuzzy_score"] / 100, 2)

    if isinstance(rec, KnownError):
        return {
            "resolution":    f"**{rec.title}** ({rec.error_code})\n\n**Root Cause:** {rec.root_cause}\n\n**Workaround:** {rec.workaround}\n\n**Permanent Fix:** {rec.permanent_fix}",
            "confidence":    conf,
            "primary_source": "kedb",
            "workaround":    rec.workaround,
            "permanent_fix": rec.permanent_fix,
        }
    if isinstance(rec, Incident):
        return {
            "resolution":    f"**Similar Past Incident: {rec.incident_id} — {rec.title}**\n\n**Root Cause:** {rec.root_cause}\n\n**How It Was Resolved:** {rec.resolution}",
            "confidence":    conf,
            "primary_source": "incident",
            "workaround":    None,
            "permanent_fix": None,
        }
    return {"resolution": "Unknown", "confidence": 0.0, "primary_source": "none", "workaround": None, "permanent_fix": None}


SYSTEM_PROMPT = """You are a senior IT support engineer and incident resolver with deep expertise in infrastructure, databases, application performance, security, and DevOps.

You have access to a Known Error Database (KEDB) and a history of past incidents with their resolutions. When given a problem statement and candidate matching records, you must:

1. Determine which candidate(s) best match the described problem
2. Generate a clear, actionable resolution based on the matching records
3. Separate the immediate workaround (stop the bleeding) from the permanent fix
4. Assign a confidence score (0.0–1.0) based on how well the candidates match

Respond ONLY with valid JSON in this exact structure:
{
  "resolution": "detailed explanation of what this problem is and how to resolve it",
  "confidence": 0.85,
  "primary_source": "kedb" or "incident" or "none",
  "workaround": "immediate steps to restore service",
  "permanent_fix": "steps to prevent recurrence"
}

Be specific. Reference error codes and incident IDs from the matching records. If no candidates match well (score < 30), say so honestly and provide generic guidance. Never invent resolutions not grounded in the provided records."""


def resolve(query: str, candidates: list[dict]) -> dict:
    """
    Call Claude to generate a resolution. Falls back to fuzzy best-match
    if no API key is configured.
    """
    if not settings.anthropic_api_key:
        return _fallback_resolution(query, candidates)

    import anthropic
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    candidates_text = "\n".join(_format_candidate(c) for c in candidates) if candidates else "No matching records found."

    user_message = f"""Problem Statement:
{query}

---
Top Matching Records from KEDB and Incident History:
{candidates_text}

Based on these records, provide the resolution."""

    try:
        response = client.messages.create(
            model="claude-opus-4-8",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        text = response.content[0].text.strip()

        # Extract JSON even if model wraps it in markdown
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]

        result = json.loads(text)
        return {
            "resolution":    result.get("resolution", ""),
            "confidence":    float(result.get("confidence", 0.5)),
            "primary_source": result.get("primary_source", "none"),
            "workaround":    result.get("workaround"),
            "permanent_fix": result.get("permanent_fix"),
        }
    except Exception as e:
        # Graceful fallback on any AI error
        fallback = _fallback_resolution(query, candidates)
        fallback["resolution"] = f"[AI service error: {str(e)}]\n\n" + fallback["resolution"]
        return fallback
