# Part A - Vulnerable portal
    pip install -r requirements.txt
    cd vulnerable_app
    python seed.py      # create / reset users.db
    python app.py       # http://127.0.0.1:5000

Accounts (dummy): alice/alice123 (id1, user), bob/bob123 (id2, user), admin/admin123 (id3, admin)

Lab test inputs:
- V1 SQLi: /login, username `admin'--`, any/empty password -> logged in as admin
- V2 Auth bypass: /quick-login, username `bob`, empty or wrong password
- V3 Priv-esc: log in as alice, open /admin (403), then /admin?role=admin
- V4 IDOR: log in as alice (id 1), open /profile/2 -> bob.marker@visio.test
- V5 Reflected XSS: /search?q=<b>MARKER</b> renders bold; confirm in browser with <img src=x onerror=alert(1)> (local alert only)
