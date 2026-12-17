"""
Parses KLE_TIMETABLE_ENTRIES from demo/frontend/src/data/timetableData.ts
and upserts them into MongoDB `auro_db.timetables` so backend schedule
and availability checks use the exact official CSE Y3 classes.
"""

import re
import json
import pymongo

MONGODB_URL = "mongodb://localhost:27017"
DB_NAME = "auro_db"
TS_PATH = "d:/mini project/demo/frontend/src/data/timetableData.ts"

def main():
    with open(TS_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    start_marker = "export const KLE_TIMETABLE_ENTRIES: ScheduleEntry[] = ["
    start_idx = text.find(start_marker)
    if start_idx == -1:
        raise RuntimeError("Could not find KLE_TIMETABLE_ENTRIES")
    arr_start = text.find("[", start_idx)
    # Find matching closing ];
    end_idx = text.find("];", arr_start)
    block = text[arr_start + 1:end_idx]

    entries = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        # Parse JS object literal fields cleanly using regex
        obj = {}
        for key in ["id", "day", "time", "code", "subject", "faculty", "room", "building", "type", "batch", "division"]:
            m = re.search(rf"{key}:\s*'([^']*)'", line)
            if m:
                obj[key] = m.group(1)
        m_dur = re.search(r"duration:\s*(\d+)", line)
        obj["duration"] = int(m_dur.group(1)) if m_dur else 1
        obj["department"] = "CSE"
        obj["year"] = "Y3"
        obj["semester"] = "Sem 5"
        if obj.get("id"):
            entries.append(obj)

    client = pymongo.MongoClient(MONGODB_URL)
    db = client[DB_NAME]
    tt_col = db["timetables"]

    # Remove generic CSE Y3 placeholders and insert official KLE entries
    del_res = tt_col.delete_many({"department": "CSE", "year": "Y3"})
    for e in entries:
        tt_col.update_one({"id": e["id"]}, {"$set": e}, upsert=True)

    print(f"Removed {del_res.deleted_count} generic CSE Y3 entries; upserted {len(entries)} official KLE CSE Y3 entries.")
    print(f"Total timetables in MongoDB: {tt_col.count_documents({})}")

if __name__ == "__main__":
    main()
