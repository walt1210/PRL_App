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
import csv
import os

class Database:
    def __init__(self, path=DB_PATH):
        initialize_database()   # Initialize database if empty yet
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row  # Enable dict-like access for rows
        self.conn.execute("PRAGMA foreign_keys = ON")  # Enable FK constraints
        print("Foreign keys enabled:", self.conn.execute("PRAGMA foreign_keys;").fetchone()[0])


    def get_connection(self):
        return self.conn

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None





class CategoryModel:
    def __init__(self, db: Database):
        self.conn = db.get_connection()

    # def add_category(self, name: str):
    #     self.conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
    #     self.conn.commit()


    def add_category(self, name: str):
        if not name or not name.strip():
            raise ValueError("Category name cannot be empty.")

        # Check if category name already exists (case-insensitive)
        existing = self.conn.execute(
            "SELECT id FROM categories WHERE LOWER(name) = LOWER(?)", (name.strip(),)
        ).fetchone()
        if existing:
            raise ValueError(f"Category '{name}' already exists.")

        try:
            self.conn.execute("INSERT INTO categories (name) VALUES (?)", (name.strip(),))
            self.conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to add category: {e}")


    # def get_all_categories(self):
    #     cursor = self.conn.execute("SELECT * FROM categories")
    #     return cursor.fetchall()

    def get_all_categories(self):
        try:
            cursor = self.conn.execute("SELECT * FROM categories ORDER BY id")
            return cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve categories: {e}")


    # def get_category_by_id(self, category_id: int):
    #     cursor = self.conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
    #     return cursor.fetchone()

    def get_category_by_id(self, category_id: int):
        try:
            cursor = self.conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
            return cursor.fetchone()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve category: {e}")

    # def delete_category(self, category_id: int):
    #     if category_id == 1:
    #         raise ValueError(f"Category with id={category_id} cannot be deleted.")

    #     # Safe to delete
    #     self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    #     self.conn.commit()

    def delete_category(self, category_id: int):
        if category_id == 1:
            raise ValueError("Default category (id=1) cannot be deleted.")

        try:
            self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
            self.conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Database error while deleting category: {e}")

class TaskModel:
    def __init__(self, db: Database):
        self.conn = db.get_connection()

    #To validate data
    
    def validate_task_data(self, category_id: int, title: str, priority: int):
        # Validate category existence
        cur = self.conn.execute("SELECT id FROM categories WHERE id = ?", (category_id,))
        if not cur.fetchone():
            raise ValueError(f"Category with ID {category_id} does not exist.")

        # Validate title
        if not title or not isinstance(title, str):
            raise ValueError("Title must be a non-empty string.")

        # Validate priority
        if not (1 <= priority <= 5):
            raise ValueError("Priority must be between 1 (highest) and 5 (lowest).")


    # def add_task(self, category_id: int, title: str, description: Optional[str] = None,
    #              due_date: Optional[datetime] = None, priority: int = 3,
    #              reminder_at: Optional[datetime] = None):
    #     self.conn.execute("""
    #         INSERT INTO tasks
    #         (category_id, title, description, due_date, priority, reminder_at)
    #         VALUES (?, ?, ?, ?, ?, ?)
    #     """, (
    #         category_id,
    #         title,
    #         description,
    #         due_date.isoformat() if due_date else None,
    #         priority,
    #         reminder_at.isoformat() if reminder_at else None
    #     ))
    #     self.conn.commit()

    def add_task(self, category_id: int = 1, title: str = "", description: Optional[str] = None,
                due_date: Optional[datetime] = None, priority: int = 3,
                reminder_at: Optional[datetime] = None):
        try:
            self.validate_task_data(category_id, title, priority)

            self.conn.execute("""
                INSERT INTO tasks
                (category_id, title, description, due_date, priority, reminder_at, done, deleted)
                VALUES (?, ?, ?, ?, ?, ?, 0, 0)
            """, (
                category_id,
                title,
                description,
                due_date.isoformat() if due_date else None,
                priority,
                reminder_at.isoformat() if reminder_at else None
            ))
            self.conn.commit()
        except Exception as e:
            raise RuntimeError(f"Failed to add task: {e}")

    # def get_all_tasks(self, include_deleted: bool = False):
    #     query = "SELECT * FROM tasks"
    #     if not include_deleted:
    #         query += " WHERE deleted = 0"
    #     cursor = self.conn.execute(query)
    #     return cursor.fetchall()

    def get_all_tasks(self, include_deleted: bool = False):
        try:
            query = "SELECT * FROM tasks"
            if not include_deleted:
                query += " WHERE deleted = 0"
            cursor = self.conn.execute(query)
            return cursor.fetchall()
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve tasks: {e}")


    # def get_task_by_id(self, task_id: int):
    #     cursor = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    #     return cursor.fetchone()


    def get_task_by_id(self, task_id: int):
        try:
            cursor = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            return cursor.fetchone()
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve task by ID: {e}")


    # def get_tasks_by_category(self, category_id: int):
    #     cursor = self.conn.execute(
    #         "SELECT * FROM tasks WHERE category_id = ? AND deleted = 0",
    #         (category_id,)
    #     )
    #     return cursor.fetchall()
    
    def get_tasks_by_category(self, category_id: int):
        try:
            cursor = self.conn.execute(
                "SELECT * FROM tasks WHERE category_id = ? AND deleted = 0",
                (category_id,)
            )
            return cursor.fetchall()
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve tasks by category: {e}")


    # def get_tasks_by_due_date(self, due_date: datetime):
    #     date_str = due_date.strftime("%Y-%m-%d")
    #     cursor = self.conn.execute("""
    #         SELECT * FROM tasks 
    #         WHERE date(due_date) = ? AND deleted = 0
    #     """, (date_str,))
    #     return cursor.fetchall()

    def get_tasks_by_due_date(self, due_date: datetime):
        try:
            date_str = due_date.strftime("%Y-%m-%d")
            cursor = self.conn.execute("""
                SELECT * FROM tasks 
                WHERE date(due_date) = ? AND deleted = 0
            """, (date_str,))
            return cursor.fetchall()
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve tasks by due date: {e}")

    # def update_task(self, task_id: int, **updates):
    #     fields = []
    #     values = []
    #     for key, value in updates.items():
    #         fields.append(f"{key} = ?")
    #         if isinstance(value, datetime):
    #             value = value.isoformat()
    #         values.append(value)
    #     values.append(task_id)
    #     query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"
    #     self.conn.execute(query, tuple(values))
    #     self.conn.commit()


    def update_task(self, task_id: int, **updates):
        if not updates:
            raise ValueError("No updates provided.")

        fields = []
        values = []

        for key, value in updates.items():
            if key == "priority" and not (1 <= value <= 5):
                raise ValueError("Priority must be between 1 and 5")
            if isinstance(value, datetime):
                value = value.isoformat()
            fields.append(f"{key} = ?")
            values.append(value)

        values.append(task_id)
        query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"

        try:
            self.conn.execute(query, tuple(values))
            self.conn.commit()
        except Exception as e:
            raise RuntimeError(f"Failed to update task: {e}")


    # def delete_task(self, task_id: int, hard_delete: bool = False):
    #     if hard_delete:
    #         self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    #     else:
    #         self.conn.execute("UPDATE tasks SET deleted = 1 WHERE id = ?", (task_id,))
    #     self.conn.commit()

    def delete_task(self, task_id: int, hard_delete: bool = False):
        try:
            if hard_delete:
                self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            else:
                self.conn.execute("UPDATE tasks SET deleted = 1 WHERE id = ?", (task_id,))
            self.conn.commit()
        except Exception as e:
            raise RuntimeError(f"Failed to delete task: {e}")
        



#Import and export tasks

    def export_tasks_to_csv(self, file_path: str, include_deleted: bool = False):
        tasks = self.get_all_tasks(include_deleted=include_deleted)
        fieldnames = list(tasks[0].keys()) if tasks else []

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for task in tasks:
                    writer.writerow(dict(task))
        except Exception as e:
            raise RuntimeError(f"Failed to export tasks to CSV: {e}")

    def import_tasks_from_csv(self, file_path: str):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"No such file: {file_path}")

        try:
            with open(file_path, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        # Clean & convert values
                        category_id = int(row["category_id"])
                        title = row["title"]
                        description = row.get("description") or None
                        due_date = datetime.fromisoformat(row["due_date"]) if row.get("due_date") else None
                        priority = int(row.get("priority", 3))
                        reminder_at = datetime.fromisoformat(row["reminder_at"]) if row.get("reminder_at") else None

                        self.add_task(category_id, title, description, due_date, priority, reminder_at)
                    except Exception as task_err:
                        print(f"Skipping task due to error: {task_err}")

        except Exception as e:
            raise RuntimeError(f"Failed to import tasks from CSV: {e}")
