#to initialize database

import sqlite3
from config import DB_PATH

def initialize_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    #code to create tables with attributes
    #  cursor.execute('''
    #     CREATE TABLE IF NOT EXISTS tasks (
    #         id INTEGER PRIMARY KEY AUTOINCREMENT,
    #         title TEXT NOT NULL,
    #         description TEXT,
    #         done INTEGER NOT NULL DEFAULT 0
    #     )
    # ''')

    # Enable foreign key constraints (important in SQLite)
    cursor.execute('PRAGMA foreign_keys = ON')

    # Create categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')

    # Create tasks table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            due_date DATETIME,
            priority INTEGER CHECK(priority >= 1 AND priority <= 5),
            reminder_at DATETIME,
            done INTEGER NOT NULL DEFAULT 0,
            deleted INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    ''')

    conn.commit()
    conn.close()