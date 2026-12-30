# Juice Shop Pentest — Poori Kahani (Detailed Hinglish Learning Guide)

**Yeh document kiske liye hai:** jo banda is project ko *ekdum shuru se, poora* samajhna chahta hai — bina kisi cheez ko skip kiye. Technical report alag hai (`Pentest-Report-OWASP-Juice-Shop.md`); yeh uski **poori kahani + seekhne wali guide** hai, aasaan Hinglish mein. Isko padhke tum ye project kisi interviewer ko khud confidently samjha sakte ho.

> **Promise:** is guide ki har value (token, hash, HTTP code, CVSS score, command) project ke **saved evidence files** se li gayi hai — kuch banaya (make up) nahi gaya. Jahan bhi number aaye, woh asli run ka output hai.

**Table of Contents**
1. Bade picture mein samajh
2. Environment aur setup (Docker, version, kyun legal)
3. 4-phase methodology
4. Scope & Rules of Engagement (aur woh galti jo maani gayi)
5. Phase 1 — Recon (Nmap + Nikto, command by command)
6. Phase 2 — Scanning (OWASP ZAP, har warning samjha)
7. Phase 3 — Exploitation (6 findings, poore detail mein)
8. CVSS scoring — number kaise aaya
9. Tools — kaun, kyun, aur Burp ka substitution
10. Problems jo aayi aur kaise solve hui
11. Imaandari wali kahani (do passes, galtiyan theek ki)
12. Skills jo is project se dikhti hain
13. Reproduce kaise karein (commands)
14. Glossary — har mushkil word aasaan bhasha mein
15. Ek line mein poora project

---

## Chapter 1 — Pehle bada picture samajh lo

Socho internet par ek nayi juice ki online dukaan hai: **OWASP Juice Shop**. Yeh koi normal dukaan nahi — yeh **jaan-boojh kar kamzor (vulnerable) banayi gayi** website hai. **OWASP** (Open Worldwide Application Security Project — ek security non-profit) ne ise isliye banaya taaki students aur security engineers ispe hacking **legally** seekh sakein.

**Pentester ka kaam kya hota hai?** Ek pentester (penetration tester) ek "achhा chor" jaisa hai — jise company khud bulaati hai, taaki woh unki website mein ghusne ke raaste dhoonde **pehle**, uss se pehle ki koi asli bura chor dhoonde. Phir woh ek report deta hai: "yeh-yeh kamzoriyan hain, itni khatarnak hain, aise fix karo."

**Is project mein humne exactly yahi kiya:**
1. Juice Shop ko apni machine par chalaya (Docker se).
2. Bahar se andar ghusne ke raaste dhoondhe (recon + scanning).
3. Un raaston ko **sach mein** kholke dikhaya (exploitation) — sirf "scanner ne bola" nahi, balki working proof.
4. Ek professional report likhi — har kamzori ka **severity score (CVSS)**, **proof (PoC)**, aur **fix**.

> **Key mindset:** ek junior kehta hai "maine scanner chalaya, usne ye flag kiya." Ek professional kehta hai "ye kamzori hai, **ye raha chalta hua exploit**, iska business par ye asar hai, aur fix ye hai." Yeh project doosri wali baat dikhata hai.

---

## Chapter 2 — Environment aur setup

### Target
- **App:** OWASP Juice Shop (Node.js + Angular se bani ek e-commerce website)
- **Version:** `v20.5.0` (fix/pin kiya hua)
- **Docker image:** `bkimminich/juice-shop:v20.5.0`
- **Image digest (fingerprint):** `sha256:c9fee339f833aafdcd7da115c9b99409f2766de5e2882f0267838efafbfedd09`
- **Kahan chali:** sirf `127.0.0.1:3000` par — matlab sirf isi computer se reachable, local network se bhi nahi.

### Version pin karna kyun zaroori hai?
Pehli baar project `latest` tag se bana tha, aur version note nahi kiya. Problem: `latest` har hafte badalta hai. Agar kal koi report dobara verify kare toh app alag hogi aur result match nahi karega. Isliye re-test mein humne ek **exact version (v20.5.0)** pin ki — taaki koi bhi, kabhi bhi, wahi result nikaal sake.

### Docker kyun?
**Docker** ek "container" banata hai — ek chhoti sealed dabbi jisme app apne saare parts ke saath chalti hai, bina tumhari machine ko gandा kiye. Humne Docker se **5 cheezein** chalayi: target app, aur Nmap/Nikto/ZAP scanners. Fayda: na Node/Perl/Java install karna pada, aur sab kuch isolated raha.

### Kyun 100% legal
Juice Shop khud OWASP ne attack karne ke liye banaya hai, aur yeh humari apni machine par Docker mein thi — koi doosri company, cloud account, ya internet ki website kabhi touch nahi hui. Isliye alag se kisi ki permission ki zaroorat nahi.

---

## Chapter 3 — 4-phase methodology

Har asli web pentest in 4 steps mein chalta hai. Humne bhi wahi follow kiya:

```
┌──────────────┐   ┌───────────────┐   ┌─────────────────┐   ┌──────────┐
│ 1. Recon     │ → │ 2. Scanning   │ → │ 3. Exploitation │ → │ 4. Report│
│ darwaze      │   │ auto-checklist│   │ sach mein ghuso │   │ CVSS,    │
│ dhoondo      │   │ (passive)     │   │ (manual, deep)  │   │ PoC, fix │
└──────────────┘   └───────────────┘   └─────────────────┘   └──────────┘
```

- **Recon:** kya-kya reachable hai, pehle ye map karo (ports, server type, chhupe folders).
- **Scanning:** ek robot se jaldi se common galtiyan check karao, taaki manual time bach  jaye.
- **Exploitation:** sabse important part — asli kamzoriyon ko haath se kholke proof banao.
- **Report:** sab kuch professional tarike se likho, score ke saath.

---

## Chapter 4 — Scope & Rules of Engagement

Kisi bhi asli pentest se **pehle** ek document banta hai: "humein kya test karne ki ijaazat hai, aur kya nahi." Ise **scope** / **Rules of Engagement (RoE)** kehte hain. Humne bhi testing shuru karne se pehle yeh likha (`00-scope-and-rules-of-engagement.md`).

- **In scope (test karna allowed):** sirf Juice Shop container (`127.0.0.1:3000`).
- **Out of scope (haath mat lagao):** is machine par chalne wali baaki koi bhi cheez — doosre Docker labs, koi aur service, internet.

### Woh galti jo humne maani
Pehle pass mein port scan galti se poore `localhost` par chal gaya, sirf target par nahi. Usne machine ke 3 aur khule ports pakad liye (80, 443, 445) jo **scope ke bahar** the. Humne unpe sirf ek connection + ek halka HTTP request kiya, aur bas. **Re-test mein isko theek kiya:** scan sirf target container par, ek alag Docker network ke through.

> **Seekh (bada point):** scope ka tootna ek real galti hai. Professional woh hota hai jo ise chhupaye nahi — balki report aur scope document dono mein saaf likhe. Humne yahi kiya. Interview mein yeh honesty tumhari taqat hai.

---

## Chapter 5 — Phase 1: Recon ("Darwaze kahan hain?")

Kisi ghar mein ghusne se pehle banda dekhta hai: kitne darwaze/khidkiyan hain, kaun khula hai. Security mein ise **reconnaissance (recon)** kehte hain.

### 5.1 Nmap — port scanner

**Port** matlab ek darwaza number (0 se 65535 tak). Har service ek port par "sunti" hai. Humne **Nmap** chalaya (Docker se):

```bash
docker run --rm --network juice-net instrumentisto/nmap -sT -sV -p- juice-shop-target
```

Flags ka matlab:
- `-sT` → TCP connect scan (har darwaze par knock karke dekho khula hai ya nahi).
- `-sV` → service version detect karo (darwaze ke peeche kaunsi service hai).
- `-p-` → saare 65,535 ports check karo (sirf common nahi).

**Natija:** sirf **ek darwaza khula** — port **3000**. Nmap ne service ko `ppp?` likha (confused tha), kyunki port 3000 kitaabi taur par "PPP" ke liye registered hai — par HTTP response se saaf tha ki yeh ek **web server** hai.

Ek doosre Nmap run mein humne scripts (`http-headers`, `http-title`, `http-robots.txt`) chalaye, jisne ye nikala:
- **Response headers:** `Access-Control-Allow-Origin: *` (dheela CORS — Finding 6 ban-ne wala tha), `X-Recruiting: /#/jobs` (ek ajeeb header).
- **robots.txt** mein ek line: `Disallow: /ftp` — yeh seedha `/ftp` folder ki taraf ishara kar raha tha (Finding 3 ban-ne wala).

> **Seekh:** recon ka chhota sa ishara bhi note karo. Yeh `/ftp` wala ishara aage ek **High severity** finding ban gaya.

### 5.2 Nikto — web server ki galtiyan dhoondne wala

**Nikto** ek aur scanner hai jo web servers mein common galtiyan (purani files, kharab headers, interesting folders) dhoondta hai:

```bash
docker run --rm --network juice-net frapsoft/nikto -h juice-shop-target -p 3000
```

**Natija (6,544 checks, ~2.5 min):** Nikto ne pakda —
- `access-control-allow-origin: *` (CORS wildcard),
- browsable `/ftp/` aur `/public/` folders,
- aur "Server leaks inodes via ETags" — **par yeh ek false positive (galat alarm) tha**: woh value asli mein ek "weak ETag" hai (file size + time se bana), inode number nahi.

> **Seekh:** scanner har baar sach nahi bolta. Nikto purana hai (v2.1.5), isliye humne uske points ko sirf **lead (ishara)** maana — final finding tab hi likha jab khud haath se confirm kiya. Isi tarah "ETag inode leak" ko humne report mein false positive bataya.

---

## Chapter 6 — Phase 2: Scanning (OWASP ZAP)

**OWASP ZAP** ek robot inspector hai. Humne uska **baseline scan** chalaya:

```bash
docker run --rm --network juice-net -v "<project>/scanning/zap:/zap/wrk/:rw" \
  zaproxy/zap-stable zap-baseline.py -t http://juice-shop-target:3000 \
  -r zap_baseline_report.html -J zap_baseline_report.json -w zap_baseline_report.md
```

### Baseline vs Active scan — farak samjho
- **Baseline (passive) scan:** website ko halke se ghoomta hai aur sirf **dekh ke** batata hai (missing headers, config galtiyan). Yeh tez hai aur live site ko nuksaan nahi karta. **Humne yahi chalaya.**
- **Active scan:** yeh asli attacks bhejta hai (SQLi, XSS payloads). Zyada powerful par dhीमा aur site par load daalta hai. Humne yeh **nahi** chalaya — isiliye report mein saaf likha "passive baseline only".

### Natija: 62 PASS, 6 WARN, 0 FAIL
6 warnings (WARN-NEW), har ek ka matlab:

| Warning | Matlab aasaan bhasha mein |
|---|---|
| **CSP Header Not Set** [10038] | Koi Content-Security-Policy nahi — browser ko ye nahi bataya ki kaunsa script chalana safe hai. (XSS ko rokne wali ek badi deewaar gayab.) |
| **Cross-Domain Misconfiguration** [10098] | Dheela CORS — doosri websites API ka data padh sakti hain. (Finding 6) |
| **Cross-Origin-Embedder-Policy missing** [90004] | Ek extra isolation header gayab — modern hardening. |
| **Deprecated Feature Policy** [10063] | Purana header use ho raha hai, naye `Permissions-Policy` ki jagah. |
| **Dangerous JS Functions** [10110] | `main.js` mein risky JavaScript functions mile. |
| **Non-Storable / Modern Web App** | Mostly informational (cache aur SPA detection). |

> **Sabse important:** website par **koi CSP header hi nahi** tha. Yeh baat aage DOM XSS (Finding 4) mein seedha kaam aayi — agar CSP hota, toh humara `javascript:` wala attack block ho jata.

> **Imaandari ka point:** ZAP ne `/ftp/` ki *Directory Browsing* check **pass** kar di (flag nahi kiya). Sirf Nikto ne use pakda. Report mein humne yeh saaf likha — galat tool ko credit dena ek jhooth hoga.

---

## Chapter 7 — Phase 3: Exploitation (6 findings, poore detail mein)

Yeh project ka **dil** hai. Har finding ka apna Python script + saved output hai, taaki koi bhi dobara chala ke dekh sake.

---

### 🔴 Finding 1 — SQL Injection: bina password admin login (Critical, CVSS 9.8)

**Yeh kamzori kya hai?**
Jab website tumhara typed input (jaise email) ko seedha database ke sawaal (SQL query) ke andar **chipka** deti hai, bina safai kiye — tab database "data" aur "command" mein farak nahi kar paata. Attacker apna SQL command ghusa deta hai.

**Database ka sawaal aisa banta hai:**
```sql
SELECT * FROM Users WHERE email = '<tumhara-email>' AND password = '<hash>'
```

**Humara attack:** email ki jagah humne yeh daala:
```
' OR 1=1-- 
```
- Pehla `'` quote ko band kar deta hai.
- `OR 1=1` matlab "hamesha sach" — toh query har row ko match karne lagti hai.
- `-- ` baaki line ko **comment** bana deta hai — matlab password check ud gaya.

Natija: query pehli row utha leti hai, jo hamesha **admin** hoti hai. Password ki zaroorat hi nahi padi.

**Proof (`exploitation/sqli/sqli_poc_output.txt` se):**
- **Control test** (galat password, bina trick): server ne `HTTP 401 — Invalid email or password` diya. ✅ Matlab normally reject karta hai.
- **Trick wala request:** server ne `HTTP 200 OK` diya aur ek **admin ka JWT token**. Token decode kiya toh andar: `"role": "admin"`, `"email": "admin@juice-sh.op"`.

**Dusri confirmation — sqlmap:**
Humne `sqlmap` (automatic SQLi tool) se bhi confirm kiya:
```bash
sqlmap -u "http://localhost:3000/rest/user/login" --method POST \
  --data='{"email":"test@test.com*","password":"test"}' -p email \
  --headers="Content-Type: application/json" --ignore-code=401 --batch \
  --level=3 --risk=2
```
sqlmap ne bataya: injection type **boolean-based blind**, database **SQLite**.

> **Chhoti par zaroori seekh:** `--level=3 --risk=2` lagana **zaroori** hai. Default level par wahi command "injectable nahi" bolta hai (humne dono chala ke confirm kiya). Isliye report mein poora, kaam karne wala command likha.

**Impact:** ek anjaan attacker, ek hi request mein, poora admin account le leta hai — saare customers ka data, order history, product price badalna, sab.

**Fix:**
1. Input ko query mein seedha mat chipkao — **parameterized query / prepared statement** use karo (database ko bolo "yeh sirf data hai, code nahi").
2. Database user ko kam se kam permission do (least privilege).
3. Extra safety ke liye input validation + WAF.

---

### 🔴 Finding 2 — JWT "Algorithm Confusion": naqli admin token (Critical, CVSS 9.8)

Yeh sabse advanced finding hai — isiliye portfolio mein sabse impressive.

**Pehle JWT samajh lo.**
Login ke baad website tumhe ek **JWT token** deti hai — ek digital entry-pass. Uspar ek **signature** (mohar) hoti hai, taaki koi use badal na sake. Juice Shop **RS256** use karta hai — ek *asymmetric* system:
- **Private key** (secret) se token sign hota hai.
- **Public key** (sabke liye) se verify hota hai.
Public key ka public hona normal baat hai — galat tab hoti hai jab server **galti** karta hai.

**Woh galti (key confusion):**
Juice Shop apni public key khullam-khulla yahan rakhti hai: `/encryptionkeys/jwt.pub` (bina login ke milti hai). Agar server verify karte waqt **algorithm ko RS256 par fix (pin) nahi karta**, toh ek classic attack chalti hai:
1. Attacker token mein `alg: HS256` likh deta hai (ek *symmetric* algorithm).
2. HS256 maanta hai ki "key" ek simple password (HMAC secret) hai.
3. Toh attacker **public key ko hi woh password** bana ke, khud apna admin token sign kar leta hai.

Kyunki public key sabko pata hai → ab "password" bhi sabko pata hai. (Yeh itni famous galti hai — CVE-2015-9235 — ki modern PyJWT library ise jaan-boojh kar mana kar deti hai. Isliye humne token **haath se** banaya.)

**Proof — aur yahan "control" sabse zaroori hai (`exploitation/broken-auth/jwt_poc_output.txt`):**
Humne `/api/Users/` par 4 test kiye:

| Request | Result |
|---|---|
| Koi token nahi | `401` ❌ |
| Toota/galat shape token | `401` ❌ |
| Sahi shape, par **GALAT key** se sign | `401 invalid signature` ❌ |
| Sahi shape, **public key** se sign (naqli) | **`200` ✅ — saari user list** |

Woh teesri line (galat key) **sabse important** hai: woh sabit karti hai ki server signature **sach mein check karta hai**. Isliye chauthi line ka pass hona matlab trick *sach* mein kaam kari — server ne laparwahi se accept nahi kiya.

Aur humne yeh bhi dikhaya ki naqli token ki **baatein maani** jaati hain, sirf padhi nahi:
- `role: accounting` daala → `/rest/order-history/orders` se **saare customers ke orders** mil gaye (`200`). Wahi request `role: customer` ke saath `403` deti hai.
- `/rest/user/whoami` ne attacker ko `admin@juice-sh.op` bata diya (bina token ke `{}` deta hai).

> **Bada point:** Finding 1 aur Finding 2 **do alag darwaze** hain. Agar sirf SQL injection fix kar do, tab bhi yeh JWT wala darwaza khula rahega. **Dono ko fix karna zaroori hai.** Yeh baat report ka sabse mazboot argument hai.

**Fix:**
1. Verify karte waqt **algorithm RS256 par pin karo** (e.g. `jwt.verify(token, key, { algorithms: ["RS256"] })`). Token ko apna algorithm khud chunne mat do.
2. Signing key material ko predictable public URL par mat rakho.
3. Library ko aisi version par rakho jo is pattern ko by default reject kare.

---

### 🟠 Finding 3 — Khula `/ftp/` folder + file-filter bypass (High, CVSS 7.5)

**Kamzori:** `/ftp/` folder bina login ke khula tha, aur uske andar sensitive files thi. `robots.txt` ne use "chhupाने" ki koshish ki (`Disallow: /ftp`), par woh sirf crawlers se ek request hai — **security nahi**. Balki woh attacker ko seedha pata bata deta hai.

**Proof (`exploitation/ftp-disclosure/ftp_disclosure_output.txt`):**
`/ftp/` khola toh 11 files dikhi. Humne har ek ko download karke dekha:

| File | Seedha request | `%2500.md` trick se |
|---|---|---|
| `acquisitions.md` ("confidential! Do not distribute!") | **200** ✅ | – |
| `incident-support.kdbx` (KeePass password database) | **200** ✅ | – |
| `announcement_encrypted.md`, `legal.md` | 200 | – |
| `package.json.bak`, `package-lock.json.bak` | 403 ❌ | **200** ✅ |
| `coupons_2013.md.bak` | 403 ❌ | **200** ✅ |
| `suspicious_errors.yml`, `encrypt.pyc`, `eastere.gg` | 403 ❌ | **200** ✅ |

**Do cheezein saaf hui:**
1. Ek **confidential document** aur ek **KeePass password database** (file ke magic bytes se confirm — asli KeePass 2.x file) seedha download ho gaye.
2. Jo files server block karta hai (403), woh ek **null-byte trick** se khul jaati hain: `package.json.bak%2500.md` maango — filter `.md` dekh ke khush ho jaata hai, phir server naam ko null byte par kaat ke asli `.bak` file bhej deta hai.

**Impact:** koi bhi internet se ek confidential business document padh sakta hai, aur ek password database utha ke offline crack kar sakta hai (bina kisi rate limit ya logging ke). `.bak` files exact dependency versions leak karti hain, jisse attacker known CVEs dhoondh sake.

**Fix:**
1. Directory listing band karo; sensitive files ke liye authentication lagao.
2. Backup/credential files web root se poori tarah hatao.
3. **Null-byte bypass fix karo:** file naam ko pehle poora decode karo, null byte ho toh reject, phir extension check.
4. `robots.txt` ko kabhi security ki tarah use mat karo.

---

### 🟡 Finding 4 — Search box mein DOM-based XSS (Medium, CVSS 6.1)

**XSS kya hai?** Cross-Site Scripting — jab attacker ka JavaScript victim ke browser mein chal jaye. **DOM-based** matlab yeh poori tarah browser ke andar hota hai; server ko payload wapas bhejne ki zaroorat bhi nahi.

**Kahan?** Search box jo tum type karte ho, usse website seedha page ke andar daal deti hai — Angular ke `bypassSecurityTrustHtml()` function se, jo Angular ke apne safety sanitizer ko *jaan-boojh kar* skip karta hai. Humne served `main.js` mein isko **8 baar** paya (`exploitation/xss/static_analysis_output.txt`), aur dekha ki search term is function se hoke `innerHTML` mein jaa raha hai.

**Payload:**
```
<iframe src="javascript:alert(`XSS-PoC-F7C3A9`)">
```
Ek `<iframe>` jiska `src` ek `javascript:` URL hai — browser jaise hi iframe load karta hai, woh JavaScript chal jaata hai.

**Proof (`exploitation/xss/dom_xss_poc_output.txt`):**
Humne ek **asli headless browser (Playwright + Chromium)** se payload wale URL par ja ke dekha. Browser ne sach mein ek alert dikha diya:
```
[JS DIALOG CAUGHT] type=alert message='XSS-PoC-F7C3A9'
Injected <iframe src="javascript:..."> elements in rendered DOM: 1
```

> **Technical imaandari:** jab alert box khula hota hai, Chromium page ka rendering rok deta hai — isliye alert ka screenshot nahi aa sakta (woh timeout ho jaata hai). Isliye humari **asli proof woh dialog event** hai jo humne pakda. Screenshot alert band hone ke baad liya, jisme injected `<iframe>` search results mein dikhta hai (`evidence/xss_dom_payload_in_dom.png`).

**Impact:** Juice Shop apna login token browser ke **`localStorage`** mein rakhti hai (humne `main.js` mein `localStorage.setItem('token', ...)` paya). Toh asli attacker is XSS se victim ka token churaa sakta hai → poora account takeover, bina password. (Humne sirf execution tak dikhaya, chori nahi ki.)

**Fix:**
1. Search term ko plain text ki tarah dikhao (`bypassSecurityTrustHtml()` hatao).
2. Agar HTML rendering zaroori hai, toh DOMPurify jaisi library se sanitize karo.
3. Ek strict **CSP header** lagao — yeh `javascript:` attack ko rok deta.
4. Token ko `localStorage` se nikaal ke `HttpOnly` cookie mein daalo, taaki XSS use padh na sake.

---

### 🟡 Finding 5 — Password unsalted MD5 mein store (Medium, CVSS 5.3)

**Kamzori:** login ka JWT token andar admin ka **password hash** bhi le ke aaya (`data.password` field mein) — jo apne aap mein ek galti hai (hash token mein bhejna hi nahi chahiye). Hash tha:
```
0192023a7bbd73250516f069df18b500
```

**Humne proof kaise banaya (`exploitation/password-storage/md5_hash_output.txt`):**
```
Hash found inside the JWT (data.password): 0192023a7bbd73250516f069df18b500
MD5 of the password, no salt:              0192023a7bbd73250516f069df18b500
Match: True
```
Matlab yeh seedha `MD5("admin123")` hai, bina **salt** ke.

**Terms samajh lo:**
- **Hash:** password ko ek-tarafa (one-way) uljhī hui string mein badalna.
- **Salt:** har password ke saath ek random value milana, taaki do same passwords ka hash alag aaye. Yahan salt **nahi** tha.
- **MD5:** ek bahut purana, tez, toota hua hash — GPU se **arabon guesses per second** lagaye ja sakte hain.

**Impact:** agar kabhi password database leak ho (Finding 1/3 se, ya kisi future bug se), toh unsalted MD5 hashes crack karna bachcho ka khel hai — matlab passwords lagbhag plaintext ke barabar.

**Fix:**
1. Passwords ko **bcrypt / scrypt / Argon2id** (slow + salted) se hash karo.
2. Hash ko kabhi token ya kisi client response mein mat bhejo.
3. Strong password policy + breached-password check lagao.

---

### 🟡 Finding 6 — Wildcard CORS policy (Medium, CVSS 4.3)

**CORS kya hai?** Cross-Origin Resource Sharing — browser ka woh niyam jo decide karta hai ki website A ka JavaScript, website B ke data ko padh sakta hai ya nahi. `Access-Control-Allow-Origin` header isko control karta hai.

**Kamzori:** Juice Shop har API response mein `Access-Control-Allow-Origin: *` bhejta hai — matlab **koi bhi** website is API ka jawaab padh sakti hai.

**Proof (`exploitation/cors/cors_output.txt`):**
Humne ek hostile `Origin: https://evil.example.com` bhej ke 5 endpoints test kiye — sabne `Access-Control-Allow-Origin: *` diya:
```
GET /rest/products/search?q= -> HTTP 200
    Access-Control-Allow-Origin:      *
    Access-Control-Allow-Credentials: (absent)
```

> **Thanda karne wali baat (mitigating factor):** header ek literal `*` hai (reflected attacker-origin nahi), aur `Access-Control-Allow-Credentials: true` saath mein nahi aata. CORS rules ke hisaab se, browser wildcard origin ke saath cookies/credentials attach nahi karta. Isiliye yeh sirf **Medium** hai, High nahi — aur report mein humne yeh imaandari se likha.

**Impact:** abhi mostly public product data leak hota hai, par pattern galat hai — jis din koi endpoint user-specific data is hi global policy ke under de, bada cross-origin leak ban jaayega.

**Fix:**
1. `*` ki jagah ek **fixed trusted origins list** rakho.
2. Wildcard ko kabhi `Allow-Credentials: true` ke saath mat milao.
3. CORS policy har route ke hisaab se alag rakho (sensitive endpoints par strict).

---

## Chapter 8 — CVSS scoring: number kaise aaya

Sirf "High/Medium/Low" bolna ek opinion hai. Isliye humne **CVSS v3.1** use kiya — ek standard formula jo har finding ko ek number (0–10) deta hai, jise koi bhi dobara check kar sake.

Score in baaton se banta hai:
- **Attack Vector (AV):** network se ho sakta hai (N) ya paas jaana padta hai?
- **Attack Complexity (AC):** aasaan (L) ya mushkil?
- **Privileges Required (PR):** login chahiye ya nahi?
- **User Interaction (UI):** victim ko kuch click karna padta hai (R) ya nahi (N)?
- **Scope (S):** asar sirf app tak (U) ya bahar bhi (C)?
- **C / I / A:** Confidentiality (data chori), Integrity (data badalna), Availability (service down) — har ek High/Low/None.

Humari 6 findings ke exact vectors:

| # | Finding | Vector | Score |
|---|---|---|---|
| 1 | SQL Injection | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | **9.8** |
| 2 | JWT forgery | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | **9.8** |
| 3 | `/ftp/` disclosure | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N` | **7.5** |
| 4 | DOM XSS | `AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N` | **6.1** |
| 5 | Unsalted MD5 | `AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N` | **5.3** |
| 6 | Wildcard CORS | `AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:N/A:N` | **4.3** |

Dekho kaise logic jhalakta hai: SQLi ko **9.8** (network se, bina login, bina click, poora C/I/A nuksaan). DOM XSS ko **6.1** (victim ko link **click** karna padta hai — `UI:R` — aur sirf partial nuksaan). Har number apne aap mein justify hota hai.

---

## Chapter 9 — Tools: kaun, kyun, aur Burp ka substitution

| Tool | Kaam | Kyun yeh |
|---|---|---|
| **Docker** | Target + scanners chalaye | Host machine gandi nahi hoti, sab isolated, dobara chalana aasaan |
| **Nmap** | Port/service scan | Khule darwaze aur service pehchanne ka standard tool |
| **Nikto** | Web server galtiyan | Tez, purana par useful — leads deta hai |
| **OWASP ZAP** | Passive baseline scan | Missing headers aur config issues jaldi pakadta hai |
| **sqlmap** | SQLi confirm | SQL injection ka industry-standard automatic tool |
| **Playwright** | Asli headless browser chalaya | XSS ka **sach-much execution** dikhane ke liye (sirf reflection nahi) |
| **Python 3** | Har exploit ka PoC script | Taaki dobara chal sakein, review ho sakein, version control ho |
| **curl** | Quick HTTP requests | Manual testing aur report ke commands ke liye |

**Burp Suite kyun nahi?** Brief mein Burp tha, par uska free (Community) version **script se nahi chalta** — koi CLI/automation nahi. Ek reproducible, script-based workflow ke liye yeh fit nahi baithता. Isliye uski jagah **sqlmap + Python scripts** use kiye — aur report mein yeh saaf bataya, chhupaya nahi ("Burp use kiya" jhooth nahi likha).

---

## Chapter 10 — Problems jo aayi aur kaise solve hui

Asli engagement kabhi perfect nahi chalta. Yeh list dikhati hai ki har dikkat par kya kiya (yeh khud ek skill hai):

| Problem | Asli wajah | Solution |
|---|---|---|
| **Nmap install nahi hua** (`winget` fail) | Nmap ka Windows installer npcap driver maangta hai, jise interactive admin-click chahiye | Pehle pass: Python se chhota port scanner. Re-test: asli Nmap **Docker** se chalaya |
| **Burp scriptable nahi** | Community edition mein CLI nahi | sqlmap + Python PoC scripts se replace kiya, report mein likha |
| **Galat ZAP image** (`owasp/zap2docker-stable`) | Woh purana/hata hua image hai | Sahi image `zaproxy/zap-stable` use kiya |
| **Galat Nikto image** (`sullo/nikto`) | Woh Docker Hub namespace nahi hai | Sahi image `frapsoft/nikto` |
| **sqlmap `python -m` se nahi chala** | Package layout `-m` support nahi karta | Direct `Scripts/sqlmap.exe` call kiya |
| **sqlmap pehle hi request par ruk gaya** | Login endpoint normally 401 deta hai (galat password par), sqlmap use failure samjha | `--ignore-code=401` add kiya |
| **JWT ka pehla test jhooth bola** | `/rest/user/whoami` har haal mein 200 deta hai, even bina token | Sahi auth-gated endpoint `/api/Users/` use kiya + controls |
| **PyJWT ne naqli token banane se mana kiya** | Modern PyJWT ye attack by default rokti hai | Token `hmac`/`hashlib` se **haath se** banaya |
| **XSS alert ka screenshot timeout** | Chromium dialog khulne par rendering rok deta hai | Dialog **event** ko proof maana + alert band hone ke baad screenshot |
| **Publish kiya sqlmap command kaam nahi karta tha** | `--level=3 --risk=2` chhoot gaya tha | Dono versions chala ke confirm kiya, command har jagah theek kiya |

---

## Chapter 11 — Imaandari wali kahani (do passes)

Yeh project do baar hua — aur yeh hissa interview mein tumhari sabse badi taqat hai:

1. **Pehla pass (24 Nov 2026):** report likhi gayi, par `latest` image use hui aur version note nahi kiya.
2. **Review:** report ko uske *apne* saved sabooton se mila ke dekha — kuch galtiyan nikli:
   - Version `v18.x` likha tha, jo kabhi check hi nahi hua (asli mein v20.5.0).
   - `.bak` files ko "leaked" bola, jabki scanner output ke paas unka `403` likha tha.
   - ZAP ko `/ftp/` ka credit diya, jabki ZAP ne woh check pass kar di thi (sirf Nikto ne pakda).
   - Pehle scan ne galti se scope ke bahar ports (80/443/445) chhu liye the.
   - `/ftp/` aur CORS findings ka koi saved output nahi tha.
   - JWT proof mein wrong-key control nahi tha, aur ek aisa endpoint use kiya jo har logged-in user ko khula hai.
   - Ek screenshot ko "alert dikha raha hai" bola, par woh nahi dikha raha tha.
3. **Dobara test (30 Dec 2026):** sab kuch pinned v20.5.0 par phir se chalaya, har finding ka apna script + output banaya, galat claims theek ki, aur **galtiyan report mein saaf likhi**. Purani files `brain/archive-2026-11-24-first-pass/` mein safe rakhi.

> **Bada point:** yeh chhupane ki baat nahi — **dikhane** ki baat hai. Asli pentester ki pehchaan yeh nahi ki usse galti nahi hui; pehchaan yeh hai ki usne apne kaam ko dobara check kiya, galti maani, aur proof ke saath theek ki. Yeh professional maturity dikhata hai.

---

## Chapter 12 — Skills jo is project se dikhti hain

- **Recon & enumeration** — Nmap/Nikto, scope ke andar reh kar.
- **Automated scanning samajhna** — ZAP output ko sahi padhna, false positive pehchanna.
- **Manual exploitation** — SQLi, DOM XSS, aur ek non-trivial crypto attack (JWT confusion).
- **Confirmation discipline** — controls jo result ko *galat* sabit kar sakte the (wrong password, wrong key, wrong role) — tab hi finding maani.
- **Scripting/automation** — har exploit ek dobara-chalne wala Python script.
- **Browser automation** — Playwright se asli JS execution dikhाna.
- **CVSS scoring** — standard, reproducible risk rating.
- **Professional writing** — har claim ke peeche exact evidence file.
- **Self-review & honesty** — apni report ki galtiyan pakadna aur theek karna.

---

## Chapter 13 — Reproduce kaise karein

Chahiye: Docker + Python 3.10+. Sirf apni local copy par chalao.

```bash
# 1) Target chalao (sirf is machine se reachable)
docker network create juice-net
docker run -d --name juice-shop-target --network juice-net \
  -p 127.0.0.1:3000:3000 bkimminich/juice-shop:v20.5.0

# 2) Recon + Scanning
docker run --rm --network juice-net instrumentisto/nmap -sT -sV -p- juice-shop-target
docker run --rm --network juice-net frapsoft/nikto -h juice-shop-target -p 3000
docker run --rm --network juice-net -v "$(pwd)/scanning/zap:/zap/wrk/:rw" \
  zaproxy/zap-stable zap-baseline.py -t http://juice-shop-target:3000 \
  -r zap_baseline_report.html -J zap_baseline_report.json -w zap_baseline_report.md

# 3) Exploitation
pip install -r requirements.txt
python -m playwright install chromium
python exploitation/sqli/sqli_login_bypass_poc.py        # Finding 1
python exploitation/broken-auth/jwt_alg_confusion_poc.py # Finding 2
python exploitation/ftp-disclosure/ftp_disclosure_poc.py # Finding 3
python exploitation/xss/dom_xss_poc.py                   # Finding 4
python exploitation/password-storage/md5_hash_poc.py     # Finding 5
python exploitation/cors/cors_poc.py                     # Finding 6

# 4) Cleanup
docker rm -f juice-shop-target && docker network rm juice-net
```
Windows par Git Bash mein pehle `export MSYS_NO_PATHCONV=1` chalao (ZAP path ke liye).

---

## Chapter 14 — Glossary (har mushkil word aasaan bhasha mein)

- **Vulnerability:** kamzori — koi aisi galti jise attacker use kar sake.
- **Exploit:** woh asli tarika/code jo kamzori ko use karke kaam kara deta hai.
- **PoC (Proof of Concept):** chhota demo jo sabit kare "haan, yeh sach mein chalti hai".
- **Port:** service ka darwaza number (jaise web = 80/443/3000).
- **Payload:** attack ka woh input jo trick karta hai (jaise `' OR 1=1-- `).
- **SQL Injection:** input ko database query mein ghusa ke uska matlab badalna.
- **XSS:** attacker ka JavaScript victim ke browser mein chalana.
- **DOM:** browser ke andar page ka live structure (jahan HTML render hota hai).
- **JWT:** signed digital entry-pass (login ke baad milta hai).
- **RS256 / HS256:** JWT sign karne ke algorithms — ek asymmetric (key-pair), ek symmetric (ek secret).
- **Public/Private key:** asymmetric crypto ki jodi — private se sign, public se verify.
- **Hash:** one-way "fingerprint" of data (wapas original nahi nikal sakte).
- **Salt:** hash se pehle milaya gaya random value, taaki same password ka hash alag aaye.
- **MD5:** purana, tez, kamzor hash — password ke liye bilkul galat.
- **CORS:** browser ka cross-website data-sharing niyam.
- **CSP:** Content-Security-Policy — browser ko batata hai kaunse scripts safe hain (XSS rokta hai).
- **CVE:** kisi known public vulnerability ka official ID (jaise CVE-2015-9235).
- **CVSS:** vulnerability ko 0–10 score dene ka standard formula.
- **Recon:** target ke bare mein info ikattha karna (ports, folders, headers).
- **DAST:** Dynamic Application Security Testing — chalti hui app ko bahar se test karna (ZAP).
- **False positive:** galat alarm — scanner ne bola par asli mein problem nahi.
- **Scope / RoE:** kya test karna allowed hai, likhit mein.
- **Remediation:** fix — kamzori ko kaise theek karein.

---

## Chapter 15 — Ek line mein poora project

> Humne ek jaan-boojh kar kamzor banayi website (OWASP Juice Shop v20.5.0) ko bahar se andar tak test kiya, 6 kamzoriyan **sach mein** kholke dikhayi (2 toh poora admin control deti hain), har ek ko standard CVSS score diya, detail mein fix bataya, har claim ke peeche saved evidence rakha — aur jab apni hi report mein galtiyan mili, toh unhe imaandari se theek karke dobara proof ke saath likha.

**Agli baar seekhne ke liye:** ek doosra target (jaise DVWA — classic PHP app) le ke yahi poora process alag tech stack par dohrana, taaki portfolio mein variety aaye.

---

*Yeh ek seekhne wali guide hai. Asli technical report: `report/Pentest-Report-OWASP-Juice-Shop.md` (aur uska PDF). Saara raw evidence `recon/`, `scanning/`, aur `exploitation/` folders mein hai — har finding ke peeche uska apna script aur output file.*
