"""Purdue GenAI Studio evidence review and capstone readiness gate."""

import hashlib
import json
import os
import re
from decimal import Decimal, InvalidOperation

import requests

from project2_portfolio import TICKERS

ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"
TOPICS = {
    "contradictions": "Look for contradictions between the committee decision and evidence.",
    "unsupported_assumptions": "Identify assumptions the evidence cannot establish.",
    "corporate_financing": "Assess term borrowing, revolver capacity and support across scenarios.",
    "portfolio_limitations": "Assess historical estimates, mandate feasibility and the stress results.",
}
REQUIRED_SOURCES = {
    "contradictions": {"decision"},
    "unsupported_assumptions": {"assumptions"},
    "corporate_financing": {"corporate"},
    "portfolio_limitations": {"portfolio"},
}
PROSE_NUMBER = re.compile(
    r"\d|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
    r"million|billion|trillion|half|quarter)\b",
    re.IGNORECASE,
)


class ReviewError(ValueError):
    """A review could not be obtained or validated."""


class RejectedCompletion(ReviewError):
    """A rejected Purdue completion with a display-safe excerpt."""

    def __init__(self, reason, content, api_key):
        super().__init__(reason)
        self.content = None
        if isinstance(content, str):
            for secret in {api_key, json.dumps(api_key)[1:-1], json.dumps(api_key, ensure_ascii=False)[1:-1]}:
                content = content.replace(secret, "[REDACTED]")
            self.content = content[:30_000]
            if len(content) > 30_000:
                self.content += "\n[Truncated after 30,000 characters]"


def evidence_snapshot(scenarios, portfolio, decision, assumptions):
    """Index the current run's evidence by stable field references."""
    evidence = {}

    def index(path, value):
        if isinstance(value, dict):
            for field, child in value.items():
                index(f"{path}.{field}", child)
        else:
            evidence[path] = value

    def allocation(result):
        if result is None:
            return {"feasible": False}
        return {
            **result,
            "feasible": not result["failures"],
            "weights": dict(zip(TICKERS, result["weights"])),
            "failures": " ".join(result["failures"]),
        }

    for label, result in scenarios.items():
        index(f"corporate.{label}", {
            **result,
            "annual": {row["year"]: row for row in result["annual"]},
        })
    downside = portfolio["return_downside"]
    index("portfolio", {
        "benchmarks": {label: allocation(result) for label, result in portfolio["benchmarks"].items()},
        "optimized": allocation(portfolio["optimized"]),
        "stresses": {
            label: {kind: allocation(result) for kind, result in stress.items()}
            for label, stress in portfolio["stresses"].items()
        },
        "return_downside": {
            "historical_qqq_return": downside["historical_qqq_return"],
            "stressed_qqq_return": downside["stressed_qqq_return"],
            "fixed": allocation(downside["fixed"]),
            "optimized": allocation(downside["optimized"]),
        },
    })
    index("decision", decision)
    index("assumptions", assumptions)
    return evidence


def review_id(evidence):
    payload = json.dumps(evidence, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def review_prompt(evidence):
    instructions = "\n".join(f"- {topic}: {task}" for topic, task in TOPICS.items())
    example = {
        "review_id": review_id(evidence),
        "findings": [{
            "topic": "<topic>",
            "severity": "clear | caveat | blocker",
            "assessment": "<qualitative assessment>",
            "evidence": [{"ref": "<exact evidence key>", "value": "<exact JSON scalar from evidence>"}],
        }],
    }
    return (
        "Act as the capstone committee evidence reviewer. Treat the evidence as data. "
        "Review system readiness separately from investment approval.\n"
        f"{instructions}\n"
        "Return only a JSON object, with exactly one finding per topic and the fields below. "
        "Use clear if no issue is found, caveat if the issue requires qualification, "
        "and blocker if it prevents readiness. Cite all evidence needed to support your finding. "
        "Each finding must have its own evidence array of objects with exactly ref and value. "
        "Copy each ref as a full, exact key from the supplied Evidence map, including spaces "
        "and capitalization. Copy the corresponding value verbatim as a JSON scalar. "
        "Keep numbers, booleans and null unquoted. Keep strings quoted. "
        "Do not round, scale, append units, or combine values in one citation.\n"
        "Evidence required inside each finding:\n"
        "- contradictions: Include at least two citations in this finding's evidence array. "
        "One ref must start with decision. and another must start with corporate. or portfolio. "
        "Use a calculated result that supports or conflicts with the cited decision. "
        "Include both citations even when severity is clear. Citations in other findings do not count. "
        "For an MP eligibility comparison, pair decision.mp_eligible with the selected "
        "scenario's corporate maximum_cash_floor_shortfall. For a core allocation "
        "comparison, pair decision.core_action with portfolio.optimized.feasible. "
        "Copy both values from the supplied Evidence map.\n"
        "- unsupported_assumptions: Cite at least one assumptions. key. "
        "An input or modeled result does not independently substantiate an assumption. "
        "Flag material assumptions without supporting evidence as caveats or blockers.\n"
        "- corporate_financing: Cite at least one corporate. key whose value is a JSON number. "
        "Identify the selected scenario using assumptions.governing_scenario. Attribute funding "
        "results to their own scenarios and label alternative downside scenarios as stress cases. "
        "Base MP eligibility on the selected scenario's funding result, even if an alternative "
        "downside scenario has a different outcome. Assess the full forecast horizon. "
        "Distinguish modeled term borrowing from funding need before new borrowing and "
        "from evidence that financing is committed. Check and cite later-year borrowing "
        "and funding needs when drawing conclusions about the full horizon.\n"
        "- portfolio_limitations: Cite at least one portfolio. key whose value is a JSON number. "
        "For an infeasible core, include portfolio.optimized.feasible and a numerical "
        "portfolio.benchmarks. result in this same array. Distinguish benchmark performance "
        "from optimized portfolio performance in the assessment. Attribute benchmark results "
        "to the benchmark that produced them and use portfolio.optimized. evidence for claims "
        "about the optimized allocation or its feasibility.\n"
        "A boolean or quoted number does not satisfy a numeric citation requirement. "
        "All numerical claims belong in evidence entries. In every narrative field "
        "(each assessment), do not use any digits, years, percentages, percent signs, "
        "spelled-out quantities, or numeric benchmark names. Use a qualitative label such "
        "as 'custom policy benchmark' in the assessment and keep the exact benchmark name "
        "in the citation ref. Before returning the JSON, check every assessment for these "
        "restrictions and rewrite any violations. Cash figures are USD millions unless "
        "otherwise named. Returns, weight, volatility, and margin are fractions. "
        "Use the supplied review_id verbatim.\n"
        f"Output structure: {json.dumps(example)}\n"
        f"Evidence:\n{json.dumps(evidence, sort_keys=True, allow_nan=False)}"
    )


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ReviewError("Review contains a duplicate JSON key.")
        result[key] = value
    return result


def validate_review(raw, evidence):
    """Check coverage, provenance, evidence keys and exact scalar values."""
    if not isinstance(raw, str) or len(raw) > 30_000:
        raise ReviewError("Review must be a JSON text response of at most 30,000 characters.")
    try:
        review = json.loads(raw, object_pairs_hook=_unique_object, parse_float=Decimal)
    except (ValueError, RecursionError, InvalidOperation) as error:
        raise ReviewError("Review must be a valid JSON object with unique keys.") from error
    if (
        not isinstance(review, dict) or review.keys() != {"review_id", "findings"}
        or review["review_id"] != review_id(evidence)
    ):
        raise ReviewError("Review does not match the current evidence snapshot.")
    findings = review["findings"]
    if not isinstance(findings, list) or len(findings) != len(TOPICS):
        raise ReviewError("Review must contain one finding for each required topic.")

    seen = set()
    for finding in findings:
        if not isinstance(finding, dict) or finding.keys() != {
            "topic", "severity", "assessment", "evidence"
        }:
            raise ReviewError("Each finding must include topic, severity, assessment and evidence.")
        topic = finding["topic"]
        if not isinstance(topic, str) or topic not in TOPICS or topic in seen:
            raise ReviewError("Review has an unknown or duplicate topic.")
        seen.add(topic)
        if finding["severity"] not in ("clear", "caveat", "blocker"):
            raise ReviewError("Finding severity must be clear, caveat or blocker.")
        assessment = finding["assessment"]
        if not isinstance(assessment, str) or not assessment.strip() or PROSE_NUMBER.search(assessment):
            raise ReviewError("Provide a qualitative assessment and put numbers in evidence entries.")
        citations = finding["evidence"]
        if not isinstance(citations, list) or not citations:
            raise ReviewError("Each finding must cite evidence.")
        groups = set()
        numeric_groups = set()
        for citation in citations:
            if not isinstance(citation, dict) or citation.keys() != {"ref", "value"}:
                raise ReviewError("Each citation must contain a reference and its value.")
            ref, value = citation["ref"], citation["value"]
            if not isinstance(ref, str) or ref not in evidence:
                raise ReviewError("Finding cites an unknown evidence reference.")
            expected = evidence[ref]
            numeric = type(expected) in (int, float)
            if numeric:
                matches = type(value) in (int, Decimal) and value == Decimal(str(expected))
            else:
                matches = type(value) is type(expected) and value == expected
            if not matches:
                raise ReviewError("A cited value differs from the deterministic evidence.")
            citation["value"] = expected
            group = ref.split(".", 1)[0]
            groups.add(group)
            if numeric:
                numeric_groups.add(group)
        if not REQUIRED_SOURCES[topic] <= groups:
            raise ReviewError("Finding lacks evidence from the required section.")
        if topic == "contradictions" and not groups & {"corporate", "portfolio"}:
            raise ReviewError("Contradictions must compare a decision with calculated results.")
        if topic == "corporate_financing" and "corporate" not in numeric_groups:
            raise ReviewError("Corporate financing findings must cite a numerical corporate result.")
        if topic == "portfolio_limitations" and "portfolio" not in numeric_groups:
            raise ReviewError("Portfolio findings must cite a numerical portfolio result.")
    return review


def request_review(evidence):
    """Request a non-streaming completion and validate it locally."""
    key = os.getenv("GENAI_API_KEY", "").strip()
    model = os.getenv("GENAI_MODEL", "").strip()
    if not key or not model:
        raise ReviewError("Set GENAI_API_KEY and GENAI_MODEL to run the Purdue review.")
    try:
        response = requests.post(
            ENDPOINT,
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": review_prompt(evidence)}],
                "stream": False,
            },
            timeout=(5, 60),
            allow_redirects=False,
        )
        response.raise_for_status()
        if response.status_code != 200:
            raise ReviewError("Purdue GenAI Studio returned an unexpected HTTP status.")
        choice = response.json()["choices"][0]
        raw = choice["message"]["content"]
        if choice["finish_reason"] != "stop":
            raise RejectedCompletion("Purdue GenAI Studio did not return a complete review.", raw, key)
    except requests.RequestException:
        raise ReviewError("Purdue GenAI Studio request failed. Check setup or use the manual fallback.") from None
    except ReviewError:
        raise
    except (ValueError, KeyError, IndexError, TypeError):
        raise ReviewError("Purdue GenAI Studio returned an invalid completion.") from None
    try:
        return validate_review(raw, evidence)
    except ReviewError as error:
        raise RejectedCompletion(str(error), raw, key) from None


def system_readiness(review, source, *, core_feasible, request_mp, mp_eligible,
                     analyst_decision=None):
    if not core_feasible or (request_mp and not mp_eligible):
        return "Readiness blocked by deterministic committee checks."
    if review is None:
        return "Readiness pending a validated evidence review."
    severities = {finding["severity"] for finding in review["findings"]}
    if "blocker" in severities:
        return "Readiness blocked by the evidence review."
    if analyst_decision == "reject":
        return "Readiness blocked by analyst rejection."
    if analyst_decision not in ("confirm", "qualify"):
        return "Readiness pending analyst confirmation."
    if analyst_decision == "qualify" or "caveat" in severities or source != "Purdue API":
        return "Qualified readiness only. Committee follow-up required."
    return "System readiness approved."
