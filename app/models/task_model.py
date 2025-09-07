#For CRUD operations

import sqlite3
from config import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH)

#category: id, name
#add category
#get category: all, by id
#update task

# task: id, category_id, title, description(optional), 
#     due_date(datetime), priority(1 highest-5lowest), reminder_at (datetime), 
#      done(bool), deleted(bool)
#add_task
#get task: all, by id, by category, by date?, 
#update task
# delete task

