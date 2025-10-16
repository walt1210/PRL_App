import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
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

GOLD = "#c59f53"
DELETE_RED = "#b33939"

class PaAlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x500")
        self.root.configure(bg=root.style.colors.bg)

        # Try to load background
        try:
            self.bg_img = Image.open("bckgrnd.png").resize((800, 500))
            self.bg_photo = ImageTk.PhotoImage(self.bg_img)
            self.bg_label = tb.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            pass

        # Logo
        try:
            self.logo_img = Image.open("logo.png").resize((250, 80))
            self.logo_photo = ImageTk.PhotoImage(self.logo_img)
            self.logo_label = tb.Label(self.root, image=self.logo_photo, bootstyle=PRIMARY)
            self.logo_label.pack(pady=5)
        except:
            tb.Label(self.root, text="PA-ALARM", font=("Arial", 20, "bold"),
                     bootstyle=PRIMARY).pack()

        # Day ribbon (rounded buttons)
        self.day_frame = tb.Frame(self.root)
        self.day_frame.pack(fill="x", pady=5)

        self.day_buttons = {}
        for day in tasks.keys():
            btn = tb.Button(self.day_frame, text=day, width=10, bootstyle=SECONDARY,
                            command=lambda d=day: self.show_tasks(d))
            btn.pack(side="left", padx=4, pady=6, ipadx=6, ipady=4)
            self.day_buttons[day] = btn

        # Task list area (scrollable)
        self.task_frame = tb.Frame(self.root)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.canvas = tb.Canvas(self.task_frame, highlightthickness=0)
        self.scrollbar = tb.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview, bootstyle=ROUND)
        self.scroll_frame = tb.Frame(self.canvas)

        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Floating golden FAB (+ button)
        self.add_btn = tb.Canvas(self.root, width=60, height=60, highlightthickness=0)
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
            task_box = tb.Frame(self.scroll_frame, padding=8, bootstyle=SECONDARY)
            task_box.pack(fill="x", pady=6, padx=10, ipadx=4, ipady=4)

            # Left side
            left = tb.Frame(task_box, bootstyle=SECONDARY)
            left.pack(side="left", fill="both", expand=True)

            tb.Label(left, text=task["title"], font=("Arial", 13, "bold"),
                     bootstyle=INVERSE).pack(anchor="w")
            tb.Label(left, text=task["context"], font=("Arial", 10),
                     bootstyle=INVERSE).pack(anchor="w")

            # Time (gold)
            tb.Label(task_box, text=task["time"], font=("Arial", 14, "bold"),
                     foreground=GOLD, width=10, bootstyle=SECONDARY).pack(side="left", padx=10)

            # Right side (Edit/Delete)
            right = tb.Frame(task_box, bootstyle=SECONDARY)
            right.pack(side="right")

            tb.Button(right, text="Edit", bootstyle=WARNING,
                      command=lambda i=idx: self.open_editor(i)).pack(pady=2, ipadx=5)
            tb.Button(right, text="Delete", bootstyle=DANGER,
                      command=lambda i=idx: self.delete_task(i)).pack(pady=2, ipadx=5)

    def delete_task(self, index):
        tasks[current_day].pop(index)
        self.show_tasks(current_day)

    def open_editor(self, task_index=None):
        editor = tb.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("400x350")
        editor.configure(bg=editor.style.colors.bg)

        # Title
        tb.Label(editor, text="Title:", font=("Arial", 11, "bold"), bootstyle=INVERSE).pack(anchor="w", padx=10, pady=4)
        title_entry = tb.Entry(editor, width=40)
        title_entry.pack(padx=10, pady=4)

        # Context
        tb.Label(editor, text="Context:", font=("Arial", 11, "bold"), bootstyle=INVERSE).pack(anchor="w", padx=10, pady=4)
        context_text = tb.Text(editor, width=40, height=4)
        context_text.pack(padx=10, pady=4)

        # Time
        tb.Label(editor, text="Time (HH:MM AM/PM):", font=("Arial", 11, "bold"), bootstyle=INVERSE).pack(anchor="w", padx=10, pady=4)
        time_entry = tb.Entry(editor, width=20)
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

        tb.Button(editor, text="✓ DONE", bootstyle=SUCCESS, font=("Arial", 11, "bold"),
                  command=save_task).pack(pady=15, ipadx=10, ipady=4)

if __name__ == "__main__":
    root = tb.Window(themename="darkly")
    app = PaAlarmApp(root)
    root.mainloop()
