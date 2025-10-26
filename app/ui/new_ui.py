# app/ui/new_ui.py
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os
import re

from app.controllers import task_controller as controller

# Colors (kept from your design)
COLOR_DARK_GREEN = "#274f46"
COLOR_CARD_GREEN = "#3e635c"
COLOR_LIGHT_BEIGE = "#e3d1ac"
COLOR_GOLD_ACCENT = "#c59f53"
COLOR_DELETE_RED = "#b33939"

# Asset filenames (preserve exact names)
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
BG_IMG = os.path.join(ASSETS_DIR, "bg.png")
LOGO_IMG = os.path.join(ASSETS_DIR, "logo.png")
FAB_IMG = os.path.join(ASSETS_DIR, "floatingbutton.png")

TIME_REGEX = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)H?$")

def normalize_time(t):
    t = (t or "").strip().upper()
    m = TIME_REGEX.match(t)
    if not m:
        return None
    hh, mm = m.group(1), m.group(2)
    return f"{hh}:{mm}"  # store as HH:MM (without trailing H), display may append H if desired

class PaAlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x550")
        self.root.resizable(False, False)

        controller.init()

        self.current_day = "SUNDAY"
        self._load_assets()
        if hasattr(self, "bg_photo"):
            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.root.configure(bg=COLOR_DARK_GREEN)

        self._setup_header()
        self._setup_day_ribbon()
        self._setup_task_list()
        self._setup_fab()

        # Show initial
        self.show_tasks(self.current_day)

    def _load_assets(self):
        try:
            if os.path.exists(BG_IMG):
                img = Image.open(BG_IMG).resize((800, 550))
                self.bg_photo = ImageTk.PhotoImage(img)
            if os.path.exists(LOGO_IMG):
                logo = Image.open(LOGO_IMG).resize((760, 100))
                self.logo_photo = ImageTk.PhotoImage(logo)
            if os.path.exists(FAB_IMG):
                fab = Image.open(FAB_IMG).resize((60, 60))
                self.fab_photo = ImageTk.PhotoImage(fab)
        except Exception as e:
            print("Asset load error:", e)

    def _setup_header(self):
        if hasattr(self, "logo_photo"):
            self.logo_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
            self.logo_frame.pack(pady=(15, 0))
            tk.Label(self.logo_frame, image=self.logo_photo, bg=COLOR_DARK_GREEN).pack()
        else:
            tk.Label(self.root, text="PA-ALARM", font=("Arial", 28, "bold"),
                     bg=COLOR_DARK_GREEN, fg=COLOR_LIGHT_BEIGE).pack(pady=15)

    def _setup_day_ribbon(self):
        self.day_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.day_frame.pack(fill="x", pady=10)
        self.day_buttons = {}
        style = ttk.Style()
        try:
            style.theme_use('default')
        except:
            pass
        style.configure('Day.TButton', background=COLOR_CARD_GREEN, foreground=COLOR_LIGHT_BEIGE, font=("Arial", 10, "bold"), relief="flat", padding=[10,5])
        style.map('Day.TButton', background=[('active', COLOR_GOLD_ACCENT)], foreground=[('active', COLOR_DARK_GREEN)])
        self.center_frame = tk.Frame(self.day_frame, bg=COLOR_DARK_GREEN)
        self.center_frame.pack(expand=True)
        for day in controller.weekdays():
            btn = ttk.Button(self.center_frame, text=day, style='Day.TButton', command=lambda d=day: self.show_tasks(d))
            btn.pack(side="left", padx=3, pady=6, ipadx=4, ipady=3)
            self.day_buttons[day] = btn

    def _setup_task_list(self):
        self.task_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.canvas = tk.Canvas(self.task_frame, bg=COLOR_DARK_GREEN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=COLOR_DARK_GREEN)
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=760)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def _setup_fab(self):
        self.add_btn_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN, width=60, height=60)
        # Move slightly left from scrollbar so it doesn't overlap on narrow systems
        self.add_btn_frame.place(relx=0.82, rely=0.88)
        if hasattr(self, "fab_photo"):
            self.add_btn = tk.Label(self.add_btn_frame, image=self.fab_photo, bg=COLOR_DARK_GREEN)
        else:
            self.add_btn = tk.Canvas(self.add_btn_frame, width=60, height=60, bg=COLOR_DARK_GREEN, highlightthickness=0)
            self.add_btn.create_oval(5,5,55,55, fill=COLOR_GOLD_ACCENT, outline="")
            self.add_btn.create_text(30,30, text="+", font=("Arial", 24, "bold"), fill=COLOR_DARK_GREEN)
        self.add_btn.pack(fill="both", expand=True)
        self.add_btn.bind("<Button-1>", lambda e: self.open_editor())

    def show_tasks(self, day):
        self.current_day = day
        # styles
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, font=("Arial",10,"bold"))
        style.map('Gold.TButton', background=[('active', COLOR_GOLD_ACCENT)])
        style.configure('Red.TButton', background=COLOR_DELETE_RED, foreground='white', font=("Arial",10,"bold"))
        style.map('Red.TButton', background=[('active', COLOR_DELETE_RED)])
        style.configure('Selected.Day.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, font=("Arial",10,"bold"))

        for d, btn in self.day_buttons.items():
            btn.configure(style='Selected.Day.TButton' if d == day else 'Day.TButton')

        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        tasks = controller.list_tasks_for_weekday(day)
        for idx, task in enumerate(tasks):
            self._create_task_card(task, idx)

    def _create_task_card(self, task, index):
        task_box = tk.Frame(self.scroll_frame, bg=COLOR_CARD_GREEN, padx=15, pady=10)
        task_box.pack(fill="x", pady=8, padx=10, ipadx=4, ipady=4)

        left_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        left_frame.pack(side="left", fill="both", expand=True)

        title_text = f"[{task['priority']}] {task['title']}"
        tk.Label(left_frame, text=title_text, font=("Arial", 14, "bold"), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w", pady=(0,2))
        tk.Label(left_frame, text=task.get("context",""), font=("Arial", 8), justify="left", wraplength=450, bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")

        time_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        time_frame.pack(side="left", padx=20)
        # display time with trailing H for familiarity, but stored value is HH:MM
        display_time = f"{task['time']}H" if not task['time'].endswith('H') else task['time']
        tk.Label(time_frame, text=display_time, font=("Arial", 18, "bold"), bg=COLOR_CARD_GREEN, fg=COLOR_GOLD_ACCENT).pack(anchor="center")

        right_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        right_frame.pack(side="right")

        ttk.Button(right_frame, text="Edit", command=lambda tid=task['id']: self.open_editor(task_id=tid), style='Gold.TButton').pack(pady=3, ipadx=5, fill='x')
        ttk.Button(right_frame, text="Delete", command=lambda tid=task['id']: self.delete_task(tid), style='Red.TButton').pack(pady=3, ipadx=5, fill='x')

    def delete_task(self, task_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            controller.delete_task(task_id)
            self.show_tasks(self.current_day)

    def open_editor(self, task_id=None):
        editor = tk.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("450x450")
        editor.resizable(False, False)
        editor.configure(bg=COLOR_DARK_GREEN)
        editor.transient(self.root)
        editor.grab_set()

        is_editing = task_id is not None

        editor.title(f"{'Edit' if is_editing else 'Add'} Task for {self.current_day}")

        content_frame = tk.Frame(editor, bg=COLOR_DARK_GREEN)
        content_frame.pack(fill='both', expand=True, padx=10, pady=(10,0))

        tk.Label(content_frame, text="TITLE:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=15, pady=(5,2))
        title_entry = tk.Entry(content_frame, width=40, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat")
        title_entry.pack(padx=15, pady=4, ipady=5, fill='x')

        tk.Label(content_frame, text="CONTEXT:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=15, pady=(8,2))
        context_text = tk.Text(content_frame, width=40, height=6, font=("Arial", 11), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat")
        context_text.pack(padx=15, pady=4, fill='x')

        row = tk.Frame(content_frame, bg=COLOR_DARK_GREEN)
        row.pack(fill='x', padx=15, pady=(6,2))
        tk.Label(row, text="TIME (HH:MM):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 12, "bold")).pack(side='left', padx=(0,6))
        time_entry = tk.Entry(row, width=12, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, bd=0, relief="flat")
        time_entry.pack(side='left', ipady=4)
        tk.Label(row, text="   PRIORITY:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 12, "bold")).pack(side='left', padx=(8,6))
        priority_cb = ttk.Combobox(row, width=3, values=[1,2,3,4,5], state='readonly')
        priority_cb.set(3)
        priority_cb.pack(side='left')

        # If editing, prefill fields
        if is_editing:
            tasks = controller.list_tasks_for_weekday(self.current_day)
            # find by id
            for t in tasks:
                if t['id'] == task_id:
                    title_entry.insert(0, t['title'])
                    context_text.insert("1.0", t['context'])
                    # stored as HH:MM; populate entry with same
                    time_entry.insert(0, t['time'])
                    priority_cb.set(t['priority'])
                    break

        # Bottom frame so Done is visible
        button_frame = tk.Frame(editor, bg=COLOR_DARK_GREEN)
        button_frame.pack(side='bottom', fill='x', pady=12)

        def save_task():
            title = title_entry.get().strip()
            context = context_text.get("1.0", "end-1c").strip()
            time_raw = time_entry.get().strip()
            normalized = normalize_time(time_raw)
            if not title or not normalized:
                messagebox.showwarning("Warning", "Title is required and time must be in HH:MM format (e.g., 07:00).", parent=editor)
                return
            priority = int(priority_cb.get() or 3)
            if is_editing:
                controller.edit_task(task_id, title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)
            else:
                controller.create_task(title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)
            editor.destroy()
            self.show_tasks(self.current_day)

        ttk.Button(button_frame, text="✓ DONE", command=save_task, style='Gold.TButton').pack(pady=6, ipadx=20, ipady=8)


def main():
    root = tk.Tk()
    app = PaAlarmApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
