"""
Generates ID variations to test against a candidate field, and evaluates
whether a response indicates unauthorized cross-object access.
"""

from __future__ import annotations

import logging
import re
import uuid
from dataclasses import dataclass
from typing import Iterable, Optional

from .query_builder import CandidateField, PoCQuery, build_poc_query
from .utils import GraphQLClient

logger = logging.getLogger("graphql_idor")

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)


@dataclass
class Finding:
    candidate: CandidateField
    id_tested: str
    status: str  # "access_granted", "denied", "error"
    detail: str = ""


def generate_id_variants(seed_id: str, count: int = 5) -> list[str]:
    """
    Given a known-good ID (belonging to the authenticated test account),
    generate plausible neighboring IDs to test.
    """
    variants: list[str] = []

    if seed_id.isdigit():
        base = int(seed_id)
        # Sequential neighbors in both directions — classic IDOR surface.
        for offset in range(1, count + 1):
            variants.append(str(base - offset))
        for offset in range(1, count + 1):
            variants.append(str(base + offset))
    elif UUID_RE.match(seed_id):
        # Can't predict a real UUID, but include a handful of random ones
        # to check whether the endpoint leaks distinguishing error messages
        # (existence oracle) even without a valid hit.
        variants = [str(uuid.uuid4()) for _ in range(count)]
    else:
        # Unknown ID shape — try incrementing trailing digits, if any.
        match = re.search(r"(\d+)$", seed_id)
        if match:
            prefix = seed_id[: match.start()]
            num = int(match.group(1))
            for offset in range(1, count + 1):
                variants.append(f"{prefix}{num - offset}")
                variants.append(f"{prefix}{num + offset}")
        else:
            logger.debug("Could not infer ID pattern for seed %r; skipping fuzz", seed_id)

    return variants


def test_candidate(
    client: GraphQLClient,
    candidate: CandidateField,
    seed_id: str,
    variant_count: int = 5,
) -> list[Finding]:
    """
    Runs the seed ID plus generated variants against a candidate field
    and classifies each response.
    """
    findings: list[Finding] = []
    ids_to_test = [seed_id] + generate_id_variants(seed_id, count=variant_count)

    for id_value in ids_to_test:
        poc = build_poc_query(candidate, id_value)
        try:
            result = client.query(poc.query, poc.variables)
        except Exception as exc:  # noqa: BLE001
            findings.append(
                Finding(candidate=candidate, id_tested=id_value, status="error", detail=str(exc))
            )
            continue

        findings.append(_classify_response(candidate, id_value, result))

    return findings


def _classify_response(candidate: CandidateField, id_value: str, result: dict) -> Finding:
    data = result.get("data") or {}
    errors = result.get("errors")
    field_data = data.get(candidate.field_name)

    if field_data:
        return Finding(
            candidate=candidate,
            id_tested=id_value,
            status="access_granted",
            detail=f"Non-null response returned for {candidate.field_name}({id_value})",
        )
    if errors:
        return Finding(
            candidate=candidate,
            id_tested=id_value,
            status="denied",
            detail=str(errors[0].get("message", "unspecified error")),
        )
    return Finding(
        candidate=candidate,
        id_tested=id_value,
        status="denied",
        detail="Null response, no error — likely not found or access denied",
    )


def summarize_findings(findings: Iterable[Finding]) -> list[Finding]:
    """Filter down to only the findings worth reporting (access_granted)."""
    return [f for f in findings if f.status == "access_granted"]
