# Deployment Guide (Prefect Cloud & Local Prefect Server)

The live deployment runs on **Prefect Cloud** and is defined in [`prefect.yaml`](../prefect.yaml):
- **Flow:** `credit-risk-data-pipeline` (`pipeline.py:credit_risk_pipeline`)
- **Deployment:** `credit-risk-2min-deployment`
- **Schedule:** cron `*/2 * * * *` (every 2 minutes, active)
- **Work pool:** `managed-pool` (type `prefect:managed`; Prefect Cloud runs the infrastructure, so no local worker is needed)
- **Code source:** `git_clone` of `https://github.com/2025AA05686/credit-risk-pipeline.git`
- **Python packages:** `pandas`, `scikit-learn`, `matplotlib`, `seaborn` (installed per run via `pip_packages`)

---

## Option A: Prefect Cloud Mode (live deployment)

Never commit Prefect Cloud API keys or `.env` files to Git.

1. Log in to Prefect Cloud (or set `PREFECT_API_URL` and `PREFECT_API_KEY` in a gitignored `.env`):
   ```bash
   prefect cloud login
   ```
2. Create the managed work pool (once) and deploy `prefect.yaml`:
   ```bash
   prefect work-pool create --type prefect:managed managed-pool
   prefect --no-prompt deploy --all
   prefect deployment ls
   ```
3. Open [https://app.prefect.cloud](https://app.prefect.cloud) -> **Deployments** -> `credit-risk-2min-deployment` and verify:
   - Active cron schedule `*/2 * * * *`
   - Consecutive scheduled flow runs completing ~2 minutes apart
   - Task run logs (`[INGEST]`, `[PREPROCESS]`, `[NORMALIZE]`, `[EDA]`) and Prefect artifacts
4. Verify through the API: `python scripts/prefect_cloud_details.py` or the Postman collection in `postman/` (see `docs/API_TESTING.md`).
5. After the demo, pause the schedule to avoid unnecessary runs:
   ```bash
   prefect deployment schedule ls credit-risk-data-pipeline/credit-risk-2min-deployment
   prefect deployment schedule pause credit-risk-data-pipeline/credit-risk-2min-deployment <SCHEDULE_ID>
   ```

---

## Option B: Local Prefect Server Mode (development only)

`prefect.yaml` targets the Cloud managed pool. To try the flow locally, run it directly or serve it with a local process pool:

```bash
# Run once, no server needed
python pipeline.py

# Or: local server + process pool
prefect server start --host 127.0.0.1 --port 4200
export PREFECT_API_URL=http://127.0.0.1:4200/api
prefect work-pool create --type process local-process-pool --overwrite
prefect deploy pipeline.py:credit_risk_pipeline -n local-2min --pool local-process-pool --cron "*/2 * * * *"
prefect worker start --pool local-process-pool
```
