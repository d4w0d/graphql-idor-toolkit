"""
Schema introspection and parsing.

Either pulls the schema live via the standard GraphQL introspection query,
or loads a local .graphql SDL file when introspection is disabled on the target.
"""

from __future__ import annotations

import logging
from typing import Optional

from .utils import GraphQLClient

logger = logging.getLogger("graphql_idor")

INTROSPECTION_QUERY = """
query IntrospectionQuery {
  __schema {
    types {
      name
      kind
      fields {
        name
        args { name type { name kind ofType { name kind } } }
        type { name kind ofType { name kind } }
      }
    }
  }
}
"""


def fetch_schema(client: GraphQLClient) -> Optional[dict]:
    """Attempt live introspection. Returns None if disabled/blocked."""
    try:
        result = client.query(INTROSPECTION_QUERY)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Introspection request failed: %s", exc)
        return None

    if "errors" in result and "data" not in result:
        logger.warning("Introspection appears disabled on this endpoint.")
        return None

    schema = result.get("data", {}).get("__schema")
    if not schema:
        logger.warning("Introspection returned no schema data.")
        return None

    type_count = len(schema.get("types", []))
    logger.info("Introspection successful — %d types found", type_count)
    return schema


def load_schema_file(path: str) -> str:
    """Load a local .graphql SDL file as raw text (fallback parsing path)."""
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()
