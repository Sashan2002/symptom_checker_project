"""
Main Application Entry Point
AI-Powered Medical Symptom Checker
"""

import tkinter as tk
from tkinter import messagebox, ttk
import threading
import sys
import os

# Add root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ── Color Palette ──────────────────────────────────────────────────────────────
BG_DARK = '#0D1117'
BG_CARD = '#161B22'
BG_INPUT = '#21262D'
ACCENT_BLUE = '#58A6FF'
ACCENT_GREEN = '#3FB950'
TEXT_PRIMARY = '#E6EDF3'
TEXT_SECONDARY = '#8B949E'
TEXT_MUTED = '#484F58'
BORDER_COLOR = '#30363D'


class SplashScreen:
    """Loading splash screen while model initializes"""

    def __init__(self, root: tk.Tk):
        self.root = root
        root.title('AI Symptom Checker')
        root.configure(bg=BG_DARK)
        root.geometry('440x280')
        root.resizable(False, False)

        # Center on screen
        root.update_idletasks()
        x = (root.winfo_screenwidth() - 440) // 2
        y = (root.winfo_screenheight() - 280) // 2
        root.geometry(f'+{x}+{y}')

        self._build()

    def _build(self):
        tk.Label(self.root, text='🏥', font=('Segoe UI', 52), bg=BG_DARK).pack(pady=(30, 4))
        tk.Label(self.root, text='AI Medical Symptom Checker',
                 font=('Segoe UI', 16, 'bold'), fg=TEXT_PRIMARY, bg=BG_DARK).pack()
        tk.Label(self.root, text='Powered by NLP & Machine Learning',
                 font=('Segoe UI', 9), fg=TEXT_SECONDARY, bg=BG_DARK).pack(pady=(2, 0))

        self.status_lbl = tk.Label(self.root, text='Initializing...',
                                   font=('Segoe UI', 9), fg=ACCENT_BLUE, bg=BG_DARK)
        self.status_lbl.pack(pady=(20, 6))

        progress_bg = tk.Frame(self.root, bg=BORDER_COLOR, height=4, width=300)
        progress_bg.pack()
        progress_bg.pack_propagate(False)
        self.progress_bar = tk.Frame(progress_bg, bg=ACCENT_BLUE, height=4, width=0)
        self.progress_bar.place(x=0, y=0)

        tk.Label(self.root, text='For educational use only — Not a substitute for medical advice',
                 font=('Segoe UI', 7), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=(18, 0))

    def update_status(self, msg: str, progress: int = 0):
        self.status_lbl.configure(text=msg)
        self.progress_bar.configure(width=int(300 * progress / 100))
        self.root.update()


class Application:
    def __init__(self):
        self.root = tk.Tk()
        self.splash = SplashScreen(self.root)
        self.checker = None
        self.db = None

    def initialize(self):
        """Load model and database in background"""
        def _init():
            try:
                # Step 1: Database
                self.splash.update_status('Connecting to database...', 15)
                from db.database import get_db
                self.db = get_db()

                # Step 2: NLP
                self.splash.update_status('Loading NLP engine...', 35)
                from nlp.processor import get_processor
                get_processor()

                # Step 3: ML Model
                self.splash.update_status('Loading ML model...', 60)
                from ml.model import get_checker
                self.checker = get_checker()

                if not self.checker.is_model_trained():
                    self.splash.update_status('Training model (first run)...', 70)
                    csv_path = os.path.join(os.path.dirname(__file__), 'data', 'symptoms_dataset.csv')
                    self.checker.train(csv_path)
                else:
                    self.checker.load_model()

                self.splash.update_status('Launching application...', 90)
                self.root.after(300, self._launch_main)

            except Exception as e:
                self.root.after(0, lambda: self._init_error(str(e)))

        threading.Thread(target=_init, daemon=True).start()

    def _launch_main(self):
        """Destroy splash and open main window"""
        # Clear splash
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title('AI Medical Symptom Checker')
        self.root.configure(bg=BG_DARK)
        self.root.geometry('1120x760')
        self.root.resizable(True, True)

        # Center main window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 1120) // 2
        y = (self.root.winfo_screenheight() - 760) // 2
        self.root.geometry(f'1120x760+{x}+{y}')

        # Build main UI + Menu
        self._build_menu()
        from ui.main_window import SymptomCheckerUI
        SymptomCheckerUI(self.root, self.checker, self.db)

    def _build_menu(self):
        menubar = tk.Menu(self.root, bg=BG_DARK, fg=TEXT_PRIMARY,
                          activebackground=ACCENT_BLUE, activeforeground='white',
                          relief='flat')

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=TEXT_PRIMARY,
                            activebackground=ACCENT_BLUE, activeforeground='white')
        file_menu.add_command(label='📁 Patient History', command=self.open_history)
        file_menu.add_separator()
        file_menu.add_command(label='🚪 Exit', command=self.root.quit)
        menubar.add_cascade(label='File', menu=file_menu)

        # Admin menu
        admin_menu = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=TEXT_PRIMARY,
                             activebackground=ACCENT_BLUE, activeforeground='white')
        admin_menu.add_command(label='⚙️ Admin Dashboard', command=self.open_admin)
        admin_menu.add_command(label='🔄 Retrain Model', command=self.retrain_model)
        menubar.add_cascade(label='Admin', menu=admin_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=TEXT_PRIMARY,
                            activebackground=ACCENT_BLUE, activeforeground='white')
        help_menu.add_command(label='ℹ About', command=self.show_about)
        menubar.add_cascade(label='Help', menu=help_menu)

        self.root.configure(menu=menubar)

    def open_admin(self):
        from ui.admin_dashboard import AdminLoginDialog, AdminDashboard
        dlg = AdminLoginDialog(self.root, self.db)
        self.root.wait_window(dlg)
        if dlg.result:
            AdminDashboard(self.root, self.db)

    def open_history(self):
        from ui.patient_history import PatientHistoryWindow
        PatientHistoryWindow(self.root, self.db)

    def retrain_model(self):
        if messagebox.askyesno('Retrain Model',
                               'This will retrain the ML model on the dataset.\nContinue?'):
            def _retrain():
                try:
                    csv_path = os.path.join(os.path.dirname(__file__), 'data', 'symptoms_dataset.csv')
                    result = self.checker.train(csv_path)
                    self.root.after(0, lambda: messagebox.showinfo(
                        'Done',
                        f'Model retrained successfully!\nAccuracy: {result["accuracy"]*100:.2f}%\nDiseases: {result["num_diseases"]}'
                    ))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror('Error', str(e)))

            threading.Thread(target=_retrain, daemon=True).start()

    def show_about(self):
        about = tk.Toplevel(self.root)
        about.title('About')
        about.configure(bg=BG_DARK)
        about.geometry('380x260')
        about.resizable(False, False)

        tk.Label(about, text='🏥', font=('Segoe UI', 40), bg=BG_DARK).pack(pady=(20, 4))
        tk.Label(about, text='AI Medical Symptom Checker',
                 font=('Segoe UI', 13, 'bold'), fg=TEXT_PRIMARY, bg=BG_DARK).pack()
        tk.Label(about, text='Version 1.0.0', font=('Segoe UI', 9),
                 fg=TEXT_SECONDARY, bg=BG_DARK).pack(pady=2)

        info = """
Technologies: Python 3.10, Scikit-learn, NLTK
Model: Random Forest + TF-IDF (bigrams)
NLP: Tokenization, Lemmatization, Stopword Removal
Database: SQLite (SQL Server ready)

Diseases Supported: 60+
Severity Levels: Low / Medium / High / Critical
        """
        tk.Label(about, text=info.strip(), font=('Segoe UI', 8),
                 fg=TEXT_SECONDARY, bg=BG_DARK, justify='left').pack(padx=30, pady=8)

        tk.Label(about, text='⚠ For educational purposes only.',
                 font=('Segoe UI', 8, 'bold'), fg='#FFA500', bg=BG_DARK).pack()

    def _init_error(self, msg: str):
        messagebox.showerror('Initialization Error',
                             f'Failed to initialize the application:\n\n{msg}\n\nCheck that all dependencies are installed.')
        self.root.quit()

    def run(self):
        self.initialize()
        self.root.mainloop()


if __name__ == '__main__':
    app = Application()
    app.run()
