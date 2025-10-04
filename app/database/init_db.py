#to initialize database

import sqlite3
from config import DB_PATH

def initialize_database():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Optional, for dict-like access

    # Enable foreign key constraints (important in SQLite)
    conn.execute("PRAGMA foreign_keys = ON")

    cursor = conn.cursor()

    # Create categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')


    cursor.execute('''
        INSERT OR IGNORE INTO categories (id, name)
        VALUES (1, 'Default')
    ''')

    # Create tasks table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER DEFAULT 1,
            title TEXT NOT NULL,
            description TEXT,
            due_date DATETIME,
            priority INTEGER CHECK(priority >= 1 AND priority <= 5),
            reminder_at DATETIME,
            done INTEGER NOT NULL DEFAULT 0,
            deleted INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET DEFAULT

        )
    ''')


    conn.commit()
    # conn.close()

# if __name__ == "__main__":
#     initialize_database()