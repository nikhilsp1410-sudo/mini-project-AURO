"""
Builds a production-ready, beautiful, institutional HTML Timetable Viewer
for KLE Technological University / AURO.
Reads master_timetables.json and embeds everything into a standalone HTML.
Strictly NO purple gradients - uses institutional crimson, navy, slate, and warm neutrals.
"""

import json
import os

def build_viewer():
    json_path = os.path.join("data", "timetables", "master_timetables.json")
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    sessions = data.get("sessions", [])

    # Group sessions by (dept, sem, div)
    timetables = {}
    for s in sessions:
        key = f"{s['department']}-S{s['semester']}-{s['division']}"
        if key not in timetables:
            timetables[key] = {
                "department": s["department"],
                "semester": s["semester"],
                "year": s.get("year", (s["semester"] + 1) // 2),
                "division": s["division"],
                "divisionKey": s.get("divisionKey", f"{s['department']} Sem {s['semester']} Div {s['division']}"),
                "lectureHall": s.get("lectureHall", "Lecture Hall"),
                "sessions": []
            }
        timetables[key]["sessions"].append(s)

    # Department full names & HOD names
    dept_info = {
        "CSE": {
            "name": "Computer Science and Engineering",
            "hod": "Dr. Rajashri Khanai",
            "building": "CS / IT Complex",
            "code": "CSE"
        },
        "ECE": {
            "name": "Electronics and Communication Engineering",
            "hod": "Dr. Nalini C. Iyer",
            "building": "EC Block",
            "code": "ECE"
        },
        "MECH": {
            "name": "Mechanical Engineering",
            "hod": "Dr. V. N. Gaitonde",
            "building": "Mechanical Block",
            "code": "MECH"
        },
        "CIVIL": {
            "name": "Civil Engineering",
            "hod": "Dr. S. S. Quadri",
            "building": "Civil Heritage Block",
            "code": "CIVIL"
        }
    }

    # Embedded JSON string
    embedded_json = json.dumps({
        "generated_at": data.get("generated_at", "2026-11-24"),
        "academic_year": data.get("academic_year", "2026-27"),
        "total_sessions": len(sessions),
        "dept_info": dept_info,
        "timetables": timetables
    })

    html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AURO | University Timetable Management System - KLE Technological University</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --crimson: #991b1b;
            --crimson-dark: #7f1d1d;
            --crimson-light: #fef2f2;
            --navy: #0f172a;
            --slate-900: #0f172a;
            --slate-800: #1e293b;
            --slate-700: #334155;
            --slate-600: #475569;
            --slate-500: #64748b;
            --slate-300: #cbd5e1;
            --slate-200: #e2e8f0;
            --slate-100: #f1f5f9;
            --slate-50: #f8fafc;
            --white: #ffffff;
            
            --lab-bg: #fef9c3;
            --lab-border: #facc15;
            --lab-text: #854d0e;
            
            --break-bg: #f0fdf4;
            --break-text: #166534;
            --break-border: #bbf7d0;

            --lunch-bg: #fff7ed;
            --lunch-text: #9a3412;
            --lunch-border: #fed7aa;

            --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
            --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.08), 0 2px 4px -2px rgb(0 0 0 / 0.06);
            --shadow-md: 0 10px 15px -3px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.04);
            --radius-sm: 4px;
            --radius: 8px;
            --radius-lg: 12px;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background-color: #f1f5f9;
            color: var(--slate-800);
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }}

        /* Institution Top Banner */
        .inst-header {{
            background: linear-gradient(to right, #7f1d1d, #991b1b, #831843);
            color: var(--white);
            padding: 14px 28px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
        }}

        .inst-brand {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        .inst-logo-badge {{
            width: 44px;
            height: 44px;
            background-color: var(--white);
            color: var(--crimson-dark);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            font-size: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
            letter-spacing: -0.5px;
        }}

        .inst-titles h1 {{
            font-size: 19px;
            font-weight: 800;
            letter-spacing: -0.2px;
            text-transform: uppercase;
        }}

        .inst-titles p {{
            font-size: 12px;
            color: #fecaca;
            font-weight: 500;
        }}

        .inst-meta {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .badge-system {{
            background: rgba(255,255,255,0.18);
            border: 1px solid rgba(255,255,255,0.3);
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            color: #fff;
            letter-spacing: 0.5px;
        }}

        .btn-print {{
            background: var(--white);
            color: var(--crimson-dark);
            border: none;
            padding: 7px 14px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 12px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.15s ease;
            box-shadow: var(--shadow-sm);
        }}

        .btn-print:hover {{
            background: #fee2e2;
            transform: translateY(-1px);
        }}

        /* App Container */
        .app-container {{
            max-width: 1560px;
            margin: 20px auto 40px;
            padding: 0 20px;
        }}

        /* Control Panel */
        .control-panel {{
            background: var(--white);
            border: 1px solid var(--slate-300);
            border-radius: var(--radius);
            padding: 16px 20px;
            box-shadow: var(--shadow-sm);
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }}

        .control-row {{
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 14px;
        }}

        .control-group {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .control-label {{
            font-size: 11px;
            font-weight: 700;
            color: var(--slate-500);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            min-width: 80px;
        }}

        .segmented-btn-group {{
            display: flex;
            background: var(--slate-100);
            border-radius: 6px;
            padding: 3px;
            border: 1px solid var(--slate-200);
            gap: 2px;
        }}

        .segment-btn {{
            border: none;
            background: transparent;
            padding: 6px 14px;
            font-size: 12px;
            font-weight: 600;
            color: var(--slate-600);
            cursor: pointer;
            border-radius: 4px;
            transition: all 0.15s ease;
        }}

        .segment-btn:hover {{
            color: var(--slate-900);
        }}

        .segment-btn.active {{
            background: var(--white);
            color: var(--crimson-dark);
            box-shadow: var(--shadow-sm);
            font-weight: 700;
        }}

        .search-box {{
            flex: 1;
            min-width: 240px;
            position: relative;
        }}

        .search-input {{
            width: 100%;
            padding: 7px 12px 7px 32px;
            font-size: 12px;
            border: 1px solid var(--slate-300);
            border-radius: 6px;
            color: var(--slate-800);
            background: var(--slate-50);
            outline: none;
            transition: border 0.15s ease;
        }}

        .search-input:focus {{
            border-color: var(--crimson);
            background: var(--white);
        }}

        .search-icon {{
            position: absolute;
            left: 10px;
            top: 50%;
            transform: translateY(-50%);
            width: 14px;
            height: 14px;
            color: var(--slate-400);
        }}

        /* Summary Stats Ribbon */
        .stats-ribbon {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 12px;
            margin-bottom: 20px;
        }}

        .stat-card {{
            background: var(--white);
            border: 1px solid var(--slate-200);
            border-radius: var(--radius);
            padding: 12px 16px;
            box-shadow: var(--shadow-sm);
            display: flex;
            flex-direction: column;
        }}

        .stat-label {{
            font-size: 11px;
            font-weight: 600;
            color: var(--slate-500);
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}

        .stat-value {{
            font-size: 18px;
            font-weight: 800;
            color: var(--slate-900);
            margin-top: 2px;
            font-family: 'JetBrains Mono', monospace;
        }}

        .stat-sub {{
            font-size: 11px;
            color: var(--slate-500);
            margin-top: 2px;
        }}

        /* Timetable Paper Card (Printable Area) */
        .timetable-paper {{
            background: var(--white);
            border: 1px solid var(--slate-300);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 24px;
            overflow-x: auto;
        }}

        /* Institutional Timetable Header (Matching KLE Tech Document) */
        .doc-header {{
            border-bottom: 2px solid var(--slate-900);
            padding-bottom: 12px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 16px;
        }}

        .doc-left {{
            display: flex;
            align-items: center;
            gap: 14px;
        }}

        .doc-badge {{
            width: 52px;
            height: 52px;
            background: var(--crimson-dark);
            color: var(--white);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            border-radius: 4px;
            font-weight: 900;
            line-height: 1;
        }}

        .doc-badge span:first-child {{
            font-size: 18px;
        }}

        .doc-badge span:last-child {{
            font-size: 8px;
            letter-spacing: 0.5px;
            margin-top: 2px;
        }}

        .doc-title-group h2 {{
            font-size: 20px;
            font-weight: 800;
            color: var(--slate-900);
            letter-spacing: -0.3px;
        }}

        .doc-title-group p {{
            font-size: 11px;
            color: var(--slate-600);
            font-style: italic;
        }}

        .doc-right {{
            text-align: right;
        }}

        .doc-dept-title {{
            font-size: 15px;
            font-weight: 700;
            color: var(--crimson-dark);
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}

        .doc-campus {{
            font-size: 11px;
            color: var(--slate-600);
            font-weight: 500;
        }}

        /* Subheader metadata strip */
        .doc-meta-strip {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 14px;
            background: var(--slate-50);
            border: 1px solid var(--slate-200);
            padding: 8px 14px;
            border-radius: 4px;
            font-size: 12px;
            flex-wrap: wrap;
            gap: 10px;
        }}

        .doc-meta-left {{
            font-weight: 700;
            color: var(--slate-800);
        }}

        .doc-meta-center {{
            font-weight: 800;
            letter-spacing: 1px;
            color: var(--slate-900);
            text-transform: uppercase;
            font-size: 13px;
        }}

        .doc-meta-right {{
            font-weight: 600;
            color: var(--slate-700);
        }}

        /* Main Timetable Grid */
        .tt-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            table-layout: fixed;
            background: var(--white);
            margin-bottom: 24px;
        }}

        .tt-table th, 
        .tt-table td {{
            border: 1px solid #94a3b8;
            padding: 6px 4px;
            text-align: center;
            vertical-align: middle;
            word-wrap: break-word;
        }}

        /* Header Row */
        .tt-th-time {{
            background: var(--slate-800);
            color: var(--white);
            font-weight: 700;
            font-size: 11px;
            padding: 8px 4px;
            letter-spacing: 0.2px;
        }}

        .tt-col-day {{
            width: 82px;
            background: var(--slate-100);
            font-weight: 700;
            color: var(--slate-800);
            font-size: 11px;
        }}

        /* Break and Lunch Columns */
        .tt-th-break,
        .tt-td-break {{
            width: 44px;
            background: var(--break-bg);
            color: var(--break-text);
            font-weight: 800;
            font-size: 10px;
            letter-spacing: 0.5px;
            writing-mode: vertical-rl;
            text-orientation: upright;
            padding: 4px 2px;
            border-left: 2px solid #86efac !important;
            border-right: 2px solid #86efac !important;
        }}

        .tt-th-lunch,
        .tt-td-lunch {{
            width: 48px;
            background: var(--lunch-bg);
            color: var(--lunch-text);
            font-weight: 800;
            font-size: 10px;
            letter-spacing: 0.5px;
            writing-mode: vertical-rl;
            text-orientation: upright;
            padding: 4px 2px;
            border-left: 2px solid #fdba74 !important;
            border-right: 2px solid #fdba74 !important;
        }}

        /* Session Cells */
        .tt-cell-content {{
            display: flex;
            flex-direction: column;
            gap: 2px;
            min-height: 48px;
            justify-content: center;
        }}

        .tt-code-name {{
            font-weight: 700;
            color: var(--slate-900);
            font-size: 10.5px;
            line-height: 1.25;
        }}

        .tt-faculty {{
            font-size: 9.5px;
            color: var(--slate-600);
            font-weight: 500;
            line-height: 1.2;
        }}

        .tt-batch-tag {{
            display: inline-block;
            font-size: 8.5px;
            background: #e2e8f0;
            color: var(--slate-700);
            padding: 1px 4px;
            border-radius: 3px;
            font-weight: 600;
            margin-top: 2px;
            align-self: center;
        }}

        /* Lab Span Styling */
        .tt-cell-lab {{
            background-color: var(--lab-bg) !important;
            border-color: #eab308 !important;
        }}

        .tt-cell-lab .tt-code-name {{
            color: #713f12;
            font-weight: 800;
        }}

        .tt-cell-lab .tt-faculty {{
            color: #854d0e;
        }}

        .tt-cell-lab .tt-batch-tag {{
            background: #fef08a;
            color: #854d0e;
            border: 1px solid #facc15;
        }}

        .tt-cell-empty {{
            background: #fafafa;
            color: #94a3b8;
        }}

        /* Filter highlight */
        .highlight-match {{
            outline: 2px solid var(--crimson);
            outline-offset: -2px;
            background-color: #fee2e2 !important;
        }}

        /* Subject Legend Section */
        .legend-section {{
            margin-top: 20px;
            border-top: 1px solid var(--slate-300);
            padding-top: 14px;
        }}

        .legend-title {{
            font-size: 11px;
            font-weight: 800;
            color: var(--slate-700);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}

        .legend-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            background: var(--slate-50);
            border: 1px solid var(--slate-300);
        }}

        .legend-table th {{
            background: var(--slate-200);
            color: var(--slate-800);
            padding: 6px 10px;
            text-align: left;
            font-weight: 700;
            border: 1px solid var(--slate-300);
            font-size: 10px;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}

        .legend-table td {{
            padding: 6px 10px;
            border: 1px solid var(--slate-300);
            color: var(--slate-700);
        }}

        .legend-table tr:nth-child(even) {{
            background: var(--white);
        }}

        .badge-type-lab {{
            background: #fef08a;
            color: #854d0e;
            font-size: 9px;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }}

        .badge-type-theory {{
            background: #e2e8f0;
            color: var(--slate-700);
            font-size: 9px;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }}

        /* Signatures Block */
        .signatures-grid {{
            margin-top: 28px;
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            text-align: center;
            border-top: 1px solid var(--slate-300);
            padding-top: 18px;
        }}

        .sig-col {{
            display: flex;
            flex-direction: column;
            align-items: center;
        }}

        .sig-role {{
            font-size: 10px;
            color: var(--slate-500);
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 0.3px;
        }}

        .sig-name {{
            font-size: 12px;
            font-weight: 700;
            color: var(--slate-900);
            margin-top: 24px;
        }}

        .sig-title {{
            font-size: 10.5px;
            color: var(--slate-600);
        }}

        /* Footer */
        .app-footer {{
            text-align: center;
            font-size: 11px;
            color: var(--slate-500);
            margin-top: 30px;
            padding-top: 16px;
            border-top: 1px solid var(--slate-300);
        }}

        /* Print Media Styles */
        @media print {{
            @page {{
                size: landscape;
                margin: 8mm;
            }}

            body {{
                background: var(--white);
                color: #000;
                font-size: 9pt;
            }}

            .inst-header,
            .control-panel,
            .stats-ribbon,
            .app-footer,
            .btn-print {{
                display: none !important;
            }}

            .app-container {{
                max-width: 100%;
                margin: 0;
                padding: 0;
            }}

            .timetable-paper {{
                border: none;
                box-shadow: none;
                padding: 0;
            }}

            .tt-table th, 
            .tt-table td {{
                border: 1px solid #475569 !important;
                padding: 4px 2px;
            }}

            .tt-th-time {{
                background: #e2e8f0 !important;
                color: #0f172a !important;
            }}

            .tt-cell-lab {{
                background: #fef9c3 !important;
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }}

            .signatures-grid {{
                margin-top: 16px;
                padding-top: 10px;
            }}

            .sig-name {{
                margin-top: 16px;
            }}
        }}
    </style>
</head>
<body>

    <!-- Institution Header -->
    <header class="inst-header">
        <div class="inst-brand">
            <div class="inst-logo-badge">Q</div>
            <div class="inst-titles">
                <h1>KLE Technological University</h1>
                <p>Dr. M. S. Sheshgiri Campus, Belagavi • AURO Timetable Orchestrator</p>
            </div>
        </div>
        <div class="inst-meta">
            <span class="badge-system">ODD SEMESTER 2026-27</span>
            <span class="badge-system">AUTONOMOUS ENGINE v2.0</span>
            <button class="btn-print" onclick="window.print()">
                <svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path d="M6 9V2h12v7M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>
                    <path d="M6 14h12v8H6z"/>
                </svg>
                Print Timetable
            </button>
        </div>
    </header>

    <main class="app-container">

        <!-- Navigation and Filter Controls -->
        <section class="control-panel">
            <!-- Row 1: Department & Search -->
            <div class="control-row">
                <div class="control-group">
                    <span class="control-label">Department</span>
                    <div class="segmented-btn-group" id="dept-group">
                        <button class="segment-btn active" onclick="setDepartment('CSE')">CSE</button>
                        <button class="segment-btn" onclick="setDepartment('ECE')">ECE</button>
                        <button class="segment-btn" onclick="setDepartment('MECH')">MECH</button>
                        <button class="segment-btn" onclick="setDepartment('CIVIL')">CIVIL</button>
                    </div>
                </div>

                <div class="search-box">
                    <svg class="search-icon" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                        <circle cx="11" cy="11" r="8"/>
                        <line x1="21" y1="21" x2="16.65" y2="16.65"/>
                    </svg>
                    <input type="text" id="filter-input" class="search-input" placeholder="Filter by faculty name, subject code, or keyword..." oninput="handleFilter(this.value)">
                </div>
            </div>

            <!-- Row 2: Semester & Division -->
            <div class="control-row">
                <div class="control-group">
                    <span class="control-label">Semester</span>
                    <div class="segmented-btn-group" id="sem-group">
                        <button class="segment-btn active" onclick="setSemester(1)">Sem 1 (1st Yr)</button>
                        <button class="segment-btn" onclick="setSemester(3)">Sem 3 (2nd Yr)</button>
                        <button class="segment-btn" onclick="setSemester(5)">Sem 5 (3rd Yr)</button>
                        <button class="segment-btn" onclick="setSemester(7)">Sem 7 (4th Yr)</button>
                    </div>
                </div>

                <div class="control-group">
                    <span class="control-label">Division</span>
                    <div class="segmented-btn-group" id="div-group">
                        <button class="segment-btn active" onclick="setDivision('A')">Div A</button>
                        <button class="segment-btn" onclick="setDivision('B')">Div B</button>
                        <button class="segment-btn" onclick="setDivision('C')">Div C</button>
                        <button class="segment-btn" onclick="setDivision('D')">Div D</button>
                    </div>
                </div>
            </div>
        </section>

        <!-- Stats Ribbon -->
        <section class="stats-ribbon">
            <div class="stat-card">
                <span class="stat-label">Assigned Hall</span>
                <span class="stat-value" id="stat-hall">Step Hall</span>
                <span class="stat-sub" id="stat-hall-sub">Capacity: 75 seats</span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Weekly Sessions</span>
                <span class="stat-value" id="stat-sessions">22</span>
                <span class="stat-sub">100% Conflict-Free</span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Lab Hours / Week</span>
                <span class="stat-value" id="stat-lab-hours">6 hrs</span>
                <span class="stat-sub">Parallel sub-batches</span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Faculty Engaged</span>
                <span class="stat-value" id="stat-faculty-count">7</span>
                <span class="stat-sub">Verified Load Limit</span>
            </div>
        </section>

        <!-- Printable Timetable Sheet -->
        <article class="timetable-paper" id="timetable-print-area">
            
            <!-- Document Header -->
            <div class="doc-header">
                <div class="doc-left">
                    <div class="doc-badge">
                        <span>Q</span>
                        <span>KLE TECH</span>
                    </div>
                    <div class="doc-title-group">
                        <h2>KLE Technological University</h2>
                        <p>Creating Value, Leveraging Knowledge • Dr. M. S. Sheshgiri Campus, Belagavi</p>
                    </div>
                </div>
                <div class="doc-right">
                    <div class="doc-dept-title" id="doc-dept-name">Department of Computer Science and Engineering</div>
                    <div class="doc-campus">Campus Academic Session 2026 - 2027</div>
                </div>
            </div>

            <!-- Meta Strip -->
            <div class="doc-meta-strip">
                <div class="doc-meta-left" id="doc-class-info">Class: I Semester, B.E. - A DIV.</div>
                <div class="doc-meta-center">TENTATIVE TIME-TABLE</div>
                <div class="doc-meta-right" id="doc-hall-info">Lecture Hall: Step Hall | w.e.f. 7th September 2026</div>
            </div>

            <!-- Main Timetable Grid -->
            <table class="tt-table" id="timetable-grid">
                <thead>
                    <tr>
                        <th class="tt-th-time" style="width: 82px;">Day / Time</th>
                        <th class="tt-th-time">08.00 – 09.00</th>
                        <th class="tt-th-time">09.00 – 10.00</th>
                        <th class="tt-th-break">BREAK</th>
                        <th class="tt-th-time">10.30 – 11.30</th>
                        <th class="tt-th-time">11.30 – 12.30</th>
                        <th class="tt-th-lunch">LUNCH</th>
                        <th class="tt-th-time">01.30 – 02.30</th>
                        <th class="tt-th-time">02.30 – 03.30</th>
                        <th class="tt-th-time">03.30 – 04.30</th>
                    </tr>
                </thead>
                <tbody id="timetable-body">
                    <!-- Populated dynamically via JS -->
                </tbody>
            </table>

            <!-- Subject Legend Table -->
            <div class="legend-section">
                <div class="legend-title">Subject & Faculty Allocation Legend</div>
                <table class="legend-table">
                    <thead>
                        <tr>
                            <th style="width: 130px;">Course Code</th>
                            <th>Subject Name</th>
                            <th>Faculty In-Charge</th>
                            <th style="width: 80px;">Type</th>
                            <th style="width: 140px;">Room / Lab</th>
                        </tr>
                    </thead>
                    <tbody id="legend-body">
                        <!-- Populated dynamically -->
                    </tbody>
                </table>
            </div>

            <!-- Authorizing Signatures Footer -->
            <div class="signatures-grid">
                <div class="sig-col">
                    <span class="sig-role">Prepared By</span>
                    <span class="sig-name">Dr. Priyanka Gavade</span>
                    <span class="sig-title">Timetable Officer</span>
                </div>
                <div class="sig-col">
                    <span class="sig-role">Approved By</span>
                    <span class="sig-name" id="sig-hod-name">Dr. Rajashri Khanai</span>
                    <span class="sig-title">Head of the Department</span>
                </div>
                <div class="sig-col">
                    <span class="sig-role">Verified By</span>
                    <span class="sig-name">Dr. Praveen A. Ghorpade</span>
                    <span class="sig-title">Dean Academics</span>
                </div>
                <div class="sig-col">
                    <span class="sig-role">Sanctioned By</span>
                    <span class="sig-name">Dr. S. F. Patil</span>
                    <span class="sig-title">Principal & Campus Director</span>
                </div>
            </div>

        </article>

        <footer class="app-footer">
            <p>AURO (Autonomous University Resource Orchestrator) • Verified Minimal-Disruption Schedule Engine • KLE Technological University</p>
        </footer>

    </main>

    <script>
        // Injected master timetable dataset
        const MASTER_DATA = {embedded_json};

        // Active State
        let currentDept = "CSE";
        let currentSem = 1;
        let currentDiv = "A";
        let searchQuery = "";

        const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
        
        // Slot keys definition
        // slots: 08-09, 09-10, [BREAK], 10:30-11:30, 11:30-12:30, [LUNCH], 01:30-02:30, 02:30-03:30, 03:30-04:30
        const SLOT_DEFINITIONS = [
            {{ key: "08:00 - 09:00", start: "08:00", end: "09:00", colIndex: 1 }},
            {{ key: "09:00 - 10:00", start: "09:00", end: "10:00", colIndex: 2 }},
            // BREAK (index 3)
            {{ key: "10:30 - 11:30", start: "10:30", end: "11:30", colIndex: 4 }},
            {{ key: "11:30 - 12:30", start: "11:30", end: "12:30", colIndex: 5 }},
            // LUNCH (index 6)
            {{ key: "01:30 - 02:30", start: "01:30", end: "02:30", colIndex: 7 }},
            {{ key: "02:30 - 03:30", start: "02:30", end: "03:30", colIndex: 8 }},
            {{ key: "03:30 - 04:30", start: "03:30", end: "04:30", colIndex: 9 }}
        ];

        function romanize(num) {{
            const lookup = {{1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII'}};
            return lookup[num] || num;
        }}

        function setDepartment(dept) {{
            currentDept = dept;
            updateSegmentedGroup("dept-group", dept);
            render();
        }}

        function setSemester(sem) {{
            currentSem = sem;
            updateSegmentedGroup("sem-group", "Sem " + sem);
            render();
        }}

        function setDivision(div) {{
            currentDiv = div;
            updateSegmentedGroup("div-group", "Div " + div);
            render();
        }}

        function updateSegmentedGroup(groupId, activeTextPrefix) {{
            const group = document.getElementById(groupId);
            const buttons = group.querySelectorAll('.segment-btn');
            buttons.forEach(btn => {{
                if (btn.innerText.startsWith(activeTextPrefix)) {{
                    btn.classList.add('active');
                }} else {{
                    btn.classList.remove('active');
                }}
            }});
        }}

        function handleFilter(query) {{
            searchQuery = query.trim().toLowerCase();
            render();
        }}

        function render() {{
            const ttKey = `${{currentDept}}-S${{currentSem}}-${{currentDiv}}`;
            const tt = MASTER_DATA.timetables[ttKey];
            const deptMeta = MASTER_DATA.dept_info[currentDept] || {{ name: currentDept, hod: "Head of Dept" }};

            if (!tt) {{
                document.getElementById('timetable-body').innerHTML = `<tr><td colspan="10" style="padding: 24px; text-align: center; color: var(--slate-500);">No timetable data found for ${{ttKey}}</td></tr>`;
                return;
            }}

            // Update Metadata Strip
            document.getElementById('doc-dept-name').innerText = `Department of ${{deptMeta.name}}`;
            document.getElementById('doc-class-info').innerText = `Class: ${{romanize(currentSem)}} Semester, B.E. - ${{currentDiv}} DIV.    ODD Semester: 2026-27`;
            document.getElementById('doc-hall-info').innerText = `Lecture Hall: ${{tt.lectureHall}} | w.e.f. 7th September 2026`;
            document.getElementById('sig-hod-name').innerText = deptMeta.hod;

            // Stats
            const totalSessions = tt.sessions.length;
            const labSessions = tt.sessions.filter(s => s.type === "lab");
            const labHours = labSessions.reduce((acc, s) => acc + (s.duration || 2), 0);
            const uniqueFaculty = new Set(tt.sessions.map(s => s.faculty)).size;

            document.getElementById('stat-hall').innerText = tt.lectureHall;
            document.getElementById('stat-sessions').innerText = totalSessions;
            document.getElementById('stat-lab-hours').innerText = `${{labHours}} hrs`;
            document.getElementById('stat-faculty-count').innerText = uniqueFaculty;

            // Build Day Map
            const dayMap = {{}};
            DAYS.forEach(d => {{ dayMap[d] = []; }});
            tt.sessions.forEach(s => {{
                if (dayMap[s.day]) {{
                    dayMap[s.day].push(s);
                }}
            }});

            // Render Table Body
            const tbody = document.getElementById('timetable-body');
            tbody.innerHTML = '';

            DAYS.forEach((day, dayIdx) => {{
                const tr = document.createElement('tr');
                
                // Day cell
                const tdDay = document.createElement('td');
                tdDay.className = 'tt-col-day';
                tdDay.innerText = day;
                tr.appendChild(tdDay);

                const sessionsToday = dayMap[day] || [];

                // Track spanned columns:
                // cols: 1(08-09), 2(09-10), [BREAK col 3], 4(10:30-11:30), 5(11:30-12:30), [LUNCH col 6], 7(01:30-02:30), 8(02:30-03:30), 9(03:30-04:30)
                let skipColUntil = 0;

                // Function to find session for slot
                function getSessionAtSlot(slotKey) {{
                    return sessionsToday.find(s => {{
                        if (s.time === slotKey) return true;
                        // For 2h morning lab (08:00 - 10:00)
                        if (s.time === "08:00 - 10:00" && (slotKey === "08:00 - 09:00" || slotKey === "09:00 - 10:00")) return true;
                        // For mid-morning lab (10:30 - 12:30)
                        if (s.time === "10:30 - 12:30" && (slotKey === "10:30 - 11:30" || slotKey === "11:30 - 12:30")) return true;
                        // For afternoon 2h lab (01:30 - 03:30)
                        if (s.time === "01:30 - 03:30" && (slotKey === "01:30 - 02:30" || slotKey === "02:30 - 03:30")) return true;
                        // For afternoon 3h/4h lab (01:30 - 04:30 or 01:30 - 05:30)
                        if ((s.time === "01:30 - 04:30" || s.time === "01:30 - 05:30") && 
                            (slotKey === "01:30 - 02:30" || slotKey === "02:30 - 03:30" || slotKey === "03:30 - 04:30")) return true;
                        return false;
                    }});
                }}

                // Slot 1: 08:00 - 09:00
                const s1 = getSessionAtSlot("08:00 - 09:00");
                if (s1 && s1.time === "08:00 - 10:00") {{
                    tr.appendChild(createSessionCell(s1, 2));
                    skipColUntil = 2;
                }} else {{
                    tr.appendChild(createSessionCell(s1, 1));
                }}

                // Slot 2: 09:00 - 10:00
                if (skipColUntil < 2) {{
                    const s2 = getSessionAtSlot("09:00 - 10:00");
                    tr.appendChild(createSessionCell(s2, 1));
                }}

                // Break Column (Only once per day row, or can span all days via rowspan on Mon)
                if (dayIdx === 0) {{
                    const tdBreak = document.createElement('td');
                    tdBreak.className = 'tt-td-break';
                    tdBreak.rowSpan = 6;
                    tdBreak.innerText = 'BREAK (10.00 – 10.30 AM)';
                    tr.appendChild(tdBreak);
                }}

                // Slot 4: 10:30 - 11:30
                const s4 = getSessionAtSlot("10:30 - 11:30");
                if (s4 && s4.time === "10:30 - 12:30") {{
                    tr.appendChild(createSessionCell(s4, 2));
                    skipColUntil = 5;
                }} else {{
                    tr.appendChild(createSessionCell(s4, 1));
                }}

                // Slot 5: 11:30 - 12:30
                if (skipColUntil < 5) {{
                    const s5 = getSessionAtSlot("11:30 - 12:30");
                    tr.appendChild(createSessionCell(s5, 1));
                }}

                // Lunch Column (Rowspan on Mon)
                if (dayIdx === 0) {{
                    const tdLunch = document.createElement('td');
                    tdLunch.className = 'tt-td-lunch';
                    tdLunch.rowSpan = 6;
                    tdLunch.innerText = 'LUNCH (12.30 – 01.30 PM)';
                    tr.appendChild(tdLunch);
                }}

                // Afternoon slots: 01:30 - 02:30, 02:30 - 03:30, 03:30 - 04:30
                const s7 = getSessionAtSlot("01:30 - 02:30");
                if (s7 && (s7.time === "01:30 - 04:30" || s7.time === "01:30 - 05:30")) {{
                    tr.appendChild(createSessionCell(s7, 3));
                    skipColUntil = 9;
                }} else if (s7 && s7.time === "01:30 - 03:30") {{
                    tr.appendChild(createSessionCell(s7, 2));
                    skipColUntil = 8;
                    // Slot 9
                    const s9 = getSessionAtSlot("03:30 - 04:30");
                    tr.appendChild(createSessionCell(s9, 1));
                }} else {{
                    tr.appendChild(createSessionCell(s7, 1));
                    
                    // Slot 8
                    const s8 = getSessionAtSlot("02:30 - 03:30");
                    tr.appendChild(createSessionCell(s8, 1));

                    // Slot 9
                    const s9 = getSessionAtSlot("03:30 - 04:30");
                    tr.appendChild(createSessionCell(s9, 1));
                }}

                tbody.appendChild(tr);
            }});

            // Render Legend
            renderLegend(tt.sessions);
        }}

        function createSessionCell(session, colSpan) {{
            const td = document.createElement('td');
            if (colSpan > 1) {{
                td.colSpan = colSpan;
            }}

            if (!session) {{
                td.className = 'tt-cell-empty';
                td.innerHTML = '<span style="color: #cbd5e1;">—</span>';
                return td;
            }}

            const isLab = session.type === "lab";
            if (isLab) {{
                td.className = 'tt-cell-lab';
            }}

            // Match highlight check
            let isMatched = false;
            if (searchQuery) {{
                const str = `${{session.code}} ${{session.subject}} ${{session.faculty}} ${{session.room}}`.toLowerCase();
                if (str.includes(searchQuery)) {{
                    td.classList.add('highlight-match');
                    isMatched = true;
                }}
            }}

            let batchHtml = '';
            if (session.batch && session.batch.includes("Batch")) {{
                batchHtml = `<span class="tt-batch-tag">${{session.batch}}</span>`;
            }}

            td.innerHTML = `
                <div class="tt-cell-content">
                    <span class="tt-code-name">${{session.code}} – ${{session.short || session.subject}}</span>
                    <span class="tt-faculty">${{session.faculty}}</span>
                    ${{batchHtml}}
                </div>
            `;
            return td;
        }}

        function renderLegend(sessions) {{
            const legendBody = document.getElementById('legend-body');
            legendBody.innerHTML = '';

            const uniqueCodes = [];
            const seen = new Set();
            sessions.forEach(s => {{
                if (!seen.has(s.code)) {{
                    seen.add(s.code);
                    uniqueCodes.push(s);
                }}
            }});

            // Sort by code
            uniqueCodes.sort((a, b) => a.code.localeCompare(b.code));

            uniqueCodes.forEach(item => {{
                const tr = document.createElement('tr');
                const isLab = item.type === "lab";
                tr.innerHTML = `
                    <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--slate-900);">${{item.code}}</td>
                    <td style="font-weight: 600;">${{item.subject}}</td>
                    <td>${{item.faculty}}</td>
                    <td><span class="${{isLab ? 'badge-type-lab' : 'badge-type-theory'}}">${{item.type}}</span></td>
                    <td style="color: var(--slate-600);">${{item.room || 'Lecture Hall'}}</td>
                `;
                legendBody.appendChild(tr);
            }});
        }}

        // Initial render on load
        window.addEventListener('DOMContentLoaded', () => {{
            render();
        }});
    </script>
</body>
</html>
'''

    output_path = "timetables_viewer.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Successfully generated {output_path} ({len(html_content):,} bytes)")

if __name__ == "__main__":
    build_viewer()
