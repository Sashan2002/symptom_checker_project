"""
Admin Dashboard UI Module
Full analytics and patient log management for administrators
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BG_DARK = '#0D1117'
BG_CARD = '#161B22'
BG_INPUT = '#21262D'
ACCENT_BLUE = '#58A6FF'
ACCENT_GREEN = '#3FB950'
ACCENT_YELLOW = '#D29922'
ACCENT_RED = '#F85149'
TEXT_PRIMARY = '#E6EDF3'
TEXT_SECONDARY = '#8B949E'
TEXT_MUTED = '#484F58'
BORDER_COLOR = '#30363D'

SEVERITY_COLORS = {
    'Low': '#3FB950',
    'Medium': '#D29922',
    'High': '#F0883E',
    'Critical': '#F85149',
    'Unknown': '#8B949E'
}


class AdminLoginDialog(tk.Toplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.result = False
        self.title('Admin Login')
        self.configure(bg=BG_DARK)
        self.geometry('340x260')
        self.resizable(False, False)
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text='🔐 ADMIN LOGIN', font=('Segoe UI', 14, 'bold'),
                 fg=TEXT_PRIMARY, bg=BG_DARK).pack(pady=(24, 4))
        tk.Label(self, text='Enter admin credentials to continue',
                 font=('Segoe UI', 9), fg=TEXT_SECONDARY, bg=BG_DARK).pack(pady=(0, 20))

        frame = tk.Frame(self, bg=BG_DARK)
        frame.pack(fill='x', padx=40)

        tk.Label(frame, text='Username', font=('Segoe UI', 9), fg=TEXT_SECONDARY, bg=BG_DARK).pack(anchor='w')
        self.user_var = tk.StringVar(value='admin')
        self._entry(frame, self.user_var).pack(fill='x', pady=(2, 10))

        tk.Label(frame, text='Password', font=('Segoe UI', 9), fg=TEXT_SECONDARY, bg=BG_DARK).pack(anchor='w')
        self.pass_var = tk.StringVar()
        e = self._entry(frame, self.pass_var)
        e.configure(show='●')
        e.pack(fill='x', pady=(2, 0))
        e.bind('<Return>', lambda _: self.login())

        tk.Button(self, text='LOGIN', font=('Segoe UI', 10, 'bold'),
                  bg=ACCENT_BLUE, fg='white', relief='flat', cursor='hand2',
                  pady=8, command=self.login).pack(fill='x', padx=40, pady=16)

        self.err_label = tk.Label(self, text='', font=('Segoe UI', 9),
                                  fg=ACCENT_RED, bg=BG_DARK)
        self.err_label.pack()

    def _entry(self, parent, var) -> tk.Entry:
        e = tk.Entry(parent, textvariable=var, font=('Segoe UI', 10),
                     bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT_BLUE,
                     relief='flat', bd=0)
        e.configure(highlightthickness=1, highlightbackground=BORDER_COLOR,
                    highlightcolor=ACCENT_BLUE)
        return e

    def login(self):
        u = self.user_var.get().strip()
        p = self.pass_var.get().strip()
        if self.db.verify_admin(u, p):
            self.result = True
            self.destroy()
        else:
            self.err_label.configure(text='Invalid username or password')


class AdminDashboard(tk.Toplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title('Admin Dashboard — Symptom Checker')
        self.configure(bg=BG_DARK)
        self.geometry('1050x680')
        self.minsize(900, 600)
        self._build()
        self._load_data()

    def _build(self):
        # ── Header ─────────────────────────────────────────────────────────────
        header = tk.Frame(self, bg='#1B2838', height=55)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(header, text='⚙️  Admin Dashboard', font=('Segoe UI', 14, 'bold'),
                 fg=TEXT_PRIMARY, bg='#1B2838').pack(side='left', padx=20, pady=12)

        btn_frame = tk.Frame(header, bg='#1B2838')
        btn_frame.pack(side='right', padx=15, pady=10)
        tk.Button(btn_frame, text='↻ Refresh', font=('Segoe UI', 9),
                  bg=BG_INPUT, fg=TEXT_SECONDARY, relief='flat', cursor='hand2',
                  command=self._load_data).pack(side='left', padx=4)
        tk.Button(btn_frame, text='📊 Export Excel', font=('Segoe UI', 9),
                  bg=ACCENT_GREEN, fg='white', relief='flat', cursor='hand2',
                  command=self.export_excel).pack(side='left', padx=4)
        tk.Button(btn_frame, text='📄 Export CSV', font=('Segoe UI', 9),
                  bg=ACCENT_BLUE, fg='white', relief='flat', cursor='hand2',
                  command=self.export_csv).pack(side='left', padx=4)

        # ── Tabs ───────────────────────────────────────────────────────────────
        style = ttk.Style()
        style.configure('Admin.TNotebook', background=BG_DARK, borderwidth=0)
        style.configure('Admin.TNotebook.Tab', background=BG_INPUT, foreground=TEXT_SECONDARY,
                        font=('Segoe UI', 9, 'bold'), padding=[15, 8])
        style.map('Admin.TNotebook.Tab', background=[('selected', BG_CARD)],
                  foreground=[('selected', TEXT_PRIMARY)])

        self.notebook = ttk.Notebook(self, style='Admin.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=10, pady=8)

        # Tab 1: Overview
        self.tab_overview = tk.Frame(self.notebook, bg=BG_DARK)
        self.notebook.add(self.tab_overview, text='📈 Overview')

        # Tab 2: Patient Logs
        self.tab_logs = tk.Frame(self.notebook, bg=BG_DARK)
        self.notebook.add(self.tab_logs, text='📋 Patient Logs')

        # Tab 3: Search Patient
        self.tab_search = tk.Frame(self.notebook, bg=BG_DARK)
        self.notebook.add(self.tab_search, text='🔍 Search Patient')

        self._build_overview_tab()
        self._build_logs_tab()
        self._build_search_tab()

    # ── Overview Tab ───────────────────────────────────────────────────────────
    def _build_overview_tab(self):
        parent = self.tab_overview

        # Stats row
        self.stats_frame = tk.Frame(parent, bg=BG_DARK)
        self.stats_frame.pack(fill='x', padx=15, pady=12)

        self.stat_cards = {}
        stats_def = [
            ('total_consultations', '🩺 Total Consultations', ACCENT_BLUE),
            ('total_patients', '👥 Unique Patients', ACCENT_GREEN),
            ('top_disease', '🏆 Most Common', ACCENT_YELLOW),
            ('critical_count', '🚨 Critical Cases', ACCENT_RED),
        ]
        for key, label, color in stats_def:
            card = tk.Frame(self.stats_frame, bg=BG_CARD,
                            highlightbackground=BORDER_COLOR, highlightthickness=1)
            card.pack(side='left', fill='both', expand=True, padx=4)
            tk.Label(card, text=label, font=('Segoe UI', 8), fg=TEXT_SECONDARY, bg=BG_CARD).pack(pady=(12, 2))
            val_lbl = tk.Label(card, text='—', font=('Segoe UI', 18, 'bold'), fg=color, bg=BG_CARD)
            val_lbl.pack(pady=(0, 12))
            self.stat_cards[key] = val_lbl

        # Two columns: top diseases + severity dist
        cols = tk.Frame(parent, bg=BG_DARK)
        cols.pack(fill='both', expand=True, padx=15, pady=(0, 10))

        # Top diseases list
        left = tk.Frame(cols, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left.pack(side='left', fill='both', expand=True, padx=(0, 6))
        tk.Label(left, text='🏆 TOP DISEASES', font=('Segoe UI', 9, 'bold'),
                 fg=TEXT_SECONDARY, bg=BG_CARD).pack(anchor='w', padx=15, pady=(12, 6))
        tk.Frame(left, bg=BORDER_COLOR, height=1).pack(fill='x', padx=15)
        self.disease_list_frame = tk.Frame(left, bg=BG_CARD)
        self.disease_list_frame.pack(fill='both', expand=True, padx=15, pady=8)

        # Severity distribution
        right = tk.Frame(cols, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right.pack(side='left', fill='both', expand=True, padx=(6, 0))
        tk.Label(right, text='⚠ SEVERITY BREAKDOWN', font=('Segoe UI', 9, 'bold'),
                 fg=TEXT_SECONDARY, bg=BG_CARD).pack(anchor='w', padx=15, pady=(12, 6))
        tk.Frame(right, bg=BORDER_COLOR, height=1).pack(fill='x', padx=15)
        self.severity_frame = tk.Frame(right, bg=BG_CARD)
        self.severity_frame.pack(fill='both', expand=True, padx=15, pady=8)

    def _update_overview(self, stats: dict):
        total = stats.get('total_consultations', 0)
        patients = stats.get('total_patients', 0)
        top_diseases = stats.get('top_diseases', [])
        top_d = top_diseases[0]['disease'] if top_diseases else '—'
        severity_dist = stats.get('severity_distribution', {})
        critical = severity_dist.get('Critical', 0)

        self.stat_cards['total_consultations'].configure(text=str(total))
        self.stat_cards['total_patients'].configure(text=str(patients))
        self.stat_cards['top_disease'].configure(text=top_d[:18] if top_d != '—' else '—')
        self.stat_cards['critical_count'].configure(text=str(critical))

        # Top diseases
        for w in self.disease_list_frame.winfo_children():
            w.destroy()
        for i, d in enumerate(top_diseases):
            row = tk.Frame(self.disease_list_frame, bg=BG_CARD)
            row.pack(fill='x', pady=3)
            tk.Label(row, text=f'#{i+1}', font=('Segoe UI', 9, 'bold'),
                     fg=TEXT_MUTED, bg=BG_CARD, width=3).pack(side='left')
            tk.Label(row, text=d['disease'], font=('Segoe UI', 10),
                     fg=TEXT_PRIMARY, bg=BG_CARD).pack(side='left', padx=6)
            tk.Label(row, text=str(d['count']), font=('Segoe UI', 9, 'bold'),
                     fg=ACCENT_BLUE, bg=BG_CARD).pack(side='right')

        # Severity bars
        for w in self.severity_frame.winfo_children():
            w.destroy()
        total_sev = max(sum(severity_dist.values()), 1)
        for sev in ['Low', 'Medium', 'High', 'Critical']:
            cnt = severity_dist.get(sev, 0)
            pct = cnt / total_sev
            color = SEVERITY_COLORS.get(sev, TEXT_SECONDARY)

            row = tk.Frame(self.severity_frame, bg=BG_CARD)
            row.pack(fill='x', pady=5)
            tk.Label(row, text=sev, font=('Segoe UI', 9),
                     fg=color, bg=BG_CARD, width=10, anchor='w').pack(side='left')
            bar_bg = tk.Frame(row, bg=BG_DARK, height=16)
            bar_bg.pack(side='left', fill='x', expand=True, padx=8)
            w_fill = max(4, int(pct * 200))
            tk.Frame(bar_bg, bg=color, height=16, width=w_fill).place(x=0, y=0)
            tk.Label(row, text=str(cnt), font=('Segoe UI', 9, 'bold'),
                     fg=TEXT_SECONDARY, bg=BG_CARD, width=4).pack(side='right')

    # ── Logs Tab ───────────────────────────────────────────────────────────────
    def _build_logs_tab(self):
        parent = self.tab_logs

        cols = ('ID', 'Patient', 'Symptoms', 'Diagnosis', 'Confidence', 'Severity', 'Specialist', 'Timestamp')
        col_widths = (40, 100, 200, 140, 80, 70, 120, 140)

        style = ttk.Style()
        style.configure('Logs.Treeview', background=BG_CARD, fieldbackground=BG_CARD,
                        foreground=TEXT_PRIMARY, rowheight=28,
                        font=('Segoe UI', 9))
        style.configure('Logs.Treeview.Heading', background=BG_INPUT, foreground=TEXT_SECONDARY,
                        font=('Segoe UI', 9, 'bold'))
        style.map('Logs.Treeview', background=[('selected', '#1F3A5F')])

        tree_frame = tk.Frame(parent, bg=BG_DARK)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=8)

        self.tree = ttk.Treeview(tree_frame, columns=cols, show='headings',
                                  style='Logs.Treeview', selectmode='browse')
        for col, width in zip(cols, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=40)

        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        # Actions
        act = tk.Frame(parent, bg=BG_DARK)
        act.pack(fill='x', padx=10, pady=(0, 8))
        tk.Button(act, text='🗑 Delete Selected', font=('Segoe UI', 9),
                  bg=ACCENT_RED, fg='white', relief='flat', cursor='hand2',
                  command=self.delete_selected).pack(side='left', padx=4)
        self.log_count_lbl = tk.Label(act, text='', font=('Segoe UI', 9),
                                       fg=TEXT_MUTED, bg=BG_DARK)
        self.log_count_lbl.pack(side='right', padx=4)

    def _update_logs(self, logs: list):
        self.tree.delete(*self.tree.get_children())
        for log in logs:
            tag = log.get('severity', 'Unknown').lower()
            self.tree.insert('', 'end', iid=str(log['id']), values=(
                log.get('id', ''),
                log.get('patient_name', ''),
                (log.get('symptoms_raw', '') or '')[:50] + '...',
                log.get('top_diagnosis', ''),
                f"{log.get('confidence', 0):.1f}%",
                log.get('severity', ''),
                log.get('specialist', ''),
                log.get('timestamp', '')
            ), tags=(tag,))

        # Color rows by severity
        self.tree.tag_configure('low', foreground='#3FB950')
        self.tree.tag_configure('medium', foreground='#D29922')
        self.tree.tag_configure('high', foreground='#F0883E')
        self.tree.tag_configure('critical', foreground='#F85149')

        self.log_count_lbl.configure(text=f'{len(logs)} record(s)')

    # ── Search Tab ─────────────────────────────────────────────────────────────
    def _build_search_tab(self):
        parent = self.tab_search

        search_row = tk.Frame(parent, bg=BG_DARK)
        search_row.pack(fill='x', padx=15, pady=12)
        tk.Label(search_row, text='Patient Name:', font=('Segoe UI', 10),
                 fg=TEXT_SECONDARY, bg=BG_DARK).pack(side='left')
        self.patient_search_var = tk.StringVar()
        e = tk.Entry(search_row, textvariable=self.patient_search_var,
                     font=('Segoe UI', 10), bg=BG_INPUT, fg=TEXT_PRIMARY,
                     insertbackground=ACCENT_BLUE, relief='flat', bd=0, width=25)
        e.configure(highlightthickness=1, highlightbackground=BORDER_COLOR,
                    highlightcolor=ACCENT_BLUE)
        e.pack(side='left', padx=8)
        e.bind('<Return>', lambda _: self.search_patient())
        tk.Button(search_row, text='Search', font=('Segoe UI', 9),
                  bg=ACCENT_BLUE, fg='white', relief='flat', cursor='hand2',
                  command=self.search_patient).pack(side='left')

        self.search_results = tk.Frame(parent, bg=BG_DARK)
        self.search_results.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        tk.Label(self.search_results, text='Search for a patient to view their history',
                 font=('Segoe UI', 11), fg=TEXT_MUTED, bg=BG_DARK).pack(expand=True)

    def search_patient(self):
        name = self.patient_search_var.get().strip()
        if not name:
            messagebox.showwarning('Search', 'Please enter a patient name.')
            return

        records = self.db.get_patient_history(name)

        for w in self.search_results.winfo_children():
            w.destroy()

        if not records:
            tk.Label(self.search_results, text=f'No records found for "{name}"',
                     font=('Segoe UI', 11), fg=TEXT_MUTED, bg=BG_DARK).pack(expand=True)
            return

        tk.Label(self.search_results, text=f'History for: {name} ({len(records)} records)',
                 font=('Segoe UI', 11, 'bold'), fg=TEXT_PRIMARY, bg=BG_DARK).pack(anchor='w', pady=(0, 8))

        scroll_canvas = tk.Canvas(self.search_results, bg=BG_DARK, highlightthickness=0)
        sb = ttk.Scrollbar(self.search_results, orient='vertical', command=scroll_canvas.yview)
        inner = tk.Frame(scroll_canvas, bg=BG_DARK)
        inner.bind('<Configure>', lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox('all')))
        scroll_canvas.create_window((0, 0), window=inner, anchor='nw')
        scroll_canvas.configure(yscrollcommand=sb.set)
        scroll_canvas.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')

        for rec in records:
            card = tk.Frame(inner, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
            card.pack(fill='x', pady=3)
            top = tk.Frame(card, bg=BG_CARD)
            top.pack(fill='x', padx=12, pady=(8, 2))
            sev = rec.get('severity', 'Unknown')
            tk.Label(top, text=rec.get('top_diagnosis', '—'),
                     font=('Segoe UI', 11, 'bold'), fg=TEXT_PRIMARY, bg=BG_CARD).pack(side='left')
            tk.Label(top, text=sev, font=('Segoe UI', 8, 'bold'),
                     fg='white', bg=SEVERITY_COLORS.get(sev, TEXT_MUTED),
                     padx=6, pady=2).pack(side='right')
            tk.Label(card, text=f"🕒 {rec.get('timestamp', '')}  |  👨‍⚕️ {rec.get('specialist', '')}  |  Confidence: {rec.get('confidence', 0):.1f}%",
                     font=('Segoe UI', 8), fg=TEXT_SECONDARY, bg=BG_CARD).pack(anchor='w', padx=12, pady=(0, 8))

    # ── Actions ────────────────────────────────────────────────────────────────
    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Delete', 'No record selected.')
            return
        if messagebox.askyesno('Confirm', f'Delete {len(sel)} record(s)?'):
            for iid in sel:
                self.db.delete_log(int(iid))
            self._load_data()

    def export_excel(self):
        from utils.exporter import export_to_excel
        logs = self.db.get_all_logs()
        stats = self.db.get_statistics()
        filepath = export_to_excel(logs, stats)
        if filepath:
            messagebox.showinfo('Exported', f'Excel saved to:\n{filepath}')
        else:
            messagebox.showerror('Error', 'Export failed — no data or missing openpyxl.')

    def export_csv(self):
        from utils.exporter import export_to_csv
        logs = self.db.get_all_logs()
        filepath = export_to_csv(logs)
        if filepath:
            messagebox.showinfo('Exported', f'CSV saved to:\n{filepath}')
        else:
            messagebox.showerror('Error', 'Export failed — no data.')

    def _load_data(self):
        def _fetch():
            logs = self.db.get_all_logs()
            stats = self.db.get_statistics()
            self.after(0, lambda: self._update_overview(stats))
            self.after(0, lambda: self._update_logs(logs))

        threading.Thread(target=_fetch, daemon=True).start()
