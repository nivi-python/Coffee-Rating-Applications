from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)

COFFEES = ["Espresso", "Cappuccino", "Latte", "Mocha", "Cold Brew", "Filter Coffee"]

def get_db():
    conn = sqlite3.connect("coffee.db")
    conn.execute("CREATE TABLE IF NOT EXISTS votes (name TEXT PRIMARY KEY, count INTEGER)")
    for c in COFFEES:
        conn.execute("INSERT OR IGNORE INTO votes VALUES (?, 0)", (c,))
    conn.commit()
    return conn

@app.route("/", methods=["GET", "POST"])
def home():
    conn = get_db()
    if request.method == "POST":
        name = request.form.get("coffee")
        conn.execute("UPDATE votes SET count = count + 1 WHERE name = ?", (name,))
        conn.commit()
        return redirect("/")
    rows = conn.execute("SELECT name, count FROM votes").fetchall()
    conn.close()

    with open("index.html") as f:
        template = f.read()

    cards = ""
    for name, count in rows:
        cards += f"""
        <div class="card">
            <h2>☕ {name}</h2>
            <h1>{count} Votes</h1>
            <form method="POST">
                <input type="hidden" name="coffee" value="{name}">
                <button type="submit">+ Vote</button>
            </form>
        </div>
        """

    html = template.replace("{{CARDS}}", cards)
    return html

if __name__ == "__main__":
    app.run(debug=True)
