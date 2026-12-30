# Juice Shop Pentest — Poori Kahani (Easy Hinglish Learning Guide)

**Yeh document kiske liye hai:** jo banda is project ko *samajhna* chahta hai — ekdum shuru se. Technical report alag hai (`Pentest-Report-OWASP-Juice-Shop.md`); yeh uski **kahani** hai, aasaan Hinglish mein, taki tum ise interview mein khud se samjha sako.

> Note: yeh guide seekhne ke liye hai. Saari values (tokens, hashes, HTTP codes) project ke saved output files se li gayi hain — koi cheez banayi nahi gayi.

---

## Chapter 0 — Pehle setting samajh lo

Socho ek nayi dukaan hai internet par: **OWASP Juice Shop**. Yeh ek *jaan-boojh kar kamzor banayi gayi* website hai. OWASP (ek security non-profit) ne ise isliye banaya taaki log ispe hacking seekh sakein — bina kisi asli company ko nuksaan pahunchaye. Matlab ise todna 100% legal hai, kyunki yeh apni hi machine par, Docker ke andar chal rahi hai.

**Humara kaam (ek pentester jaisa):** dukaan ke bahar se andar ghusne ke raaste dhoondo, un raaston ko *sach mein* kholke dikhao, aur ek professional report likho — jisme har khatre ki **severity** (kitna khatarnak), **proof** (saboot), aur **fix** (kaise theek karein) ho.

**Target version:** `bkimminich/juice-shop:v20.5.0` (fix kiya hua, taaki kal ko result badle na).

### Char phase ka plan (har asli pentest aise hi chalta hai)

```
1. Recon        2. Scanning       3. Exploitation     4. Report
(darwaze dhoondo) (auto-checklist) (sach mein ghuso)  (likho)
```

---

## Chapter 1 — Recon: "Darwaze kahan hain?"

Kisi ghar mein ghusne se pehle chor dekhta hai: kitne darwaze hain, kaun sa khula hai. Security mein ise **reconnaissance** (recon) kehte hain.

### Nmap — port scanner

**Port** matlab ek darwaza number. Humne **Nmap** chalaya (Docker ke through), jo saare 65,535 ports check karta hai. Natija: sirf **ek darwaza khula** tha — port **3000**, aur uspar ek web server chal raha tha.

Ek interesting baat: server ne response headers mein ek ajeeb header bheja — `X-Recruiting: /#/jobs` — aur `robots.txt` ne ek `/ftp` folder ki taraf ishara kar diya. (Yeh aage kaam aayega.)

> **Seekh:** recon mein chota ishara bhi note karo. `/ftp` wala ishara aage ek badi finding ban gaya.

### Nikto — web server ki purani-cheezein dhoondne wala

**Nikto** ek aur tool hai jo common galtiyan dhoondta hai. Usne bhi `/ftp/` folder aur ek dheela CORS setting (iska matlab Chapter 5 mein) pakda. Nikto purana tool hai (v2.1.5), isliye humne uske points ko *lead* (ishara) ki tarah liya — final finding tab hi maana jab khud haath se confirm kiya.

---

## Chapter 2 — Scanning: "Auto checklist chala do"

**OWASP ZAP** ek robot inspector hai. Humne uska **baseline scan** chalaya — yeh website ko halke se ghoomta hai aur common galtiyan (missing security headers waghairah) note karta hai. Yeh *active attack* nahi karta, sirf dekh ke batata hai.

Natija: **62 checks pass**, **6 warning**. Sabse bada warning — website par **koi Content-Security-Policy (CSP) header hi nahi** tha. Yeh baat aage XSS wali kahani mein seedha kaam aayi.

> **Important honesty point:** ZAP ne `/ftp/` ki *directory browsing* wali check **pass** kar di (matlab usne ise flag nahi kiya). Sirf Nikto ne ise pakda. Report mein humne yeh saaf likha — kyunki galat tool ko credit dena ek jhooth hoga.

---

## Chapter 3 — Finding 1: SQL Injection se bina password login 🔴 (Critical, 9.8)

### Kahani
Login form socho. Normally tum email + password dete ho, aur database check karta hai. Database ka sawaal kuch aisa banta hai:

```
SELECT * FROM Users WHERE email = '<tumhara-email>' AND password = '<hash>'
```

Problem: website tumhare email ko seedha is sawaal ke andar **chipka** deti hai, bina safai kiye. Toh agar email ki jagah hum yeh daalein:

```
' OR 1=1-- 
```

...toh sawaal ka matlab badal jaata hai: *"pehla user utha lo, password check chhod do"*. Pehla user hamesha **admin** hota hai. Boom — bina sahi password ke admin ka login mil gaya.

### Proof (saved output se)
- **Control test** (pehle galat password, bina trick): server ne `401 Invalid email or password` diya. ✅ Matlab normally reject karta hai.
- **Trick wala request:** server ne `200 OK` diya aur ek **admin ka JWT token** de diya. Token decode karne par andar likha tha `"role": "admin"`.

Humne isko **sqlmap** (ek automatic SQLi tool) se bhi dobara confirm kiya. Ek chhoti seekh: sqlmap tab hi kaam karta hai jab `--level=3 --risk=2` lagao. Default pe woh "injectable nahi" bolta hai — yeh baat humne test karke report mein likhi.

### Impact aur Fix
- **Impact:** ek anjaan attacker, ek hi request mein, poora admin account le leta hai.
- **Fix:** query mein input ko seedha mat chipkao — **parameterized query** use karo (database ko bolo "yeh data hai, code nahi").

---

## Chapter 4 — Finding 2: JWT "Algorithm Confusion" se naqli admin token 🔴 (Critical, 9.8)

Yeh finding thodi advanced hai — aur isiliye portfolio mein sabse impressive hai.

### Pehle JWT samajh lo
Login ke baad website tumhe ek **JWT token** deti hai — ek digital pass. Uspar ek **signature** hoti hai, taaki koi usse badal na sake. Juice Shop **RS256** use karta hai: ek **private key** se sign karti hai, aur ek **public key** se verify. Public key har kisi ko dikh sakti hai — yeh normal baat hai.

### Trick (key confusion)
Juice Shop apni public key khullam-khulla yahan rakhti hai: `/encryptionkeys/jwt.pub`. Ab agar server verify karte waqt **algorithm ko fix nahi karta**, toh ek classic attack chalti hai:

- Attacker token mein likh deta hai `alg: HS256` (symmetric algorithm).
- HS256 maanta hai ki "key" ek simple password (HMAC secret) hai.
- Toh attacker **public key ko hi password** bana ke, khud apna admin token sign kar leta hai!

Kyunki public key sabko pata hai, matlab ab "password" bhi sabko pata hai. (Yeh baat itni famous hai ki modern library PyJWT ise jaan-boojh kar mana kar deti hai — isliye humne token haath se banaya.)

### Proof — aur yahan control sabse zaroori hai
Humne `/api/Users/` par 4 test kiye:

| Request | Result |
|---|---|
| Koi token nahi | 401 ❌ |
| Toota hua token | 401 ❌ |
| Sahi shape, par **galat key** se sign | 401 `invalid signature` ❌ |
| Sahi shape, **public key** se sign (naqli) | **200 ✅ — saari user list** |

Woh teesri line (galat key) sabse important hai: woh batati hai ki **server signature sach mein check karta hai**. Toh chauthi line ka pass hona matlab trick *sach* mein kaam kari — server ne lapsi nahi ki.

Aur humne yeh bhi dikhaya ki naqli token ki **baatein maani** jaati hain, sirf padhi nahi:
- `role: accounting` daalo → `/rest/order-history/orders` se saare customers ke orders mil gaye (200).
- `/rest/user/whoami` ne attacker ko `admin@juice-sh.op` bataya.

> **Badi seekh:** Finding 1 aur Finding 2 **alag-alag** raaste hain. Agar sirf SQL injection theek kar do, tab bhi yeh JWT wala darwaza khula rahega. Isliye dono ko fix karna zaroori hai.

### Fix
Server par verify karte waqt **algorithm ko RS256 par pin** karo. Token ko apna algorithm khud chunne mat do.

---

## Chapter 5 — Baaki 4 findings (chhoti, par asli)

### Finding 3 — Khula `/ftp/` folder + filter bypass 🟠 (High, 7.5)
`/ftp/` folder bina login ke khula tha. `robots.txt` ne use "chhupाने" ki koshish ki, par woh sirf ek request hai crawler ke liye — security nahi.

- Ek **confidential document** (`acquisitions.md`, jisme likha hai "Do not distribute!") seedha download ho gaya.
- Ek **KeePass password database** (`incident-support.kdbx`) bhi download ho gaya (file ke magic bytes se confirm).
- Server kuch `.bak` files ko block karta hai (403), **par** ek **null-byte trick** (`package.json.bak%2500.md`) se woh bhi khul jaati hain.

**Fix:** directory listing band karo, sensitive files web root se hatao, aur file-name ko poora decode karke null-byte reject karo.

### Finding 4 — Search box mein DOM XSS 🟡 (Medium, 6.1)
Search box jo tum type karte ho, usse website seedha page ke andar daal deti hai — Angular ke `bypassSecurityTrustHtml()` se, jo safety sanitizer ko *jaan-boojh kar* skip karta hai.

Humne ek payload bheja jisme ek `<iframe>` tha jo JavaScript chalaata hai. Phir ek **asli headless browser (Playwright)** se ja ke dekha — aur browser ne sach mein ek `alert('XSS-PoC-F7C3A9')` dikha diya.

> **Technical imaandari:** jab alert box khula hota hai, Chromium page ka rendering rok deta hai, isliye alert ka screenshot nahi aa sakta. Isliye humari asli proof woh **dialog event** hai jo humne pakda; screenshot alert band hone ke baad liya, jisme injected `<iframe>` dikh raha hai.

**Kyun maayne rakhta hai:** Juice Shop apna token browser ke `localStorage` mein rakhti hai. Toh asli attacker is XSS se victim ka token churaa sakta hai (humne sirf execution tak dikhaya, chori nahi ki). **Fix:** search term ko plain text ki tarah dikhao + ek CSP header lagao.

### Finding 5 — Password unsalted MD5 mein 🟡 (Medium, 5.3)
Login ke token ke andar admin ka password hash bhi chhupa tha: `0192023a7bbd73250516f069df18b500`. Humne check kiya — yeh seedha `MD5("admin123")` hai, bina **salt** ke.

MD5 bahut tez aur toota hua hash hai; GPU se arabon guesses per second lagaye ja sakte hain. **Fix:** bcrypt / Argon2id jaise slow, salted hash use karo. Aur hash ko token ke andar bhejo hi mat.

### Finding 6 — CORS wildcard `*` 🟡 (Medium, 4.3)
Har API response mein `Access-Control-Allow-Origin: *` tha — matlab internet ki koi bhi website browser mein is API ka jawaab padh sakti hai.

**Thanda karne wali baat (mitigating):** yeh `*` tha (reflected origin nahi), aur `Allow-Credentials: true` nahi tha — isliye browser cookies attach nahi karega. Isi wajah se yeh sirf Medium hai, High nahi. **Fix:** `*` ki jagah ek fixed trusted origins list rakho.

---

## Chapter 6 — Severity kaise decide hoti hai (CVSS)

"High/Medium/Low" bolna sirf opinion hai. Isliye humne **CVSS v3.1** use kiya — ek standard formula jo in baaton se score banata hai:

- **Attack Vector** — network se hota hai ya paas jaana padta hai?
- **Privileges / User Interaction** — login chahiye? User ko click karna padta hai?
- **C / I / A** — Confidentiality (data leak), Integrity (data badalna), Availability (service down).

Isliye SQLi ko **9.8** (anjaan attacker, ek request, poora control) aur DOM XSS ko **6.1** (victim ko link click karna padta hai) mila. Har finding mein poora vector string likha hai, taaki koi bhi khud check kar sake.

---

## Chapter 7 — Imaandari wala hissa (yeh interview mein tumhari taaqat hai)

Yeh project do baar hua:

1. **Pehla pass (24 Nov 2026):** report likhi gayi, par `latest` image use hui aur version note nahi kiya.
2. **Review:** report ko uske *apne* sabooton se mila ke dekha — toh kuch galtiyan nikli:
   - Version `v18.x` likha tha jo kabhi check hi nahi hua (asli mein v20.5.0).
   - `.bak` files ko "leaked" bola, jabki scanner ke paas unka `403` likha tha.
   - ZAP ko `/ftp/` ka credit diya, jabki ZAP ne woh check pass kar di thi.
   - Pehle scan ne galti se scope ke bahar ports (80/443/445) ko bhi chhu liya tha.
3. **Dobara test (30 Dec 2026):** sab kuch fix kiya hua version par phir se chalaya, har finding ka apna script + output banaya, aur galtiyan report mein **saaf likhi**.

> **Yeh chhupane ki baat nahi — yeh dikhane ki baat hai.** Asli pentester ki pehchaan yeh nahi ki usse galti nahi hui; pehchaan yeh hai ki usne apne kaam ko dobara check kiya, galti maani, aur theek ki. Interview mein yahi kahani sunao.

---

## Chapter 8 — Tools ek nazar mein

| Tool | Kaam | Kyun |
|---|---|---|
| Docker | Target + scanners chalaye | Host machine gandi nahi hoti, sab isolated |
| Nmap | Port scan | Khule darwaze dhoondne |
| Nikto | Web galtiyan | Purana par tez, leads deta hai |
| OWASP ZAP | Passive baseline scan | Missing headers, config issues |
| sqlmap | SQLi confirm | SQL injection ka standard tool |
| Playwright | Asli browser chalaya | XSS ka sach-much execution dikhane |
| Python scripts | Har exploit ka PoC | Dobara chal sakein, review ho sakein |

**Burp Suite kyun nahi?** Uska free version script se nahi chalta. Isliye uski jagah sqlmap + Python scripts use kiye — aur report mein yeh saaf bataya, chhupaya nahi.

---

## Chapter 9 — Ek line mein poora project

> Humne ek jaan-boojh kar kamzor banayi website ko bahar se andar tak test kiya, 6 kamzoriyan **sach mein** kholke dikhayi (2 toh poora admin control deti hain), har ek ko standard score diya, fix bataya, aur jab apni hi report mein galti mili toh use imaandari se theek karke dobara proof ke saath likha.

**Agli baar seekhne ke liye:** ek doosra target (jaise DVWA) le ke yahi process alag tech stack par dohrana.

---

*Yeh ek seekhne wali guide hai. Asli technical report: `report/Pentest-Report-OWASP-Juice-Shop.md` (aur uska PDF). Saara raw evidence `recon/`, `scanning/`, aur `exploitation/` folders mein hai.*
