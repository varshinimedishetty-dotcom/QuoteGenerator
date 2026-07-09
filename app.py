from flask import Flask, render_template_string
import requests
import sqlite3
import webbrowser
from threading import Timer

app = Flask(__name__)

# -------------------------
# Database Setup
# -------------------------
def init_db():
    conn = sqlite3.connect("quotes.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quotes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote TEXT,
        author TEXT
    )
    """)

    conn.commit()
    conn.close()

# -------------------------
# Save Quote
# -------------------------
def save_quote(quote, author):
    conn = sqlite3.connect("quotes.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO quotes(quote, author) VALUES (?, ?)",
        (quote, author)
    )

    conn.commit()
    conn.close()

# -------------------------
# Get History
# -------------------------
def get_history():
    conn = sqlite3.connect("quotes.db")
    cur = conn.cursor()

    cur.execute("SELECT quote, author FROM quotes ORDER BY id DESC")

    data = cur.fetchall()

    conn.close()

    return data

# -------------------------
# Home
# -------------------------
@app.route("/")
def home():

    try:
        response = requests.get(
            "https://api.quotable.io/random",
            timeout=5
        )

        data = response.json()

        quote = data["content"]
        author = data["author"]

    except:

        quote = "Unable to fetch quote."
        author = "System"

    save_quote(quote, author)

    history = get_history()

    html = """
    <!DOCTYPE html>
    <html>

    <head>

    <title>Quote Generator</title>

    <style>

    body{
        font-family:Arial;
        background:#f4f4f4;
        padding:40px;
    }

    .box{
        background:white;
        padding:25px;
        border-radius:10px;
        width:80%;
        margin:auto;
        box-shadow:0 0 10px gray;
    }

    h1{
        color:#2c3e50;
    }

    .quote{
        font-size:24px;
        color:#34495e;
    }

    .author{
        text-align:right;
        margin-top:10px;
        font-weight:bold;
        color:#27ae60;
    }

    button{
        padding:10px 20px;
        font-size:18px;
        background:#3498db;
        color:white;
        border:none;
        border-radius:5px;
        cursor:pointer;
    }

    table{
        width:100%;
        border-collapse:collapse;
        margin-top:20px;
    }

    th,td{
        border:1px solid #ddd;
        padding:10px;
    }

    th{
        background:#3498db;
        color:white;
    }

    </style>

    </head>

    <body>

    <div class="box">

    <h1>Random Quote Generator</h1>

    <p class="quote">"{{quote}}"</p>

    <p class="author">- {{author}}</p>

    <form action="/">
        <button>Get New Quote</button>
    </form>

    <h2>Quote History</h2>

    <table>

    <tr>
        <th>Quote</th>
        <th>Author</th>
    </tr>

    {% for q,a in history %}
    <tr>
        <td>{{q}}</td>
        <td>{{a}}</td>
    </tr>
    {% endfor %}

    </table>

    </div>

    </body>

    </html>
    """

    return render_template_string(
        html,
        quote=quote,
        author=author,
        history=history
    )

# -------------------------
# Auto Open Browser
# -------------------------
def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    init_db()
    Timer(1, open_browser).start()
    app.run(debug=False)