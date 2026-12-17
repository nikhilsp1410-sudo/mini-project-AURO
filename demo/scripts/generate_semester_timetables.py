"""
AURO Timetable Generator — Semester-wise, KLE Tech format.

Generates realistic university timetables modeled after KLE Technological University:
- 4 departments: CSE, ECE, MECH, CIVIL
- 4 years × 4 divisions (A, B, C, D) per department
- Semester-wise (ODD semester: 1, 3, 5, 7)
- Time structure:
    Morning: 08:00-09:00, 09:00-10:00  (30-min break)  10:30-11:30, 11:30-12:30
    LUNCH: 12:30-01:30 (1 hour)
    Afternoon: 01:30-02:30, 02:30-03:30, 03:30-04:30
- Labs: 2-4 hours continuous blocks
- Theory classes: 1 hour each
- Batch splits for labs: Batch 1 (Roll 1-60), Batch 2 (Roll 61-120)
"""

import json, os, uuid, copy
from datetime import datetime

# ─────────────────────────── TIME SLOT DEFINITIONS ───────────────────────────
THEORY_SLOTS = [
    {"id": "S1", "time": "08:00 - 09:00", "start": "08:00", "end": "09:00", "duration": 1},
    {"id": "S2", "time": "09:00 - 10:00", "start": "09:00", "end": "10:00", "duration": 1},
    # 30-min break 10:00-10:30
    {"id": "S3", "time": "10:30 - 11:30", "start": "10:30", "end": "11:30", "duration": 1},
    {"id": "S4", "time": "11:30 - 12:30", "start": "11:30", "end": "12:30", "duration": 1},
    # LUNCH 12:30-13:30 (1 hour)
    {"id": "S5", "time": "01:30 - 02:30", "start": "13:30", "end": "14:30", "duration": 1},
    {"id": "S6", "time": "02:30 - 03:30", "start": "14:30", "end": "15:30", "duration": 1},
    {"id": "S7", "time": "03:30 - 04:30", "start": "15:30", "end": "16:30", "duration": 1},
]

LAB_BLOCKS = {
    "morning_2h": {"time": "08:00 - 10:00", "start": "08:00", "end": "10:00", "duration": 2, "slots": ["S1","S2"]},
    "morning_full_2h": {"time": "10:30 - 12:30", "start": "10:30", "end": "12:30", "duration": 2, "slots": ["S3","S4"]},
    "afternoon_2h": {"time": "01:30 - 03:30", "start": "13:30", "end": "15:30", "duration": 2, "slots": ["S5","S6"]},
    "afternoon_3h": {"time": "01:30 - 04:30", "start": "13:30", "end": "16:30", "duration": 3, "slots": ["S5","S6","S7"]},
    "afternoon_4h": {"time": "01:30 - 05:30", "start": "13:30", "end": "17:30", "duration": 4, "slots": ["S5","S6","S7","S7+"]},
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# ─────────────────────────── DEPARTMENTS ───────────────────────────
DEPARTMENTS = {
    "CSE": {
        "name": "Computer Science and Engineering",
        "code": "CSE",
        "building": "CS Block",
        "lecture_halls": {
            "A": "Step Hall", "B": "MB204", "C": "MB208", "D": "AI Room"
        },
        "labs": ["CS Lab 1", "CS Lab 2", "CS Lab 3", "CS Lab 4", "AI Lab", "Project Lab", "Network Lab"],
    },
    "ECE": {
        "name": "Electronics and Communication Engineering",
        "code": "ECE",
        "building": "EC Block",
        "lecture_halls": {
            "A": "EC-101", "B": "EC-102", "C": "EC-201", "D": "EC-202"
        },
        "labs": ["ECE Lab 1", "ECE Lab 2", "ECE Lab 3", "VLSI Lab", "Communication Lab", "IoT Lab", "Embedded Lab"],
    },
    "MECH": {
        "name": "Mechanical Engineering",
        "code": "MECH",
        "building": "ME Block",
        "lecture_halls": {
            "A": "ME-101", "B": "ME-102", "C": "ME-201", "D": "ME-202"
        },
        "labs": ["Workshop", "CAD Lab", "Thermal Lab", "Fluid Lab", "Manufacturing Lab", "CNC Lab", "Material Testing Lab"],
    },
    "CIVIL": {
        "name": "Civil Engineering",
        "code": "CIVIL",
        "building": "CV Block",
        "lecture_halls": {
            "A": "CV-101", "B": "CV-102", "C": "CV-201", "D": "CV-202"
        },
        "labs": ["Survey Lab", "Concrete Lab", "Soil Mechanics Lab", "Environmental Lab", "CAD Lab", "GIS Lab", "Hydraulics Lab"],
    },
}

# ─────────────────────────── CURRICULUM PER SEMESTER ───────────────────────────
# Modeled after KLE Tech CSE, ECE, MECH, CIVIL curricula

CURRICULUM = {
    "CSE": {
        1: {  # Sem 1
            "subjects": [
                {"code": "22MAT101", "name": "Engineering Mathematics I", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "22PHY102", "name": "Engineering Physics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CHE103", "name": "Engineering Chemistry", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CSC104", "name": "Problem Solving using C", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22ELE105", "name": "Basic Electrical Engineering", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22PHYL106", "name": "Physics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "22CSCL107", "name": "C Programming Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA101", "name": "Constitution of India", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Ramesh Kumar", "Dr. Anita Sharma", "Dr. Vijay Patil", "Prof. Sneha Joshi",
                "Dr. Pradeep Rao", "Prof. Meera Desai", "Dr. Suresh Nair", "Prof. Kavitha Menon",
            ]
        },
        3: {  # Sem 3
            "subjects": [
                {"code": "24MAT301", "name": "Discrete Mathematics", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "24CSC302", "name": "Data Structures", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CSC303", "name": "Computer Organization", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CSC304", "name": "Object Oriented Programming", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CSC305", "name": "Digital Logic Design", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CSCL306", "name": "Data Structures Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "24CSCL307", "name": "OOP Lab (Java)", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA203", "name": "Professional Ethics", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Anil Hegde", "Dr. Pooja Kulkarni", "Prof. Ravi Shankar", "Dr. Deepa Bhat",
                "Prof. Mahesh Gowda", "Dr. Swathi Reddy", "Prof. Kiran Jain", "Dr. Nandini Rao",
            ]
        },
        5: {  # Sem 5 (from KLE Tech images)
            "subjects": [
                {"code": "25ECSC304", "name": "Cryptography & N/W Security", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "CNS"},
                {"code": "26ECSC312", "name": "Wireless and Mobile Networks", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "WMN"},
                {"code": "26ECSC313", "name": "Microcontroller & Embd Systems", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "MCES"},
                {"code": "25ECSC309", "name": "Deep Learning", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "DL"},
                {"code": "25ECSE347", "name": "Cyber Security", "type": "theory", "credits": 3, "hrs_per_week": 2, "short": "CS"},
                {"code": "25ECSW301", "name": "Mini Project", "type": "theory", "credits": 2, "hrs_per_week": 2, "short": "MP"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "26ECSE346", "name": "AI Assisted Soft. Dev.", "type": "lab", "credits": 2, "hrs_per_week": 4, "short": "AISD"},
                {"code": "26ECSP309", "name": "Deep Learning Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "DL Lab"},
                {"code": "25ECSE347L", "name": "Cyber Security Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "CS Lab"},
            ],
            "faculty_pool": [
                "Dr. Salma Shahapur", "Dr. Ryan Dias", "Amey Muchandi", "U. V. Somanatti",
                "Dr. Rajashri Khanai", "Dr. Santosh Pattar", "Sushmita P", "Priyanka Patil",
                "Supriya Belkar", "Dr. Niranjan Muchandi", "Neha Nimbalkar", "Tabassum J",
                "Madhurani S", "Dr. Prema T. A.", "Akshata P", "Ashwini B",
            ]
        },
        7: {  # Sem 7
            "subjects": [
                {"code": "26ECAC301", "name": "Cloud Computing", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "CC"},
                {"code": "26ECAC302", "name": "Deep Learning", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "DL"},
                {"code": "26ECAC304", "name": "Parallel and GPU Computing", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "PGPUC"},
                {"code": "26ECAC305", "name": "Cryptography & Network Security", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "CNS"},
                {"code": "26ECSE346", "name": "AI Assisted Soft. Dev.", "type": "lab", "credits": 2, "hrs_per_week": 2, "short": "AISSD"},
                {"code": "22ECAW301", "name": "Mini Project", "type": "theory", "credits": 4, "hrs_per_week": 2, "short": "MP"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "26ECAC302L", "name": "Deep Learning Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "DL Lab"},
                {"code": "26ECAC301L", "name": "Cloud Computing Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "CC Lab"},
            ],
            "faculty_pool": [
                "Madhurani S", "Dr. Prema T. A.", "Dr. Santosh Pattar", "U. V. Somanatti",
                "Amey Muchandi", "Priyanka Patil", "Dr. Salma S", "Sakshi S", "Swati S",
                "Shrigouri M", "New Staff", "Ashwini B",
            ]
        }
    },
    "ECE": {
        1: {
            "subjects": [
                {"code": "22MAT101", "name": "Engineering Mathematics I", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "22PHY102", "name": "Engineering Physics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CHE103", "name": "Engineering Chemistry", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22ECC104", "name": "Basic Electronics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CSC105", "name": "Programming in C", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22PHYL106", "name": "Physics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "22ECCL107", "name": "Basic Electronics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA101", "name": "Constitution of India", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Ashok Mangalore", "Prof. Deepika Naik", "Dr. Sunil Kamat", "Prof. Rekha Patil",
                "Dr. Girish Hegde", "Prof. Latha Shetty", "Dr. Mohan Kulkarni", "Prof. Vidya Rao",
            ]
        },
        3: {
            "subjects": [
                {"code": "24MAT301", "name": "Engineering Mathematics III", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "24ECC302", "name": "Analog Electronics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24ECC303", "name": "Network Analysis", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24ECC304", "name": "Signals and Systems", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24ECC305", "name": "Digital Electronics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24ECCL306", "name": "Analog Electronics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "24ECCL307", "name": "Digital Electronics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA203", "name": "Professional Ethics", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Raghav Shetty", "Prof. Anjali Deshpande", "Dr. Santosh Joshi", "Prof. Uma Hegde",
                "Dr. Prakash Naik", "Prof. Shwetha Patil", "Dr. Arun Kumar", "Prof. Divya Bhat",
            ]
        },
        5: {
            "subjects": [
                {"code": "25ECC501", "name": "VLSI Design", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "VLSI"},
                {"code": "25ECC502", "name": "Digital Communication", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "DC"},
                {"code": "25ECC503", "name": "Control Systems", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "CS"},
                {"code": "25ECC504", "name": "Microprocessors & MC", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "MP&MC"},
                {"code": "25ECC505", "name": "Embedded Systems", "type": "theory", "credits": 3, "hrs_per_week": 2, "short": "ES"},
                {"code": "25ECCW301", "name": "Mini Project", "type": "theory", "credits": 2, "hrs_per_week": 2, "short": "MP"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "25ECCL506", "name": "VLSI Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "VLSI Lab"},
                {"code": "25ECCL507", "name": "Communication Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Comm Lab"},
                {"code": "25ECCL508", "name": "Embedded Systems Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "ES Lab"},
            ],
            "faculty_pool": [
                "Dr. Vikas Deshmukh", "Prof. Anitha M", "Dr. Prashant Kulkarni", "Prof. Rashmi Shetty",
                "Dr. Naveen Patil", "Prof. Sangeetha Rao", "Dr. Mahesh Hegde", "Prof. Kavya Joshi",
                "Dr. Siddharth N", "Prof. Deepa Kulkarni", "Dr. Ramya B", "Prof. Sachin Pattar",
            ]
        },
        7: {
            "subjects": [
                {"code": "27ECC701", "name": "Wireless Communication", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "WC"},
                {"code": "27ECC702", "name": "Optical Communication", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "OC"},
                {"code": "27ECC703", "name": "IoT Architecture", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "IoT"},
                {"code": "27ECC704", "name": "Antenna & Wave Propagation", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "AWP"},
                {"code": "27ECCW701", "name": "Major Project Phase I", "type": "theory", "credits": 4, "hrs_per_week": 2, "short": "Project"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "27ECCL705", "name": "Wireless Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "WC Lab"},
                {"code": "27ECCL706", "name": "IoT Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "IoT Lab"},
            ],
            "faculty_pool": [
                "Dr. Vikas Deshmukh", "Prof. Anitha M", "Dr. Prashant K", "Prof. Rashmi S",
                "Dr. Naveen P", "Prof. Sangeetha R", "Dr. Siddharth N", "Prof. Deepa K",
            ]
        }
    },
    "MECH": {
        1: {
            "subjects": [
                {"code": "22MAT101", "name": "Engineering Mathematics I", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "22PHY102", "name": "Engineering Physics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CHE103", "name": "Engineering Chemistry", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22MEC104", "name": "Elements of Mech. Engg.", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CIV105", "name": "Engineering Mechanics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22PHYL106", "name": "Physics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "22MECL107", "name": "Workshop Practice", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA101", "name": "Constitution of India", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Rajan Nair", "Prof. Shilpa Rao", "Dr. Mahendra Joshi", "Prof. Nandita Kulkarni",
                "Dr. Suresh Patil", "Prof. Rashmi Hegde", "Dr. Vinod Shetty", "Prof. Asha Desai",
            ]
        },
        3: {
            "subjects": [
                {"code": "24MAT301", "name": "Engineering Mathematics III", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "24MEC302", "name": "Thermodynamics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24MEC303", "name": "Strength of Materials", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24MEC304", "name": "Manufacturing Process I", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24MEC305", "name": "Fluid Mechanics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24MECL306", "name": "Metallurgy Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "24MECL307", "name": "Machine Drawing", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA203", "name": "Professional Ethics", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Raghunath M", "Prof. Savita H", "Dr. Basavaraj K", "Prof. Suma Patil",
                "Dr. Girish Kumar", "Prof. Mamata R", "Dr. Deepak S", "Prof. Pankaj Shet",
            ]
        },
        5: {
            "subjects": [
                {"code": "25MEC501", "name": "Heat Transfer", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "HT"},
                {"code": "25MEC502", "name": "Design of Machine Elements I", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "DME-I"},
                {"code": "25MEC503", "name": "Manufacturing Process II", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "MP-II"},
                {"code": "25MEC504", "name": "Theory of Machines", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "ToM"},
                {"code": "25MEC505", "name": "Turbo Machinery", "type": "theory", "credits": 3, "hrs_per_week": 2, "short": "TM"},
                {"code": "25MECW301", "name": "Mini Project", "type": "theory", "credits": 2, "hrs_per_week": 2, "short": "MP"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "25MECL506", "name": "Heat Transfer Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "HT Lab"},
                {"code": "25MECL507", "name": "Manufacturing Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Mfg Lab"},
                {"code": "25MECL508", "name": "CAD/CAM Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "CAD Lab"},
            ],
            "faculty_pool": [
                "Dr. Rajan N", "Prof. Shilpa R", "Dr. Mahendra J", "Prof. Nandita K",
                "Dr. Suresh P", "Prof. Rashmi H", "Dr. Vinod S", "Prof. Asha D",
                "Dr. Basavaraj K", "Prof. Girish K", "Dr. Deepak S", "Prof. Ajay M",
            ]
        },
        7: {
            "subjects": [
                {"code": "27MEC701", "name": "Finite Element Methods", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "FEM"},
                {"code": "27MEC702", "name": "Operations Research", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "OR"},
                {"code": "27MEC703", "name": "Automobile Engineering", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "AE"},
                {"code": "27MEC704", "name": "Refrigeration & AC", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "RAC"},
                {"code": "27MECW701", "name": "Major Project Phase I", "type": "theory", "credits": 4, "hrs_per_week": 2, "short": "Project"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "27MECL705", "name": "FEM Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "FEM Lab"},
                {"code": "27MECL706", "name": "CNC Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "CNC Lab"},
            ],
            "faculty_pool": [
                "Dr. Rajan N", "Prof. Shilpa R", "Dr. Mahendra J", "Prof. Nandita K",
                "Dr. Suresh P", "Prof. Rashmi H", "Dr. Vinod S", "Prof. Ajay M",
            ]
        }
    },
    "CIVIL": {
        1: {
            "subjects": [
                {"code": "22MAT101", "name": "Engineering Mathematics I", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "22PHY102", "name": "Engineering Physics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CHE103", "name": "Engineering Chemistry", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CIV104", "name": "Engineering Graphics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22CIV105", "name": "Engineering Mechanics", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "22PHYL106", "name": "Physics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "22CIVL107", "name": "Surveying Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA101", "name": "Constitution of India", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Ajay Kulkarni", "Prof. Priya Shetty", "Dr. Chandrashekhar R", "Prof. Deepti Naik",
                "Dr. Harish Patil", "Prof. Renuka Bhat", "Dr. Sanjay Hegde", "Prof. Tanuja Desai",
            ]
        },
        3: {
            "subjects": [
                {"code": "24MAT301", "name": "Engineering Mathematics III", "type": "theory", "credits": 4, "hrs_per_week": 4},
                {"code": "24CIV302", "name": "Structural Analysis I", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CIV303", "name": "Concrete Technology", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CIV304", "name": "Geotechnical Engineering I", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CIV305", "name": "Water Supply Engineering", "type": "theory", "credits": 3, "hrs_per_week": 3},
                {"code": "24CIVL306", "name": "Concrete Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "24CIVL307", "name": "Soil Mechanics Lab", "type": "lab", "credits": 1, "hrs_per_week": 2},
                {"code": "23EHSA203", "name": "Professional Ethics", "type": "theory", "credits": 1, "hrs_per_week": 1},
            ],
            "faculty_pool": [
                "Dr. Ajay K", "Prof. Priya S", "Dr. Chandrashekhar R", "Prof. Deepti N",
                "Dr. Harish P", "Prof. Renuka B", "Dr. Sanjay H", "Prof. Tanuja D",
            ]
        },
        5: {
            "subjects": [
                {"code": "25CIV501", "name": "Design of RC Structures", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "RCC"},
                {"code": "25CIV502", "name": "Geotechnical Engineering II", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "Geotech"},
                {"code": "25CIV503", "name": "Hydrology & Irrigation", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "H&I"},
                {"code": "25CIV504", "name": "Transportation Engineering I", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "TE-I"},
                {"code": "25CIV505", "name": "Environmental Engineering", "type": "theory", "credits": 3, "hrs_per_week": 2, "short": "EE"},
                {"code": "25CIVW301", "name": "Mini Project", "type": "theory", "credits": 2, "hrs_per_week": 2, "short": "MP"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "25CIVL506", "name": "Soil Mechanics Lab II", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Soil Lab"},
                {"code": "25CIVL507", "name": "Highway Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Highway Lab"},
                {"code": "25CIVL508", "name": "Environmental Engg Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Env Lab"},
            ],
            "faculty_pool": [
                "Dr. Ajay K", "Prof. Priya S", "Dr. Chandrashekhar R", "Prof. Deepti N",
                "Dr. Harish P", "Prof. Renuka B", "Dr. Sanjay H", "Prof. Tanuja D",
                "Dr. Raghavendra M", "Prof. Suma J", "Dr. Mahantesh K", "Prof. Laxmi B",
            ]
        },
        7: {
            "subjects": [
                {"code": "27CIV701", "name": "Advanced Structural Design", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "ASD"},
                {"code": "27CIV702", "name": "Construction Management", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "CM"},
                {"code": "27CIV703", "name": "Foundation Engineering", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "FE"},
                {"code": "27CIV704", "name": "Remote Sensing & GIS", "type": "theory", "credits": 3, "hrs_per_week": 3, "short": "RS&GIS"},
                {"code": "27CIVW701", "name": "Major Project Phase I", "type": "theory", "credits": 4, "hrs_per_week": 2, "short": "Project"},
                {"code": "23EHSA303", "name": "ATAR", "type": "theory", "credits": 1, "hrs_per_week": 1, "short": "ATAR"},
                {"code": "27CIVL705", "name": "GIS Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "GIS Lab"},
                {"code": "27CIVL706", "name": "Estimation Lab", "type": "lab", "credits": 1, "hrs_per_week": 2, "short": "Est Lab"},
            ],
            "faculty_pool": [
                "Dr. Ajay K", "Prof. Priya S", "Dr. Chandrashekhar R", "Prof. Deepti N",
                "Dr. Harish P", "Prof. Renuka B", "Dr. Sanjay H", "Prof. Tanuja D",
            ]
        }
    }
}

DIVISIONS = ["A", "B", "C", "D"]
YEARS = [1, 2, 3, 4]  # Year 1→Sem 1, Year 2→Sem 3, Year 3→Sem 5, Year 4→Sem 7

def year_to_odd_semester(year):
    return (year * 2) - 1

# ─────────────────────────── TIMETABLE GENERATION ───────────────────────────

def generate_division_timetable(dept_code, year, div, semester, subjects, faculty_pool, dept_info):
    """Generate a complete weekly timetable for one division."""
    import random
    random.seed(hash(f"{dept_code}-{semester}-{div}"))

    theory_subjects = [s for s in subjects if s["type"] == "theory"]
    lab_subjects = [s for s in subjects if s["type"] == "lab"]

    # Assign faculty to subjects for this division
    faculty_assignments = {}
    fac_idx = 0
    div_offset = DIVISIONS.index(div)
    shuffled_faculty = faculty_pool[div_offset:] + faculty_pool[:div_offset]

    for subj in subjects:
        faculty_assignments[subj["code"]] = shuffled_faculty[fac_idx % len(shuffled_faculty)]
        fac_idx += 1

    lecture_hall = dept_info["lecture_halls"][div]
    building = dept_info["building"]
    labs_available = dept_info["labs"]

    sessions = []
    counter = [0]

    def make_id():
        counter[0] += 1
        return f"{dept_code}-S{semester}-{div}-{counter[0]:03d}"

    # Plan: distribute theory and labs across the week
    # Labs typically go in afternoon on specific days (Mon, Wed, Thu, Fri)
    # Saturday is lighter (fewer sessions)

    # Build a week schedule grid
    week_grid = {day: {"morning": [], "afternoon": []} for day in DAYS}

    # Schedule labs first (they need 2-4 hour continuous blocks)
    lab_days_afternoon = ["Monday", "Wednesday", "Thursday"]
    lab_days_morning = ["Tuesday", "Friday", "Saturday"]

    for li, lab in enumerate(lab_subjects):
        hrs = lab.get("hrs_per_week", 2)
        lab_room = labs_available[li % len(labs_available)]
        lab_fac = faculty_assignments[lab["code"]]

        if hrs >= 4:
            # 4-hour lab block in afternoon
            day = lab_days_afternoon[li % len(lab_days_afternoon)]
            session = {
                "assignment_id": make_id(),
                "department": dept_code,
                "semester": semester,
                "year": year,
                "division": div,
                "divisionKey": f"{dept_code} Sem {semester} Div {div}",
                "code": lab["code"],
                "subject": lab["name"],
                "short": lab.get("short", lab["code"]),
                "type": "lab",
                "faculty": lab_fac,
                "room": lab_room,
                "lectureHall": lecture_hall,
                "building": building,
                "day": day,
                "time": "01:30 - 05:30",
                "start_time": "13:30",
                "end_time": "17:30",
                "duration": 4,
                "batch": f"Batch 1 (1-60)",
                "batch_info": "Batch 1 (Roll 1 to 60)",
                "student_count": 60,
            }
            sessions.append(session)
            week_grid[day]["afternoon"].append(session)

            # Also schedule Batch 2 same day
            session2 = dict(session)
            session2["assignment_id"] = make_id()
            session2["batch"] = "Batch 2 (61-120)"
            session2["batch_info"] = "Batch 2 (Roll 61 to 120)"
            session2["room"] = labs_available[(li + 1) % len(labs_available)]
            session2["faculty"] = shuffled_faculty[(fac_idx + li + 1) % len(shuffled_faculty)]
            sessions.append(session2)

        elif hrs >= 2:
            # 2-hour lab block
            if li % 2 == 0:
                day = lab_days_afternoon[(li // 2) % len(lab_days_afternoon)]
                time_block = "01:30 - 03:30"
                start_t, end_t = "13:30", "15:30"
                period = "afternoon"
            else:
                day = lab_days_morning[li % len(lab_days_morning)]
                time_block = "08:00 - 10:00"
                start_t, end_t = "08:00", "10:00"
                period = "morning"

            session = {
                "assignment_id": make_id(),
                "department": dept_code,
                "semester": semester,
                "year": year,
                "division": div,
                "divisionKey": f"{dept_code} Sem {semester} Div {div}",
                "code": lab["code"],
                "subject": lab["name"],
                "short": lab.get("short", lab["code"]),
                "type": "lab",
                "faculty": lab_fac,
                "room": lab_room,
                "lectureHall": lecture_hall,
                "building": building,
                "day": day,
                "time": time_block,
                "start_time": start_t,
                "end_time": end_t,
                "duration": 2,
                "batch": "Full Division",
                "batch_info": f"All students (Roll 1 to 120)",
                "student_count": 120,
            }
            sessions.append(session)
            week_grid[day][period].append(session)

    # Schedule theory classes to fill remaining slots
    # Each theory subject needs hrs_per_week sessions of 1 hour each
    theory_needs = []
    for subj in theory_subjects:
        for _ in range(subj.get("hrs_per_week", 3)):
            theory_needs.append(subj)

    random.shuffle(theory_needs)

    # Available morning slots per day: S1, S2, S3, S4 (4 theory slots)
    # Available afternoon slots: S5, S6, S7 (3 theory slots)
    morning_slots_template = [
        ("08:00 - 09:00", "08:00", "09:00"),
        ("09:00 - 10:00", "09:00", "10:00"),
        ("10:30 - 11:30", "10:30", "11:30"),
        ("11:30 - 12:30", "11:30", "12:30"),
    ]
    afternoon_slots_template = [
        ("01:30 - 02:30", "13:30", "14:30"),
        ("02:30 - 03:30", "14:30", "15:30"),
        ("03:30 - 04:30", "15:30", "16:30"),
    ]

    # Track which slots are occupied
    occupied = {}  # (day, start_time) -> True
    for s in sessions:
        # Mark lab slots as occupied
        st = s["start_time"]
        dur = s["duration"]
        day = s["day"]
        # Mark individual hour slots
        if st == "13:30":
            for offset in range(dur):
                h = 13 + offset
                occupied[(day, f"{h:02d}:30")] = True
        elif st == "08:00":
            for offset in range(dur):
                h = 8 + offset
                occupied[(day, f"{h:02d}:00")] = True
        elif st == "10:30":
            for offset in range(dur):
                h = 10 + offset
                key = f"{h:02d}:30" if h == 10 else f"{h:02d}:30"
                occupied[(day, f"{10+offset}:30" if offset == 0 else f"{11+offset-1}:30")] = True

    # Fill theory into available slots
    theory_idx = 0
    for day in DAYS:
        if theory_idx >= len(theory_needs):
            break

        # Morning slots
        for slot_time, s_start, s_end in morning_slots_template:
            if theory_idx >= len(theory_needs):
                break
            if (day, s_start) in occupied:
                continue

            subj = theory_needs[theory_idx]
            session = {
                "assignment_id": make_id(),
                "department": dept_code,
                "semester": semester,
                "year": year,
                "division": div,
                "divisionKey": f"{dept_code} Sem {semester} Div {div}",
                "code": subj["code"],
                "subject": subj["name"],
                "short": subj.get("short", subj["code"]),
                "type": "theory",
                "faculty": faculty_assignments[subj["code"]],
                "room": lecture_hall,
                "lectureHall": lecture_hall,
                "building": building,
                "day": day,
                "time": slot_time,
                "start_time": s_start,
                "end_time": s_end,
                "duration": 1,
                "batch": "Full Division",
                "batch_info": "All students",
                "student_count": 120,
            }
            sessions.append(session)
            occupied[(day, s_start)] = True
            theory_idx += 1

        # Afternoon slots (if not occupied by labs)
        for slot_time, s_start, s_end in afternoon_slots_template:
            if theory_idx >= len(theory_needs):
                break
            if (day, s_start) in occupied:
                continue

            subj = theory_needs[theory_idx]
            session = {
                "assignment_id": make_id(),
                "department": dept_code,
                "semester": semester,
                "year": year,
                "division": div,
                "divisionKey": f"{dept_code} Sem {semester} Div {div}",
                "code": subj["code"],
                "subject": subj["name"],
                "short": subj.get("short", subj["code"]),
                "type": "theory",
                "faculty": faculty_assignments[subj["code"]],
                "room": lecture_hall,
                "lectureHall": lecture_hall,
                "building": building,
                "day": day,
                "time": slot_time,
                "start_time": s_start,
                "end_time": s_end,
                "duration": 1,
                "batch": "Full Division",
                "batch_info": "All students",
                "student_count": 120,
            }
            sessions.append(session)
            occupied[(day, s_start)] = True
            theory_idx += 1

    return sessions, faculty_assignments


def generate_all_timetables():
    all_sessions = []
    dept_sessions = {d: [] for d in DEPARTMENTS}
    metadata = {
        "generated_at": datetime.now().isoformat(),
        "academic_year": "2026-27",
        "semester_type": "ODD",
        "university": "KLE Technological University",
        "campus": "Dr. M. S. Sheshgiri Campus, Belagavi",
        "departments": list(DEPARTMENTS.keys()),
        "divisions": DIVISIONS,
        "years": YEARS,
        "time_structure": {
            "morning_slots": ["08:00-09:00", "09:00-10:00"],
            "break_30min": "10:00-10:30",
            "mid_morning_slots": ["10:30-11:30", "11:30-12:30"],
            "lunch_1hr": "12:30-01:30",
            "afternoon_slots": ["01:30-02:30", "02:30-03:30", "03:30-04:30"],
        }
    }

    for dept_code, dept_info in DEPARTMENTS.items():
        for year in YEARS:
            semester = year_to_odd_semester(year)
            if semester not in CURRICULUM[dept_code]:
                continue

            sem_data = CURRICULUM[dept_code][semester]
            subjects = sem_data["subjects"]
            faculty_pool = sem_data["faculty_pool"]

            for div in DIVISIONS:
                sessions, fac_map = generate_division_timetable(
                    dept_code, year, div, semester, subjects, faculty_pool, dept_info
                )
                all_sessions.extend(sessions)
                dept_sessions[dept_code].extend(sessions)

    return all_sessions, dept_sessions, metadata


def main():
    print("Generating AURO Semester-wise Timetables (KLE Tech format)...")

    all_sessions, dept_sessions, metadata = generate_all_timetables()

    os.makedirs("data/timetables", exist_ok=True)

    # Master file
    master = {
        "metadata": metadata,
        "total_sessions": len(all_sessions),
        "sessions": all_sessions
    }
    with open("data/timetables/master_timetables.json", "w") as f:
        json.dump(master, f, indent=2, default=str)

    # Per-department files
    for dept_code, sessions in dept_sessions.items():
        dept_file = {
            "department": dept_code,
            "department_name": DEPARTMENTS[dept_code]["name"],
            "total_sessions": len(sessions),
            "sessions": sessions
        }
        fname = f"data/timetables/{dept_code.lower()}_timetable.json"
        with open(fname, "w") as f:
            json.dump(dept_file, f, indent=2, default=str)
        print(f"  {dept_code}: {len(sessions)} sessions -> {fname}")

    print(f"\nTotal: {len(all_sessions)} sessions across {len(DEPARTMENTS)} departments")
    print("Done!")


if __name__ == "__main__":
    main()
