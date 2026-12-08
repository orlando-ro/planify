import os
import sqlite3

DB_NAME = "tasks.db"


def get_db_path():
    return os.environ.get("DATABASE_PATH", DB_NAME)


def get_db_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE (user_id, name COLLATE NOCASE)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_id INTEGER DEFAULT NULL,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            priority TEXT DEFAULT 'Media',
            due_date TEXT DEFAULT '',
            status TEXT DEFAULT 'Pendiente',
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE SET NULL
        )
    """)

    existing_columns = {
        row["name"] for row in cursor.execute("PRAGMA table_info(tasks)").fetchall()
    }
    if "category_id" not in existing_columns:
        cursor.execute(
            """
            ALTER TABLE tasks
            ADD COLUMN category_id INTEGER DEFAULT NULL
            REFERENCES categories (id) ON DELETE SET NULL
            """
        )

    conn.commit()
    conn.close()
