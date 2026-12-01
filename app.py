from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)
DATABASE = "votes.db"

ITEMS = [
    {"id": 1, "name": "Cats", "description": "Cute, calm and independent companions.", "emoji": "🐱"},
    {"id": 2, "name": "Dogs", "description": "Loyal, playful and friendly companions.", "emoji": "🐶"},
    {"id": 3, "name": "Birds", "description": "Colorful, cheerful and full of personality.", "emoji": "🐦"},
    {"id": 4, "name": "Rabbits", "description": "Gentle, fluffy and adorable companions.", "emoji": "🐰"}
]

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    connection = get_db_connection()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            item_id INTEGER PRIMARY KEY,
            vote_count INTEGER NOT NULL DEFAULT 0
        )
    """)
    for item in ITEMS:
        connection.execute(
            "INSERT OR IGNORE INTO votes (item_id, vote_count) VALUES (?, 0)",
            (item["id"],)
        )
    connection.commit()
    connection.close()

@app.route("/")
def home():
    connection = get_db_connection()
    rows = connection.execute("SELECT item_id, vote_count FROM votes").fetchall()
    connection.close()
    counts = {row["item_id"]: row["vote_count"] for row in rows}
    total = sum(counts.values())
    return render_template("index.html", items=ITEMS, counts=counts, total=total)

@app.route("/vote/<int:item_id>", methods=["POST"])
def vote(item_id):
    if item_id not in [item["id"] for item in ITEMS]:
        return jsonify({"success": False, "message": "Invalid voting option."}), 404

    connection = get_db_connection()
    connection.execute(
        "UPDATE votes SET vote_count = vote_count + 1 WHERE item_id = ?",
        (item_id,)
    )
    row = connection.execute(
        "SELECT vote_count FROM votes WHERE item_id = ?", (item_id,)
    ).fetchone()
    total = connection.execute(
        "SELECT SUM(vote_count) AS total FROM votes"
    ).fetchone()["total"]
    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "item_id": item_id,
        "votes": row["vote_count"],
        "total": total or 0
    })

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
