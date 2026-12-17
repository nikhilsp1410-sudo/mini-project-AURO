"""
Fast & robust updater to convert all Excel workbooks to strictly 4 divisions (A, B, C, D).
"""

import os
import sys
import openpyxl

def process_department_file(file_path):
    print(f"Processing department workbook: {os.path.basename(file_path)}...", flush=True)
    wb = openpyxl.load_workbook(file_path)
    student_counts = {}

    for year_name in ['Year 1', 'Year 2', 'Year 3', 'Year 4']:
        if year_name not in wb.sheetnames:
            continue
        ws = wb[year_name]
        
        # 1. Update Title in row 1
        if ws.cell(1, 1).value and "6 Divisions (A-F)" in str(ws.cell(1, 1).value):
            ws.cell(1, 1).value = str(ws.cell(1, 1).value).replace("6 Divisions (A-F)", "4 Divisions (A-D)")
        
        # 2. Find row where DIVISION E starts
        div_e_row = None
        for r_idx in range(1, ws.max_row + 1):
            val = str(ws.cell(r_idx, 1).value or '')
            if "DIVISION E" in val:
                div_e_row = r_idx
                break
        
        if div_e_row:
            num_rows = ws.max_row - div_e_row + 1
            ws.delete_rows(div_e_row, num_rows)
            print(f"  {year_name}: Deleted {num_rows} rows from row {div_e_row} (Divisions E and F)", flush=True)
        
        # Count remaining students in Div A-D
        count = 0
        for r_idx in range(1, ws.max_row + 1):
            val = ws.cell(r_idx, 6).value
            if val in ['A', 'B', 'C', 'D']:
                count += 1
        student_counts[year_name] = count

    # Process Overview sheet
    if 'Overview' in wb.sheetnames:
        ws_ov = wb['Overview']
        total_students = sum(student_counts.values())
        
        for r_idx in range(1, ws_ov.max_row + 1):
            c1_val = str(ws_ov.cell(r_idx, 1).value or '').strip()
            
            if c1_val == 'Divisions / Year':
                ws_ov.cell(r_idx, 2).value = 'Y1: 4 (A-D) - Y2: 4 (A-D) - Y3: 4 (A-D) - Y4: 4 (A-D)'
            elif c1_val == 'Students / Year':
                y1 = student_counts.get('Year 1', 230)
                y2 = student_counts.get('Year 2', 230)
                y3 = student_counts.get('Year 3', 230)
                y4 = student_counts.get('Year 4', 230)
                ws_ov.cell(r_idx, 2).value = f'Y1: {y1} / Y2: {y2} / Y3: {y3} / Y4: {y4}  (Total {total_students})'
            elif c1_val == 'Total Sessions / Week':
                ws_ov.cell(r_idx, 2).value = '1072 across all 16 divisions'
            elif c1_val in ['Year 1', 'Year 2', 'Year 3', 'Year 4']:
                ws_ov.cell(r_idx, 3).value = '4 (A-D)'
                ws_ov.cell(r_idx, 4).value = student_counts.get(c1_val, 230)
                lectures = ws_ov.cell(r_idx, 6).value or 49
                labs = ws_ov.cell(r_idx, 7).value or 18
                if isinstance(lectures, (int, float)) and isinstance(labs, (int, float)):
                    ws_ov.cell(r_idx, 8).value = int((lectures + labs) * 4)

    wb.save(file_path)
    print(f"Saved: {file_path}", flush=True)
    return student_counts

def process_master_campus_file(file_path, all_dept_counts):
    print(f"Processing master campus workbook: {os.path.basename(file_path)}...", flush=True)
    wb = openpyxl.load_workbook(file_path)

    # 1. Process Students sheet via fast in-memory reconstruction
    if 'Students' in wb.sheetnames:
        old_ws = wb['Students']
        kept_rows = []
        for row in old_ws.iter_rows(values_only=True):
            val_col0 = str(row[0] or '') if len(row) > 0 else ''
            div_val = row[3] if len(row) > 3 else None
            
            # Check section header
            if "Divisions A-F" in val_col0:
                row = list(row)
                row[0] = val_col0.replace("Divisions A-F", "4 Divisions (A-D)")
                kept_rows.append(row)
            elif div_val in ['E', 'F']:
                # Skip Division E & F
                continue
            else:
                kept_rows.append(list(row))
        
        # Replace old sheet with updated sheet
        idx = wb.sheetnames.index('Students')
        wb.remove(old_ws)
        new_ws = wb.create_sheet(title='Students', index=idx)
        for r in kept_rows:
            new_ws.append(r)
        print(f"  Students sheet rebuilt: {len(kept_rows)} rows retained (Divisions E & F removed)", flush=True)

    # 2. Process Overview sheet
    if 'Overview' in wb.sheetnames:
        ws_ov = wb['Overview']
        total_students_campus = 0
        
        for r_idx in range(1, ws_ov.max_row + 1):
            c1_val = str(ws_ov.cell(r_idx, 1).value or '').strip()
            
            if c1_val in ['CSE', 'ECE', 'MECH', 'CIVIL']:
                ws_ov.cell(r_idx, 4).value = '4 / 4 / 4 / 4'
                counts = all_dept_counts.get(c1_val, {})
                y1 = counts.get('Year 1', 230)
                y2 = counts.get('Year 2', 230)
                y3 = counts.get('Year 3', 230)
                y4 = counts.get('Year 4', 230)
                dept_tot = y1 + y2 + y3 + y4
                total_students_campus += dept_tot
                ws_ov.cell(r_idx, 5).value = f'{y1} / {y2} / {y3} / {y4}'
            elif c1_val == 'TOTAL':
                ws_ov.cell(r_idx, 4).value = '4/4/4/4 x 4 (64 divisions)'
                ws_ov.cell(r_idx, 5).value = f'{total_students_campus} students'

    wb.save(file_path)
    print(f"Saved: {file_path}", flush=True)

def main():
    dirs = [
        "d:\\mini project\\demo\\data",
        "d:\\mini project\\mini-project-AURO\\data"
    ]
    for d in dirs:
        if not os.path.exists(d):
            continue
        print(f"\n--- Processing: {d} ---", flush=True)
        dept_counts = {}
        for dept in ["CSE", "ECE", "MECH", "CIVIL"]:
            f = os.path.join(d, f"AURO_{dept}_Department_Data_2026-27.xlsx")
            if os.path.exists(f):
                dept_counts[dept] = process_department_file(f)
        m = os.path.join(d, "AURO_Master_Campus_Data_2026-27.xlsx")
        if os.path.exists(m):
            process_master_campus_file(m, dept_counts)
    print("\nAll workbooks successfully updated to strictly 4 divisions!", flush=True)

if __name__ == "__main__":
    main()
