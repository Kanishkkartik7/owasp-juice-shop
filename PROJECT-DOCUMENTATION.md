# Project Documentation: Vulnerability Assessment & Penetration Test
## OWASP Juice Shop — End-to-End Build Log, Methodology, and Rationale

**Author:** Kanishk
**Dates:** 2026-11-24 (first pass), 2026-12-30 (full re-test against v20.5.0)
**Purpose of this document:** This is a *process* document, not the client
deliverable. It explains, in detail, what this project is, why it was built
this way, what every tool does and why it was chosen, how each phase was
executed, what problems came up and how they were solved, and what the
project demonstrates. The formal, client-facing output of this project is
[`report/Pentest-Report-OWASP-Juice-Shop.md`](report/Pentest-Report-OWASP-Juice-Shop.md).
Read this document if you want to understand or explain *how the work was
actually done*; read that one if you want the findings themselves.

---

## Table of Contents

1. [What This Project Is](#1-what-this-project-is)
2. [Why This Project Exists](#2-why-this-project-exists)
3. [Objectives](#3-objectives)
4. [Target Selection: What and Why](#4-target-selection-what-and-why)
5. [Environment & Tooling Inventory](#5-environment--tooling-inventory)
6. [Overall Methodology](#6-overall-methodology)
7. [Phase 1 — Reconnaissance (Deep Dive)](#7-phase-1--reconnaissance-deep-dive)
8. [Phase 2 — Vulnerability Scanning (Deep Dive)](#8-phase-2--vulnerability-scanning-deep-dive)
9. [Phase 3 — Exploitation (Deep Dive)](#9-phase-3--exploitation-deep-dive)
10. [Phase 4 — Reporting & CVSS Scoring Methodology](#10-phase-4--reporting--cvss-scoring-methodology)
11. [Problems Encountered and How They Were Solved](#11-problems-encountered-and-how-they-were-solved)
12. [Project Folder Structure Explained](#12-project-folder-structure-explained)
13. [Skills Demonstrated](#13-skills-demonstrated)
14. [Results Summary](#14-results-summary)
15. [Lessons Learned / Reflection](#15-lessons-learned--reflection)
16. [How to Reproduce This Entire Project](#16-how-to-reproduce-this-entire-project)
17. [Conclusion](#17-conclusion)

---

## 1. What This Project Is

This is a **self-directed, hands-on web application penetration test** built
as a portfolio piece for pentest/security-analyst job applications. It targets
the brief:

> *"Vulnerability assessment and pentest report (best for pentest and
> general security roles) — target intentionally vulnerable apps... scan
> with Nmap, Nikto, Burp Suite, and OWASP ZAP, then exploit the findings
> (SQLi, XSS, broken auth). Write a professional report with severity
> ratings (CVSS), proof of concept, and remediation steps."*

Concretely, this project:
- Stood up a real, running instance of an intentionally vulnerable web
  application (OWASP Juice Shop) in Docker.
- Performed reconnaissance and automated vulnerability scanning against it
  using industry-standard open-source tools.
- **Manually exploited** three classes of vulnerability called for in the
  brief — SQL injection, XSS, and broken authentication — with
  **working, re-runnable proof-of-concept code**, not just "the scanner
  flagged it."
- Wrote a professional vulnerability assessment report with CVSS v3.1
  scoring, proof-of-concept evidence, and remediation guidance for every
  finding.

Every result quoted in the final report comes from a real run against a real
(if deliberately vulnerable) application, and the output of each script and
scanner is saved in this folder.

**Two passes.** The first pass on 2026-11-24 used the `latest` image without
recording its version. A later review of that report against its own evidence
found several errors, so the whole engagement was repeated on 2026-12-30 against
a pinned release. [Section 11](#11-problems-encountered-and-how-they-were-solved)
lists what was wrong and how it was fixed. All results now come from the re-test.

---

## 2. Why This Project Exists

Two things motivated the specific shape of this project:

1. **The portfolio gap it's meant to close.** For pentest/security-analyst
   roles, a candidate who can only show *tool screenshots* ("I ran nmap, I
   ran ZAP, here's a scan result") looks the same as every other entry-level
   applicant. What differentiates a candidate is the ability to go from
   "the scanner found something" to "here is exactly why that's exploitable,
   here is a working exploit, here is the business impact, and here is how
   to fix it" — i.e., the analytical and reporting skill, not just tool
   familiarity. This project was deliberately built to demonstrate that
   full chain, which is why so much effort went into *manual exploitation
   with working PoC scripts* rather than stopping at automated scan output.

2. **Honesty about tooling constraints.** The original brief names Burp Suite,
   whose free edition cannot be scripted, so it was replaced and the report says
   so. Nmap could not be installed on the Windows host, so the first pass used a
   small Python scanner; the re-test runs the real Nmap through Docker. In a
   real engagement, being open about tooling and method is a core professional
   skill, and that is modeled here on purpose.

---

## 3. Objectives

1. Stand up an intentionally vulnerable, legally-testable target with
   minimal infrastructure overhead.
2. Perform reconnaissance to map the attack surface (open ports, running
   services, web server fingerprint).
3. Run automated vulnerability scanning to get broad, fast coverage of
   common issues.
4. Manually confirm and exploit the three vulnerability classes the brief
   calls out by name — SQL injection, XSS, broken authentication — with
   working proof-of-concept exploits, going deeper than what the automated
   scanners found on their own.
5. Score every finding using an industry-standard, reproducible severity
   framework (CVSS v3.1) rather than subjective "High/Medium/Low" labels
   with no justification.
6. Produce a report at the standard of a real client deliverable.

---

## 4. Target Selection: What and Why

The brief offered four target options: **OWASP Juice Shop, DVWA,
Metasploitable, or a TryHackMe/HackTheBox machine.** Each was weighed:

| Option | Considered? | Verdict |
|---|---|---|
| **OWASP Juice Shop** | ✅ Chosen | Pure Node.js app, runs as a single Docker container with zero extra infrastructure. Explicitly built and maintained by OWASP *for the exact purpose of being attacked for training* — meaning no separate authorization question, and its vulnerabilities are well-documented enough to score CVSS accurately rather than inventing numbers. Covers SQLi, XSS, and broken auth natively, satisfying the brief's required vulnerability classes in one target. |
| DVWA | ❌ Not used this round | Needs a LAMP stack (PHP + MySQL) — more moving parts for the same vulnerability classes Juice Shop already covers. A good candidate for a later project with a different tech stack/tooling flavor (classic PHP vs. modern JS/Angular). |
| Metasploitable | ❌ Not used | Distributed as a full VM image (OVA/ISO), requiring VirtualBox/VMware and a multi-GB download — disproportionate setup overhead versus the other options for a single report. |
| TryHackMe / HackTheBox machine | ❌ Not used | Requires an account, VPN connection to their infrastructure, and (for most useful boxes) a paid subscription — adds external dependencies and cost outside of the engineer's own control, and isn't something that can be fully automated end-to-end from a terminal session the way a local Docker container can. |

**Decision:** OWASP Juice Shop, run from the pinned image
`bkimminich/juice-shop:v20.5.0` and published on `127.0.0.1` only. One command,
no VM, no extra services, fully self-contained.

---

## 5. Environment & Tooling Inventory

The engagement ran on a Windows 11 host with Docker Desktop, Node.js,
Python, and git already present. Here is the full tool-by-tool breakdown —
**what each tool is, why it was chosen, and what role it played**:

| Tool | What it is | Why it was used here |
|---|---|---|
| **Docker Desktop** | Container runtime | Runs the target (Juice Shop) and three of the scanning tools (Nmap, Nikto, ZAP) as throwaway, isolated containers with zero host pollution — no need to install Node/PHP/Perl/Java toolchains directly on the host for tools used once. |
| **OWASP Juice Shop** (`bkimminich/juice-shop`) | Intentionally vulnerable Node.js/Angular e-commerce app | The target. Purpose-built by OWASP to contain realistic, well-documented vulnerabilities across the OWASP Top 10. |
| **Nmap** (`instrumentisto/nmap` Docker image) | Industry-standard port/service scanner | Called for explicitly in the brief. Sweeps every TCP port of the target container. |
| **Nikto** (`frapsoft/nikto` Docker image) | Open-source web server scanner | Fast, classic recon tool for web-server misconfigurations, dangerous files, outdated headers, and interesting paths. Called for explicitly in the brief. |
| **OWASP ZAP** (`zaproxy/zap-stable` Docker image) | Open-source DAST (Dynamic Application Security Testing) scanner | Called for explicitly in the brief. Used in headless "baseline scan" automation mode (`zap-baseline.py`) so it runs fully from the CLI with no GUI, producing HTML/JSON/Markdown reports. |
| **sqlmap** (installed via `pip install sqlmap`) | Open-source automatic SQL injection and database takeover tool | Industry-standard tool for *confirming* SQL injection findings with proper technique classification (boolean-based blind, UNION-based, etc.) and backend DBMS fingerprinting — used here to independently corroborate the manually-found SQLi rather than relying on a single data point. |
| **Python 3** (standard library: `socket`, `http.client`, `urllib`, `hmac`, `hashlib`, `base64`, `json`) | Scripting language | Used to write every custom reconnaissance script and every exploit proof-of-concept, so each exploit is fully reproducible, version-controllable, and reviewable line-by-line — rather than a one-off manual click-through that can't be re-run or audited later. |
| **Playwright (Python)** with headless Chromium | Browser automation framework | Used specifically to prove the DOM-based XSS finding with **actual JavaScript execution** inside a real browser engine (captured via a native `alert()` dialog event), which is categorically stronger evidence than just showing a payload appears unescaped in an HTTP response. |
| **curl** | HTTP client | Used throughout for quick, inspectable, copy-pasteable HTTP requests during manual testing and for the final report's reproducible command snippets. |
| ~~Burp Suite~~ | Industry-standard intercepting proxy / manual testing suite | **Called for in the brief but not used**: the free edition has no scriptable automation. See [Section 11](#11-problems-encountered-and-how-they-were-solved). |

---

## 6. Overall Methodology

The engagement followed the same four-phase structure used in real-world
web application penetration tests, so the process itself — not just the
findings — mirrors professional practice:

```
┌────────────────┐    ┌──────────────────┐    ┌───────────────┐    ┌───────────┐
│ 1. Reconnaissance│ → │ 2. Vuln Scanning │ → │ 3. Exploitation│ → │ 4. Report │
│  (map attack     │   │  (broad automated│   │  (manual, deep,│   │ (CVSS,    │
│   surface)        │   │   coverage)      │   │   PoC-driven)  │   │  PoC, fix)│
└────────────────┘    └──────────────────┘    └───────────────┘    └───────────┘
```

A **rules-of-engagement document** was written *first*
([`00-scope-and-rules-of-engagement.md`](00-scope-and-rules-of-engagement.md)),
before any scanning began — exactly as a real engagement would require
written authorization and scope before a single packet is sent. The scope is one
target container and nothing else on the machine. The first pass broke that rule:
its port scan ran against `localhost` and so also touched ports belonging to the
host. That is recorded in the scope document and was corrected in the re-test by
scanning the target container directly over its own Docker network.

---

## 7. Phase 1 — Reconnaissance (Deep Dive)

**Goal:** Map what's actually reachable and running before guessing at
vulnerabilities.

### 7.1 Port & service discovery
```bash
docker run --rm --network juice-net instrumentisto/nmap -sT -sV -p- juice-shop-target
```
Nmap swept all 65,535 TCP ports of the target container and found one open:
3000. A second run with the `http-headers`, `http-title` and `http-robots.txt`
scripts captured the response headers, the page title and the `/ftp` entry in
`robots.txt`. Nmap labels the service `ppp?` because port 3000 is registered to
PPP; the HTTP responses in the same output show it is a web server.

**Result:** one open port, a wildcard CORS header, an unusual
`X-Recruiting: /#/jobs` header, and a first pointer to `/ftp`. Full output:
`recon/nmap/nmap_juiceshop.txt`.

The Python scanner written for the first pass is kept in `scripts/port_scan.py`
as a fallback, and now checks only the in-scope port by default.

### 7.2 Web server scanning (Nikto)
Run via Docker so no local Perl install was needed:
```bash
docker run --rm --network juice-net frapsoft/nikto -h juice-shop-target -p 3000
```
Both containers share a Docker network, so Nikto addresses the target container
by name instead of scanning a port on the host.

**Result (149-second scan, 6,544 checks):** flagged a wildcard CORS header and
the browsable `/ftp/` directory. It also reported "inode leakage via ETags",
which is a false positive: the value is a weak ETag built from file size and
modification time. This Nikto release (2.1.5) is old, so its results were used as
leads to check by hand. Full output: `recon/nikto/nikto_juiceshop.txt`.

---

## 8. Phase 2 — Vulnerability Scanning (Deep Dive)

**Goal:** get broad, automated coverage of common web vulnerability classes
before spending manual effort, so manual testing time goes toward
confirming/deepening real signals rather than searching blind.

**Tool: OWASP ZAP**, run completely headlessly via its official Docker
image, using the "Automation Framework" baseline scan:
```bash
docker run --rm --network juice-net -v "<local-path>:/zap/wrk/:rw" \
  zaproxy/zap-stable zap-baseline.py -t http://juice-shop-target:3000 \
  -r zap_baseline_report.html -J zap_baseline_report.json -w zap_baseline_report.md
```
A **baseline scan** (as opposed to a full active scan) crawls the
application passively and runs ZAP's passive scan rule set against every
response — it does not attempt active exploitation itself, which makes it
fast and safe to run against a live target, while still surfacing a wide
range of missing-header, misconfiguration, and information-disclosure
issues. The volume-mounted output directory lets the containerized scanner
write its HTML/JSON/Markdown reports directly back onto the host filesystem.

**Why ZAP specifically (beyond "the brief said so"):** it's free,
open-source, scriptable from the CLI with no license friction (unlike Burp
Suite's paid tiers for automation features), and its Automation Framework
output format (`PASS` / `WARN-NEW` / `FAIL-NEW` per rule) is immediately
readable and maps cleanly onto a findings table.

**Result:** 62 passive rules passed cleanly; 6 rules came back `WARN-NEW`,
most notably **no Content-Security-Policy header set at all** — a finding
that later became directly relevant to the XSS exploit in Phase 3 (a CSP
would have blocked the `javascript:` URI technique used in that PoC). ZAP
crawled `/ftp/` but its Directory Browsing rule passed, so it missed Finding 3. Full
output: `scanning/zap/zap_baseline_report.{html,json,md}` and
`zap_baseline_console.txt`.

---

## 9. Phase 3 — Exploitation (Deep Dive)

This is the heart of the project — the part that separates "I ran some
scanners" from "I understand how and why these applications break." Every
exploit below was written as a standalone, reusable Python script, run
against the live target, with full raw output saved.

### 9.1 SQL Injection — Authentication Bypass

**What it is:** SQL injection happens when user input is concatenated
directly into a SQL query string instead of being passed as a bound
parameter. The database can no longer tell the difference between "data"
and "code," so an attacker can inject SQL syntax that changes the query's
logic.

**How it was found and confirmed:**
1. Manual testing first — a control request with a wrong password returned
   `401`. Then the classic tautology payload `' OR 1=1-- ` was sent as the
   `email` field to `POST /rest/user/login`. This works because the backend
   query is shaped roughly like
   `SELECT * FROM Users WHERE email = '<email>' AND password = '<hash>'`;
   closing the quote and commenting out the rest of the line turns the
   `WHERE` clause into something that's always true for the *first* row in
   the table, which happens to be the built-in administrator account.
2. The server responded `HTTP 200` with a full, validly-signed admin JWT —
   not the 401 from the control. That difference is the first proof.
3. **Decoded the returned JWT** to verify the claimed identity. This is
   possible with zero cryptographic attack of any kind: JWTs are *signed*,
   not *encrypted* — the payload segment is just base64url-encoded JSON,
   readable by anyone who intercepts the token. Decoding confirmed
   `"role": "admin"`, proving the bypass didn't just "work" in some vague
   sense but granted the highest privilege level in the application.
4. **Independently re-confirmed with sqlmap**, a dedicated automated SQLi
   tool, against the same endpoint:
   ```bash
   sqlmap -u "http://localhost:3000/rest/user/login" --method POST \
     --data='{"email":"test@test.com*","password":"test"}' -p email \
     --headers="Content-Type: application/json" --ignore-code=401 --batch \
     --level=3 --risk=2
   ```
   sqlmap independently classified the injection as **boolean-based blind**
   and correctly fingerprinted the backend as **SQLite** — a second,
   independent data point confirming the manual finding wasn't a fluke or
   misread response.

**Why both manual *and* automated confirmation:** relying on a single tool's
output is a common junior mistake. Showing the same vulnerability confirmed
two different ways (hand-crafted payload + dedicated automated tool, with
two different detection techniques) is exactly the kind of rigor a real
engagement report needs before a Critical-severity finding goes to a client.

**Artifacts:** `exploitation/sqli/sqli_login_bypass_poc.py` (the exploit
script), `exploitation/sqli/sqli_poc_output.txt` (manual PoC run output),
`exploitation/sqli/sqlmap_console.txt` (sqlmap's full run transcript).

### 9.2 Broken Authentication — JWT Algorithm-Confusion Forgery

**What it is:** this is a deliberately more advanced finding than a typical
portfolio project attempts, chosen specifically to demonstrate depth beyond
"ran sqlmap, found SQLi" — a very common, surface-level portfolio entry.

Juice Shop signs its session JWTs with **RS256** (RSA + SHA-256), an
*asymmetric* algorithm: a private key signs tokens, and a separate public
key verifies them. Critically, the application also **exposes that public
key at a predictable, unauthenticated URL**
(`/encryptionkeys/jwt.pub`) — which is not inherently wrong (public keys are
meant to be public) *unless* the server's verification logic doesn't pin
which algorithm it expects.

**The attack, step by step:**
1. Fetch the public key — no authentication needed, it's served to anyone.
2. Understand the vulnerable logic class: some JWT verification code is
   written generically as "verify this token using *this* key," without
   separately checking that the token's declared algorithm matches what the
   key *should* be used for. If an attacker crafts a token with
   `"alg": "HS256"` instead of `"alg": "RS256"`, and the verifier is handed
   that same public key string, **HS256 treats whatever key it's given as a
   plain symmetric HMAC secret** — and since the public key is, again,
   public, anyone now has the "password" the server will accept.
3. **Built the forged token by hand**, computing the HMAC-SHA256 signature
   manually over the base64url-encoded header and payload, using the
   fetched public key string as the HMAC key — deliberately bypassing
   PyJWT's higher-level `encode()` API, because **modern PyJWT refuses to do
   this on purpose** (`InvalidKeyError: The specified key is an asymmetric
   key... should not be used as an HMAC secret`). That refusal is itself
   confirmation of how well-understood and dangerous this exact pattern is
   industry-wide — the library's own safety guard describes precisely the
   attack being demonstrated.
4. **Ruled out false positives with controls.** On `/api/Users/`, a missing
   token, a malformed token, and a correctly formed token signed with the wrong
   key all return `401`; the same claims signed with the public key return `200`.
   The wrong-key control matters most: without it, the result could just as well
   mean that the server ignores signatures.
5. **Proved the forged claims are trusted.** `/api/Users/` accepts any logged-in
   user, so it cannot show elevated access. `/rest/order-history/orders` can: it
   returns `403` for a forged `customer` and `200` for a forged `accounting`
   role. `/rest/user/whoami` then reports the forger as `admin@juice-sh.op`.

**Why this finding matters most for the portfolio:** it required (a)
understanding asymmetric vs. symmetric cryptography well enough to see why
exposing a public key is only safe *if* the algorithm is pinned, (b)
recognizing and working around a library's deliberate safety guard to
demonstrate what an unguarded implementation would accept, and (c) the
discipline to use controls that could have disproved the result. This is a materially higher skill
bar than running an off-the-shelf scanner.

**Artifacts:** `exploitation/broken-auth/jwt_alg_confusion_poc.py`,
`exploitation/broken-auth/jwt_poc_output.txt` (includes every control).

### 9.3 DOM-Based Cross-Site Scripting (XSS)

**What it is:** DOM-based XSS happens entirely on the client side — the
server never needs to reflect the payload back in its HTTP response at all.
Instead, client-side JavaScript reads attacker-controlled data (here, a URL
query parameter) and writes it into the page's DOM through an unsafe sink.

**How it was found:**
1. **Static analysis of the client bundle.** Downloaded the app's served
   `main.js` and searched it for known-dangerous Angular APIs. Found 8
   occurrences of `bypassSecurityTrustHtml()` — an Angular API that exists
   specifically to let a developer *deliberately* skip Angular's normally
   automatic HTML sanitization for a given piece of content. Its presence
   is a strong signal of an intentional (or careless) sanitizer bypass
   somewhere in the rendering path. One of them receives the search term, and
   the result is bound to `innerHTML`.
2. **Crafted a payload** targeting the search feature's `q` URL parameter:
   ``<iframe src="javascript:alert(`XSS-PoC-F7C3A9`)">``. An `<iframe>`
   with a `javascript:` URI as its `src` executes that JavaScript the
   moment the browser tries to load the iframe — a classic, browser-level
   execution primitive once HTML injection is confirmed.
3. **Proved real execution, not just reflection**, using Playwright to
   drive an actual headless Chromium instance to the payload URL and
   registering a listener for the browser's native `dialog` event (the
   event a real `alert()` call fires). Capturing that event with the exact
   marker string from the payload is unambiguous proof that attacker-
   supplied JavaScript ran inside a real browser engine — a meaningfully
   stronger standard of evidence than simply showing the payload text
   appears unescaped somewhere in a response body, which is where many
   XSS write-ups stop.
4. **Captured a screenshot of the result.** Chromium stops rendering while a
   native dialog is open, so the alert box itself cannot be screenshotted. The
   captured dialog *event* is the proof of execution; the screenshot, taken after
   the dialog closes, shows the injected `<iframe>` in the search results.

**Why this matters beyond "found an XSS":** Juice Shop stores its session
JWT in browser `localStorage`, not an `HttpOnly` cookie — meaning this XSS,
in a real attack, could exfiltrate a victim's session token and
achieve full account takeover with zero password needed. That chain (XSS →
localStorage token theft → account takeover) is exactly the kind of
business-impact reasoning that turns a "found an XSS" bullet point into a
report finding a client actually acts on urgently.

**Artifacts:** `exploitation/xss/dom_xss_poc.py`,
`exploitation/xss/dom_xss_poc_output.txt`,
`exploitation/xss/static_analysis_output.txt`,
`evidence/xss_dom_payload_in_dom.png`.

### 9.4 Open `/ftp/` directory and file-filter bypass

`robots.txt` names `/ftp`, and the directory index is served without a login. The
script downloads every listed file and records what the server really does with
each. A confidential document and a KeePass database download directly. The
`.bak`, `.yml`, `.pyc` and `.gg` files are refused with `403`, but asking for
`<name>%2500.md` gets past the filter: the extension check sees `.md`, and the
server then cuts the name at the null byte and sends the original file.

**Artifacts:** `exploitation/ftp-disclosure/ftp_disclosure_poc.py`,
`exploitation/ftp-disclosure/ftp_disclosure_output.txt`.

### 9.5 Password storage and CORS

- **Unsalted MD5:** the login token contains the password hash. Recomputing a
  plain MD5 of the known password gives the same value, which proves there is no
  salt. Artifacts: `exploitation/password-storage/`.
- **Wildcard CORS:** five endpoints were sent a hostile `Origin` header and all
  answered `Access-Control-Allow-Origin: *`. None allowed credentials, which is
  why this is rated Medium. Artifacts: `exploitation/cors/`.

---

## 10. Phase 4 — Reporting & CVSS Scoring Methodology

**Why CVSS instead of "High/Medium/Low":** a severity label with no
supporting math is a subjective opinion; a CVSS v3.1 vector string is a
reproducible, industry-standard calculation that any other security
professional can re-derive and check. Every finding in the final report
carries a full vector string (e.g. `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`)
plus the resulting numeric score, not just a word.

**How each score was actually derived** (not guessed): CVSS v3.1's base
score comes from two sub-scores computed from the vector's metrics:

- **Exploitability** = `8.22 × AttackVector × AttackComplexity ×
  PrivilegesRequired × UserInteraction`
- **Impact** = a function of Confidentiality/Integrity/Availability impact,
  with a different formula depending on whether the vulnerability's effect
  stays within the vulnerable component ("Scope: Unchanged") or spills
  beyond it ("Scope: Changed")
- **Base Score** = `roundup(min(Impact + Exploitability, 10))` (Scope
  Unchanged) or a scaled variant for Scope Changed.

For example, the SQL injection finding (network-reachable, no special
conditions required, no privileges needed, no user interaction, full
confidentiality/integrity/availability impact on the application) maps to
`AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`, which computes out to **9.8**,
matching the real-world convention that an unauthenticated, network-
reachable full-compromise SQLi is almost always scored in the high-9s. The
DOM XSS finding, by contrast, requires the victim to click a crafted link
(`UI:R`) and its effect spills into the victim's browser context beyond the
vulnerable server component (`S:C`), with only partial
confidentiality/integrity impact — which computes to a meaningfully lower
**6.1**, consistent with how reflected/DOM XSS is conventionally scored
industry-wide.

**Report structure** follows the shape of a real professional pentest
deliverable: Executive Summary → Scope & Rules of Engagement → Methodology
& Tools (including an explicit, non-hidden accounting of every tool
substitution) → a findings summary table → one fully detailed write-up per
finding (description, CVSS vector, affected location, root cause, PoC
evidence, business impact, remediation steps) → an overall risk rating and
prioritized remediation roadmap.

---

## 11. Problems Encountered and How They Were Solved

Documenting problems and workarounds honestly is itself part of what this
project is meant to demonstrate — real engagements never go perfectly to
plan, and how a tester adapts matters.

| Problem | Root cause | Resolution |
|---|---|---|
| **Nmap would not install** (`winget install Insecure.Nmap` failed, exit code 199) | Nmap's Windows installer bundles the Npcap driver, which requires an **interactive** UAC elevation prompt. | First pass: a small Python TCP scanner (`scripts/port_scan.py`), documented as a substitute. Re-test: ran the real Nmap in Docker, the same way as Nikto and ZAP, which should have been the first choice. |
| **Burp Suite not usable for a scripted workflow** | Burp Suite Community Edition's core functionality (intercepting proxy, manual repeater/intruder) is GUI-driven with no free-tier CLI/automation API — fundamentally incompatible with a reproducible, scriptable exploitation workflow. | Substituted **sqlmap** for the SQL injection tooling requirement (a purpose-built, scriptable, industry-standard alternative) and wrote hand-crafted Python/curl proof-of-concept scripts for XSS and broken authentication, each saved and re-runnable — arguably *more* reproducible than manual Burp clicks would have been for a written report. |
| **Wrong Docker image name for OWASP ZAP** (`owasp/zap2docker-stable` — "pull access denied, repository does not exist") | That image name is the old, now-deprecated ZAP Docker image; OWASP migrated their official images to the `zaproxy/` namespace. | Pulled the correct current image, `zaproxy/zap-stable`. |
| **Wrong Docker image name for Nikto** (`sullo/nikto` — "pull access denied") | `sullo` is Nikto's GitHub maintainer, but that is not the Docker Hub namespace the image is published under. | Found and used the actual published image, `frapsoft/nikto`. |
| **sqlmap's console script couldn't be invoked via `python -m sqlmap`** | sqlmap's package layout doesn't expose a `__main__.py` that supports `-m` invocation the way some other pip packages do. | Located and called the installed console-script entry point directly (`Scripts/sqlmap.exe`) that `pip` had already generated. |
| **sqlmap's very first request returned a false "not authorized" abort** | sqlmap treats an HTTP 401 on its initial connectivity check as a hard failure by default, but the login endpoint being tested *legitimately* returns 401 for the baseline wrong-password request before any injection payload is tried — that's expected, not a sign the target is unreachable. | Added `--ignore-code=401` so sqlmap continues past that expected baseline status and proceeds to test injection payloads properly. |
| **The published sqlmap command did not work** | The report left out `--level=3 --risk=2`. At the default level sqlmap reports the parameter as not injectable. | Ran both versions side by side to confirm, then corrected the command everywhere it appears. |
| **First JWT-forgery test endpoint gave a misleading "it worked" result** (`/rest/user/whoami` returned `HTTP 200 {"user":{}}` even with *no* Authorization header at all) | That specific endpoint doesn't enforce authentication the way assumed — it returns the same harmless empty response regardless of auth state, making it useless as a test oracle. | Before trusting any "it worked" result, deliberately tested the *same* request with no token and with a garbage token first, found they behaved identically (making the endpoint untrustworthy as evidence), then found and switched to a genuinely auth-gated endpoint (`/api/Users/`, confirmed to return 401 for bad/missing auth) as the real oracle. |
| **PyJWT refused to forge the HS256-via-public-key token** (`InvalidKeyError: The specified key is an asymmetric key... should not be used as an HMAC secret`) | Modern PyJWT (2.x) added this exact safety check specifically to prevent this well-known attack class — a case of the tooling being "too secure" to demonstrate an attack against a less careful implementation. | Bypassed the high-level `jwt.encode()` API and constructed the token manually with Python's low-level `hmac`/`hashlib`/`base64` modules, exactly reproducing what an unguarded JWT implementation (older libraries, or any verifier that doesn't separately pin the algorithm) would accept. |
| **Couldn't screenshot the live XSS alert dialog** (`Page.screenshot: Timeout 30000ms exceeded`) | Headless Chromium pauses page rendering while a native JS dialog is open. | The captured `dialog` event is the proof of execution, and the script saves a screenshot after the dialog closes. |
| **The XSS script missed the alert on a busy machine** | It waited a fixed two seconds, but the search page once took over 16 seconds to render under load. | The script now waits for the dialog itself, for up to 40 seconds. |

### Errors in the first report, corrected in the re-test

| Error | Correction |
|---|---|
| Stated the target was v18.x; the version had never been checked. | Re-tested against v20.5.0, with the version and image digest saved in `recon/target_version.txt`. |
| Said the `.bak` files in `/ftp/` leaked data, although the server refused them with `403`. | Tested every file. The bypass that does expose them is now demonstrated. |
| Said ZAP had flagged `/ftp/`. | ZAP's Directory Browsing rule passed. Only Nikto flagged it, and the report says so. |
| The port scan went beyond the agreed scope, and the report did not mention it. | Disclosed in the report and scope document. The re-test scanned only the target container. |
| No saved output for the `/ftp/` and CORS findings. | Each finding now has its own script and saved output. |
| The JWT proof had no wrong-key control and relied on an endpoint open to any logged-in user. | Added the control plus separate role and identity checks. |
| One screenshot was labelled as showing the alert but did not. | Removed. The remaining screenshot shows the injected element. |

---

## 12. Project Folder Structure Explained

```
.
├── README.md                                ← overview, findings, how to reproduce
├── PROJECT-DOCUMENTATION.md                 ← this file
├── 00-scope-and-rules-of-engagement.md      ← scope and deviation record
├── requirements.txt
├── recon/
│   ├── target_version.txt                   ← version and image digest tested
│   ├── nmap/nmap_juiceshop.txt
│   └── nikto/nikto_juiceshop.txt
├── scanning/zap/                            ← ZAP reports (3 formats) and console log
├── exploitation/                            ← one folder per finding: script + output
│   ├── sqli/                                ← Finding 1
│   ├── broken-auth/                         ← Finding 2
│   ├── ftp-disclosure/                      ← Finding 3
│   ├── xss/                                 ← Finding 4
│   ├── password-storage/                    ← Finding 5
│   └── cors/                                ← Finding 6
├── evidence/                                ← screenshot
├── scripts/                                 ← PDF builder, fallback port scanner
└── report/                                  ← THE FINAL REPORT (Markdown and PDF)
```

---

## 13. Skills Demonstrated

This project was deliberately structured to make the following concretely
visible, not just claimed:

- **Reconnaissance & enumeration** with Nmap and Nikto, kept strictly to the
  in-scope target.
- **Automated DAST scanning** and reading/interpreting its output correctly
  (ZAP baseline scan, Nikto).
- **Manual web application exploitation**: SQL injection, DOM-based XSS,
  and a non-trivial cryptographic authentication bypass (JWT algorithm
  confusion) — the latter specifically chosen to go beyond beginner-level
  findings.
- **Confirmation discipline**: controls that could disprove a result (wrong
  password, wrong signing key, wrong role) before calling it a finding.
- **Self-review**: checking a finished report against its own raw evidence,
  correcting it, and recording what was wrong.
- **Scripting and automation**: every exploit is a standalone, re-runnable
  Python script, not a one-off manual action — demonstrating engineering
  habits (reproducibility, documentation, clean code) on top of raw
  security knowledge.
- **Browser automation for security testing** (Playwright) to produce a
  stronger standard of proof (actual JS execution) than static payload
  reflection.
- **Industry-standard, reproducible risk scoring** (CVSS v3.1), including
  understanding and applying the actual scoring formula rather than
  guessing a label.
- **Professional security writing**: a report structured and worded the way
  a real client deliverable is, including explicit chain-of-custody for
  every claim (every finding links back to the exact raw tool output file
  that backs it).
- **Engineering judgment under real-world constraints**: documenting and
  justifying every tool substitution transparently rather than hiding gaps
  between what was planned and what was actually usable.

---

## 14. Results Summary

| # | Finding | Severity | CVSS v3.1 | Vulnerability Class (brief requirement) |
|---|---|---|---|---|
| 1 | SQL Injection — Authentication Bypass | Critical | 9.8 | ✅ SQLi (required) |
| 2 | Broken Authentication — JWT Algorithm-Confusion Forgery | Critical | 9.8 | ✅ Broken Auth (required) |
| 3 | Sensitive Information Disclosure — Directory Listing and File Download | High | 7.5 | Bonus (found during recon) |
| 4 | DOM-Based Cross-Site Scripting (XSS) | Medium | 6.1 | ✅ XSS (required) |
| 5 | Insecure Password Storage — Unsalted MD5 | Medium | 5.3 | Bonus (found via JWT decode) |
| 6 | CORS Misconfiguration — Wildcard Origin | Medium | 4.3 | Bonus (found during scanning) |

All three vulnerability classes explicitly named in the original brief
(SQLi, XSS, broken auth) were not just scanned for but **fully exploited**
with working proof-of-concept code, plus three additional findings
discovered organically during the recon and scanning phases.

---

## 15. Lessons Learned / Reflection

- **Automated scanners are a starting point, not an endpoint.** ZAP's
  baseline scan surfaced header/config issues reliably but found zero of
  the three Critical/High findings in this report — those all required
  manual testing and exploit-writing. This is a realistic, important
  lesson for anyone planning a pentest-focused career: tool output
  triages where to look; it rarely does the actual finding for you on
  anything beyond basic misconfiguration.
- **A single successful test is not confirmation.** The first JWT test proved
  less than it claimed, because nothing ruled out a server that ignores
  signatures. One extra request with the wrong key settled it.
- **Check the report against the evidence, line by line.** The first version of
  this report claimed data leaks that the scanner output beside it showed as
  `403`. The review that caught this also led to the bypass that makes the
  finding real.
- **Tool substitutions are normal and should be documented, not hidden.**
  Every real engagement runs into tooling friction (licensing, platform
  quirks, driver/elevation issues). What separates professional work from
  amateur work isn't the absence of friction — it's transparently
  documenting exactly what was substituted and why, so a reader can judge
  the evidence on its actual merits.
- **Writing the exploit as reusable code, not a one-off manual action,**
  paid off immediately: several scripts needed small fixes mid-engagement
  (the `/api/Users/` oracle swap, the sqlmap `--ignore-code` flag, the
  manual-HMAC rewrite after PyJWT's safety guard) — all trivial to iterate
  on because the logic lived in an inspectable script, not in a sequence of
  manual clicks that would have needed to be repeated from scratch.

---

## 16. How to Reproduce This Entire Project

The full, tested command list is in [`README.md`](README.md#reproduce-it), so it
is kept in one place only.

---

## 17. Conclusion

This project covers a full, small-scale engagement: a written scope, broad
automated coverage, manual exploitation with working scripts, CVSS scoring, and
remediation advice. The two critical findings each give full administrator access
on their own. The most useful lesson came from the re-test: a report is only as
good as the evidence behind each sentence, and checking that is part of the job.
