import re
from collections import Counter

with open('d:/mini project/demo/frontend/src/data/allTimetables.ts', 'r', encoding='utf-8') as f:
    text = f.read()

depts_years = re.findall(r'"department":\s*"([^"]+)",\s*"year":\s*"([^"]+)"', text)
counts = Counter(depts_years)
print("Sessions per Dept & Year:")
for (d, y), c in sorted(counts.items()):
    print(f"  {d} {y}: {c} sessions")
