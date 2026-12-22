
import sqlite3
import json

from pathlib import Path


# Database file location
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "conversations.db"
)


def initialize_database():
    """
    Create the database and conversations table.
    """

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                user_id TEXT PRIMARY KEY,
                history TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()


def get_conversation_history(user_id: str):
    """
    Retrieve conversation history for a user.
    """

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute(
            """
            SELECT history
            FROM conversations
            WHERE user_id = ?
            """,
            (user_id,)
        )

        result = cursor.fetchone()

    if result is None:
        return []

    return json.loads(result[0])


def save_conversation_history(user_id: str, history: list):
    """
    Save or update conversation history.
    """

    history_json = json.dumps(
        history,
        ensure_ascii=False
    )

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute(
            """
            INSERT INTO conversations (user_id, history)
            VALUES (?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET
                history = excluded.history,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, history_json)
        )

        connection.commit()

def delete_conversation_history(user_id: str):
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "DELETE FROM conversations WHERE user_id = ?",
            (user_id,)
        )
        connection.commit()