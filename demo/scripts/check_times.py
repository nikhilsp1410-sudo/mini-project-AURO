import re

with open('d:/mini project/demo/frontend/src/data/allTimetables.ts', 'r', encoding='utf-8') as f:
    text = f.read()

times = set(re.findall(r'"time":\s*"([^"]+)"', text))
days = set(re.findall(r'"day":\s*"([^"]+)"', text))
print("Times in MASTER_TIMETABLES:", sorted(list(times)))
print("Days in MASTER_TIMETABLES:", sorted(list(days)))
