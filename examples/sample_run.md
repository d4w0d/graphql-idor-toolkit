# Sample Run (Sanitized Demo)

This walkthrough uses the generic booking-platform schema in [`example_schema.graphql`](example_schema.graphql) — not a real target — to illustrate how the tool works end to end.

## Scenario

Account A (the tester's account) owns booking `1042`. The goal is to check whether `booking(id:)` enforces that the requester actually owns the booking they're asking for, or whether any authenticated user can pull any booking by ID.

## Command

```bash
python -m graphql_idor scan \
  --url https://demo.example-booking.com/graphql \
  --auth-header "Authorization: Bearer <account-A-token>" \
  --seed-id 1042
```

## Annotated output

```
[+] Introspection successful — 3 types found
[+] 3 candidate object-reference fields identified
[+] Testing field: booking(id: ID!)
    [!] Potential IDOR — booking(id=1041): Non-null response returned for booking(1041)
    [!] Potential IDOR — booking(id=1043): Non-null response returned for booking(1043)
[+] Testing field: bookingsByUser(userId: ID!)
[+] Testing field: user(id: ID!)
[+] Burp-ready requests exported to ./output/burp_requests.txt
[+] Scan complete — 3 candidate fields tested, 2 potential findings.
```

## Interpretation

Bookings `1041` and `1043` — sequential neighbors of the account's own booking `1042` — both returned data despite belonging to other users. This indicates `booking(id:)` performs no per-object authorization check; it only verifies the requester is authenticated, not that they own the requested object.

## Next steps (manual)

1. Confirm `1041`/`1043` genuinely belong to different accounts (not shared/public bookings).
2. Check the exported Burp request file and manually verify the response body contains sensitive data (destination, status) rather than a generic placeholder.
3. Write up the finding using the minimal PoC query only — do not include full response bodies containing other users' data in the report beyond what's needed to demonstrate impact.
