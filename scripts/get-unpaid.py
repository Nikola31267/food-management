#!/usr/bin/env python3

import json
import os
from datetime import datetime
from pymongo import MongoClient
from bson import ObjectId

# ── Configuration ──────────────────────────────────────────────
MONGO_URI = ""
DATABASE_NAME = "test"
OUTPUT_DIR = "./mongo_exports"
# ───────────────────────────────────────────────────────────────


class MongoEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)


def export_unpaids():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Connecting to MongoDB Atlas...")
    client = MongoClient(MONGO_URI)
    client.admin.command("ping")
    print("Connection successful!\n")

    db = client[DATABASE_NAME]
    unpaids_raw = list(db["unpaids"].find({}, {
        "_id":   0,
        "email": 1,
        "name":  1,
        "total": 1
    }))
    client.close()

    unpaids = dict()
    for entry in unpaids_raw:
        email  = entry["email"]
        name   = entry["name"]
        total  = float(entry["total"])
        amount = round(total, 2)
        if email not in unpaids:
            unpaids[email] = {
                "Name":   name,
                "Amount": f'{amount:.2f}'
            }
        else:
            sum = float(unpaids[email]["Amount"]) + amount
            unpaids[email]["Amount"] = f'{sum:.2f}'

    print(f"Total users overdue: {len(unpaids)}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.abspath(os.path.join(OUTPUT_DIR, f"overdue_{timestamp}.json"))

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(unpaids, f, cls=MongoEncoder, indent=2, ensure_ascii=False)

    print(f"\nExport: {output_file}")


if __name__ == "__main__":
    export_unpaids()
