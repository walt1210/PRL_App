#For CRUD operations

import sqlite3
from config import DB_PATH
from datetime import datetime


# class Database:
#     def __init__(self, path=DB_PATH):
#         self.conn = sqlite3.connect(path)
#         self.conn.row_factory = sqlite3.Row


# def get_connection():
#     return sqlite3.connect(DB_PATH)

#category: id, name
#add category
#get category: all, by id
#update task

# task: id, category_id, title, description(optional), 
#     due_date(datetime), priority(1 highest-5lowest), reminder_at (datetime), 
#      done(bool), deleted(bool)
#add_task
#get task: all, by id, by category, by due_date?, 
#update task
# delete task










# import sqlite3
# from datetime import datetime

# class Database:
#     def __init__(self, db_path='todo.db'):
#         self.conn = sqlite3.connect(db_path)
#         self.conn.row_factory = sqlite3.Row  # Access columns by name
#         self.cursor = self.conn.cursor()

#     def commit(self):
#         self.conn.commit()

#     def close(self):
#         self.conn.close()

# class Category:
#     def __init__(self, id=None, name=None):
#         self.id = id
#         self.name = name

#     @staticmethod
#     def create_table(db: Database):
#         db.cursor.execute("""
#         CREATE TABLE IF NOT EXISTS categories (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             name TEXT NOT NULL UNIQUE
#         )
#         """)
#         db.commit()

#     def save(self, db: Database):
#         if self.id:
#             db.cursor.execute(
#                 "UPDATE categories SET name = ? WHERE id = ?",
#                 (self.name, self.id)
#             )
#         else:
#             db.cursor.execute(
#                 "INSERT INTO categories (name) VALUES (?)",
#                 (self.name,)
#             )
#             self.id = db.cursor.lastrowid
#         db.commit()

#     @staticmethod
#     def get_all(db: Database):
#         db.cursor.execute("SELECT * FROM categories")
#         rows = db.cursor.fetchall()
#         return [Category(id=row['id'], name=row['name']) for row in rows]

#     @staticmethod
#     def get_by_id(db: Database, category_id):
#         db.cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
#         row = db.cursor.fetchone()
#         if row:
#             return Category(id=row['id'], name=row['name'])
#         return None


# class Task:
#     def __init__(
#         self, id=None, category_id=None, title=None, description=None,
#         due_date=None, priority=3, reminder_at=None, done=False, deleted=False
#     ):
#         self.id = id
#         self.category_id = category_id
#         self.title = title
#         self.description = description
#         self.due_date = due_date  # datetime object or None
#         self.priority = priority
#         self.reminder_at = reminder_at  # datetime object or None
#         self.done = done
#         self.deleted = deleted

#     @staticmethod
#     def create_table(db: Database):
#         db.cursor.execute("""
#         CREATE TABLE IF NOT EXISTS tasks (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             category_id INTEGER,
#             title TEXT NOT NULL,
#             description TEXT,
#             due_date TEXT,
#             priority INTEGER DEFAULT 3,
#             reminder_at TEXT,
#             done INTEGER DEFAULT 0,
#             deleted INTEGER DEFAULT 0,
#             FOREIGN KEY(category_id) REFERENCES categories(id)
#         )
#         """)
#         db.commit()

#     def save(self, db: Database):
#         due_date_str = self.due_date.isoformat() if self.due_date else None
#         reminder_str = self.reminder_at.isoformat() if self.reminder_at else None
#         done_int = 1 if self.done else 0
#         deleted_int = 1 if self.deleted else 0

#         if self.id:
#             db.cursor.execute("""
#                 UPDATE tasks SET
#                     category_id = ?, title = ?, description = ?, due_date = ?,
#                     priority = ?, reminder_at = ?, done = ?, deleted = ?
#                 WHERE id = ?
#             """, (
#                 self.category_id, self.title, self.description, due_date_str,
#                 self.priority, reminder_str, done_int, deleted_int, self.id
#             ))
#         else:
#             db.cursor.execute("""
#                 INSERT INTO tasks (
#                     category_id, title, description, due_date,
#                     priority, reminder_at, done, deleted
#                 ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
#             """, (
#                 self.category_id, self.title, self.description, due_date_str,
#                 self.priority, reminder_str, done_int, deleted_int
#             ))
#             self.id = db.cursor.lastrowid

#         db.commit()

#     @staticmethod
#     def get_by_id(db: Database, task_id):
#         db.cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
#         row = db.cursor.fetchone()
#         if row:
#             return Task._row_to_task(row)
#         return None

#     @staticmethod
#     def get_all(db: Database, include_deleted=False):
#         if include_deleted:
#             db.cursor.execute("SELECT * FROM tasks")
#         else:
#             db.cursor.execute("SELECT * FROM tasks WHERE deleted=0")
#         rows = db.cursor.fetchall()
#         return [Task._row_to_task(row) for row in rows]

#     @staticmethod
#     def _row_to_task(row):
#         return Task(
#             id=row['id'],
#             category_id=row['category_id'],
#             title=row['title'],
#             description=row['description'],
#             due_date=datetime.fromisoformat(row['due_date']) if row['due_date'] else None,
#             priority=row['priority'],
#             reminder_at=datetime.fromisoformat(row['reminder_at']) if row['reminder_at'] else None,
#             done=bool(row['done']),
#             deleted=bool(row['deleted'])
#         )

#     def mark_done(self, db: Database):
#         self.done = True
#         self.save(db)

#     def delete(self, db: Database):
#         self.deleted = True
#         self.save(db)






# models/category_model.py

from dataclasses import dataclass
import sqlite3
from datetime import datetime
from typing import Optional

@dataclass
class Category:
    id: int
    name: str

    #Turns a row of task from db into dataclass
    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Category":
        """
        Factory to build a Category instance from a sqlite3.Row
        (requires connection with row_factory=sqlite3.Row).
        """
        return cls(
            id=row["id"],
            name=row["name"]
        )


# models/task_model.py

from dataclasses import dataclass

import sqlite3

@dataclass
class Task:
    id: int
    category_id: Optional[int]
    title: str
    description: Optional[str]
    due_date: Optional[datetime]
    priority: int
    reminder_at: Optional[datetime]
    done: bool
    deleted: bool


    #Turns a row of task from db into dataclass
    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Task":
        """
        Factory to build a Task instance from a sqlite3.Row
        (requires connection with row_factory=sqlite3.Row and
         detect_types=sqlite3.PARSE_DECLTYPES).
        """
        return cls(
            id=row["id"],
            category_id=row["category_id"],
            title=row["title"],
            description=row["description"],
            due_date=row["due_date"],
            priority=row["priority"],
            reminder_at=row["reminder_at"],
            done=bool(row["done"]),
            deleted=bool(row["deleted"])
        )
