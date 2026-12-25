# Inbound Qualification Engine | Hone FDE proof

Can a sales team increase qualified pipeline while keeping false qualification below 5%? This local simulation tracks qualification, review and delivery separately. The dashboard measures contradictory claims that slipped through automatic routing. Actual conversion and false qualification require downstream labels and remain unknown.

## Quick start

Use Python 3.12 and Docker Compose v2 from the repository root.

```sh
python demo_tokens.py
docker compose up --build -d --wait
```

Generate tokens once. Open [the dashboard](http://127.0.0.1:8080), paste the value of ENGINE_TOKEN from the ignored .env file and click **Connect / Refresh**. Use fictional data only. The three local tokens represent roles and offer no enterprise identity assurance.

[Five-minute walkthrough](docs/FDE_DEMO.md) | [Deployment and recovery](docs/DEPLOYMENT.md) | [Architecture](docs/ARCHITECTURE.md)

## What runs

- **Outcome** separates 50 historical examples from accepted runtime webhooks. Qualification and simulated CRM delivery can differ.
- **Bootstrapping** describes a fictional SOP and open questions. The examples are static.
- **Refining inbox** lets an AE approve, reject or escalate. Contradictions require escalation and can only be rejected. Historical corrections illustrate feedback. Reviews do not retrain scoring.
- **Live lead** submits validated samples, displays saved citations and supports FDE retries after simulated timeout or failure.
- **Trap lead** explains the fixed TinyCo example. Submit TinyCo under Live lead to create an actual review.
- **Permissions & audit** shows role boundaries and the latest 100 events.
- **Replay gate** compares scoring rules on a fixed cohort and flags regressions. There is no deployment automation for rules.

React and TypeScript use a same-origin FastAPI API. SQLite stores lead history and simulated CRM receipts. No external enrichment, CRM, email or LLM calls occur at runtime. Earlier screenshots and application materials describe the original prototype.

## Checks

```sh
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
cd ../frontend
npm ci
npx tsc --noEmit
npm run build
```

CI runs these checks on pushes and pull requests. Tests use temporary or in-memory databases.
