"""Query the Prefect Cloud REST API and print the application details table.

Sub-Objective 2 (API access). Sends the same requests as the Postman collection in
``postman/``: POST /flows/filter, /deployments/filter, /flow_runs/filter and
/work_pools/filter, plus a negative test with a wrong API key (expects 401).

Reads PREFECT_API_URL and PREFECT_API_KEY from the environment (or a gitignored
``.env`` in the repo root). The key is never printed.

Usage:
    python scripts/prefect_cloud_details.py           # print the table
    python scripts/prefect_cloud_details.py --json    # also save outputs/api_details.json
Exit code is 0 only if every check passes.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


def post(client: httpx.Client, url: str, path: str, key: str, body: dict) -> httpx.Response:
    return client.post(
        f"{url}/{path}",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json=body,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="save outputs/api_details.json")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    url = os.environ.get("PREFECT_API_URL", "").rstrip("/")
    key = os.environ.get("PREFECT_API_KEY", "")
    if "api.prefect.cloud" not in url or not key:
        print("Set PREFECT_API_URL (Prefect Cloud workspace URL) and PREFECT_API_KEY first.")
        return 2

    checks: list[tuple[str, bool, str]] = []
    with httpx.Client(timeout=20) as client:
        flows = post(client, url, "flows/filter", key, {"limit": 10})
        deps = post(client, url, "deployments/filter", key, {"limit": 10})
        runs = post(
            client, url, "flow_runs/filter", key,
            {"limit": 5, "sort": "START_TIME_DESC",
             "flow_runs": {"state": {"type": {"any_": ["COMPLETED", "FAILED", "CRASHED"]}}}},
        )
        pools = post(client, url, "work_pools/filter", key, {"limit": 10})
        completed = post(client, url, "flow_runs/count", key,
                         {"flow_runs": {"state": {"type": {"any_": ["COMPLETED"]}}}})
        bad = post(client, url, "flows/filter", "pnu_this_is_an_invalid_key", {"limit": 1})

    for name, resp in [("POST /flows/filter", flows), ("POST /deployments/filter", deps),
                       ("POST /flow_runs/filter", runs), ("POST /work_pools/filter", pools)]:
        checks.append((name, resp.status_code == 200, f"HTTP {resp.status_code}"))
    checks.append(("Wrong API key (negative test)", bad.status_code == 401, f"HTTP {bad.status_code}"))
    if not all(ok for _, ok, _ in checks[:4]):
        for name, ok, detail in checks:
            print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
        return 1

    flow = flows.json()[0]
    dep = deps.json()[0]
    run = runs.json()[0] if runs.json() else {}
    pool = pools.json()[0]
    cron = next((s["schedule"].get("cron") for s in dep.get("schedules", []) if s.get("schedule")), None)

    details = {
        "Flow name": flow["name"],
        "Flow ID": flow["id"],
        "Deployment name": dep["name"],
        "Deployment status": f"{dep['status']} (paused: {dep['paused']})",
        "Schedule (cron)": cron,
        "Work pool": f"{pool['name']} ({pool['type']}, {pool['status']})",
        "Latest run": run.get("name"),
        "Latest run state": run.get("state_name"),
        "Latest run started (UTC)": run.get("start_time"),
        "Latest run duration (s)": round(run.get("total_run_time", 0), 2),
        "Completed runs so far": completed.json() if completed.status_code == 200 else "n/a",
    }
    checks.append(("Deployment READY and not paused", dep["status"] == "READY" and not dep["paused"], dep["status"]))
    checks.append(("Schedule is */2 * * * *", cron == "*/2 * * * *", str(cron)))
    checks.append(("Latest finished run is Completed", run.get("state_type") == "COMPLETED", str(run.get("state_type"))))
    checks.append(("Work pool READY", pool["status"] == "READY", pool["status"]))

    width = max(len(k) for k in details)
    print("\nPrefect Cloud application details")
    print("-" * (width + 50))
    for k, v in details.items():
        print(f"{k:<{width}}  {v}")
    print("\nChecks")
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

    if args.json:
        out = ROOT / "outputs" / "api_details.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps({"details": details, "checks": [
            {"check": n, "passed": ok, "detail": d} for n, ok, d in checks]}, indent=2))
        print(f"\nSaved {out.relative_to(ROOT)}")
    return 0 if all(ok for _, ok, _ in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
