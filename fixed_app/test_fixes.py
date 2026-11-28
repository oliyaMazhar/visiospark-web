"""Regression self-check: V1-V5 blocked, legitimate use still works.
Run: python test_fixes.py  (uses Flask test client, no server needed; reseeds users.db)"""
import seed, app as portal

seed.main()
portal.app.testing = True


def client(username=None, password=None):
    c = portal.app.test_client()
    if username:
        r = c.post("/login", data={"username": username, "password": password})
        assert r.status_code == 302, f"valid login failed for {username}"
    return c


def logged_in(c):
    return b"LOGGED IN AS" in c.get("/dashboard").data

# V1: SQLi input fails, valid login works
c = client(); c.post("/login", data={"username": "admin'--", "password": ""})
assert not logged_in(c), "V1 still vulnerable"
assert logged_in(client("alice", "alice123"))
c = client(); c.post("/login", data={"username": "alice", "password": "wrong"})
assert not logged_in(c)

# V2: quick-login with missing / wrong password fails, correct password works
for pw in ("", "wrong"):
    c = client(); c.post("/quick-login", data={"username": "bob", "password": pw})
    assert not logged_in(c), f"V2 still vulnerable (password={pw!r})"
c = client(); c.post("/quick-login", data={"username": "bob", "password": "bob123"})
assert logged_in(c)

# V3: ?role=admin ignored for standard user; real admin still allowed
c = client("alice", "alice123")
assert c.get("/admin").status_code == 403
r = c.get("/admin?role=admin")
assert r.status_code == 403 and b"ADMIN-PANEL-ACCESS-GRANTED" not in r.data, "V3 still vulnerable"
assert b"ADMIN-PANEL-ACCESS-GRANTED" in client("admin", "admin123").get("/admin").data

# V4: alice cannot read bob; own profile and admin access still work
r = c.get("/profile/2")
assert r.status_code == 403 and b"bob.marker" not in r.data, "V4 still vulnerable"
assert b"alice.marker" in c.get("/profile/1").data
assert b"bob.marker" in client("admin", "admin123").get("/profile/2").data

# V5: marker escaped, not rendered as markup
r = client().get("/search?q=<b>MARKER</b>")
assert b"<b>MARKER</b>" not in r.data and b"&lt;b&gt;MARKER&lt;/b&gt;" in r.data, "V5 still vulnerable"

# logout clears session
c = client("alice", "alice123"); c.post("/logout")
assert not logged_in(c)

print("ALL FIXED-APP CHECKS PASSED")
