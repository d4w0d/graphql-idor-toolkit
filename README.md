# GraphQL IDOR Toolkit

Automated discovery and PoC generation for Insecure Direct Object Reference (IDOR) vulnerabilities in GraphQL APIs.

> Built for authorized penetration testing and bug bounty research. See [Responsible Use](#responsible-use) before running this against any target.

## Why

REST-focused IDOR scanners are common; GraphQL-native tooling is not. GraphQL's flexible query structure, nested resolvers, and introspection make it easy to miss authorization gaps that traditional scanners don't understand. This toolkit parses a target's GraphQL schema, identifies object-reference fields (IDs, UUIDs, slugs), and generates minimal proof-of-concept queries to test whether authorization is enforced per-object rather than just per-endpoint.

## Features

- **Schema introspection** — pulls and parses the target's GraphQL schema (or accepts a local `.graphql` file if introspection is disabled)
- **Reference field detection** — flags fields likely to reference user-owned objects (`id`, `userId`, `orderId`, etc.)
- **Minimal PoC query generation** — builds the smallest possible query needed to demonstrate access to an object
- **ID fuzzing** — tests sequential IDs, UUID variations, and cross-account substitution
- **Burp Suite export** — outputs ready-to-import request files for manual follow-up
- **Sanitized reporting** — generates a findings summary suitable for a bug bounty report

## Quick Start

```bash
pip install -r requirements.txt

# Point at a target with introspection enabled
python -m graphql_idor scan --url https://api.target.com/graphql --auth-header "Authorization: Bearer <token>"

# Or supply a schema file directly if introspection is disabled
python -m graphql_idor scan --schema examples/example_schema.graphql --url https://api.target.com/graphql
```

Example output:

```
[+] Introspection successful — 42 types found
[+] 6 candidate object-reference fields identified
[+] Testing field: order(id: ID!)
    [!] Potential IDOR — accessed order 1042 using session for user 1041
[+] Burp-ready requests exported to ./output/burp_requests.txt
```

See [`examples/sample_run.md`](examples/sample_run.md) for a full annotated walkthrough against a sanitized demo schema.

## Installation

Requires Python 3.10+.

```bash
git clone https://github.com/d4w0d/graphql-idor-toolkit.git
cd graphql-idor-toolkit
pip install -r requirements.txt
```

## Usage

```
graphql-idor scan [OPTIONS]

Options:
  --url TEXT              Target GraphQL endpoint
  --schema PATH           Local schema file (skips introspection)
  --auth-header TEXT      Authorization header for the primary test account
  --secondary-auth TEXT   Optional second account for cross-account IDOR testing
  --output PATH           Directory for reports and Burp exports (default: ./output)
  --rate-limit INT        Requests per second (default: 5)
```

## Methodology

The general testing approach is documented in [`docs/methodology.md`](docs/methodology.md) — covers how candidate fields are prioritized, how PoC queries are minimized, and how findings are validated before being reported.

## Responsible Use

This tool is intended **only** for use against systems you own, or where you have explicit written authorization to test (e.g., an active bug bounty program scope). Unauthorized access to computer systems is illegal in most jurisdictions.

Before scanning any target:
- Confirm the target is in-scope for a bug bounty or pentest engagement
- Respect rate limits and program-specific testing restrictions
- Never exfiltrate or retain data beyond what's needed to demonstrate impact
- Report findings through the program's official disclosure channel

Full disclaimer: [`docs/responsible_disclosure.md`](docs/responsible_disclosure.md)

## Contributing

Issues and PRs welcome. Please open an issue to discuss significant changes before submitting a PR. See [`tests/`](tests/) for the existing test suite — new detection logic should include corresponding tests.

## License

MIT — see [LICENSE](LICENSE).

## Author

Built by [d4w0d] — penetration tester and bug bounty researcher focused on API and cloud security. [LinkedIn](#) · [HackerOne profile](#)
