"""
Identifies likely object-reference fields from an introspected schema
and builds minimal PoC queries to test per-object authorization.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger("graphql_idor")

# Field/argument name fragments that commonly indicate an object reference.
REFERENCE_HINTS = (
    "id", "uuid", "userid", "orderid", "accountid",
    "customerid", "profileid", "invoiceid", "bookingid", "ticketid",
)

# Scalar leaf fields to request when we don't know the object's shape.
# Kept intentionally minimal — the goal is existence/access proof, not data dump.
DEFAULT_LEAF_FIELDS = ("id", "__typename")


@dataclass
class CandidateField:
    parent_type: str
    field_name: str
    arg_name: str
    arg_type: str


@dataclass
class PoCQuery:
    candidate: CandidateField
    query: str
    variables: dict = field(default_factory=dict)
    description: str = ""


def _looks_like_reference(name: str) -> bool:
    lowered = name.lower()
    return any(hint in lowered for hint in REFERENCE_HINTS)


def find_candidate_fields(schema: dict) -> list[CandidateField]:
    """
    Walk the introspected schema and flag query fields whose arguments
    look like they accept an object identifier (id, orderId, etc).
    """
    candidates: list[CandidateField] = []
    types = schema.get("types", [])

    for gql_type in types:
        type_name = gql_type.get("name", "")
        if type_name.startswith("__"):
            continue  # skip introspection meta-types

        for f in gql_type.get("fields") or []:
            field_name = f.get("name", "")
            for arg in f.get("args") or []:
                arg_name = arg.get("name", "")
                if _looks_like_reference(arg_name) or _looks_like_reference(field_name):
                    arg_type_info = arg.get("type") or {}
                    arg_type = arg_type_info.get("name") or (
                        arg_type_info.get("ofType") or {}
                    ).get("name", "ID")
                    candidates.append(
                        CandidateField(
                            parent_type=type_name,
                            field_name=field_name,
                            arg_name=arg_name,
                            arg_type=arg_type or "ID",
                        )
                    )

    logger.info("%d candidate object-reference fields identified", len(candidates))
    return candidates


def build_poc_query(candidate: CandidateField, id_value: str) -> PoCQuery:
    """
    Build the smallest possible query to test access to a single object
    via the candidate field, requesting only minimal leaf fields.
    """
    leaf_fields = " ".join(DEFAULT_LEAF_FIELDS)
    query = (
        f"query TestIDOR($val: {candidate.arg_type}!) {{\n"
        f"  {candidate.field_name}({candidate.arg_name}: $val) {{\n"
        f"    {leaf_fields}\n"
        f"  }}\n"
        f"}}"
    )
    variables = {"val": id_value}
    description = (
        f"Requests {candidate.parent_type}.{candidate.field_name} "
        f"using {candidate.arg_name}={id_value!r}"
    )
    return PoCQuery(candidate=candidate, query=query, variables=variables, description=description)
