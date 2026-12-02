import random
import sqlite3
from datetime import datetime
import requests
from flask import Flask, jsonify, render_template

app = Flask(__name__)
DB_NAME = "quotes.db"

FALLBACK_QUOTES = [
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("Simplicity is the soul of efficiency.", "Austin Freeman"),
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("Code is like humor. When you have to explain it, it’s bad.", "Cory House"),
]


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quote_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT NOT NULL,
            author TEXT NOT NULL,
            fetched_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def fetch_external_quote():
    try:
        response = requests.get("https://dummyjson.com/quotes/random", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("quote"), data.get("author", "Unknown")
    except Exception:
        return random.choice(FALLBACK_QUOTES)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/quote/new", methods=["POST"])
def generate_quote():
    quote_text, author = fetch_external_quote()
    fetched_at = datetime.now().strftime("%b %d, %I:%M %p")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO quote_history (quote, author, fetched_at) VALUES (?, ?, ?)",
        (quote_text, author, fetched_at),
    )
    quote_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return (
        jsonify(
            {
                "id": quote_id,
                "quote": quote_text,
                "author": author,
                "fetched_at": fetched_at,
            }
        ),
        201,
    )


@app.route("/api/history", methods=["GET"])
def get_history():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, quote, author, fetched_at FROM quote_history ORDER BY id DESC"
    )
    history = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(history)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
