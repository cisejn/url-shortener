import sqlite3
import string
import random
from datetime import datetime
from functools import wraps
from flask import Flask, request, redirect, jsonify, render_template, abort, session, url_for

ADMIN_PASSWORD = "admin123"  # ← change this!

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = "urls.db"


# ── Database helpers ──────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                original  TEXT    NOT NULL,
                short     TEXT    NOT NULL UNIQUE,
                clicks    INTEGER DEFAULT 0,
                created   TEXT    NOT NULL
            )
        """)
        conn.commit()


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


# ── Admin auth ────────────────────────────────────────────────────────────────

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


# ── Public routes ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    original = (data.get("url") or "").strip()

    if not original:
        return jsonify({"error": "URL is required"}), 400

    if not original.startswith(("http://", "https://")):
        original = "https://" + original

    with get_db() as conn:
        row = conn.execute(
            "SELECT short FROM urls WHERE original = ?", (original,)
        ).fetchone()

        if row:
            short = row["short"]
        else:
            while True:
                short = generate_code()
                exists = conn.execute(
                    "SELECT 1 FROM urls WHERE short = ?", (short,)
                ).fetchone()
                if not exists:
                    break

            conn.execute(
                "INSERT INTO urls (original, short, created) VALUES (?, ?, ?)",
                (original, short, datetime.utcnow().isoformat()),
            )
            conn.commit()

    short_url = request.host_url + short
    return jsonify({"short_url": short_url, "code": short, "original": original})


@app.route("/api/stats", methods=["GET"])
def stats():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT short, original, clicks, created FROM urls ORDER BY created DESC LIMIT 20"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/<code>")
def redirect_short(code):
    # Don't intercept admin routes
    if code in ("admin", "admin-login", "admin-logout"):
        abort(404)
    with get_db() as conn:
        row = conn.execute(
            "SELECT original FROM urls WHERE short = ?", (code,)
        ).fetchone()
        if not row:
            abort(404)
        conn.execute("UPDATE urls SET clicks = clicks + 1 WHERE short = ?", (code,))
        conn.commit()
    return redirect(row["original"], code=302)


# ── Admin routes ──────────────────────────────────────────────────────────────

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        error = "Wrong password."
    return render_template("admin_login.html", error=error)


@app.route("/admin-logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    search = request.args.get("q", "").strip()
    with get_db() as conn:
        if search:
            rows = conn.execute(
                "SELECT * FROM urls WHERE original LIKE ? OR short LIKE ? ORDER BY created DESC",
                (f"%{search}%", f"%{search}%")
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM urls ORDER BY created DESC"
            ).fetchall()

        total_links  = conn.execute("SELECT COUNT(*) FROM urls").fetchone()[0]
        total_clicks = conn.execute("SELECT SUM(clicks) FROM urls").fetchone()[0] or 0
        top_link     = conn.execute(
            "SELECT short, original, clicks FROM urls ORDER BY clicks DESC LIMIT 1"
        ).fetchone()

    return render_template("admin.html",
        rows=rows,
        search=search,
        total_links=total_links,
        total_clicks=total_clicks,
        top_link=top_link
    )


@app.route("/admin/delete/<int:link_id>", methods=["POST"])
@admin_required
def admin_delete(link_id):
    with get_db() as conn:
        conn.execute("DELETE FROM urls WHERE id = ?", (link_id,))
        conn.commit()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/reset-clicks/<int:link_id>", methods=["POST"])
@admin_required
def admin_reset_clicks(link_id):
    with get_db() as conn:
        conn.execute("UPDATE urls SET clicks = 0 WHERE id = ?", (link_id,))
        conn.commit()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/delete-all", methods=["POST"])
@admin_required
def admin_delete_all():
    with get_db() as conn:
        conn.execute("DELETE FROM urls")
        conn.commit()
    return redirect(url_for("admin_dashboard"))


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
