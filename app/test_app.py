# test_app.py

# from database.database import Database
# from database.init_db import initialize_database
from models.task_model import CategoryModel, TaskModel, Database
from datetime import datetime

# #Initialize Database
# initialize_database()

# Initialize models
db = Database()
category_model = CategoryModel(db)
task_model = TaskModel(db)

# # Add a category
# try:
#     category_model.add_category("School")
#     print("Added category: School")
# except Exception as e:
#     print("Category already exists or error:", e)

# # Show all categories
# print("\n📂 Categories:")
# for cat in category_model.get_all_categories():
#     print(dict(cat))

# # Add a task
# task_model.add_task(
#     category_id=2,
#     title="Finish project",
#     description="Complete the to-do app by Sunday",
#     due_date=datetime(2025, 9, 9, 18, 0),
#     priority=2,
#     reminder_at=datetime(2025, 9, 9, 12, 0)
# )
# print("\n✅ Task added!")

# # Show all tasks
# print("\n📝 Tasks:")
# for task in task_model.get_all_tasks():
#     print(dict(task))

# task_model.delete_task(3, True)
# task_model.delete_task(5)
# task_model.delete_task(4)

# # Export tasks to CSV
# task_model.export_tasks_to_csv("tasks_export.csv")

# # Import tasks from CSV
# task_model.import_tasks_from_csv("tasks_export.csv")

# try:
#     category_model.delete_category(2)
#     print("Deleted Category")
# except Exception as e:
#     print("Deleting error:", e)

# task = task_model.get_task_by_id(1)  # Replace with actual task ID

# if task:
#     print("Category ID:", task["category_id"])
# else:
#     print("Task not found.")

