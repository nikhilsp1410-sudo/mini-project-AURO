"""
Generate detailed Excel files for AURO timetables.
Each department gets a workbook with:
- One sheet per division per semester (e.g., "CSE Sem5 Div A")
- Formatted like KLE Tech timetable: days as rows, time slots as columns
- Labs shown as merged cells spanning their duration
- Subject legend at the bottom
"""

import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, numbers
from openpyxl.utils import get_column_letter

SLOT_HEADERS = [
    "08:00 - 09:00", "09:00 - 10:00", "", "10:30 - 11:30", "11:30 - 12:30",
    "", "01:30 - 02:30", "02:30 - 03:30", "03:30 - 04:30"
]
SLOT_COLS = {
    "08:00 - 09:00": 2,
    "09:00 - 10:00": 3,
    "10:30 - 11:30": 5,
    "11:30 - 12:30": 6,
    "01:30 - 02:30": 8,
    "02:30 - 03:30": 9,
    "03:30 - 04:30": 10,
}
# Labs spanning multiple slots
LAB_COL_SPANS = {
    "08:00 - 10:00": (2, 3),    # Morning 2h lab
    "10:30 - 12:30": (5, 6),    # Mid-morning 2h lab
    "01:30 - 03:30": (8, 9),    # Afternoon 2h lab
    "01:30 - 04:30": (8, 10),   # Afternoon 3h lab
    "01:30 - 05:30": (8, 10),   # Afternoon 4h lab (we show 3 columns + note)
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# Colors
HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
DAY_FILL = PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid")
DAY_FONT = Font(name="Calibri", bold=True, size=11)
THEORY_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
LAB_FILL = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
BREAK_FILL = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
LUNCH_FILL = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
LEGEND_FILL = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
TITLE_FONT = Font(name="Calibri", bold=True, size=14, color="1F4E79")
SUBTITLE_FONT = Font(name="Calibri", bold=True, size=12, color="333333")
CELL_FONT = Font(name="Calibri", size=10)
CELL_FONT_BOLD = Font(name="Calibri", bold=True, size=10)
THIN_BORDER = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)
ALIGN_CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
ALIGN_LEFT = Alignment(horizontal='left', vertical='center', wrap_text=True)


def add_timetable_sheet(wb, dept_code, dept_name, semester, division, sessions, lecture_hall):
    """Add a formatted timetable sheet for one division."""
    sheet_name = f"{dept_code} Sem{semester} Div {division}"
    ws = wb.create_sheet(title=sheet_name)

    # Set column widths
    ws.column_dimensions['A'].width = 12  # Day column
    for col in range(2, 11):
        ws.column_dimensions[get_column_letter(col)].width = 20

    # Row 1: University name
    ws.merge_cells('A1:J1')
    cell = ws['A1']
    cell.value = "KLE Technological University"
    cell.font = TITLE_FONT
    cell.alignment = ALIGN_CENTER

    # Row 2: Department
    ws.merge_cells('A2:J2')
    cell = ws['A2']
    cell.value = f"Department of {dept_name}"
    cell.font = SUBTITLE_FONT
    cell.alignment = ALIGN_CENTER

    # Row 3: Title
    ws.merge_cells('A3:J3')
    cell = ws['A3']
    cell.value = "TENTATIVE TIME-TABLE"
    cell.font = Font(name="Calibri", bold=True, size=13)
    cell.alignment = ALIGN_CENTER

    # Row 4: Class info and lecture hall
    ws.merge_cells('A4:E4')
    cell = ws['A4']
    cell.value = f"Class: {semester_to_roman(semester)} Semester, B.E. - {division} DIV.    ODD Semester: 2026-27"
    cell.font = Font(name="Calibri", bold=True, size=10)
    cell.alignment = ALIGN_LEFT

    ws.merge_cells('F4:J4')
    cell = ws['F4']
    cell.value = f"Lecture Hall: {lecture_hall}    w.e.f. 7th September 2026"
    cell.font = Font(name="Calibri", bold=True, size=10)
    cell.alignment = Alignment(horizontal='right', vertical='center')

    # Row 5: Headers
    headers = ["Time", "08:00 - 09:00", "09:00 - 10:00", "",
               "10:30 - 11:30", "11:30 - 12:30", "",
               "01:30 - 02:30", "02:30 - 03:30", "03:30 - 04:30"]
    # Col C-D break, Col F-G lunch
    # Actually let me use: A=Time, B=08-09, C=09-10, D=Break, E=10:30-11:30, F=11:30-12:30, G=LUNCH, H=01:30-02:30, I=02:30-03:30, J=03:30-04:30

    row = 6
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx)
        if col_idx == 4:
            cell.value = "BREAK\n(30 min)"
            cell.fill = BREAK_FILL
            cell.font = Font(name="Calibri", bold=True, size=8, color="2E7D32")
        elif col_idx == 7:
            cell.value = "LUNCH\n(1 Hour)"
            cell.fill = LUNCH_FILL
            cell.font = Font(name="Calibri", bold=True, size=8, color="BF360C")
        else:
            cell.value = header
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
        cell.alignment = ALIGN_CENTER
        cell.border = THIN_BORDER

    # Merge break and lunch cells vertically
    for day_offset in range(len(DAYS)):
        r = row + 1 + (day_offset * 2)  # Each day uses 2 rows

    # Build lookup: day -> list of sessions
    day_sessions = {d: [] for d in DAYS}
    for s in sessions:
        day_sessions[s["day"]].append(s)

    current_row = row + 1
    for day in DAYS:
        # Row 1: Subject code + short name
        # Row 2: Faculty name
        ws.cell(row=current_row, column=1, value=day).font = DAY_FONT
        ws.cell(row=current_row, column=1).fill = DAY_FILL
        ws.cell(row=current_row, column=1).alignment = ALIGN_CENTER
        ws.cell(row=current_row, column=1).border = THIN_BORDER
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row + 1, end_column=1)

        ws.cell(row=current_row + 1, column=1).border = THIN_BORDER

        # Break column
        ws.cell(row=current_row, column=4).fill = BREAK_FILL
        ws.cell(row=current_row, column=4).border = THIN_BORDER
        ws.cell(row=current_row + 1, column=4).fill = BREAK_FILL
        ws.cell(row=current_row + 1, column=4).border = THIN_BORDER

        # Lunch column
        ws.cell(row=current_row, column=7).fill = LUNCH_FILL
        ws.cell(row=current_row, column=7).border = THIN_BORDER
        ws.cell(row=current_row + 1, column=7).fill = LUNCH_FILL
        ws.cell(row=current_row + 1, column=7).border = THIN_BORDER

        # Fill in sessions
        for s in day_sessions[day]:
            time_key = s["time"]
            is_lab = s["type"] == "lab"

            if time_key in LAB_COL_SPANS and is_lab:
                start_col, end_col = LAB_COL_SPANS[time_key]
                # Adjust for break/lunch columns
                start_col_actual = start_col
                end_col_actual = end_col

                # Merge cells for lab
                if end_col > start_col:
                    ws.merge_cells(start_row=current_row, start_column=start_col_actual,
                                   end_row=current_row, end_column=end_col_actual)
                    ws.merge_cells(start_row=current_row + 1, start_column=start_col_actual,
                                   end_row=current_row + 1, end_column=end_col_actual)

                cell1 = ws.cell(row=current_row, column=start_col_actual)
                cell1.value = f"{s['code']} – {s.get('short', s['subject'])}"
                if s.get("batch", "").startswith("Batch"):
                    cell1.value += f"\n{s['batch']}"
                cell1.font = CELL_FONT_BOLD
                cell1.fill = LAB_FILL
                cell1.alignment = ALIGN_CENTER
                cell1.border = THIN_BORDER

                cell2 = ws.cell(row=current_row + 1, column=start_col_actual)
                cell2.value = s["faculty"]
                cell2.font = CELL_FONT
                cell2.fill = LAB_FILL
                cell2.alignment = ALIGN_CENTER
                cell2.border = THIN_BORDER

                # Border the merged range
                for c in range(start_col_actual, end_col_actual + 1):
                    ws.cell(row=current_row, column=c).border = THIN_BORDER
                    ws.cell(row=current_row + 1, column=c).border = THIN_BORDER

            elif time_key in SLOT_COLS:
                col = SLOT_COLS[time_key]
                fill = LAB_FILL if is_lab else THEORY_FILL

                cell1 = ws.cell(row=current_row, column=col)
                cell1.value = f"{s['code']} – {s.get('short', s['subject'])}"
                cell1.font = CELL_FONT_BOLD
                cell1.fill = fill
                cell1.alignment = ALIGN_CENTER
                cell1.border = THIN_BORDER

                cell2 = ws.cell(row=current_row + 1, column=col)
                cell2.value = s["faculty"]
                cell2.font = CELL_FONT
                cell2.fill = fill
                cell2.alignment = ALIGN_CENTER
                cell2.border = THIN_BORDER

        # Border empty cells
        for col in [2, 3, 5, 6, 8, 9, 10]:
            for r in [current_row, current_row + 1]:
                ws.cell(row=r, column=col).border = THIN_BORDER

        current_row += 2

    # Subject Legend
    current_row += 1
    ws.cell(row=current_row, column=1, value="CODE").font = CELL_FONT_BOLD
    ws.cell(row=current_row, column=1).fill = LEGEND_FILL
    ws.cell(row=current_row, column=1).border = THIN_BORDER
    ws.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=4)
    ws.cell(row=current_row, column=2, value="SUBJECT NAME").font = CELL_FONT_BOLD
    ws.cell(row=current_row, column=2).fill = LEGEND_FILL
    ws.cell(row=current_row, column=2).border = THIN_BORDER
    ws.merge_cells(start_row=current_row, start_column=5, end_row=current_row, end_column=6)
    ws.cell(row=current_row, column=5, value="FACULTY").font = CELL_FONT_BOLD
    ws.cell(row=current_row, column=5).fill = LEGEND_FILL
    ws.cell(row=current_row, column=5).border = THIN_BORDER

    # Collect unique subjects
    seen_codes = set()
    subjects_list = []
    for s in sessions:
        if s["code"] not in seen_codes:
            seen_codes.add(s["code"])
            subjects_list.append(s)

    for subj in subjects_list:
        current_row += 1
        ws.cell(row=current_row, column=1, value=subj["code"]).font = CELL_FONT
        ws.cell(row=current_row, column=1).border = THIN_BORDER
        ws.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=4)
        ws.cell(row=current_row, column=2, value=subj["subject"]).font = CELL_FONT
        ws.cell(row=current_row, column=2).border = THIN_BORDER
        ws.merge_cells(start_row=current_row, start_column=5, end_row=current_row, end_column=6)
        ws.cell(row=current_row, column=5, value=subj["faculty"]).font = CELL_FONT
        ws.cell(row=current_row, column=5).border = THIN_BORDER

    # Print settings
    ws.sheet_properties.pageSetUpPr = None
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth = 1


def semester_to_roman(sem):
    roman = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII"}
    return roman.get(sem, str(sem))


def generate_excel_files():
    """Generate Excel workbooks for each department and a master workbook."""
    DEPT_NAMES = {
        "CSE": "Computer Science and Engineering",
        "ECE": "Electronics and Communication Engineering",
        "MECH": "Mechanical Engineering",
        "CIVIL": "Civil Engineering"
    }
    LECTURE_HALLS = {
        "CSE": {"A": "Step Hall", "B": "MB204", "C": "MB208", "D": "AI Room"},
        "ECE": {"A": "EC-101", "B": "EC-102", "C": "EC-201", "D": "EC-202"},
        "MECH": {"A": "ME-101", "B": "ME-102", "C": "ME-201", "D": "ME-202"},
        "CIVIL": {"A": "CV-101", "B": "CV-102", "C": "CV-201", "D": "CV-202"},
    }

    # Load master timetable
    with open("data/timetables/master_timetables.json", "r") as f:
        master = json.load(f)

    all_sessions = master["sessions"]

    # Group sessions
    grouped = {}  # (dept, semester, division) -> [sessions]
    for s in all_sessions:
        key = (s["department"], s["semester"], s["division"])
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(s)

    # Generate per-department workbooks
    for dept_code in ["CSE", "ECE", "MECH", "CIVIL"]:
        wb = Workbook()
        wb.remove(wb.active)  # Remove default sheet

        for semester in [1, 3, 5, 7]:
            for div in ["A", "B", "C", "D"]:
                key = (dept_code, semester, div)
                if key not in grouped:
                    continue
                sessions = grouped[key]
                lh = LECTURE_HALLS.get(dept_code, {}).get(div, "LH")
                add_timetable_sheet(wb, dept_code, DEPT_NAMES[dept_code],
                                    semester, div, sessions, lh)

        fname = f"data/AURO_{dept_code}_Department_Data_2026-27.xlsx"
        wb.save(fname)
        print(f"  Generated: {fname} ({len(wb.sheetnames)} sheets)")

    # Generate master workbook with all departments
    wb_master = Workbook()
    wb_master.remove(wb_master.active)

    for dept_code in ["CSE", "ECE", "MECH", "CIVIL"]:
        for semester in [1, 3, 5, 7]:
            for div in ["A", "B", "C", "D"]:
                key = (dept_code, semester, div)
                if key not in grouped:
                    continue
                sessions = grouped[key]
                lh = LECTURE_HALLS.get(dept_code, {}).get(div, "LH")
                add_timetable_sheet(wb_master, dept_code, DEPT_NAMES[dept_code],
                                    semester, div, sessions, lh)

    fname = "data/AURO_Master_Campus_Data_2026-27.xlsx"
    wb_master.save(fname)
    print(f"  Generated: {fname} ({len(wb_master.sheetnames)} sheets)")


if __name__ == "__main__":
    print("Generating AURO Excel timetable files...")
    generate_excel_files()
    print("Done!")
