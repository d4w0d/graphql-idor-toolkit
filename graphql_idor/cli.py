"""
Command-line entry point.

    graphql-idor scan --url https://api.target.com/graphql --auth-header "Authorization: Bearer <token>"
"""

from __future__ import annotations

import argparse
import logging
import sys

from .burp_export import export_requests
from .id_fuzzer import summarize_findings, test_candidate
from .introspection import fetch_schema
from .query_builder import build_poc_query, find_candidate_fields
from .utils import GraphQLClient, parse_auth_header, setup_logging

logger = logging.getLogger("graphql_idor")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="graphql-idor",
        description="Schema-aware IDOR discovery and PoC generation for GraphQL APIs.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Introspect a target and test candidate fields for IDOR")
    scan.add_argument("--url", required=True, help="Target GraphQL endpoint")
    scan.add_argument("--schema", help="Local schema file (skips live introspection)")
    scan.add_argument("--auth-header", help="e.g. 'Authorization: Bearer <token>'")
    scan.add_argument(
        "--seed-id",
        help="A known-good object ID belonging to the authenticated account, "
        "used as the basis for generating test variants",
    )
    scan.add_argument("--output", default="./output", help="Directory for reports/exports")
    scan.add_argument("--rate-limit", type=float, default=5.0, help="Requests per second")
    scan.add_argument("--verbose", action="store_true")

    return parser


def run_scan(args: argparse.Namespace) -> int:
    setup_logging(verbose=args.verbose)

    headers = parse_auth_header(args.auth_header)
    client = GraphQLClient(url=args.url, headers=headers, rate_limit=args.rate_limit)

    if args.schema:
        logger.warning(
            "Local schema file parsing (SDL) is not yet implemented in this scaffold — "
            "falling back to live introspection."
        )

    schema = fetch_schema(client)
    if not schema:
        logger.error(
            "Could not obtain a schema (introspection disabled and no --schema fallback "
            "implemented yet). Exiting."
        )
        return 1

    candidates = find_candidate_fields(schema)
    if not candidates:
        logger.info("No candidate object-reference fields found. Nothing to test.")
        return 0

    if not args.seed_id:
        logger.warning(
            "No --seed-id supplied — printing candidate fields only, "
            "no live requests will be sent."
        )
        for c in candidates:
            print(f"  {c.parent_type}.{c.field_name}({c.arg_name}: {c.arg_type})")
        return 0

    all_findings = []
    poc_queries = []
    for candidate in candidates:
        logger.info("Testing field: %s(%s: %s)", candidate.field_name, candidate.arg_name, candidate.arg_type)
        findings = test_candidate(client, candidate, args.seed_id)
        all_findings.extend(findings)
        poc_queries.append(build_poc_query(candidate, args.seed_id))

    hits = summarize_findings(all_findings)
    for hit in hits:
        logger.warning(
            "[!] Potential IDOR — %s(%s=%s): %s",
            hit.candidate.field_name, hit.candidate.arg_name, hit.id_tested, hit.detail,
        )

    export_path = export_requests(poc_queries, args.url, headers, args.output)
    logger.info("Burp-ready requests exported to %s", export_path)

    logger.info(
        "Scan complete — %d candidate fields tested, %d potential findings.",
        len(candidates), len(hits),
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        return run_scan(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
