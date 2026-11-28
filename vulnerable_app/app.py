"""VULNERABLE employee portal - LAB USE ONLY. Bind to 127.0.0.1:5000 only."""
import os, sqlite3
from flask import Flask, render_template, request, session, redirect, url_for, abort

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "users.db")

app = Flask(__name__)
app.secret_key = "lab-only-weak-key"   # weak on purpose (vulnerable version)


def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def login_user(row):
    session.clear()
    session["user_id"] = row["id"]
    session["username"] = row["username"]
    session["role"] = row["role"]


@app.route("/")
def index():
    return redirect(url_for("login"))


# ---- V1: SQL injection (string-built query) -------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # VULNERABLE: user input concatenated straight into SQL
        query = ("SELECT * FROM users WHERE username = '" + username +
                 "' AND password = '" + password + "'")
        try:
            row = get_db().execute(query).fetchone()
        except sqlite3.Error:
            row = None
            error = "Database error"
        if row:
            login_user(row)
            return redirect(url_for("dashboard"))
        error = error or "Invalid username or password"
        return render_template("login.html", error=error), 401
    return render_template("login.html", error=None)


# ---- V2: Authentication bypass (password never checked) --------------------
@app.route("/quick-login", methods=["GET", "POST"])
def quick_login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        # password is accepted but IGNORED (parameterized lookup, so this is
        # NOT SQL injection - keeps V1 and V2 independent)
        row = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row:
            login_user(row)
            return redirect(url_for("dashboard"))
        error = "Unknown user"
        return render_template("quick_login.html", error=error), 401
    return render_template("quick_login.html", error=None)


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html",
                           username=session["username"], role=session["role"],
                           user_id=session["user_id"])


# ---- V3: Privilege escalation (client-supplied role trusted) ---------------
@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect(url_for("login"))
    # VULNERABLE: ?role=admin overrides the real role from the session
    role = request.args.get("role", session["role"])
    if role != "admin":
        return render_template("denied.html"), 403
    return render_template("admin.html", username=session["username"])


# ---- V4: IDOR (no ownership check) -----------------------------------------
@app.route("/profile/<int:uid>")
def profile(uid):
    if "user_id" not in session:
        return redirect(url_for("login"))
    # VULNERABLE: any logged-in user can read any profile by ID
    row = get_db().execute(
        "SELECT id, username, display_name, email FROM users WHERE id = ?",
        (uid,)).fetchone()
    if not row:
        abort(404)
    return render_template("profile.html", u=row)


# ---- V5: Reflected XSS (|safe in template) ---------------------------------
@app.route("/search")
def search():
    q = request.args.get("q", "")
    return render_template("search.html", q=q)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    if not os.path.exists(DB):
        import seed; seed.main()
    app.run(host="127.0.0.1", port=5000, debug=False)
