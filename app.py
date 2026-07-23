import os
import json
import sqlite3
import urllib.request
import urllib.error

from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "capstone_secret_key")


DATABASE_NAME = "database.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def initialize_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL DEFAULT 'New Chat',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations (conversation_id)
        )
    """)

    conn.commit()
    conn.close()


def get_ai_response(user_message, conversation_history=None):
    gemini_key = os.getenv("GEMINI_API_KEY")

    if not gemini_key:
        return (
            "Demo Mode: I received your message. "
            "A live AI provider is not currently configured, but the chat system, "
            "user accounts, message storage, and conversation history are working."
        )

    if conversation_history is None:
        conversation_history = []

    history_text = ""
    for message in conversation_history:
        history_text += f"{message['sender']}: {message['content']}\n"

    prompt = f"""
You are an AI-powered virtual assistant inside a student-built Flask web application.

Answer clearly and helpfully. Use the recent conversation history only when it is relevant.
Use plain text only. Do not use Markdown formatting, asterisks, hashtags, or headings unless the user specifically asks.
Keep responses helpful but not too long.
Do not mention that you are reading a prompt or using conversation history.

Recent conversation:
{history_text}
"""

    models_to_try = [
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
    ]

    last_error = ""

    for model in models_to_try:
        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/"
                f"models/{model}:generateContent"
                f"?key={gemini_key}"
            )

            data = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "maxOutputTokens": 400,
                    "temperature": 0.7
                }
            }

            request_data = json.dumps(data).encode("utf-8")

            req = urllib.request.Request(
                url,
                data=request_data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=60) as response:
                raw_response = response.read().decode("utf-8")

            result = json.loads(raw_response)
            return result["candidates"][0]["content"]["parts"][0]["text"]

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            last_error = error_body
            print(f"Gemini HTTP error with {model}:", error_body)

        except Exception as e:
            last_error = str(e)
            print(f"Gemini REST API error with {model}:", repr(e))

    return (
        "Gemini tried to respond, but all available models were busy or unavailable. "
        "The rest of the chat system is still working. "
        f"Last error: {last_error[:300]}"
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        existing_user = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (username, email)
        ).fetchone()

        if existing_user:
            message = "Username or email already exists."
        else:
            conn.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            conn.commit()
            conn.close()
            return redirect("/login")

        conn.close()

    return render_template("register.html", message=message)


@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            return redirect("/chat")
        else:
            message = "Invalid username or password."

    return render_template("login.html", message=message)


@app.route("/chat", methods=["GET", "POST"])
@app.route("/chat/<int:conversation_id>", methods=["GET", "POST"])
def chat(conversation_id=None):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    if conversation_id is None:
        conversation = conn.execute(
            "SELECT * FROM conversations WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (session["user_id"],)
        ).fetchone()

        if conversation is None:
            cursor = conn.execute(
                "INSERT INTO conversations (user_id, title) VALUES (?, ?)",
                (session["user_id"], "New Chat")
            )
            conn.commit()
            conversation_id = cursor.lastrowid
        else:
            conversation_id = conversation["conversation_id"]

        conn.close()
        return redirect(f"/chat/{conversation_id}")

    current_conversation = conn.execute(
        "SELECT * FROM conversations WHERE conversation_id = ? AND user_id = ?",
        (conversation_id, session["user_id"])
    ).fetchone()

    if current_conversation is None:
        conn.close()
        return redirect("/chat")

    if request.method == "POST":
        user_message = request.form["message"].strip()

        if user_message:
            conn.execute(
                "INSERT INTO messages (conversation_id, sender, content) VALUES (?, ?, ?)",
                (conversation_id, "User", user_message)
            )

            if current_conversation["title"] == "New Chat":
                title = user_message[:30]
                conn.execute(
                    "UPDATE conversations SET title = ? WHERE conversation_id = ?",
                    (title, conversation_id)
                )

            conversation_history = conn.execute(
                """
                SELECT sender, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY timestamp ASC
                LIMIT 12
                """,
                (conversation_id,)
            ).fetchall()

            conn.commit()
            conn.close()

            bot_response = get_ai_response(user_message, conversation_history)

            conn = get_db_connection()
            conn.execute(
                "INSERT INTO messages (conversation_id, sender, content) VALUES (?, ?, ?)",
                (conversation_id, "Assistant", bot_response)
            )
            conn.commit()
            conn.close()

            return redirect(f"/chat/{conversation_id}")

        conn.close()
        return redirect(f"/chat/{conversation_id}")

    messages = conn.execute(
        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY timestamp ASC",
        (conversation_id,)
    ).fetchall()

    conversations = conn.execute(
        "SELECT * FROM conversations WHERE user_id = ? ORDER BY created_at DESC",
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "chat.html",
        username=session["username"],
        messages=messages,
        conversations=conversations,
        current_conversation=current_conversation
    )


@app.route("/new_chat")
def new_chat():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    cursor = conn.execute(
        "INSERT INTO conversations (user_id, title) VALUES (?, ?)",
        (session["user_id"], "New Chat")
    )

    conn.commit()
    conversation_id = cursor.lastrowid
    conn.close()

    return redirect(f"/chat/{conversation_id}")


@app.route("/delete_chat/<int:conversation_id>")
def delete_chat(conversation_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conversation = conn.execute(
        "SELECT * FROM conversations WHERE conversation_id = ? AND user_id = ?",
        (conversation_id, session["user_id"])
    ).fetchone()

    if conversation:
        conn.execute(
            "DELETE FROM messages WHERE conversation_id = ?",
            (conversation_id,)
        )

        conn.execute(
            "DELETE FROM conversations WHERE conversation_id = ? AND user_id = ?",
            (conversation_id, session["user_id"])
        )

        conn.commit()

    conn.close()

    return redirect("/chat")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


initialize_database()

if __name__ == "__main__":
    app.run(debug=True)
