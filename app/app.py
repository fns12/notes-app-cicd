"""Notes App: a simple Flask web application that stores notes in PostgreSQL."""

import os
import time

import psycopg2
from flask import Flask, jsonify, redirect, render_template_string, request, url_for

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "notesdb"),
    "user": os.environ.get("DB_USER", "notes"),
    "password": os.environ.get("DB_PASSWORD", "notes123"),
}

PAGE = """<!DOCTYPE html>
<html>
<head>
  <title>Notes App</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 640px; margin: 40px auto; }
    form { display: flex; gap: 8px; margin-bottom: 20px; }
    input { flex: 1; padding: 8px; }
    button { padding: 8px 16px; }
    li { padding: 6px 0; border-bottom: 1px solid #ddd; }
    footer { margin-top: 30px; color: #666; font-size: 13px; }
  </style>
</head>
<body>
  <h1 id="title">Notes App</h1>
  <form id="note-form" method="post" action="{{ url_for('add_note') }}">
    <input id="note-input" name="text" placeholder="Write a note..." maxlength="200" required>
    <button id="add-btn" type="submit">Add Note</button>
  </form>
  <p id="note-count">Total notes: {{ notes|length }}</p>
  <ul id="notes-list">
    {% for note in notes %}
      <li class="note">{{ note[1] }}</li>
    {% endfor %}
  </ul>
  <footer>CI/CD with Jenkins, Docker and Selenium &middot; Fareena Noor (SP23-BAI-012)</footer>
</body>
</html>
"""


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def init_db(retries=10, delay=3):
    """Create the notes table, waiting for the database container to start."""
    for attempt in range(1, retries + 1):
        try:
            conn = get_connection()
            with conn, conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    "id SERIAL PRIMARY KEY, "
                    "text VARCHAR(200) NOT NULL, "
                    "created_at TIMESTAMP DEFAULT NOW())"
                )
            conn.close()
            print("Database is ready")
            return
        except psycopg2.OperationalError:
            print(f"Database not ready (attempt {attempt}/{retries}), retrying...")
            time.sleep(delay)
    raise RuntimeError("Could not connect to the database")


@app.route("/")
def index():
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT id, text FROM notes ORDER BY id DESC")
        notes = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, notes=notes)


@app.route("/add", methods=["POST"])
def add_note():
    text = request.form.get("text", "").strip()
    if text:
        conn = get_connection()
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO notes (text) VALUES (%s)", (text[:200],))
        conn.close()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    try:
        conn = get_connection()
        with conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        conn.close()
        return jsonify(status="ok", database="connected")
    except psycopg2.Error:
        return jsonify(status="error", database="unreachable"), 500


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
