import tkinter as tk
from tkinter import messagebox, ttk # Correctly imports ttk for enhanced styling
from PIL import Image, ImageTk
import os

# --- Global Configuration ---

# Task storage (Initial data structure)
tasks = {
    "SUNDAY": [
        {"title": "Mag Tooth Brush", "context": "Brushing your teeth is one of the most important steps in maintaining good oral hygiene. Doing it the right way can prevent cavities, gum disease, and bad breath. Here's a step-by-step guide to help you brush your teeth effectively.", "time": "07:00H"},
        {"title": "Gawa ng Home Work", "context": "Proper oral hygiene is a fundamental aspect of overall health, with tooth brushing being a primary method for maintaining dental cleanliness and preventing oral diseases such as caries and gingivitis. Despite its simplicity, incorrect brushing techniques are common and can lead to inadequate plaque removal or even damage to oral tissues.", "time": "08:00H"},
        {"title": "Go to Gym", "context": "Going to the gym and staying fit is important because it strengthens the body, improves mental health, boosts energy, and prevents lifestyle diseases. Regular exercise helps maintain a healthy weight, builds confidence, reduces stress, and promotes discipline, leading to a longer, healthier, and more balanced life.", "time": "14:00H"},
    ],
    "MONDAY": [],
    "TUESDAY": [],
    "WEDNESDAY": [],
    "THURSDAY": [],
    "FRIDAY": [],
    "SATURDAY": []
}

current_day = "SUNDAY"

# Colors from the graphics
COLOR_DARK_GREEN = "#274f46"  # The main background color
COLOR_CARD_GREEN = "#3e635c"  # A slightly lighter green for the cards
COLOR_LIGHT_BEIGE = "#e3d1ac" # The color for the text and outlines/accents
COLOR_GOLD_ACCENT = "#c59f53"  # The gold border color and FAB/button color
COLOR_DELETE_RED = "#b33939"   # The Delete button red

# --- App Class ---

class PaAlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x550")
        self.root.resizable(False, False)
        
        # Load all image assets (Requires PIL/Pillow and the image files in the same directory)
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

        self.show_tasks("SUNDAY")
        
    def _load_assets(self):
        """Loads and prepares all image files."""
        # Using a default error handling approach if files are missing
        
        try:
            if os.path.exists("bg.png"):
                self.bg_img = Image.open("bg.png").resize((800, 550))
                self.bg_photo = ImageTk.PhotoImage(self.bg_img)
            
            if os.path.exists("logo.png"):
                # ADJUSTMENT 1: Decreased logo width from 780 to 760 for better centering/balance.
                self.logo_img = Image.open("logo.png").resize((760, 100))
                self.logo_photo = ImageTk.PhotoImage(self.logo_img)
                
            if os.path.exists("floatingbutton.png"):
                self.fab_img = Image.open("floatingbutton.png").resize((60, 60))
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
            # Fallback if logo.png is missing
            tk.Label(self.root, text="PA-ALARM", font=("Arial", 28, "bold"),
                     bg=COLOR_DARK_GREEN, fg=COLOR_LIGHT_BEIGE).pack(pady=15)

    def _setup_day_ribbon(self):
        """Creates the day navigation buttons using ttk for professional styling."""
        # ADJUSTMENT 3a: Use anchor="center" on the pack to center the frame
        self.day_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.day_frame.pack(fill="x", pady=10) # Removed expand=True, using fill="x"

        self.day_buttons = {}
        # Custom button style for the ribbon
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
        
        # New inner frame for centering the buttons
        self.center_frame = tk.Frame(self.day_frame, bg=COLOR_DARK_GREEN)
        self.center_frame.pack(expand=True)
        
        for day in tasks.keys():
            btn = ttk.Button(self.center_frame, text=day, style='Day.TButton',
                             command=lambda d=day: self.show_tasks(d))
            # ADJUSTMENT 3b: Pack buttons into the new centered frame
            btn.pack(side="left", padx=3, pady=6, ipadx=4, ipady=3)
            self.day_buttons[day] = btn

    def _setup_task_list(self):
        """Creates the scrollable area for task cards."""
        self.task_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Setup Canvas and Scrollbar
        self.canvas = tk.Canvas(self.task_frame, bg=COLOR_DARK_GREEN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=COLOR_DARK_GREEN)

        self.scroll_frame.bind("<Configure>", 
                               lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        # Note: Fixed width is 760 to ensure content fits cleanly within the 800px window
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=760) 

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
    def _setup_fab(self):
        """Creates the Floating Action Button."""
        # Using a frame placed relative to the window size
        self.add_btn_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN, width=60, height=60)
        # ADJUSTMENT 2: Moved relx from 0.92 to 0.85 to place it safely away from the right-side scrollbar.
        self.add_btn_frame.place(relx=0.85, rely=0.88)
        
        if hasattr(self, 'fab_photo'):
            # Use the image for the FAB
            self.add_btn = tk.Label(self.add_btn_frame, image=self.fab_photo, bg=COLOR_DARK_GREEN)
        else:
            # Fallback if image is missing
            self.add_btn = tk.Canvas(self.add_btn_frame, width=60, height=60, bg=COLOR_DARK_GREEN, highlightthickness=0)
            self.add_btn.create_oval(5, 5, 55, 55, fill=COLOR_GOLD_ACCENT, outline="")
            self.add_btn.create_text(30, 30, text="+", font=("Arial", 24, "bold"), fill=COLOR_DARK_GREEN)

        self.add_btn.pack(fill="both", expand=True)
        self.add_btn.bind("<Button-1>", lambda e: self.open_editor())

    # --- Core Functionality ---

    def show_tasks(self, day):
        """Displays tasks for the selected day."""
        global current_day
        current_day = day
        
        # Define styles for Gold and Red buttons used in task cards
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, relief="flat", font=("Arial", 10, "bold"))
        style.map('Gold.TButton', background=[('active', COLOR_GOLD_ACCENT)])
        style.configure('Red.TButton', background=COLOR_DELETE_RED, foreground='white', relief="flat", font=("Arial", 10, "bold"))
        style.map('Red.TButton', background=[('active', COLOR_DELETE_RED)])
        
        # Visually highlight the current day button
        # Must re-configure the style here to ensure it applies immediately
        style.configure('Selected.Day.TButton', 
                        background=COLOR_GOLD_ACCENT, 
                        foreground=COLOR_DARK_GREEN,
                        font=("Arial", 10, "bold"))
                        
        for d, btn in self.day_buttons.items():
            if d == day:
                btn.configure(style='Selected.Day.TButton')
            else:
                btn.configure(style='Day.TButton')

        # Clear existing tasks
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        # Display new tasks
        for idx, task in enumerate(tasks[day]):
            self._create_task_card(task, idx)

    def _create_task_card(self, task, index):
        """Creates a single professionally styled task card."""
        task_box = tk.Frame(self.scroll_frame, bg=COLOR_CARD_GREEN, padx=15, pady=10)
        task_box.pack(fill="x", pady=8, padx=10, ipadx=4, ipady=4)
        
        # Task Description Area
        left_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        left_frame.pack(side="left", fill="both", expand=True)

        # Title 
        tk.Label(left_frame, text=task["title"], font=("Arial", 14, "bold"),
                 bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w", pady=(0, 2))
        # Context (Smaller font, wrapped)
        tk.Label(left_frame, text=task["context"], font=("Arial", 8), justify="left", wraplength=450,
                 bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")

        # Time Display Area (Hour)
        time_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        time_frame.pack(side="left", padx=20)
        tk.Label(time_frame, text=task["time"], font=("Arial", 18, "bold"),
                 bg=COLOR_CARD_GREEN, fg=COLOR_GOLD_ACCENT).pack(anchor="center")

        # Edit/Delete Buttons Area
        right_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        right_frame.pack(side="right")
        
        # Professional-looking buttons (Gold and Red styles defined in show_tasks)
        ttk.Button(right_frame, text="Edit", 
                   command=lambda i=index: self.open_editor(i),
                   style='Gold.TButton').pack(pady=3, ipadx=5, fill='x')
        ttk.Button(right_frame, text="Delete", 
                   command=lambda i=index: self.delete_task(i),
                   style='Red.TButton').pack(pady=3, ipadx=5, fill='x')
        
    def delete_task(self, index):
        """Deletes a task and refreshes the list."""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            tasks[current_day].pop(index)
            self.show_tasks(current_day)

    def open_editor(self, task_index=None):
        """Opens a top-level window for adding or editing a task."""
        editor = tk.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("450x450")
        editor.resizable(False, False)
        editor.configure(bg=COLOR_DARK_GREEN)

        is_editing = task_index is not None
        editor.title(f"{'Edit' if is_editing else 'Add'} Task for {current_day}")
        
        # --- Editor UI elements ---
        
        # Title
        tk.Label(editor, text="TITLE:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        title_entry = tk.Entry(editor, width=40, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        title_entry.pack(padx=25, pady=4, ipady=5, fill='x')

        # Context
        tk.Label(editor, text="CONTEXT:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        context_text = tk.Text(editor, width=40, height=6, font=("Arial", 11), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        context_text.pack(padx=25, pady=4, fill='x')

        # Time
        tk.Label(editor, text="TIME (e.g., 07:00H, 14:30H):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15, 2))
        time_entry = tk.Entry(editor, width=20, font=("Arial", 12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        time_entry.pack(padx=25, pady=4, ipady=5, fill='x')

        # Populate fields if editing
        if is_editing:
            task = tasks[current_day][task_index]
            title_entry.insert(0, task["title"])
            context_text.insert("1.0", task["context"])
            time_entry.insert(0, task["time"])

        # Save button
        def save_task():
            """Handles validation and saving/updating the task."""
            title = title_entry.get().strip()
            context = context_text.get("1.0", "end-1c").strip()
            time = time_entry.get().strip()

            if not title or not time:
                # Use parent=editor to anchor the message box to the editor window
                messagebox.showwarning("Warning", "Title and Time are required!", parent=editor)
                return

            new_task = {"title": title, "context": context, "time": time}
            if is_editing:
                tasks[current_day][task_index] = new_task
            else:
                tasks[current_day].append(new_task)

            editor.destroy()
            self.show_tasks(current_day)
            
        # Done Button (Uses Gold.TButton style)
        ttk.Button(editor, text="✓ DONE", command=save_task, style='Gold.TButton').pack(pady=30, ipadx=20, ipady=10)

# --- Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = PaAlarmApp(root)
    root.mainloop()
