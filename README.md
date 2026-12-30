# OWASP Juice Shop: Vulnerability Assessment & Pentest Report

A black-box penetration test of **OWASP Juice Shop v20.5.0**, a deliberately
vulnerable training application, from reconnaissance through exploitation to a
CVSS-scored report.

- **Report:** [Markdown](report/Pentest-Report-OWASP-Juice-Shop.md) | [PDF](report/Pentest-Report-OWASP-Juice-Shop.pdf)
- **How it was done:** [PROJECT-DOCUMENTATION.md](PROJECT-DOCUMENTATION.md)
- **Scope:** [00-scope-and-rules-of-engagement.md](00-scope-and-rules-of-engagement.md)

## Findings

| # | Finding | Severity | CVSS v3.1 | Proof |
|---|---|---|---|---|
| 1 | SQL injection: login bypass as administrator | Critical | 9.8 | [script](exploitation/sqli/sqli_login_bypass_poc.py), [output](exploitation/sqli/sqli_poc_output.txt), [sqlmap](exploitation/sqli/sqlmap_console.txt) |
| 2 | JWT algorithm confusion: forged admin session | Critical | 9.8 | [script](exploitation/broken-auth/jwt_alg_confusion_poc.py), [output](exploitation/broken-auth/jwt_poc_output.txt) |
| 3 | Open `/ftp/` directory with a file-filter bypass | High | 7.5 | [script](exploitation/ftp-disclosure/ftp_disclosure_poc.py), [output](exploitation/ftp-disclosure/ftp_disclosure_output.txt) |
| 4 | DOM-based XSS in search | Medium | 6.1 | [script](exploitation/xss/dom_xss_poc.py), [output](exploitation/xss/dom_xss_poc_output.txt), [screenshot](evidence/xss_dom_payload_in_dom.png) |
| 5 | Passwords stored as unsalted MD5 | Medium | 5.3 | [script](exploitation/password-storage/md5_hash_poc.py), [output](exploitation/password-storage/md5_hash_output.txt) |
| 6 | Wildcard CORS policy | Medium | 4.3 | [script](exploitation/cors/cors_poc.py), [output](exploitation/cors/cors_output.txt) |

Findings 1 and 2 are independent: fixing one still leaves the administrator
account open through the other.

## Reproduce it

You need Docker and Python 3.10 or newer. Only run this against your own local
copy of the target.

```bash
# 1. Start the target, reachable from this machine only
docker network create juice-net
docker run -d --name juice-shop-target --network juice-net \
  -p 127.0.0.1:3000:3000 bkimminich/juice-shop:v20.5.0

# 2. Reconnaissance and scanning (target container only)
docker run --rm --network juice-net instrumentisto/nmap -sT -sV -p- juice-shop-target
docker run --rm --network juice-net frapsoft/nikto -h juice-shop-target -p 3000
docker run --rm --network juice-net -v "$(pwd)/scanning/zap:/zap/wrk/:rw" \
  zaproxy/zap-stable zap-baseline.py -t http://juice-shop-target:3000 \
  -r zap_baseline_report.html -J zap_baseline_report.json -w zap_baseline_report.md

# 3. Exploitation
pip install -r requirements.txt
python -m playwright install chromium
python exploitation/sqli/sqli_login_bypass_poc.py
python exploitation/broken-auth/jwt_alg_confusion_poc.py
python exploitation/ftp-disclosure/ftp_disclosure_poc.py
python exploitation/xss/static_analysis.py
python exploitation/xss/dom_xss_poc.py
python exploitation/password-storage/md5_hash_poc.py
python exploitation/cors/cors_poc.py
sqlmap -u "http://localhost:3000/rest/user/login" --method POST \
  --data='{"email":"test@test.com*","password":"test"}' -p email \
  --headers="Content-Type: application/json" --ignore-code=401 --batch \
  --level=3 --risk=2

# 4. Clean up
docker rm -f juice-shop-target && docker network rm juice-net
```

On Windows, run these in Git Bash and first run `export MSYS_NO_PATHCONV=1`, so
the ZAP folder path is passed to Docker unchanged. ZAP exits with code 2 when it
reports warnings; that is expected.

In the saved outputs each scanner ran against its own copy of the target on a
separate network (`js-nmap`, `js-nikto`, `js-zap`), so the scans could run at the
same time without affecting each other.

## Folder layout

| Folder | Contents |
|---|---|
| `recon/` | Target version, Nmap and Nikto output |
| `scanning/zap/` | OWASP ZAP baseline reports (HTML, JSON, Markdown) and console log |
| `exploitation/` | One folder per finding: script and saved output |
| `evidence/` | Screenshot |
| `report/` | The report, in Markdown and PDF |
| `scripts/` | PDF builder and a fallback port scanner |

## Tools

Nmap, Nikto, OWASP ZAP (passive baseline scan), sqlmap, Playwright and Python.
Burp Suite was not used: its free edition cannot be scripted, so its role was
filled by sqlmap and the Python scripts.
