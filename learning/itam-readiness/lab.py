"""Synthetic asset readiness demonstration. No personal data or real device changes."""
import csv, io, json
from pathlib import Path
CHECKS = ("wipe","os","battery","charger","endpoint","patch","validation","signoff")
CSV = """asset_id,register_status,wipe,os,battery,charger,endpoint,patch,validation,signoff
LAB-101,Returned,yes,yes,yes,yes,yes,yes,yes,yes
LAB-102,Returned,no,yes,yes,no,yes,yes,no,no
LAB-103,Returned,yes,yes,no,yes,yes,no,yes,no
LAB-104,Returned,yes,yes,yes,yes,yes,yes,yes,no
"""
def evaluate(data):
    rows = list(csv.DictReader(io.StringIO(data)))
    ids = [r["asset_id"] for r in rows]
    if len(ids) != len(set(ids)): raise ValueError("Duplicate asset ID")
    return [{"asset":r["asset_id"],"outcome":"READY" if not (missing:=[k for k in CHECKS if r.get(k,"").strip().lower()!="yes"]) else "HOLD","missing":missing} for r in rows]
def summary(rows): return {"ready":sum(x["outcome"]=="READY" for x in rows),"hold":sum(x["outcome"]=="HOLD" for x in rows)}
first=evaluate(CSV)
# Simulated authorised check completion in a copy; no physical device action.
fixed=CSV.replace("LAB-102,Returned,no,yes,yes,no,yes,yes,no,no","LAB-102,Returned,yes,yes,yes,yes,yes,yes,yes,yes")
second=evaluate(fixed)
assert summary(first)=={"ready":1,"hold":3}
assert summary(second)=={"ready":2,"hold":2}
assert first[1]["missing"]==["wipe","charger","validation","signoff"]
assert first[3]["missing"]==["signoff"]
try: evaluate(CSV+CSV.splitlines()[1]+"\n")
except ValueError: duplicate="Duplicate asset ID rejected"
else: raise AssertionError("Duplicate not rejected")
assert evaluate(CSV.replace("LAB-101,Returned,yes","LAB-101,Returned,"))[0]["outcome"]=="HOLD"
evidence={"initial":first,"initial_summary":summary(first),"after":second,"after_summary":summary(second),"duplicate_test":duplicate,"blank_test":"Blank evidence -> HOLD","tests":"6/6 assertions passed"}
print(json.dumps(evidence,indent=2))
Path(__file__).with_name("lab_evidence.json").write_text(json.dumps(evidence,indent=2))
Path(__file__).with_name("synthetic_assets.csv").write_text(CSV)
