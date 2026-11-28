# VisioSpark - Web Application Security Challenge

> **Visio Spark 2026** | Hands-On Web Security - Build, Break & Secure

---

## 📋 Overview

This project contains **three modules** for a web application security competition:

| Module | Description | Port |
|--------|-------------|------|
| `vulnerable_app/` | Intentionally vulnerable employee portal (Part A) | `5000` |
| `fixed_app/` | Secured version with all 5 vulnerabilities fixed (Part A) | `5000` |
| `pentest_tool/` | Web-based penetration testing dashboard (Part B) | `5001` |

> ⚠️ **Run only on `127.0.0.1`.** Never expose these apps to a public or shared network.

---

## 🔧 Setup (One Time)

### Prerequisites
- Python 3.x
- pip

### Install Dependencies
```bash
pip install -r requirements.txt
```

This installs **Flask**, **Werkzeug**, and **requests**, which is everything needed for all three modules.

---

## 🚀 How to Run Each Module

### Part A - Vulnerable Portal (`vulnerable_app/`)

```bash
cd vulnerable_app
python seed.py      # Create / reset users.db (plaintext passwords)
python app.py       # Starts on http://127.0.0.1:5000
```

Open **http://127.0.0.1:5000** in your browser. You'll see a **red banner** ("⚠ VULNERABLE LAB BUILD").

**Stop the server** with `Ctrl+C` before running the fixed version.

---

### Part A - Fixed Portal (`fixed_app/`)

```bash
cd fixed_app
python seed.py      # Create / reset users.db (hashed passwords)
python app.py       # Starts on http://127.0.0.1:5000
```

Open **http://127.0.0.1:5000** in your browser. You'll see a **green banner** ("✅ Secured Build").

> **Important:** The vulnerable and fixed portals both run on port 5000. Stop one before starting the other.

---

### Part B - Penetration Testing Tool (`pentest_tool/`)

**First**, make sure either the vulnerable or fixed portal is running on port 5000. Then in a **second terminal**:

```bash
cd pentest_tool
python app.py       # Starts on http://127.0.0.1:5001
```

Open **http://127.0.0.1:5001** in your browser to access the testing dashboard.

---

## 👥 Dummy Accounts

All three modules share the same test accounts:

| Username | Password  | Role  | ID | Email                    |
|----------|-----------|-------|----|--------------------------|
| alice    | alice123  | user  | 1  | alice.marker@visio.test  |
| bob      | bob123    | user  | 2  | bob.marker@visio.test    |
| admin    | admin123  | admin | 3  | admin.marker@visio.test  |

---

## 🔴 Five Vulnerabilities (Vulnerable Portal)

### V1 - SQL Injection (`/login`)
- **Route:** `POST /login`
- **Test:** Username: `admin'--`, Password: `x`
- **Result:** Logs in as admin without knowing the password
- **Why:** User input concatenated directly into the SQL query

### V2 - Authentication Bypass (`/quick-login`)
- **Route:** `POST /quick-login`
- **Test:** Username: `bob`, Password: _(empty or wrong)_
- **Result:** Logs in as bob without correct password
- **Why:** Code looks up the username but never checks the password

### V3 - Privilege Escalation (`/admin`)
- **Route:** `GET /admin`
- **Test:** Log in as alice → visit `/admin?role=admin`
- **Result:** Regular user gains admin panel access
- **Why:** `request.args.get("role")` overrides the session role

### V4 - IDOR (`/profile/<id>`)
- **Route:** `GET /profile/<id>`
- **Test:** Log in as alice (id 1) → visit `/profile/2`
- **Result:** Alice sees Bob's private email
- **Why:** No ownership check, so any logged-in user can view any profile

### V5 - Reflected XSS (`/search`)
- **Route:** `GET /search?q=`
- **Test:** Visit `/search?q=<b>MARKER</b>`
- **Result:** "MARKER" renders as bold HTML (not escaped)
- **Why:** Template uses `{{ q|safe }}` which disables auto-escaping

---

## 🟢 Security Fixes (Fixed Portal)

| ID | Fix Applied | Result After Fix |
|----|------------|------------------|
| V1 | Parameterized SQL query + Werkzeug password hashing | SQLi payload rejected; valid login still works |
| V2 | Quick-login now uses same `authenticate()` as `/login` | Missing/wrong password is rejected |
| V3 | Role read from server-side DB only; `?role=` ignored | Standard user gets 403; real admin can still access |
| V4 | Owner-or-admin check before showing profile | Alice can't view Bob's profile; admin can view all |
| V5 | Removed `|safe` filter; Jinja2 auto-escaping active | HTML tags displayed as plain text, not rendered |

**Additional hardening:**
- Random secret key (not hardcoded)
- `SESSION_COOKIE_HTTPONLY=True`
- `SESSION_COOKIE_SAMESITE="Lax"`
- `debug=False`

---

## 🛠 Penetration Testing Tool

The testing tool on port **5001** provides:

| Feature | Description |
|---------|-------------|
| **Dashboard** | Web UI with individual test controls for V1 to V5 |
| **Run Test** | Execute any single vulnerability test |
| **Run All** | Execute all 5 tests in sequence |
| **Result Cards** | Shows test ID, route, expected vs observed, status |
| **Status Labels** | `VULNERABLE`, `NOT VULNERABLE`, or `INCONCLUSIVE/ERROR` |
| **Export JSON** | Download results at `/export/json` |
| **Export CSV** | Download results at `/export/csv` |
| **Clear** | Reset all stored results |

### Typical Workflow

```
Terminal 1:  cd vulnerable_app && python seed.py && python app.py
Terminal 2:  cd pentest_tool && python app.py
```

1. Open **http://127.0.0.1:5001** to view the testing dashboard
2. Click **Run All** or run individual tests (V1 to V5)
3. Review results on the dashboard
4. Export evidence as JSON or CSV
5. Stop the vulnerable portal (`Ctrl+C` in Terminal 1)
6. Start the fixed portal:
   ```
   Terminal 1:  cd fixed_app && python seed.py && python app.py
   ```
7. Back on **http://127.0.0.1:5001**, click **Run All** again
8. Compare: all tests should now show `NOT VULNERABLE`
9. Export the after-fix evidence

---

## 📁 Project Structure

```
VisioSpark/
├── requirements.txt              # Unified dependencies (Flask, Werkzeug, requests)
├── README.md                     # This file
│
├── vulnerable_app/               # Part A - Intentionally vulnerable portal
│   ├── app.py                    # Flask app with 5 vulnerabilities
│   ├── seed.py                   # DB seeder (plaintext passwords)
│   └── templates/
│       ├── base.html             # Layout with red "VULNERABLE" banner
│       ├── login.html            # Login form (V1 target)
│       ├── quick_login.html      # Quick login form (V2 target)
│       ├── dashboard.html        # Logged-in dashboard
│       ├── admin.html            # Admin panel (V3 target)
│       ├── denied.html           # 403 access denied page
│       ├── profile.html          # User profile (V4 target)
│       └── search.html           # Search page (V5 target)
│
├── fixed_app/                    # Part A - Secured portal
│   ├── app.py                    # Flask app with all fixes applied
│   ├── seed.py                   # DB seeder (hashed passwords)
│   ├── test_fixes.py             # Automated fix verification
│   └── templates/
│       ├── base.html             # Layout with green "SECURED" banner
│       └── (same templates as vulnerable_app)
│
└── pentest_tool/                 # Part B - Web-based testing tool
    ├── app.py                    # Flask dashboard on port 5001
    ├── config.py                 # Target URL, test accounts, markers
    ├── scanner/
    │   ├── engine.py             # Test orchestration (run_test, run_all)
    │   ├── http_client.py        # Session management, safe HTTP requests
    │   ├── result_handler.py     # Result storage, JSON/CSV export
    │   └── test_support.py       # Login helpers, identity extraction
    ├── tests/
    │   ├── v1_sql_injection.py   # SQL injection test module
    │   ├── v2_auth_bypass.py     # Authentication bypass test module
    │   ├── v3_privilege_escalation.py
    │   ├── v4_idor.py            # IDOR test module
    │   └── v5_reflected_xss.py   # XSS reflection test module
    ├── templates/                # Dashboard UI templates
    └── static/                   # CSS styles
```

---

## ⏱ Quick Reference - Run Commands

| Task | Command |
|------|---------|
| Install dependencies | `pip install -r requirements.txt` |
| Seed vulnerable DB | `cd vulnerable_app && python seed.py` |
| Run vulnerable portal | `cd vulnerable_app && python app.py` |
| Seed fixed DB | `cd fixed_app && python seed.py` |
| Run fixed portal | `cd fixed_app && python app.py` |
| Run pentest tool | `cd pentest_tool && python app.py` |
| Reset everything | Stop all servers, re-run `seed.py` in each app |

---

## 📌 Known Limitations

- Vulnerable and fixed portals share port 5000, so run them **one at a time**
- The pentest tool expects the target portal on `http://127.0.0.1:5000`
- `users.db` is in `.gitignore`, so always run `seed.py` after cloning
- This is a **lab environment** and not production-secure even after fixes

---

## 💡 Our Approach

We started by reading through the competition brief carefully and breaking the work into three clear phases: build the vulnerable portal, build the testing tool, and then fix everything.

For the **vulnerable portal**, we focused on making each of the five vulnerabilities realistic but isolated from each other. We deliberately put SQL injection on `/login` and the authentication bypass on `/quick-login` as separate routes so that fixing one doesn't accidentally fix the other. Each vulnerability is a real-world pattern, like string concatenation in SQL queries or trusting client-supplied URL parameters for access control decisions.

When building the **pentest tool**, we wanted it to actually prove whether something is vulnerable, not just check HTTP status codes. So for the SQL injection test, it checks the dashboard page for a logged-in marker rather than just looking at whether the server returned 200. For XSS, it notes that reflection alone is not proof of execution and flags that manual browser validation is still needed. We also made sure the tool can't accidentally hit external hosts by hardcoding the target URL and validating all redirects stay on the local origin.

The **fixed portal** was built as a separate copy, not an in-place toggle, so judges can run both versions side by side and compare. Each fix addresses the root cause: parameterized queries for SQL injection, shared authentication logic for the bypass, server-side role lookups for privilege escalation, ownership checks for IDOR, and removing the `|safe` filter for XSS. We also added password hashing with Werkzeug, random secret keys, and secure session cookie settings.

We wrote `test_fixes.py` as a quick regression check that runs without even starting a server. It uses Flask's built-in test client to verify that all five attacks are blocked while legitimate logins, admin access, and profile views still work.

Throughout the project we tried to keep the code simple and readable. No external CSS frameworks, no complex JavaScript libraries. Just clean Python, straightforward HTML templates, and enough styling to make it look professional. The goal was to make everything easy to understand and easy to explain during a demo.

---

## 🔒 Local Scope and Safety

The pentest tool is designed to be safe and limited in scope:

- The target URL is hardcoded to `http://127.0.0.1:5000` and cannot be changed from the UI
- There is no input field or configuration option that lets users point the tool at external hosts
- All HTTP redirects are validated before following them, so the tool never leaves the local origin
- Each test creates a fresh session, keeping test runs isolated from each other
- Every request has a 5-second timeout so nothing hangs indefinitely
- Each test module makes only 2 to 4 requests, keeping the total request count small
- All test modules have try/except error handling so the tool never crashes on unexpected responses
- Timeouts, crashes, and generic HTTP 200 responses are reported as `INCONCLUSIVE/ERROR`, never as confirmed findings
- For XSS (V5), the tool only checks for HTML reflection. It does not attempt to execute scripts, access cookies, or contact external services
