from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import psycopg2
import psycopg2.extras
import os
import socket
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")

DB_HOST = os.environ.get("DB_HOST", "db")
DB_NAME = os.environ.get("DB_NAME", "notesdb")
DB_USER = os.environ.get("DB_USER", "notesuser")
DB_PASS = os.environ.get("DB_PASS", "notespass")


# ── DB Connection ─────────────────────────────────────────────────────────────

def get_db():
    return psycopg2.connect(
        host=DB_HOST, dbname=DB_NAME,
        user=DB_USER, password=DB_PASS,
        cursor_factory=psycopg2.extras.RealDictCursor
    )


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(80) UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            title VARCHAR(120) NOT NULL,
            content TEXT,
            color VARCHAR(20) DEFAULT 'default',
            pinned BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


# ── Auth Decorator ────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated


# ── Pages ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("notes_page"))
    return redirect(url_for("login_page"))

@app.route("/login")
def login_page():
    return render_template("auth.html", mode="login")

@app.route("/register")
def register_page():
    return render_template("auth.html", mode="register")

@app.route("/notes")
@login_required
def notes_page():
    return render_template("notes.html", username=session.get("username"))


# ── Auth API ──────────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username", "").strip().lower()
    password = data.get("password", "")
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s) RETURNING id",
            (username, generate_password_hash(password))
        )
        user_id = cur.fetchone()["id"]
        conn.commit()
        cur.close(); conn.close()
        session["user_id"] = user_id
        session["username"] = username
        return jsonify({"ok": True, "username": username}), 201
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "Username already taken"}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username", "").strip().lower()
    password = data.get("password", "")
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close(); conn.close()
        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Invalid credentials"}), 401
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return jsonify({"ok": True, "username": user["username"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"ok": True})


# ── Notes API ─────────────────────────────────────────────────────────────────

@app.route("/api/notes", methods=["GET"])
@login_required
def get_notes():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM notes WHERE user_id = %s ORDER BY pinned DESC, updated_at DESC",
        (session["user_id"],)
    )
    notes = cur.fetchall()
    cur.close(); conn.close()
    return jsonify([dict(n) for n in notes])

@app.route("/api/notes", methods=["POST"])
@login_required
def create_note():
    data = request.get_json()
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notes (user_id, title, content, color) VALUES (%s, %s, %s, %s) RETURNING *",
        (session["user_id"], data.get("title", "Untitled"), data.get("content", ""), data.get("color", "default"))
    )
    note = dict(cur.fetchone())
    conn.commit(); cur.close(); conn.close()
    return jsonify(note), 201

@app.route("/api/notes/<int:note_id>", methods=["PUT"])
@login_required
def update_note(note_id):
    data = request.get_json()
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """UPDATE notes SET title=%s, content=%s, color=%s, pinned=%s, updated_at=NOW()
           WHERE id=%s AND user_id=%s RETURNING *""",
        (data.get("title"), data.get("content"), data.get("color", "default"),
         data.get("pinned", False), note_id, session["user_id"])
    )
    note = cur.fetchone()
    conn.commit(); cur.close(); conn.close()
    if not note:
        return jsonify({"error": "Not found"}), 404
    return jsonify(dict(note))

@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
@login_required
def delete_note(note_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id=%s AND user_id=%s", (note_id, session["user_id"]))
    conn.commit(); cur.close(); conn.close()
    return jsonify({"ok": True})


# ── Health / Info ─────────────────────────────────────────────────────────────

@app.route("/api/health")
def health():
    try:
        conn = get_db()
        conn.close()
        db_status = "connected"
    except Exception:
        db_status = "unreachable"
    return jsonify({
        "status": "ok",
        "hostname": socket.gethostname(),
        "db": db_status,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })


# ── Startup ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import time
    for attempt in range(10):
        try:
            init_db()
            print("✅ DB initialized")
            break
        except Exception as e:
            print(f"⏳ Waiting for DB... ({attempt+1}/10): {e}")
            time.sleep(3)

    app.run(host="0.0.0.0", port=5000)
