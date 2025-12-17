from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "239118"

DB_FILE = "users.db"


def create_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            user TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

create_db()

def get_connection():
    return sqlite3.connect(DB_FILE)

@app.route("/")
def start():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        user = request.form.get("user")
        password = request.form.get("password")

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users(name, user, password) VALUES (?, ?, ?)",
                (name, user, password)
            )
            conn.commit()
            return redirect("/login")
        except sqlite3.IntegrityError:
            return "Username already exists"
        finally:
            conn.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user")
        password = request.form.get("password")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM users WHERE user=? AND password=?",
            (user, password)
        )
        data = cur.fetchone()
        conn.close()

        if data:
            session["user"] = data[2]
            return redirect("/main")
        else:
            return "Wrong username or password"
    
    return render_template("login.html")

@app.route("/main")
def main():
    if "user" in session:
        return render_template("main.html", username=session["user"])
    return redirect("/login")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)

