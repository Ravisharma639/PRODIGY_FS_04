from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, emit, join_room, leave_room
import sqlite3

app = Flask(__name__)
app.secret_key = "secret_key_123"

socketio = SocketIO(app, cors_allowed_origins="*")

DB = "users.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room TEXT,
        username TEXT,
        message TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():

    if "username" in session:
        return redirect("/chat")

    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:

            session["username"] = username

            return redirect("/chat")

        else:

            error = "Invalid username or password"

    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        try:

            conn = get_db()

            cur = conn.cursor()

            cur.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, password)
            )

            conn.commit()

            conn.close()

            return redirect("/login")

        except:

            error = "Username already exists"

    return render_template("register.html", error=error)


@app.route("/chat")
def chat():

    if "username" not in session:

        return redirect("/login")

    return render_template(
        "chat.html",
        username=session["username"]
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# ---------------- SOCKET EVENTS ---------------- #

@socketio.on("join")
def handle_join(data):

    username = data.get("username")
    room = data.get("room", "Lobby")

    join_room(room)

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT username, message, created_at
        FROM messages
        WHERE room = ?
        ORDER BY id ASC
    """, (room,))

    rows = cur.fetchall()
    conn.close()

    history = []

    for row in rows:
        history.append({
            "username": row["username"],
            "msg": row["message"],
            "time": row["created_at"]
        })

    # Send old messages only to user who joined
    emit("history", history)

    # Notify everyone in room
    emit(
        "status",
        {
            "msg": f"{username} joined the room."
        },
        room=room
    )


@socketio.on("message")
def handle_message(data):

    username = data.get("username")
    room = data.get("room")
    msg = data.get("msg")

    if not msg:
        return

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO messages(room, username, message)
        VALUES (?, ?, ?)
        """,
        (room, username, msg)
    )

    conn.commit()

    cur.execute("""
        SELECT created_at
        FROM messages
        ORDER BY id DESC
        LIMIT 1
    """)

    time = cur.fetchone()["created_at"]

    conn.close()

    emit(
        "message",
        {
            "username": username,
            "msg": msg,
            "time": time
        },
        room=room
    )


@socketio.on("leave")
def handle_leave(data):

    username = data.get("username")
    room = data.get("room")

    leave_room(room)

    emit(
        "status",
        {
            "msg": f"{username} left the room."
        },
        room=room
    )


# ---------------- START APP ---------------- #

if __name__ == "__main__":

    init_db()

socketio.run(
    app,
    host="127.0.0.1",
    port=5000,
    debug=True
)