import json
from reconcile_engine import get_xbrl_data

# Ingest the raw parsed XBRL dataset
xbrl_dataset = get_xbrl_data("Data/incoming_xbrl/INFY.xml")

print("======================================================")
print("🔍 ALL AVAILABLE XBRL CATEGORIES & TAGS EXTRACTED:")
print("======================================================")
for category, periods in xbrl_dataset.items():
    print(f"\n📁 Category: {category}")
    for fy in ["DCYMain", "DPYMain"]:
        print(f"  📅 {fy} Tags:")
        tags = periods.get(fy, {}).keys()
        if tags:
            for tag in tags:
                val = periods[fy][tag]["value"]
                print(f"    ├─ Tag: {tag} (Value: {val:,})")
        else:
            print("    ├─ No tags found.")