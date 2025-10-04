import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

# Task storage
tasks = {
    "SUNDAY": [],
    "MONDAY": [],
    "TUESDAY": [],
    "WEDNESDAY": [],
    "THURSDAY": [],
    "FRIDAY": [],
    "SATURDAY": []
}
current_day = "SUNDAY"

# Colors
BG_COLOR = "#24443d"
CARD_COLOR = "#3e635c"
GOLD = "#c59f53"
DELETE_RED = "#b33939"

class PaAlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x500")
        self.root.configure(bg=BG_COLOR)

        # Try to load background
        try:
            self.bg_img = Image.open("bckgrnd.png").resize((800, 500))
            self.bg_photo = ImageTk.PhotoImage(self.bg_img)
            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            pass

        # Logo
        try:
            self.logo_img = Image.open("logo.png").resize((250, 80))
            self.logo_photo = ImageTk.PhotoImage(self.logo_img)
            self.logo_label = tk.Label(self.root, image=self.logo_photo, bg=BG_COLOR)
            self.logo_label.pack(pady=5)
        except:
            tk.Label(self.root, text="PA-ALARM", font=("Arial", 20, "bold"),
                     bg=BG_COLOR, fg="white").pack()

        # Day ribbon (rounded buttons)
        self.day_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.day_frame.pack(fill="x", pady=5)

        self.day_buttons = {}
        for day in tasks.keys():
            btn = tk.Button(self.day_frame, text=day, font=("Arial", 10, "bold"),
                            bg=CARD_COLOR, fg="white", width=10,
                            relief="flat", bd=0, highlightthickness=0,
                            command=lambda d=day: self.show_tasks(d))
            btn.pack(side="left", padx=4, pady=6, ipadx=6, ipady=4)
            btn.configure(overrelief="groove")
            self.day_buttons[day] = btn

        # Task list area (scrollable)
        self.task_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(self.task_frame, bg=BG_COLOR, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=BG_COLOR)

        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Floating golden FAB (+ button)
        self.add_btn = tk.Canvas(self.root, width=60, height=60, bg=BG_COLOR, highlightthickness=0)
        self.add_btn.place(relx=0.9, rely=0.85)
        self.add_btn.create_oval(5, 5, 55, 55, fill=GOLD, outline="")
        self.add_btn.create_text(30, 30, text="+", font=("Arial", 24, "bold"), fill="black")
        self.add_btn.bind("<Button-1>", lambda e: self.open_editor())

        self.show_tasks("SUNDAY")

    def show_tasks(self, day):
        global current_day
        current_day = day
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        for idx, task in enumerate(tasks[day]):
            task_box = tk.Frame(self.scroll_frame, bg=CARD_COLOR, pady=8, padx=8)
            task_box.pack(fill="x", pady=6, padx=10, ipadx=4, ipady=4)

            # Left side
            left = tk.Frame(task_box, bg=CARD_COLOR)
            left.pack(side="left", fill="both", expand=True)

            tk.Label(left, text=task["title"], font=("Arial", 13, "bold"),
                     bg=CARD_COLOR, fg="white").pack(anchor="w")
            tk.Label(left, text=task["context"], font=("Arial", 10),
                     bg=CARD_COLOR, fg="white").pack(anchor="w")

            # Time (gold)
            tk.Label(task_box, text=task["time"], font=("Arial", 14, "bold"),
                     bg=CARD_COLOR, fg=GOLD, width=10).pack(side="left", padx=10)

            # Right side (Edit/Delete)
            right = tk.Frame(task_box, bg=CARD_COLOR)
            right.pack(side="right")

            tk.Button(right, text="Edit", bg=GOLD, fg="black",
                      relief="flat", command=lambda i=idx: self.open_editor(i)).pack(pady=2, ipadx=5)
            tk.Button(right, text="Delete", bg=DELETE_RED, fg="white",
                      relief="flat", command=lambda i=idx: self.delete_task(i)).pack(pady=2, ipadx=5)

    def delete_task(self, index):
        tasks[current_day].pop(index)
        self.show_tasks(current_day)

    def open_editor(self, task_index=None):
        editor = tk.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("400x350")
        editor.configure(bg=BG_COLOR)

        # Title
        tk.Label(editor, text="Title:", fg="white", bg=BG_COLOR, font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=4)
        title_entry = tk.Entry(editor, width=40)
        title_entry.pack(padx=10, pady=4)

        # Context
        tk.Label(editor, text="Context:", fg="white", bg=BG_COLOR, font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=4)
        context_text = tk.Text(editor, width=40, height=4)
        context_text.pack(padx=10, pady=4)

        # Time
        tk.Label(editor, text="Time (HH:MM AM/PM):", fg="white", bg=BG_COLOR, font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=4)
        time_entry = tk.Entry(editor, width=20)
        time_entry.pack(padx=10, pady=4)

        if task_index is not None:
            task = tasks[current_day][task_index]
            title_entry.insert(0, task["title"])
            context_text.insert("1.0", task["context"])
            time_entry.insert(0, task["time"])

        # Save button
        def save_task():
            title = title_entry.get().strip()
            context = context_text.get("1.0", "end-1c").strip()
            time = time_entry.get().strip()

            if not title or not time:
                messagebox.showwarning("Warning", "Title and Time are required!")
                return

            new_task = {"title": title, "context": context, "time": time}
            if task_index is not None:
                tasks[current_day][task_index] = new_task
            else:
                tasks[current_day].append(new_task)

            editor.destroy()
            self.show_tasks(current_day)

        tk.Button(editor, text="✓ DONE", bg=GOLD, fg="black", relief="flat",
                  font=("Arial", 11, "bold"), command=save_task).pack(pady=15, ipadx=10, ipady=4)

root = tk.Tk()
app = PaAlarmApp(root)
root.mainloop()
