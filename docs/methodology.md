# Methodology

## 1. Schema acquisition

The tool first attempts live GraphQL introspection against the target endpoint. If introspection is disabled (common on hardened production APIs), a local `.graphql` SDL file can be supplied instead.

## 2. Candidate field identification

Every field and argument name in the schema is checked against a list of naming patterns commonly associated with object references (`id`, `userId`, `orderId`, `invoiceId`, etc.). This is a heuristic, not a guarantee — schemas that use non-obvious naming will need manual review of the full introspection dump.

## 3. Minimal PoC construction

For each candidate field, the smallest possible query is built: only `id` and `__typename` are requested by default. This keeps PoCs minimal for reporting and avoids pulling more data than needed to prove access.

## 4. ID variant generation

Using a known-good "seed" ID (an object the authenticated test account legitimately owns), the tool generates plausible neighboring IDs:

- **Sequential/numeric IDs** — tests `id - n` through `id + n`.
- **UUIDs** — cannot be predicted, but random UUIDs are tested to check for existence-oracle behavior (e.g., distinguishable "not found" vs. "forbidden" errors, which itself can be an information disclosure finding).
- **Composite/prefixed IDs** — attempts to isolate and increment a trailing numeric segment.

## 5. Response classification

Each response is classified as:
- **access_granted** — a non-null object was returned for an ID not belonging to the test account.
- **denied** — a GraphQL error or null result was returned.
- **error** — the request itself failed (network/auth issue, not a security finding).

## 6. Validation before reporting

Automated findings should always be manually re-verified before submission — confirm the returned object genuinely belongs to a different account/context, not just a differently-scoped but still-authorized resource (e.g., a public/shared object).

## Limitations

- Heuristic field detection will miss non-obviously-named reference fields — always review the full schema dump for a thorough assessment.
- Mutation-based IDOR (e.g., updating/deleting another user's object) is not yet covered by this scaffold — see open issues.
- Nested/multi-hop object references (object A → object B → sensitive field) require manual query construction beyond this tool's current automation.
