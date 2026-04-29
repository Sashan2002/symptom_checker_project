"""
Main Patient UI Module
Full-featured symptom checker interface with modern dark theme
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ── Color Palette ──────────────────────────────────────────────────────────────
BG_DARK = '#0D1117'
BG_CARD = '#161B22'
BG_INPUT = '#21262D'
ACCENT_BLUE = '#58A6FF'
ACCENT_GREEN = '#3FB950'
ACCENT_YELLOW = '#D29922'
ACCENT_RED = '#F85149'
ACCENT_PURPLE = '#BC8CFF'
TEXT_PRIMARY = '#E6EDF3'
TEXT_SECONDARY = '#8B949E'
TEXT_MUTED = '#484F58'
BORDER_COLOR = '#30363D'

SEVERITY_COLORS = {
    'Low': '#3FB950',
    'Medium': '#D29922',
    'High': '#F0883E',
    'Critical': '#F85149'
}

SYMPTOM_LIST = [
    "Fever", "Chills", "Headache", "Fatigue", "Nausea", "Vomiting",
    "Cough", "Dry Cough", "Shortness of Breath", "Chest Pain", "Chest Tightness",
    "Sore Throat", "Runny Nose", "Congestion", "Sneezing", "Loss of Smell",
    "Loss of Taste", "Body Aches", "Muscle Pain", "Joint Pain", "Back Pain",
    "Abdominal Pain", "Bloating", "Diarrhea", "Constipation", "Indigestion",
    "Heartburn", "Loss of Appetite", "Weight Loss", "Weight Gain",
    "Frequent Urination", "Painful Urination", "Blood in Urine",
    "Dizziness", "Fainting", "Blurred Vision", "Eye Pain", "Red Eye",
    "Ear Pain", "Hearing Loss", "Ringing in Ears",
    "Skin Rash", "Itching", "Swelling", "Jaundice",
    "Anxiety", "Depression", "Insomnia", "Confusion", "Memory Loss",
    "Numbness", "Tingling", "Tremors", "Seizures",
    "Rapid Heartbeat", "Irregular Heartbeat", "Swollen Lymph Nodes",
    "Night Sweats", "Hot Flashes", "Excessive Thirst",
]


class SymptomCheckerUI:
    def __init__(self, root: tk.Tk, checker, db):
        self.root = root
        self.checker = checker
        self.db = db
        self.symptom_vars = {}
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_symptoms)
        self.checkbox_widgets = []
        self.last_results = []

        self._setup_window()
        self._build_ui()

    def _setup_window(self):
        self.root.title("🏥 AI Medical Symptom Checker")
        self.root.configure(bg=BG_DARK)
        self.root.geometry('1100x750')
        self.root.minsize(900, 650)

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Dark.TFrame', background=BG_DARK)
        style.configure('Card.TFrame', background=BG_CARD)
        style.configure('TScrollbar', background=BG_INPUT, troughcolor=BG_DARK,
                        bordercolor=BORDER_COLOR, arrowcolor=TEXT_SECONDARY)
        style.configure('Accent.TButton', background=ACCENT_BLUE, foreground='white',
                        font=('Segoe UI', 10, 'bold'), borderwidth=0, relief='flat')
        style.map('Accent.TButton', background=[('active', '#1F6FEB')])
        style.configure('TCheckbutton', background=BG_CARD, foreground=TEXT_PRIMARY,
                        font=('Segoe UI', 9), selectcolor=BG_INPUT)
        style.map('TCheckbutton', background=[('active', BG_CARD)])

    def _build_ui(self):
        self._setup_style()

        # ── Header ─────────────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg='#1E3A5F', height=60)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(header, text='🏥  AI Medical Symptom Checker',
                 font=('Segoe UI', 16, 'bold'), fg=TEXT_PRIMARY,
                 bg='#1E3A5F').pack(side='left', padx=20, pady=15)

        tk.Label(header,
                 text='⚠ For educational use only — Not a substitute for professional medical advice',
                 font=('Segoe UI', 9), fg='#FFA500', bg='#1E3A5F').pack(side='right', padx=20)

        # ── Main Content ────────────────────────────────────────────────────────
        main = tk.Frame(self.root, bg=BG_DARK)
        main.pack(fill='both', expand=True, padx=15, pady=10)

        # Left panel
        left = tk.Frame(main, bg=BG_DARK, width=420)
        left.pack(side='left', fill='both', padx=(0, 8))
        left.pack_propagate(False)

        # Right panel
        right = tk.Frame(main, bg=BG_DARK)
        right.pack(side='left', fill='both', expand=True)

        self._build_left_panel(left)
        self._build_right_panel(right)

    def _build_left_panel(self, parent):
        # ── Patient Info Card ──────────────────────────────────────────────────
        info_card = self._card(parent, 'PATIENT INFORMATION')

        fields_frame = tk.Frame(info_card, bg=BG_CARD)
        fields_frame.pack(fill='x', padx=15, pady=(0, 10))

        tk.Label(fields_frame, text='Full Name *', font=('Segoe UI', 9),
                 fg=TEXT_SECONDARY, bg=BG_CARD).grid(row=0, column=0, sticky='w', pady=3)
        self.name_var = tk.StringVar()
        self._entry(fields_frame, self.name_var).grid(row=1, column=0, sticky='ew', pady=(0, 8))

        tk.Label(fields_frame, text='Age', font=('Segoe UI', 9),
                 fg=TEXT_SECONDARY, bg=BG_CARD).grid(row=2, column=0, sticky='w', pady=3)
        self.age_var = tk.StringVar()
        self._entry(fields_frame, self.age_var).grid(row=3, column=0, sticky='ew', pady=(0, 8))

        tk.Label(fields_frame, text='Gender', font=('Segoe UI', 9),
                 fg=TEXT_SECONDARY, bg=BG_CARD).grid(row=4, column=0, sticky='w', pady=3)
        self.gender_var = tk.StringVar(value='Not specified')
        gender_combo = ttk.Combobox(fields_frame, textvariable=self.gender_var,
                                    values=['Not specified', 'Male', 'Female', 'Other'],
                                    state='readonly', font=('Segoe UI', 9))
        gender_combo.grid(row=5, column=0, sticky='ew', pady=(0, 8))
        fields_frame.columnconfigure(0, weight=1)

        # ── Symptom Search ─────────────────────────────────────────────────────
        sym_card = self._card(parent, 'SELECT SYMPTOMS')

        search_frame = tk.Frame(sym_card, bg=BG_CARD)
        search_frame.pack(fill='x', padx=15, pady=(0, 8))
        tk.Label(search_frame, text='🔍', font=('Segoe UI', 11), fg=TEXT_SECONDARY,
                 bg=BG_CARD).pack(side='left')
        self._entry(search_frame, self.search_var,
                    placeholder='Search symptoms...').pack(side='left', fill='x', expand=True, padx=(4, 0))

        # Checkbox scroll area
        cb_outer = tk.Frame(sym_card, bg=BORDER_COLOR, bd=0)
        cb_outer.pack(fill='both', expand=True, padx=15, pady=(0, 10))

        canvas = tk.Canvas(cb_outer, bg=BG_CARD, highlightthickness=0, height=220)
        scrollbar = ttk.Scrollbar(cb_outer, orient='vertical', command=canvas.yview)
        self.cb_frame = tk.Frame(canvas, bg=BG_CARD)

        self.cb_frame.bind('<Configure>',
                           lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=self.cb_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Bind mouse wheel
        canvas.bind('<Enter>', lambda e: canvas.bind_all('<MouseWheel>',
                    lambda ev: canvas.yview_scroll(-1 * (ev.delta // 120), 'units')))
        canvas.bind('<Leave>', lambda e: canvas.unbind_all('<MouseWheel>'))

        self._populate_checkboxes()

        # Buttons row
        btn_frame = tk.Frame(sym_card, bg=BG_CARD)
        btn_frame.pack(fill='x', padx=15, pady=(0, 10))
        tk.Button(btn_frame, text='Select All', font=('Segoe UI', 8),
                  bg=BG_INPUT, fg=TEXT_SECONDARY, relief='flat', cursor='hand2',
                  command=self.select_all).pack(side='left', padx=(0, 5))
        tk.Button(btn_frame, text='Clear All', font=('Segoe UI', 8),
                  bg=BG_INPUT, fg=TEXT_SECONDARY, relief='flat', cursor='hand2',
                  command=self.clear_all).pack(side='left')
        
        # # ── Diagnose Button ─────────────────────────────────────────────────────
        # self.diagnose_btn = tk.Button(
        #     parent, text='🔍  ANALYZE SYMPTOMS',
        #     font=('Segoe UI', 12, 'bold'), bg=ACCENT_BLUE, fg='white',
        #     relief='flat', cursor='hand2', pady=12, bd=0,
        #     activebackground='#1F6FEB', activeforeground='white',
        #     command=self.run_diagnosis
        # )
        # self.diagnose_btn.pack(fill='x', pady=(8, 0))
        # ── Diagnose Button Card ────────────────────────────────────────────────
        action_card = self._card(parent, 'RUN ANALYSIS')

        self.diagnose_btn = tk.Button(
            action_card,
            text='🔍  ANALYZE SYMPTOMS',
            font=('Segoe UI', 12, 'bold'),
            bg=ACCENT_BLUE,
            fg='white',
            relief='flat',
            cursor='hand2',
            pady=12,
            bd=0,
            activebackground='#1F6FEB',
            activeforeground='white',
            command=self.run_diagnosis
        )

        self.diagnose_btn.pack(fill='x', padx=15, pady=(5, 15))

        # ── Free Text Input ─────────────────────────────────────────────────────
        txt_card = self._card(parent, 'DESCRIBE SYMPTOMS (Optional)')
        self.symptom_text = tk.Text(txt_card, height=4, bg=BG_INPUT, fg=TEXT_PRIMARY,
                                    insertbackground=ACCENT_BLUE, font=('Segoe UI', 9),
                                    relief='flat', wrap='word', padx=8, pady=6,
                                    selectbackground=ACCENT_BLUE)
        self.symptom_text.pack(fill='x', padx=15, pady=(0, 12))
        self.symptom_text.insert('1.0', 'e.g., "I have had a high fever for 3 days with severe headache..."')
        self.symptom_text.configure(fg=TEXT_MUTED)
        self.symptom_text.bind('<FocusIn>', self._clear_placeholder)
        self.symptom_text.bind('<FocusOut>', self._restore_placeholder)

        

    def _build_right_panel(self, parent):
        # ── Results Area ────────────────────────────────────────────────────────
        results_card = self._card(parent, 'DIAGNOSTIC RESULTS')
        results_card.pack(fill='both', expand=True)

        # Placeholder
        self.placeholder_frame = tk.Frame(results_card, bg=BG_CARD)
        self.placeholder_frame.pack(fill='both', expand=True)
        tk.Label(self.placeholder_frame, text='🩺',
                 font=('Segoe UI', 48), fg=TEXT_MUTED, bg=BG_CARD).pack(expand=True, pady=(40, 5))
        tk.Label(self.placeholder_frame,
                 text='Enter symptoms and click\n"Analyze Symptoms" to begin',
                 font=('Segoe UI', 12), fg=TEXT_MUTED, bg=BG_CARD,
                 justify='center').pack(expand=True, pady=(0, 40))

        # Results frame (hidden initially)
        self.results_frame = tk.Frame(results_card, bg=BG_CARD)

        # Loading
        self.loading_frame = tk.Frame(results_card, bg=BG_CARD)
        tk.Label(self.loading_frame, text='🔄 Analyzing...',
                 font=('Segoe UI', 14), fg=ACCENT_BLUE, bg=BG_CARD).pack(expand=True, pady=80)

    def _populate_checkboxes(self, filter_text=''):
        for w in self.checkbox_widgets:
            w.destroy()
        self.checkbox_widgets.clear()

        filtered = [s for s in SYMPTOM_LIST
                    if filter_text.lower() in s.lower()] if filter_text else SYMPTOM_LIST

        cols = 2
        for i, sym in enumerate(filtered):
            if sym not in self.symptom_vars:
                self.symptom_vars[sym] = tk.BooleanVar()
            r, c = divmod(i, cols)
            cb = tk.Checkbutton(
                self.cb_frame, text=sym, variable=self.symptom_vars[sym],
                bg=BG_CARD, fg=TEXT_PRIMARY, selectcolor=BG_INPUT,
                activebackground=BG_CARD, activeforeground=TEXT_PRIMARY,
                font=('Segoe UI', 9), anchor='w', cursor='hand2'
            )
            cb.grid(row=r, column=c, sticky='w', padx=8, pady=2)
            self.checkbox_widgets.append(cb)

        self.cb_frame.columnconfigure(0, weight=1)
        self.cb_frame.columnconfigure(1, weight=1)

    def filter_symptoms(self, *args):
        self._populate_checkboxes(self.search_var.get())

    def select_all(self):
        for var in self.symptom_vars.values():
            var.set(True)

    def clear_all(self):
        for var in self.symptom_vars.values():
            var.set(False)

    def _clear_placeholder(self, event):
        if self.symptom_text.get('1.0', 'end-1c').startswith('e.g.,'):
            self.symptom_text.delete('1.0', 'end')
            self.symptom_text.configure(fg=TEXT_PRIMARY)

    def _restore_placeholder(self, event):
        if not self.symptom_text.get('1.0', 'end-1c').strip():
            self.symptom_text.insert('1.0', 'e.g., "I have had a high fever for 3 days with severe headache..."')
            self.symptom_text.configure(fg=TEXT_MUTED)

    def run_diagnosis(self):
        # Validate patient name
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning('Missing Info', 'Please enter the patient name.')
            return

        # Collect symptoms
        checked = [sym for sym, var in self.symptom_vars.items() if var.get()]
        text_input = self.symptom_text.get('1.0', 'end-1c').strip()
        if text_input.startswith('e.g.,'):
            text_input = ''

        all_symptoms = checked + ([text_input] if text_input else [])
        if not all_symptoms:
            messagebox.showwarning('No Symptoms', 'Please select or describe at least one symptom.')
            return

        symptoms_str = ' '.join(all_symptoms)

        # Show loading
        self.placeholder_frame.pack_forget()
        self.results_frame.pack_forget()
        self.loading_frame.pack(fill='both', expand=True)
        self.diagnose_btn.configure(state='disabled', text='Analyzing...')
        self.root.update()

        # Run in thread
        def _run():
            try:
                results = self.checker.predict(symptoms_str)
                self.last_results = results

                # Log to DB
                try:
                    age_val = int(self.age_var.get()) if self.age_var.get().strip().isdigit() else None
                    self.db.log_diagnosis(
                        patient_name=name,
                        symptoms_raw=symptoms_str[:500],
                        predictions=results,
                        age=age_val,
                        gender=self.gender_var.get()
                    )
                except Exception as db_err:
                    print(f"[DB] Log error: {db_err}")

                self.root.after(0, lambda: self._show_results(results, symptoms_str))
            except Exception as e:
                self.root.after(0, lambda: self._show_error(str(e)))

        threading.Thread(target=_run, daemon=True).start()

    def _show_results(self, results: list, symptoms_raw: str):
        self.loading_frame.pack_forget()
        self.results_frame.pack_forget()

        # Clear old results
        for w in self.results_frame.winfo_children():
            w.destroy()

        # Scrollable results
        canvas = tk.Canvas(self.results_frame, bg=BG_CARD, highlightthickness=0)
        sb = ttk.Scrollbar(self.results_frame, orient='vertical', command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_CARD)
        inner.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=inner, anchor='nw')
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')

        canvas.bind('<Enter>', lambda e: canvas.bind_all('<MouseWheel>',
                    lambda ev: canvas.yview_scroll(-1 * (ev.delta // 120), 'units')))
        canvas.bind('<Leave>', lambda e: canvas.unbind_all('<MouseWheel>'))

        tk.Label(inner, text='TOP DIAGNOSTIC PREDICTIONS',
                 font=('Segoe UI', 10, 'bold'), fg=TEXT_SECONDARY,
                 bg=BG_CARD).pack(anchor='w', padx=15, pady=(12, 8))

        for i, pred in enumerate(results):
            self._result_card(inner, pred, i + 1)

        # Recommendation block
        top_sev = results[0]['severity'] if results else 'Low'
        rec = self.checker.get_recommendation(top_sev)
        rec_frame = tk.Frame(inner, bg=BG_INPUT, bd=0)
        rec_frame.pack(fill='x', padx=15, pady=(10, 5))

        tk.Label(rec_frame, text='📋 RECOMMENDATION',
                 font=('Segoe UI', 9, 'bold'), fg=ACCENT_YELLOW,
                 bg=BG_INPUT).pack(anchor='w', padx=12, pady=(10, 4))
        tk.Label(rec_frame, text=rec, font=('Segoe UI', 9),
                 fg=TEXT_PRIMARY, bg=BG_INPUT, wraplength=380,
                 justify='left').pack(anchor='w', padx=12, pady=(0, 12))

        tk.Label(inner,
                 text='⚠ These predictions are for informational purposes only.\nConsult a qualified medical professional for accurate diagnosis.',
                 font=('Segoe UI', 8), fg=TEXT_MUTED, bg=BG_CARD,
                 justify='center').pack(pady=(8, 12))

        self.results_frame.pack(fill='both', expand=True)
        self.diagnose_btn.configure(state='normal', text='🔍  ANALYZE SYMPTOMS')

    def _result_card(self, parent, pred: dict, rank: int):
        confidence = pred['confidence']
        severity = pred['severity']
        sev_color = SEVERITY_COLORS.get(severity, TEXT_SECONDARY)

        frame = tk.Frame(parent, bg=BG_INPUT, bd=0)
        frame.pack(fill='x', padx=15, pady=4)

        # Top row: rank, disease, severity
        top = tk.Frame(frame, bg=BG_INPUT)
        top.pack(fill='x', padx=12, pady=(10, 4))

        rank_colors = ['#F0883E', TEXT_SECONDARY, TEXT_MUTED]
        tk.Label(top, text=f'#{rank}', font=('Segoe UI', 11, 'bold'),
                 fg=rank_colors[rank - 1], bg=BG_INPUT).pack(side='left')
        tk.Label(top, text=f"  {pred['disease']}", font=('Segoe UI', 12, 'bold'),
                 fg=TEXT_PRIMARY, bg=BG_INPUT).pack(side='left')
        tk.Label(top, text=severity, font=('Segoe UI', 8, 'bold'),
                 fg='white', bg=sev_color, padx=8, pady=2).pack(side='right')

        # Confidence bar
        bar_frame = tk.Frame(frame, bg=BG_INPUT)
        bar_frame.pack(fill='x', padx=12, pady=2)
        tk.Label(bar_frame, text=f'Confidence: {confidence:.1f}%',
                 font=('Segoe UI', 8), fg=TEXT_SECONDARY, bg=BG_INPUT).pack(side='left')

        bar_bg = tk.Frame(bar_frame, bg=BG_DARK, height=6, width=200)
        bar_bg.pack(side='right', pady=5)
        bar_bg.pack_propagate(False)
        bar_fill_w = max(4, int(200 * confidence / 100))
        tk.Frame(bar_bg, bg=sev_color, width=bar_fill_w, height=6).place(x=0, y=0)

        # Specialist
        tk.Label(frame, text=f"👨‍⚕️ Recommended Specialist: {pred['specialist']}",
                 font=('Segoe UI', 9), fg=ACCENT_BLUE, bg=BG_INPUT).pack(
            anchor='w', padx=12, pady=(2, 10))

    def _show_error(self, msg: str):
        self.loading_frame.pack_forget()
        self.placeholder_frame.pack(fill='both', expand=True)
        self.diagnose_btn.configure(state='normal', text='🔍  ANALYZE SYMPTOMS')
        messagebox.showerror('Error', f'Prediction failed:\n{msg}')

    # ── Widget Helpers ─────────────────────────────────────────────────────────
    def _card(self, parent, title: str) -> tk.Frame:
        outer = tk.Frame(parent, bg=BG_CARD, bd=1, relief='flat',
                         highlightbackground=BORDER_COLOR, highlightthickness=1)
        outer.pack(fill='x', pady=(0, 8))
        tk.Label(outer, text=title, font=('Segoe UI', 8, 'bold'),
                 fg=TEXT_SECONDARY, bg=BG_CARD).pack(anchor='w', padx=15, pady=(10, 6))
        tk.Frame(outer, bg=BORDER_COLOR, height=1).pack(fill='x', padx=15, pady=(0, 8))
        return outer

    def _entry(self, parent, var, placeholder='') -> tk.Entry:
        e = tk.Entry(parent, textvariable=var, font=('Segoe UI', 9),
                     bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT_BLUE,
                     relief='flat', bd=0)
        e.configure(highlightthickness=1, highlightbackground=BORDER_COLOR,
                    highlightcolor=ACCENT_BLUE)
        return e
