# Member 4 Demo Video: API Demo in Postman (narration script)

**Segment:** "API demo in Postman", Member 4, about 2 minutes (from the team work division plan)
**Assignment requirement covered:** Sub-Objective 2. Retrieve application details with built-in APIs (3.1), display at least 4 details (3.2), and test the APIs with an API client, showing status codes (3.3).
**Total spoken length:** about 290 words, which is about 2 minutes at a calm pace.

## Before you hit record

1. Open Postman with the collection **Credit Risk Pipeline - Prefect Cloud API** expanded, and **No Environment** selected.
2. Keep the **Authorization** tab closed so the key never appears on screen. Have request 1 selected.
3. Optional: open the Prefect Cloud dashboard (Deployments, then `credit-risk-2min-deployment`) in a second tab for the closing shot.
4. Turn on your microphone, then record your screen with audio (Zoom, Google Meet or QuickTime: File > New Screen Recording, Options > your microphone).

## Script

| Time | On screen | Say this |
|---|---|---|
| 0:00–0:15 | Postman, collection expanded | "I'm Member 4, and I handled API access and testing. Prefect Cloud exposes our whole pipeline through its built-in REST API. I'll query it from Postman. Every request goes to our workspace URL and authenticates with a Bearer API key, which I keep hidden in the Authorization tab." |
| 0:15–0:35 | Request 1, click **Send**, point at the JSON `name` and **200 OK** | "First, POST flows/filter. It returns 200 OK, and the flow registered in our workspace is credit-risk-data-pipeline. That's the Prefect flow in pipeline.py that runs ingestion, pre-processing and EDA." |
| 0:35–1:00 | Request 2, **Send**, scroll to `name`, `schedule.cron`, then `work_pool_name` and `status` | "Next, deployments/filter, again 200 OK. The deployment is credit-risk-2min-deployment. Its schedule is the cron expression star-slash-two, which means every two minutes. It's active, its status is READY, it runs on our managed work pool, and it pulls the code from our GitHub repository." |
| 1:00–1:20 | Request 3, **Send**, point at `flow_name`, the `auto-scheduled` tag, then scroll to `state` → `COMPLETED` | "Third, flow_runs/filter. I filter for finished runs, newest first. The latest run was started automatically by the schedule, and its state is COMPLETED. So the pipeline isn't just scheduled, it really runs every two minutes on Prefect Cloud." |
| 1:20–1:35 | Request 4, **Send**, point at `name`, `type`, `status` | "Fourth, work_pools/filter. Our pool is managed-pool, of type prefect managed, and its status is READY. Prefect Cloud runs the infrastructure for us, so nothing has to stay running on a laptop." |
| 1:35–1:50 | Request 5, **Send**, point at **401 Unauthorized** | "Finally, a negative test. This is the same flows request, but with a wrong API key. The API correctly refuses it with 401 Unauthorized, so the endpoints are protected." |
| 1:50–2:05 | Click the **Test Results** tab on any request (or **Run collection** showing all 5 passing) | "Each request also has automated Postman tests that check the status code and key fields like the cron schedule and run state, and they all pass. So, using only the API, we retrieved the flow name, the deployment name, the two-minute schedule, the latest run state and the work pool. Back to the team for the conclusion." |

## Tips

- Speak slowly. If you run over 2:10, drop the work pool sentence about the laptop.
- Before each "Send", say what you are about to request, so viewers can follow the call.
- If a response is long, use Postman's search icon (magnifier) to jump to `cron` or `state`.
- Don't open the collection's **Variables** or the **Authorization** tab while recording.
