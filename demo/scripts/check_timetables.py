import re

with open('d:/mini project/demo/frontend/src/data/allTimetables.ts', 'r', encoding='utf-8') as f:
    text = f.read()

depts = set(re.findall(r'"department":\s*"([^"]+)"', text))
years = set(re.findall(r'"year":\s*"([^"]+)"', text))
sems = set(re.findall(r'"semester":\s*"([^"]+)"', text))
divs = set(re.findall(r'"division":\s*"([^"]+)"', text))

print("Depts:", sorted(list(depts)))
print("Years:", sorted(list(years)))
print("Sems:", sorted(list(sems)))
print("Divs:", sorted(list(divs)))
print("Total matches:", len(re.findall(r'"id":', text)))
