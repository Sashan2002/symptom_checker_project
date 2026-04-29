"""
Patient History Window
Displays past diagnoses for a specific patient
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BG_DARK = '#0D1117'
BG_CARD = '#161B22'
BG_INPUT = '#21262D'
ACCENT_BLUE = '#58A6FF'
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


class PatientHistoryWindow(tk.Toplevel):
    def __init__(self, parent, db, patient_name: str = ''):
        super().__init__(parent)
        self.db = db
        self.patient_name = patient_name
        self.title('Patient History')
        self.configure(bg=BG_DARK)
        self.geometry('700x520')
        self._build()
        if patient_name:
            self.name_var.set(patient_name)
            self._search()

    def _build(self):
        header = tk.Frame(self, bg='#1B2838', height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(header, text='📁 Patient History',
                 font=('Segoe UI', 13, 'bold'), fg='#E6EDF3', bg='#1B2838').pack(
            side='left', padx=20, pady=12)

        # Search row
        search_row = tk.Frame(self, bg=BG_DARK)
        search_row.pack(fill='x', padx=15, pady=12)
        tk.Label(search_row, text='Patient Name:', font=('Segoe UI', 10),
                 fg=TEXT_SECONDARY, bg=BG_DARK).pack(side='left')
        self.name_var = tk.StringVar()
        e = tk.Entry(search_row, textvariable=self.name_var, font=('Segoe UI', 10),
                     bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT_BLUE,
                     relief='flat', bd=0, width=28)
        e.configure(highlightthickness=1, highlightbackground=BORDER_COLOR,
                    highlightcolor=ACCENT_BLUE)
        e.pack(side='left', padx=8)
        e.bind('<Return>', lambda _: self._search())
        tk.Button(search_row, text='Search', font=('Segoe UI', 9),
                  bg=ACCENT_BLUE, fg='white', relief='flat', cursor='hand2',
                  command=self._search).pack(side='left')

        self.count_lbl = tk.Label(search_row, text='', font=('Segoe UI', 9),
                                   fg=TEXT_MUTED, bg=BG_DARK)
        self.count_lbl.pack(side='right')

        # Scrollable content
        self.canvas = tk.Canvas(self, bg=BG_DARK, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG_DARK)
        self.inner.bind('<Configure>',
                        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.create_window((0, 0), window=self.inner, anchor='nw')
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side='left', fill='both', expand=True, padx=15, pady=(0, 10))
        sb.pack(side='right', fill='y', pady=(0, 10))

        self.canvas.bind('<Enter>', lambda e: self.canvas.bind_all(
            '<MouseWheel>', lambda ev: self.canvas.yview_scroll(-1 * (ev.delta // 120), 'units')))
        self.canvas.bind('<Leave>', lambda e: self.canvas.unbind_all('<MouseWheel>'))

        tk.Label(self.inner, text='Search for a patient above',
                 font=('Segoe UI', 11), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=60)

    def _search(self):
        name = self.name_var.get().strip()
        if not name:
            return

        records = self.db.get_patient_history(name)

        for w in self.inner.winfo_children():
            w.destroy()

        if not records:
            tk.Label(self.inner, text=f'No records found for "{name}"',
                     font=('Segoe UI', 11), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=60)
            self.count_lbl.configure(text='0 records')
            return

        self.count_lbl.configure(text=f'{len(records)} record(s)')

        for rec in records:
            self._record_card(rec)

    def _record_card(self, rec: dict):
        sev = rec.get('severity', 'Unknown')
        color = SEVERITY_COLORS.get(sev, TEXT_MUTED)

        card = tk.Frame(self.inner, bg=BG_CARD,
                        highlightbackground=color, highlightthickness=1)
        card.pack(fill='x', pady=4, padx=5)

        top = tk.Frame(card, bg=BG_CARD)
        top.pack(fill='x', padx=12, pady=(10, 4))
        tk.Label(top, text=rec.get('top_diagnosis', '—'),
                 font=('Segoe UI', 12, 'bold'), fg=TEXT_PRIMARY, bg=BG_CARD).pack(side='left')
        tk.Label(top, text=f' {sev}', font=('Segoe UI', 8, 'bold'),
                 fg='white', bg=color, padx=8, pady=2).pack(side='right')

        meta = tk.Frame(card, bg=BG_CARD)
        meta.pack(fill='x', padx=12)
        tk.Label(meta,
                 text=f"🕒 {rec.get('timestamp', '')}   👨‍⚕️ {rec.get('specialist', '')}   📊 {rec.get('confidence', 0):.1f}% confidence",
                 font=('Segoe UI', 8), fg=TEXT_SECONDARY, bg=BG_CARD).pack(anchor='w')

        syms = rec.get('symptoms_raw', '')
        if syms:
            tk.Label(card, text=f"Symptoms: {syms[:100]}{'...' if len(syms) > 100 else ''}",
                     font=('Segoe UI', 8), fg=TEXT_MUTED, bg=BG_CARD).pack(
                anchor='w', padx=12, pady=(4, 10))
        else:
            tk.Frame(card, height=4, bg=BG_CARD).pack()
