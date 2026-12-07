# Sub-Objective 2: API Access (Member 4)

**Tool used:** Postman, with the Python script `scripts/prefect_cloud_details.py` as a second check
**Platform:** Prefect Cloud REST API (built-in API of the orchestration platform)
**Date tested:** 7 December 2026

## 1. How the API is accessed

Prefect Cloud exposes every object in a workspace (flows, deployments, flow runs, work pools) through a REST API. All requests go to the workspace base URL:

```
https://api.prefect.cloud/api/accounts/{ACCOUNT_ID}/workspaces/{WORKSPACE_ID}
```

| Item | Value |
|---|---|
| Account ID | `2e024c62-71ae-4ce5-9d4f-22169c346539` |
| Workspace ID | `e5d0adf9-efcd-4442-aa9e-c108a306b7d8` |
| Authentication | `Authorization: Bearer <PREFECT_API_KEY>` (a Prefect Cloud API key, kept out of the report and the repository) |
| Content type | `Content-Type: application/json` |
| Method | `POST` on the `/filter` endpoints. The JSON body holds the filter, sort order and limit |

We used the `/filter` endpoints because they are Prefect's standard query interface. One call returns a list of objects matching the filter in the body.

## 2. Requests and results

### 2.1 Flows: `POST /flows/filter`

**Request body**
```json
{ "limit": 10 }
```
**Result:** `200 OK`, 154 ms, 3 of 3 Postman tests passed.

| Detail retrieved | Value |
|---|---|
| Flow name | `credit-risk-data-pipeline` |
| Flow ID | `54c2edd3-888a-415f-9f79-3e499add3e6d` |
| Created | 2026-12-07 06:25:23 UTC |

*Screenshot: `docs/screenshots/postman_01_flows_filter_200.png`*

The flow is the Prefect `@flow` defined in `pipeline.py`. It wraps ingestion, pre-processing and EDA, and the API confirms it is registered in the Cloud workspace.

### 2.2 Deployments: `POST /deployments/filter`

**Request body**
```json
{ "limit": 10 }
```
**Result:** `200 OK`, 98 ms, 4 of 4 Postman tests passed.

| Detail retrieved | Value |
|---|---|
| Deployment name | `credit-risk-2min-deployment` |
| Schedule (cron) | `*/2 * * * *` (every 2 minutes), `is_schedule_active: true` |
| Status | `READY`, `paused: false` |
| Entrypoint | `pipeline.py:credit_risk_pipeline` |
| Source | `git_clone` from `https://github.com/2025AA05686/credit-risk-pipeline.git` |
| Work pool | `managed-pool` |

*Screenshots: `postman_02a_deployments_filter_200_schedule.png` (name and cron) and `postman_02b_deployments_filter_200_workpool.png` (entrypoint, Git source, work pool, status)*

The deployment response is the API evidence for the DataOps requirement. It shows the pipeline is scheduled every 2 minutes with a cron schedule, is active, and pulls code straight from the group's GitHub repository.

### 2.3 Flow runs: `POST /flow_runs/filter`

**Request body** (finished runs, newest first)
```json
{
  "limit": 5,
  "sort": "START_TIME_DESC",
  "flow_runs": { "state": { "type": { "any_": ["COMPLETED", "FAILED", "CRASHED"] } } }
}
```
**Result:** `200 OK`, 178 ms, 3 of 3 Postman tests passed.

| Detail retrieved | Value |
|---|---|
| Latest run | `khaki-corgi`, for flow `credit-risk-data-pipeline` |
| Triggered by | the deployment's schedule (tag `auto-scheduled`) |
| State | `COMPLETED` / `Completed` |
| Work pool / queue | `managed-pool` / `default` |
| Run history | 322 completed runs and 0 failed (from `POST /flow_runs/count` at 22:39 IST) |

*Screenshots: `postman_03a_flow_runs_filter_200.png` (run name, flow, deployment, auto-scheduled tag) and `postman_03b_flow_runs_filter_200_state.png` (state `COMPLETED`)*

This shows that the scheduled runs actually execute and finish successfully on Prefect Cloud, not just that a schedule exists.

### 2.4 Work pools: `POST /work_pools/filter`

**Request body**
```json
{ "limit": 10 }
```
**Result:** `200 OK`, 72 ms, 3 of 3 Postman tests passed.

| Detail retrieved | Value |
|---|---|
| Work pool name | `managed-pool` |
| Type | `prefect:managed` (Prefect Cloud runs the infrastructure, so no laptop or worker needs to stay online) |
| Status | `READY`, `is_paused: false` |
| Push pool | `is_push_pool: true` |

*Screenshots: `postman_04a_work_pools_filter_200.png` (name and type) and `postman_04b_work_pools_filter_200_status.png` (status `READY`)*

### 2.5 Negative test: wrong API key gives `401 Unauthorized`

The same `POST /flows/filter` request was sent with an invalid bearer token (`pnu_this_is_an_invalid_key`).

**Result:** `401 Unauthorized`, response body `{"detail": "Unauthorized"}`, 2 of 2 Postman tests passed.

*Screenshot: `postman_05_negative_test_401.png`*

This confirms that the API rejects unauthenticated requests and returns the right HTTP status code.

## 3. Summary of application details retrieved via the API

The assignment requires at least four details.

| # | Application detail | Value | Endpoint |
|---|---|---|---|
| 1 | Flow name | `credit-risk-data-pipeline` | `POST /flows/filter` |
| 2 | Deployment name | `credit-risk-2min-deployment` | `POST /deployments/filter` |
| 3 | Schedule | cron `*/2 * * * *` (every 2 minutes), active | `POST /deployments/filter` |
| 4 | Deployment status | `READY`, not paused | `POST /deployments/filter` |
| 5 | Latest run state | `Completed` (run `khaki-corgi`) | `POST /flow_runs/filter` |
| 6 | Work pool | `managed-pool`, `prefect:managed`, `READY` | `POST /work_pools/filter` |
| 7 | Run history | 322 completed, 0 failed | `POST /flow_runs/count` |

## 4. Status code verification

| Test | Expected | Observed | Postman tests |
|---|---|---|---|
| `POST /flows/filter` | 200 | 200 OK | 3/3 passed |
| `POST /deployments/filter` | 200 | 200 OK | 4/4 passed |
| `POST /flow_runs/filter` | 200 | 200 OK | 3/3 passed |
| `POST /work_pools/filter` | 200 | 200 OK | 3/3 passed |
| `POST /flows/filter` with wrong key | 401 | 401 Unauthorized | 2/2 passed |

Each Postman request has test scripts (Scripts tab) that check the status code and the key fields automatically, for example that the cron is `*/2 * * * *` and the latest run is `COMPLETED`. The **Test Results** counts in the screenshots come from these scripts.

## 5. Reproducing the tests

- **Postman:** import `postman/prefect_cloud_api.postman_collection.json`, then paste the API key into the collection variable `PREFECT_API_KEY` (Current value).
- **Python:** put `PREFECT_API_URL` and `PREFECT_API_KEY` in a local `.env`, then run `python scripts/prefect_cloud_details.py`. It sends the same requests, prints the details table, and exits with code 0 only if every check passes.

## 6. Security note

The API key was never committed to GitHub or shown in the report. It is kept in a git-ignored `.env` file and in Postman's secret variable, and the screenshots show only the request URL, body and response. The key will be rotated after submission.

## 7. Challenges (API part)

- **Unresolved variables in Postman:** the first import used environment variables, and with "No Environment" selected the URL and key placeholders did not resolve. Postman's Cloud Agent then reported "Couldn't resolve host". We fixed this by building the workspace URL into the collection and using collection-level Bearer auth.
- **Latest run versus scheduled runs:** sorting `/flow_runs/filter` by start time alone returns future *Scheduled* runs first, because they have no start time yet. We added a state filter (`COMPLETED`, `FAILED`, `CRASHED`) so the newest *finished* run comes first.
- **Different 401 messages:** Prefect returns either `"Unauthorized"` or `"Invalid authentication credentials"` depending on the key's format. The negative test accepts both.
