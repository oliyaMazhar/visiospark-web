"""FIXED employee portal - same routes as vulnerable_app, V1-V5 remediated.
Bind to 127.0.0.1:5000 only. Run vulnerable and fixed versions one at a time."""
import os, sqlite3
from flask import Flask, render_template, request, session, redirect, url_for, abort
from werkzeug.security import check_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "users.db")

app = Flask(__name__)
# Random per-start key unless one is provided; no hardcoded secret.
app.secret_key = os.environ.get("PORTAL_SECRET_KEY") or os.urandom(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def login_user(row):
    session.clear()
    session["user_id"] = row["id"]
    session["username"] = row["username"]


def authenticate(username, password):
    """Single shared credential check (V1 + V2 fix): parameterized lookup + hash verify."""
    con = get_db()
    try:
        row = con.execute("SELECT * FROM users WHERE username = ?",
                          (username,)).fetchone()
    finally:
        con.close()
    if row and password and check_password_hash(row["password"], password):
        return row
    return None


def current_user():
    """Trusted identity + role, re-read from the DB using the session user id (V3/V4 fix)."""
    uid = session.get("user_id")
    if uid is None:
        return None
    con = get_db()
    try:
        return con.execute("SELECT id, username, role FROM users WHERE id = ?",
                           (uid,)).fetchone()
    finally:
        con.close()


def do_login(template):
    if request.method == "POST":
        row = authenticate(request.form.get("username", ""),
                           request.form.get("password", ""))
        if row:
            login_user(row)
            return redirect(url_for("dashboard"))
        return render_template(template, error="Invalid username or password"), 401
    return render_template(template, error=None)


@app.route("/")
def index():
    return redirect(url_for("login"))


# ---- V1 FIXED: parameterized query + hashed password check ------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    return do_login("login.html")


# ---- V2 FIXED: quick-login now uses the same authentication as /login -------
@app.route("/quick-login", methods=["GET", "POST"])
def quick_login():
    return do_login("quick_login.html")


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    return render_template("dashboard.html", username=user["username"],
                           role=user["role"], user_id=user["id"])


# ---- V3 FIXED: role comes from server-side DB, ?role= is ignored ------------
@app.route("/admin")
def admin():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if user["role"] != "admin":
        return render_template("denied.html"), 403
    return render_template("admin.html", username=user["username"])


# ---- V4 FIXED: owner-or-admin object-level authorization --------------------
@app.route("/profile/<int:uid>")
def profile(uid):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if user["id"] != uid and user["role"] != "admin":
        abort(403)
    con = get_db()
    try:
        row = con.execute(
            "SELECT id, username, display_name, email FROM users WHERE id = ?",
            (uid,)).fetchone()
    finally:
        con.close()
    if not row:
        abort(404)
    return render_template("profile.html", u=row)


# ---- V5 FIXED: template autoescapes q (|safe removed) -----------------------
@app.route("/search")
def search():
    return render_template("search.html", q=request.args.get("q", ""))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    if not os.path.exists(DB):
        import seed; seed.main()
    app.run(host="127.0.0.1", port=5000, debug=False)
