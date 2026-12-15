
import sqlite3

DB_NAME = "chat_history.db"


def init_memory():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_memory(content):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO user_memory (content) VALUES (?)",
        (content,)
    )
    conn.commit()
    conn.close()


def get_memories():
    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute(
        "SELECT id, content FROM user_memory ORDER BY id"
    ).fetchall()
    conn.close()
    return rows


def delete_memory(memory_id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "DELETE FROM user_memory WHERE id = ?",
        (memory_id,)
    )
    conn.commit()
    conn.close()
  
