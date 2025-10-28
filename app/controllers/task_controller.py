# app/controllers/task_controller.py
from app.models import db

def init():
    db.init_db()

def list_tasks_for_weekday(weekday):
    return db.get_tasks_by_weekday(weekday)

def create_task(title, context, time, priority, weekday):
    return db.add_task(title=title, context=context, time=time, priority=priority, weekday=weekday)

def edit_task(task_id, title=None, context=None, time=None, priority=None, weekday=None):
    return db.update_task(task_id, title=title, context=context, time=time, priority=priority, weekday=weekday)

def delete_task(task_id):
    return db.soft_delete_task(task_id)

def permanently_delete_task(task_id):
    return db.permanently_delete_task(task_id)

def restore_task(task_id):
    return db.restore_task(task_id)

def list_deleted_tasks():
    return db.get_deleted_tasks()

def weekdays():
    return db.weekdays()
