# Inbound Qualification Engine

**An independent Forward Deployed Engineering proof-of-work — from incoming signals to accountable outcomes.**

**A webhook can succeed while the business outcome fails.** A prospect claims 500 employees, but the evidence shows 12. A qualified lead never reaches the CRM. A proposed scoring change would send both leads straight to sales.

This engine tracks what happens after the HTTP response. An operator can inspect the evidence, see who needs to intervene, recover a failed delivery, and trace the result back to the original decision.

I built this independent simulation to explore customer deployment challenges relevant to Forward Deployed Engineering at Hone. It is not an official Hone product.

### Watch the Product Launch

[![Watch Teerth Patel demonstrate the Inbound Qualification Engine on YouTube](https://i.ytimg.com/vi/7ZNPrcSr96g/hqdefault.jpg)](https://youtu.be/7ZNPrcSr96g)

**[Watch on YouTube](https://youtu.be/7ZNPrcSr96g)** · [Run the five-minute demo](docs/FDE_DEMO.md) · [Explore the architecture](docs/ARCHITECTURE.md)

### Why I built this

My experience with backend systems, integrations, and business workflows made me curious about what it takes to own an outcome across systems. I built this project to practice turning ambiguous requirements into decisions a customer can inspect. When evidence is incomplete, who should decide? When an integration fails, what would I need to debug it and recover without repeating work?

### Three Scenarios. Three Engineering Decisions.

#### Harbor Foods — Evidence before automation

**150 claimed · 140 observed · Score 44 · Pending approval**

The headcounts broadly agree, but the Ops Manager lead falls below the automatic routing threshold of 60. An account executive (AE) reviews the citations and approves the lead. The console shows the simulated CRM receipt alongside the original recommendation, so the reviewer can still explain why the engine paused.

#### TinyCo — When evidence contradicts the claim

**500 claimed · 12 observed · Score capped at 22 · Escalated**

For claims of at least 100 employees, evidence below 20% of the claim triggers mandatory escalation. A VP title cannot override that rule. The backend blocks approval and automatic routing. The AE can reject the lead or leave it open for investigation.

#### Northwind Logistics — When the integration fails

**520 claimed · 480 observed · Score 98 · Qualified, delivery timed out**

Select **timeout** in **Live lead**. The qualification stands, but there is no CRM receipt. An authorized FDE retries the saved delivery. The audit history records the timeout, retry, and receipt. A second retry is refused.

### How a lead moves through the engine

```mermaid
flowchart TD
    W[Incoming webhook] --> V[Authenticate and validate]
    V -->|New event| E[Evaluate evidence]
    E --> D[Persist decision and citations]
    D -->|Qualified| R[Authorize routing]
    D -->|Borderline| H[AE review]
    D -->|Contradiction| X[Mandatory escalation]
    D -->|Rejected| N[No delivery]
    H -->|Approve| R
    H -->|Reject| N
    H -->|Escalate| M[Escalated review]
    M -->|Approve| R
    M -->|Reject| N
    X -->|Reject only| N
    R --> C[Simulated CRM]
    C -->|Success| A[Save receipt and audit event]
    C -->|Failure or timeout| F[Record failure and await recovery]
    F -->|FDE retry| C
```

Every runtime decision and review is audited. The engine stores the original score, citations, current decision, and delivery status separately. **Routed** means the lead is authorized for delivery. **Delivered** means a simulated CRM receipt exists.

### Built for the Failure Cases

| Failure case | Engineering decision |
| --- | --- |
| A sender repeats a webhook | The same `Idempotency-Key`, normalized payload, and simulation mode return the current record. Changed input under the same key returns HTTP 409. |
| Two operators act at once | SQLite serializes writes with `BEGIN IMMEDIATE`. Each action checks the saved state inside the transaction. A unique CRM receipt per lead prevents duplicate local delivery. |
| An update fails halfway through | Unexpected database errors roll back state and audit writes together. A simulated timeout is a known outcome, so the engine saves it for manual recovery. |
| Someone acts outside their role | FastAPI enforces write permissions. Engine submits, AE reviews, and FDE retries. Request correlation IDs connect operational logs to audit entries. |
| A scoring change looks promising | The replay gate compares rules on 50 fixed fictional leads. Trusting claimed headcount produces **3 potential fixes and 11 regressions**. The gate reports **promotion blocked**. It checks contradictions even when a historical label is wrong. |
| The process restarts | Docker Compose mounts a named volume for SQLite. Startup preserves existing records and seeds the historical cohort only when creating the leads table. |

**A bug the tests caught.** At 200 claimed and 200 observed employees, `COORDINATOR` scored 64 and auto-routed because the title matcher found `COO` inside the word. `Coordinator` scored 44 and went to review. I reproduced the discrepancy in a [regression test](backend/tests/test_scoring.py) and changed the matcher to compare complete words case-insensitively. Both spellings now score 44.

### Stack and verification

| Technology | Responsibility |
| --- | --- |
| React + TypeScript | Seven-screen operations console |
| Python + FastAPI | Webhook validation, workflow transitions, and authorization |
| SQLite | Persistent demo state, evidence, audit events, and receipts |
| Docker Compose | Local deployment, health check, and persistent volume |
| pytest | **59 backend tests passed locally**, including concurrent writes, rollback, and recovery |
| [GitHub Actions](.github/workflows/ci.yml) | Backend tests, TypeScript checks, and frontend build on pushes and pull requests |

The **Outcome** screen separates seeded history from runtime submissions. It tracks how often contradictions bypass automatic safeguards. Measuring sales conversion or the actual false-qualification rate requires downstream outcome labels.

### Quick start

Use Git, Python 3.12, and Docker Compose v2 with Linux containers.

```sh
git clone https://github.com/teerth17/hone-inbound-engine.git
cd hone-inbound-engine
python demo_tokens.py
docker compose up --build -d --wait
```

1. Open [the local console](http://127.0.0.1:8080). Paste the value of `ENGINE_TOKEN` from the generated `.env` file and select **Connect**.
2. Open **Live lead** and submit Harbor Foods. Select **New event** before changing the sample or delivery mode.
3. Use **Switch role** and **Connect** with `AE_TOKEN` for reviews or `FDE_TOKEN` for recovery. Follow the [five-minute walkthrough](docs/FDE_DEMO.md) to exercise all three scenarios.

Generate tokens once and keep them private. Stop with `docker compose down` and resume with `docker compose up -d --wait`. Keep the named volume to preserve history. See [deployment and recovery](docs/DEPLOYMENT.md) for troubleshooting and the restart smoke test.

<details>
<summary>Run the checks locally</summary>

From the repository root, use Python 3.12 and Node.js 22.

```sh
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
cd ../frontend
npm ci
npx tsc --noEmit
npm run build
```

</details>

### Deployment boundaries

All organizations and leads are fictional. The webhook supplies simulated enrichment, and the CRM is a local receipt table. There are no production customer integrations. Human reviews update individual decisions without retraining the scoring rules.

This is a single-instance SQLite demo bound to loopback. Shared role tokens provide local access controls, not enterprise identity. Recovery requires a manual FDE action. The simulation models failure before acceptance. A real CRM could accept a request and still time out before returning a receipt.

**Before a customer rollout**, I would add individual identity, tenant isolation, managed secrets, and enforceable retention and deletion policies. I would move delivery to a durable asynchronous outbox, use downstream idempotency keys, and reconcile uncertain receipts before retrying.
