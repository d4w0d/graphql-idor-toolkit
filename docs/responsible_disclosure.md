# Responsible Use & Disclosure

This tool is built for **authorized security testing only** — bug bounty programs you're enrolled in, penetration test engagements with a signed scope, or systems you personally own.

## Before you scan

- Confirm the target is explicitly in-scope for your engagement or bounty program.
- Read the program's rules of engagement — some explicitly disallow automated scanning, ID enumeration, or require rate limits.
- Never run this against production systems without written authorization.

## While testing

- Keep `--rate-limit` conservative on shared/production infrastructure.
- Stop as soon as access is demonstrated — do not enumerate further than needed to prove the finding.
- Do not download, store, or exfiltrate data belonging to other users beyond the minimum needed for a PoC (this tool defaults to requesting only `id` and `__typename` for this reason).

## Reporting findings

- Report through the program's official channel (HackerOne, Bugcrowd, or direct contact per the engagement contract).
- Include the minimal PoC query, the two account contexts used, and clear reproduction steps.
- Do not publicly disclose a finding until the program's disclosure policy permits it.

## Legal

Unauthorized access to computer systems is a criminal offense in most jurisdictions (e.g., the Computer Fraud and Abuse Act in the US, the Computer Misuse Act in the UK, and equivalent legislation elsewhere). The author(s) of this tool assume no liability for misuse. You are responsible for ensuring you have authorization before testing any target.
