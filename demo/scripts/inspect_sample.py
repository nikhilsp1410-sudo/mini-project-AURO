with open('d:/mini project/demo/frontend/src/data/allTimetables.ts', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print('First 60 lines of allTimetables.ts:')
print(''.join(lines[:60]))
