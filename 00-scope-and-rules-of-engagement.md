# Rules of Engagement / Scope

This is a **self-authorized training exercise**, not an engagement against a
third party. Documenting it here anyway, because every real pentest report
opens with this section and a portfolio piece should model that habit.

## Authorization
- Tester: Kanishk (portfolio project).
- Target owner: self — target is a locally-run Docker container, not a
  production or third-party system.
- Authorization basis: OWASP Juice Shop is an open-source project explicitly
  published by OWASP for the purpose of being attacked for training,
  education, and tool-testing. No external network, cloud account, or
  third-party asset is touched at any point.

## Scope — IN
- OWASP Juice Shop, running in the Docker container `juice-shop-target` and
  reached at `http://localhost:3000` or over a dedicated Docker network.
- Re-test version: v20.5.0, pinned, published on `127.0.0.1` only so it is not
  reachable from the local network.

## Scope — OUT
- Any other host, container, port or service on this machine.
- Any production, third-party, or internet-facing system.
- No denial-of-service / resource-exhaustion testing, no destructive testing
  against the Docker host itself.

## Methodology
Follows a standard four-phase web app pentest flow:
1. **Reconnaissance** — port/service discovery (Nmap), web server
   fingerprinting (Nikto).
2. **Vulnerability scanning** — automated passive DAST pass (OWASP ZAP baseline
   scan, headless via Docker). No active scan.
3. **Exploitation** — manual confirmation and proof-of-concept exploitation
   of the highest-value findings: SQL injection, XSS, and broken
   authentication, using sqlmap and hand-written PoC scripts/requests.
4. **Reporting** — findings written up with CVSS v3.1 scoring, PoC evidence,
   and remediation guidance.

## Deviation record
The first pass (2026-11-24) did not keep to this scope. Its port scan checked 29
common ports on `localhost` and found 80, 443 and 445 open on the host. Contact
was limited to a connection and banner check, plus one HTTP request each to 80
and 443. That pass also published the target on all network interfaces rather
than on `127.0.0.1` only. Both were corrected in the re-test on 2026-12-30.

## Tooling note
Burp Suite Community Edition was not available/installed in this environment
and its free tier has no scriptable CLI, so it is **not** used here despite
being on the original brief's tool list. Its role (intercepting proxy /
manual request tampering) is filled by hand-written Python
scripts, plus `sqlmap` for SQL injection specifically. This substitution is
called out explicitly in the final report's Methodology & Tools section
rather than silently claiming Burp output.
