#For CRUD operations

import sqlite3
from config import DB_PATH
from datetime import datetime

# from database import Database
# from datetime import datetime
from typing import Optional


class Database:
    def __init__(self, path=DB_PATH):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row  # Enable dict-like access for rows

    def get_connection(self):
        return self.conn

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None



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


class CategoryModel:
    def __init__(self, db: Database):
        self.conn = db.get_connection()
        # self.create_table()

    # def create_table(self):
    #     self.conn.execute("""
    #         CREATE TABLE IF NOT EXISTS categories (
    #             id INTEGER PRIMARY KEY AUTOINCREMENT,
    #             name TEXT NOT NULL UNIQUE
    #         )
    #     """)
    #     self.conn.commit()

    def add_category(self, name: str):
        self.conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        self.conn.commit()

    def get_all_categories(self):
        cursor = self.conn.execute("SELECT * FROM categories")
        return cursor.fetchall()

    def get_category_by_id(self, category_id: int):
        cursor = self.conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        return cursor.fetchone()
    
    def delete_category(self, category_id: int):
        if category_id == 1:
            raise ValueError(f"Category with id={category_id} cannot be deleted.")

        # Safe to delete
        self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()


class TaskModel:
    def __init__(self, db: Database):
        self.conn = db.get_connection()
        # self.create_table()

    # def create_table(self):
    #     self.conn.execute("""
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
    #             FOREIGN KEY (category_id) REFERENCES categories(id)
    #         )
    #     """)
    #     self.conn.commit()

    def add_task(self, category_id: int, title: str, description: Optional[str] = None,
                 due_date: Optional[datetime] = None, priority: int = 3,
                 reminder_at: Optional[datetime] = None):
        self.conn.execute("""
            INSERT INTO tasks
            (category_id, title, description, due_date, priority, reminder_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            category_id,
            title,
            description,
            due_date.isoformat() if due_date else None,
            priority,
            reminder_at.isoformat() if reminder_at else None
        ))
        self.conn.commit()

    def get_all_tasks(self, include_deleted: bool = False):
        query = "SELECT * FROM tasks"
        if not include_deleted:
            query += " WHERE deleted = 0"
        cursor = self.conn.execute(query)
        return cursor.fetchall()

    def get_task_by_id(self, task_id: int):
        cursor = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return cursor.fetchone()

    def get_tasks_by_category(self, category_id: int):
        cursor = self.conn.execute(
            "SELECT * FROM tasks WHERE category_id = ? AND deleted = 0",
            (category_id,)
        )
        return cursor.fetchall()

    def get_tasks_by_due_date(self, due_date: datetime):
        date_str = due_date.strftime("%Y-%m-%d")
        cursor = self.conn.execute("""
            SELECT * FROM tasks 
            WHERE date(due_date) = ? AND deleted = 0
        """, (date_str,))
        return cursor.fetchall()

    def update_task(self, task_id: int, **updates):
        fields = []
        values = []
        for key, value in updates.items():
            fields.append(f"{key} = ?")
            if isinstance(value, datetime):
                value = value.isoformat()
            values.append(value)
        values.append(task_id)
        query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"
        self.conn.execute(query, tuple(values))
        self.conn.commit()

    def delete_task(self, task_id: int, hard_delete: bool = False):
        if hard_delete:
            self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        else:
            self.conn.execute("UPDATE tasks SET deleted = 1 WHERE id = ?", (task_id,))
        self.conn.commit()










# # models/category_model.py

# from dataclasses import dataclass
# import sqlite3
# from datetime import datetime
# from typing import Optional

# @dataclass
# class Category:
#     id: int
#     name: str

#     #Turns a row of task from db into dataclass
#     @classmethod
#     def from_row(cls, row: sqlite3.Row) -> "Category":
#         """
#         Factory to build a Category instance from a sqlite3.Row
#         (requires connection with row_factory=sqlite3.Row).
#         """
#         return cls(
#             id=row["id"],
#             name=row["name"]
#         )


# # models/task_model.py

# from dataclasses import dataclass

# import sqlite3

# @dataclass
# class Task:
#     id: int
#     category_id: Optional[int]
#     title: str
#     description: Optional[str]
#     due_date: Optional[datetime]
#     priority: int
#     reminder_at: Optional[datetime]
#     done: bool
#     deleted: bool


#     #Turns a row of task from db into dataclass
#     @classmethod
#     def from_row(cls, row: sqlite3.Row) -> "Task":
#         """
#         Factory to build a Task instance from a sqlite3.Row
#         (requires connection with row_factory=sqlite3.Row and
#          detect_types=sqlite3.PARSE_DECLTYPES).
#         """
#         return cls(
#             id=row["id"],
#             category_id=row["category_id"],
#             title=row["title"],
#             description=row["description"],
#             due_date=row["due_date"],
#             priority=row["priority"],
#             reminder_at=row["reminder_at"],
#             done=bool(row["done"]),
#             deleted=bool(row["deleted"])
#         )
