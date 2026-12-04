
import sqlite3
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "nexus_memory.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_memory():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def save_conversation(question: str, answer: str):
    if not question.strip() or not answer.strip():
        return

    initialize_memory()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO conversations (question, answer, created_at)
            VALUES (?, ?, ?)
            """,
            (
                question.strip(),
                answer.strip(),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )


def search_memory(query: str, limit: int = 5):
    initialize_memory()

    ignored_words = {
        "what", "did", "i", "you", "ask", "asked", "tell",
        "me", "about", "few", "days", "ago", "remember",
        "last", "previous", "conversation", "something",
        "the", "a", "an", "is", "was", "were", "have",
        "had", "do", "does", "can", "could", "my", "we",
    }

    words = [
        word.lower()
        for word in query.split()
        if len(word) > 2 and word.lower() not in ignored_words
    ]

    with get_connection() as connection:
        if not words:
            rows = connection.execute(
                """
                SELECT question, answer, created_at
                FROM conversations
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            conditions = []
            parameters = []

            for word in words:
                conditions.append(
                    "(question LIKE ? OR answer LIKE ?)"
                )
                parameters.extend([f"%{word}%", f"%{word}%"])

            sql = f"""
                SELECT question, answer, created_at
                FROM conversations
                WHERE {" OR ".join(conditions)}
                ORDER BY id DESC
                LIMIT ?
            """

            parameters.append(limit)
            rows = connection.execute(sql, parameters).fetchall()

    return [dict(row) for row in rows]


initialize_memory()

