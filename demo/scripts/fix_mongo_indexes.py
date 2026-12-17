import pymongo

client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["auro_db"]

# Remove null department_code entries
res_d = db["departments"].delete_many({"department_code": None})
print("Removed null departments:", res_d.deleted_count)

# Populate course_code from code if missing
updated = 0
for c in list(db["courses"].find({"course_code": None})):
    if c.get("code"):
        db["courses"].update_one({"_id": c["_id"]}, {"$set": {"course_code": c["code"]}})
        updated += 1
res_c = db["courses"].delete_many({"course_code": None})
print("Updated course_code:", updated, "Removed null courses:", res_c.deleted_count)

print("Final Counts -> Departments:", db["departments"].count_documents({}), "Courses:", db["courses"].count_documents({}))
