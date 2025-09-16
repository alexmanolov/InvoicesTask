import json

with open("landing_zone/raw_telecom_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# if it's a dict with "invoices", grab that
if isinstance(data, dict) and "invoices" in data:
    invoices = data["invoices"]
elif isinstance(data, list):
    invoices = data
else:
    invoices = []

print("Total records:", len(invoices))
print("First record keys:", list(invoices[0].keys()))
print("First record sample:", invoices[0])
