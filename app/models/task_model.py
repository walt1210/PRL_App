#For CRUD operations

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


import sqlite3
from config import DB_PATH
from datetime import datetime
from database.init_db import initialize_database
from typing import Optional


class Database:
    def __init__(self, path=DB_PATH):
        initialize_database()   #Initialize database if empty yet
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row  # Enable dict-like access for rows
        

    def get_connection(self):
        return self.conn

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None





class CategoryModel:
    def __init__(self, db: Database):
        self.conn = db.get_connection()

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
