"""Run inside the demo container against a dedicated verification volume."""
import json
import os
import sys
from urllib.request import Request, urlopen

base = "http://127.0.0.1:8000"
with urlopen(base + "/", timeout=5) as page:
    assert b"/assets/" in page.read()


def api(path, role="ENGINE", body=None):
    headers = {"Authorization": "Bearer " + os.environ[role + "_TOKEN"],
               "Content-Type": "application/json", "Idempotency-Key": "compose-smoke"}
    data = None if body is None else json.dumps(body).encode()
    with urlopen(Request(base + "/api/" + path, data, headers), timeout=5) as res:
        return json.load(res)


payload = dict(company="Smoke", title="Ops Manager", claimed_employees=150,
               evidence_employees=140, email="ops@smoke.example")
if "verify" in sys.argv:
    assert api("outcome")["runtime"]["delivered"] == 1
row = api("leads/webhook", body=payload)
if row["state"] == "approval":
    row = api(f"leads/{row['id']}/approve", "AE", {})
assert row["delivery"] == "delivered"
assert api("outcome")["runtime"]["total_leads"] == 1
print("UI, webhook, review and CRM receipt OK", row["id"])
