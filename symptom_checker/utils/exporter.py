"""
Export Utilities Module
Handles exporting diagnosis logs to Excel and CSV formats
"""

import os
import csv
import json
from datetime import datetime

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'exports')


def ensure_export_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)


def export_to_csv(logs: list, filename: str = None) -> str:
    """Export logs to CSV file"""
    ensure_export_dir()
    if not filename:
        filename = f"diagnosis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    if not logs:
        return None

    fieldnames = ['id', 'patient_name', 'symptoms_raw', 'top_diagnosis',
                  'confidence', 'severity', 'specialist', 'timestamp']

    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for log in logs:
            row = {k: log.get(k, '') for k in fieldnames}
            writer.writerow(row)

    return filepath


def export_to_excel(logs: list, stats: dict = None, filename: str = None) -> str:
    """Export logs and statistics to Excel with multiple sheets"""
    ensure_export_dir()
    if not filename:
        filename = f"diagnosis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join(EXPORT_DIR, filename)

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        from openpyxl.chart import BarChart, Reference

        wb = openpyxl.Workbook()

        # ── Sheet 1: Diagnosis Logs ────────────────────────────────────────────
        ws1 = wb.active
        ws1.title = "Diagnosis Logs"

        headers = ['ID', 'Patient Name', 'Symptoms', 'Top Diagnosis',
                   'Confidence (%)', 'Severity', 'Specialist', 'Timestamp']

        # Style header row
        header_fill = PatternFill(start_color='1E3A5F', end_color='1E3A5F', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True, size=11)
        border = Border(
            bottom=Side(style='thin', color='DDDDDD'),
            right=Side(style='thin', color='DDDDDD')
        )

        for col, h in enumerate(headers, 1):
            cell = ws1.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = border

        ws1.row_dimensions[1].height = 25

        severity_colors = {
            'Low': 'C8E6C9',
            'Medium': 'FFF9C4',
            'High': 'FFCCBC',
            'Critical': 'FFCDD2'
        }

        for r, log in enumerate(logs, 2):
            row_data = [
                log.get('id', ''),
                log.get('patient_name', ''),
                log.get('symptoms_raw', ''),
                log.get('top_diagnosis', ''),
                f"{log.get('confidence', 0):.1f}",
                log.get('severity', ''),
                log.get('specialist', ''),
                log.get('timestamp', '')
            ]
            severity = log.get('severity', '')
            row_fill = PatternFill(
                start_color=severity_colors.get(severity, 'FFFFFF'),
                end_color=severity_colors.get(severity, 'FFFFFF'),
                fill_type='solid'
            )
            for c, val in enumerate(row_data, 1):
                cell = ws1.cell(row=r, column=c, value=val)
                cell.fill = row_fill
                cell.alignment = Alignment(wrap_text=True, vertical='center')
                cell.border = border

        # Auto column widths
        col_widths = [6, 18, 40, 22, 12, 10, 22, 20]
        for i, width in enumerate(col_widths, 1):
            ws1.column_dimensions[get_column_letter(i)].width = width

        # ── Sheet 2: Statistics ────────────────────────────────────────────────
        if stats:
            ws2 = wb.create_sheet("Statistics")
            ws2.column_dimensions['A'].width = 30
            ws2.column_dimensions['B'].width = 20

            # Summary
            summary_data = [
                ('SUMMARY', ''),
                ('Total Consultations', stats.get('total_consultations', 0)),
                ('Total Unique Patients', stats.get('total_patients', 0)),
                ('', ''),
                ('TOP DISEASES', 'COUNT'),
            ]
            for d in stats.get('top_diseases', []):
                summary_data.append((d['disease'], d['count']))

            summary_data += [('', ''), ('SEVERITY DISTRIBUTION', 'COUNT')]
            for sev, cnt in stats.get('severity_distribution', {}).items():
                summary_data.append((sev, cnt))

            for r, (label, val) in enumerate(summary_data, 1):
                a = ws2.cell(row=r, column=1, value=label)
                b = ws2.cell(row=r, column=2, value=val)
                if label in ('SUMMARY', 'TOP DISEASES', 'SEVERITY DISTRIBUTION'):
                    a.font = Font(bold=True, color='1E3A5F', size=12)
                    a.fill = PatternFill(start_color='E3F2FD', end_color='E3F2FD', fill_type='solid')
                    b.fill = PatternFill(start_color='E3F2FD', end_color='E3F2FD', fill_type='solid')

            # Bar chart for top diseases
            if stats.get('top_diseases'):
                chart = BarChart()
                chart.type = "col"
                chart.title = "Top Diseases"
                chart.y_axis.title = "Count"
                chart.x_axis.title = "Disease"
                chart.style = 10

                start_row = 6
                end_row = start_row + len(stats['top_diseases']) - 1
                data_ref = Reference(ws2, min_col=2, min_row=start_row, max_row=end_row)
                cats_ref = Reference(ws2, min_col=1, min_row=start_row, max_row=end_row)
                chart.add_data(data_ref)
                chart.set_categories(cats_ref)
                chart.shape = 4
                ws2.add_chart(chart, "D5")

        wb.save(filepath)
        return filepath

    except ImportError:
        # Fallback to CSV if openpyxl not available
        return export_to_csv(logs, filename.replace('.xlsx', '.csv'))
    except Exception as e:
        print(f"[EXPORT] Excel export failed: {e}")
        return export_to_csv(logs)


def get_export_dir() -> str:
    ensure_export_dir()
    return EXPORT_DIR
