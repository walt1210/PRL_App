# app/ui/new_ui.py
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os
import re
import threading
import datetime
from playsound import playsound

from app.controllers import task_controller as controller

# --- Global Configuration ---
COLOR_DARK_GREEN = "#274f46"
COLOR_CARD_GREEN = "#3e635c"
COLOR_LIGHT_BEIGE = "#e3d1ac"
COLOR_GOLD_ACCENT = "#c59f53"
COLOR_DELETE_RED = "#b33939"

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
BG_IMG = os.path.join(ASSETS_DIR, "bg.png")
LOGO_IMG = os.path.join(ASSETS_DIR, "logo.png")
FAB_IMG = os.path.join(ASSETS_DIR, "floatingbutton.png")
ALARM_SOUND = os.path.join(ASSETS_DIR, "alarm_sound.mp3")

TIME_REGEX = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)H?$")

def normalize_time(t):
    """Accepts 'HH:MM' or 'HH:MMH' and returns 'HH:MM' or None if invalid."""
    if t is None:
        return None
    t = t.strip().upper()
    m = TIME_REGEX.match(t)
    if not m:
        return None
    return f"{m.group(1)}:{m.group(2)}"  # store as HH:MM

# --- App Class ---

class PaAlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x550")
        self.root.resizable(False, False)

        # init DB
        controller.init()

        # load image assets
        self._load_assets()

        # Set background
        if hasattr(self, 'bg_photo'):
            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.root.configure(bg=COLOR_DARK_GREEN)

        # Main header (Logo + Title Bar)
        self._setup_header()

        # Day ribbon (Navigation)
        self._setup_day_ribbon()

        # Task list area (Scrollable)
        self._setup_task_list()

        # Floating Action Button (FAB)
        self._setup_fab()

        # default day
        self.current_day = "SUNDAY"
        self.show_tasks("SUNDAY")

        # Alarm tracking: avoid repeating same task multiple times within same minute
        self.checked_times = set()
        self._schedule_alarm_check()

    def _load_assets(self):
        """Loads and prepares all image files (keeps filenames exactly)."""
        try:
            if os.path.exists(BG_IMG):
                self.bg_img = Image.open(BG_IMG).resize((800, 550))
                self.bg_photo = ImageTk.PhotoImage(self.bg_img)

            if os.path.exists(LOGO_IMG):
                # keep original sizing exactly as you used
                self.logo_img = Image.open(LOGO_IMG).resize((760, 100))
                self.logo_photo = ImageTk.PhotoImage(self.logo_img)

            if os.path.exists(FAB_IMG):
                self.fab_img = Image.open(FAB_IMG).resize((60, 60))
                self.fab_photo = ImageTk.PhotoImage(self.fab_img)
        except Exception as e:
            print(f"Error loading images: {e}. Check if Pillow is installed and images are present.")

    def _setup_header(self):
        """Sets up the main application title/logo bar."""
        if hasattr(self, 'logo_photo'):
            self.logo_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
            self.logo_frame.pack(pady=(15, 0))
            self.logo_label = tk.Label(self.logo_frame, image=self.logo_photo, bg=COLOR_DARK_GREEN)
            self.logo_label.pack()
        else:
            tk.Label(self.root, text="PA-ALARM", font=("Arial", 28, "bold"),
                     bg=COLOR_DARK_GREEN, fg=COLOR_LIGHT_BEIGE).pack(pady=15)

    def _setup_day_ribbon(self):
        """Creates the day navigation buttons using ttk for professional styling."""
        self.day_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.day_frame.pack(fill="x", pady=10)

        self.day_buttons = {}
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Day.TButton', 
                        background=COLOR_CARD_GREEN, 
                        foreground=COLOR_LIGHT_BEIGE, 
                        font=("Arial", 10, "bold"),
                        relief="flat",
                        bordercolor=COLOR_DARK_GREEN,
                        borderwidth=0,
                        padding=[10, 5])
        style.map('Day.TButton', 
                  background=[('active', COLOR_GOLD_ACCENT)], # Highlight on hover
                  foreground=[('active', COLOR_DARK_GREEN)])
        
        self.center_frame = tk.Frame(self.day_frame, bg=COLOR_DARK_GREEN)
        self.center_frame.pack(expand=True)
        
        for day in controller.weekdays():
            btn = ttk.Button(self.center_frame, text=day, style='Day.TButton',
                             command=lambda d=day: self.show_tasks(d))
            btn.pack(side="left", padx=3, pady=6, ipadx=4, ipady=3)
            self.day_buttons[day] = btn

    def _setup_task_list(self):
        """Creates the scrollable area for task cards (keeps your original canvas width)."""
        self.task_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(self.task_frame, bg=COLOR_DARK_GREEN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=COLOR_DARK_GREEN)

        self.scroll_frame.bind("<Configure>", 
                               lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # Fixed width = 760 as in your original layout
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=760) 

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def _setup_fab(self):
        """Creates the Floating Action Button (keeps relx=0.85 as you had)."""
        self.add_btn_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN, width=60, height=60)
        self.add_btn_frame.place(relx=0.85, rely=0.88)
        
        if hasattr(self, 'fab_photo'):
            self.add_btn = tk.Label(self.add_btn_frame, image=self.fab_photo, bg=COLOR_DARK_GREEN)
        else:
            self.add_btn = tk.Canvas(self.add_btn_frame, width=60, height=60, bg=COLOR_DARK_GREEN, highlightthickness=0)
            self.add_btn.create_oval(5, 5, 55, 55, fill=COLOR_GOLD_ACCENT, outline="")
            self.add_btn.create_text(30, 30, text="+", font=("Arial", 24, "bold"), fill=COLOR_DARK_GREEN)

        self.add_btn.pack(fill="both", expand=True)
        self.add_btn.bind("<Button-1>", lambda e: self.open_editor())

    # --- Core Functionality ---

    def show_tasks(self, day):
        """Displays tasks for the selected day (sorted in DB by priority then title)."""
        global_current_day = day
        self.current_day = day
        
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, relief="flat", font=("Arial", 10, "bold"))
        style.map('Gold.TButton', background=[('active', COLOR_GOLD_ACCENT)])
        style.configure('Red.TButton', background=COLOR_DELETE_RED, foreground='white', relief="flat", font=("Arial", 10, "bold"))
        style.map('Red.TButton', background=[('active', COLOR_DELETE_RED)])
        
        style.configure('Selected.Day.TButton', 
                        background=COLOR_GOLD_ACCENT, 
                        foreground=COLOR_DARK_GREEN,
                        font=("Arial", 10, "bold"))
                        
        for d, btn in self.day_buttons.items():
            if d == day:
                btn.configure(style='Selected.Day.TButton')
            else:
                btn.configure(style='Day.TButton')

        # Clear existing displayed cards
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        # Fetch tasks from DB via controller (already sorted by priority then title)
        tasks = controller.list_tasks_for_weekday(day)
        for idx, task in enumerate(tasks):
            self._create_task_card(task, idx)

    def _create_task_card(self, task, index):
        """Creates a task card exactly like your original layout but includes priority in title."""
        task_box = tk.Frame(self.scroll_frame, bg=COLOR_CARD_GREEN, padx=15, pady=10)
        task_box.pack(fill="x", pady=8, padx=10, ipadx=4, ipady=4)
        
        left_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        left_frame.pack(side="left", fill="both", expand=True)

        tk.Label(left_frame, text=f"[{task['priority']}] {task['title']}", font=("Arial", 14, "bold"),
                 bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w", pady=(0, 2))
        tk.Label(left_frame, text=task["context"], font=("Arial", 8), justify="left", wraplength=450,
                 bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")

        time_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        time_frame.pack(side="left", padx=20)
        # Display time with H as you requested (A)
        display_time = f"{task['time']}H" if not task['time'].endswith('H') else task['time']
        tk.Label(time_frame, text=display_time, font=("Arial", 18, "bold"),
                 bg=COLOR_CARD_GREEN, fg=COLOR_GOLD_ACCENT).pack(anchor="center")

        right_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        right_frame.pack(side="right")
        
        ttk.Button(right_frame, text="Edit", 
                   command=lambda i=task["id"]: self.open_editor(i),
                   style='Gold.TButton').pack(pady=3, ipadx=5, fill='x')
        ttk.Button(right_frame, text="Delete", 
                   command=lambda i=task["id"]: self.delete_task(i),
                   style='Red.TButton').pack(pady=3, ipadx=5, fill='x')
        
    def delete_task(self, task_id):
        """Soft delete a task and refresh list."""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            controller.delete_task(task_id)
            self.show_tasks(self.current_day)

    def open_editor(self, task_id=None):
        """Modal editor with DONE button always visible (keeps your original geometry)."""
        editor = tk.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("450x450")
        editor.resizable(False, False)
        editor.configure(bg=COLOR_DARK_GREEN)

        is_editing = task_id is not None
        editor.title(f"{'Edit' if is_editing else 'Add'} Task for {self.current_day}")
        
        # --- Editor UI elements ---
        tk.Label(editor, text="TITLE:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        title_entry = tk.Entry(editor, width=40, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        title_entry.pack(padx=25, pady=4, ipady=5, fill='x')

        tk.Label(editor, text="CONTEXT:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        context_text = tk.Text(editor, width=40, height=5, font=("Arial", 11), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        context_text.pack(padx=25, pady=4, fill='x')

        tk.Label(editor, text="TIME (e.g., 07:00, 14:30):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        time_entry = tk.Entry(editor, width=20, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        time_entry.pack(padx=25, pady=4, ipady=5, fill='x')

        # Priority combobox
        tk.Label(editor, text="PRIORITY (1=Highest, 5=Lowest):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 12, "bold")).pack(anchor="w", padx=25, pady=(10, 2))
        priority_cb = ttk.Combobox(editor, values=[1,2,3,4,5], state='readonly', width=5)
        priority_cb.set(3)
        priority_cb.pack(padx=25, pady=(0,8))

        # Populate fields if editing
        if is_editing:
            # fetch task from DB for current day
            tasks = controller.list_tasks_for_weekday(self.current_day)
            for t in tasks:
                if t["id"] == task_id:
                    title_entry.insert(0, t["title"])
                    context_text.insert("1.0", t["context"])
                    # show stored HH:MM but the UI displays with H appended later
                    time_entry.insert(0, t["time"])
                    priority_cb.set(t["priority"])
                    break

        # Make editor modal and ensure it stays on top
        editor.transient(self.root)
        editor.grab_set()

        # Save button in bottom frame (always visible)
        def save_task():
            title = title_entry.get().strip()
            context = context_text.get("1.0", "end-1c").strip()
            time_raw = time_entry.get().strip()
            normalized = normalize_time(time_raw)
            if not title or not normalized:
                messagebox.showwarning("Warning", "Title and Time are required! Use HH:MM or HH:MMH.", parent=editor)
                return

            priority = int(priority_cb.get() or 3)
            if is_editing:
                controller.edit_task(task_id, title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)
            else:
                controller.create_task(title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)

            editor.destroy()
            self.show_tasks(self.current_day)
            
        # Done Button (Uses Gold.TButton style)
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, relief="flat", font=("Arial", 10, "bold"))
        ttk.Button(editor, text="✓ DONE", command=save_task, style='Gold.TButton').pack(pady=(20,10), ipadx=20, ipady=8)

    # ------------ Alarm scheduling ------------
    def _schedule_alarm_check(self):
        self._check_alarm()
        self.root.after(1000, self._schedule_alarm_check)

    def _check_alarm(self):
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_weekday = now.strftime("%A").upper()

        if current_weekday not in controller.weekdays():
            return

        # clear checked set at start of each minute
        if now.second == 0:
            self.checked_times.clear()

        tasks = controller.list_tasks_for_weekday(current_weekday)
        for t in tasks:
            if t["time"] == current_time:
                key = (t["id"], current_time)
                if key not in self.checked_times:
                    self.checked_times.add(key)
                    # play sound in background
                    if os.path.exists(ALARM_SOUND):
                        threading.Thread(target=lambda: playsound(ALARM_SOUND), daemon=True).start()
                    else:
                        print("⚠ alarm_sound.mp3 not found in assets folder")
                    # show a popup with task details (blocking until user OKs it)
                    messagebox.showinfo("Alarm", f"{t['title']}\n\n{t['context']}")

# --- Execution ---
def main():
    root = tk.Tk()
    app = PaAlarmApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
