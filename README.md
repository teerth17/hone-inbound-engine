# Inbound Qualification Engine — FDE proof for Hone

A proof-of-work built for Hone's Member of Technical Staff, Forward Deployed
Engineering role. Hone Engines own an outcome over weeks, not a task; this
proof deploys that idea in inbound qualification.

**Outcome:** increase qualified pipeline, keep false-qualified below 5%.

**All customer data is fictional (50 invented leads). All connectors are
simulated and labeled. No Salesforce/Clay/Gong/VPC or enterprise
security-review experience is claimed.**

## The seven screens

1. **Outcome** — judged on pipeline quality: 18 qualified, 12 traps escalated,
   9 borderline in the approval inbox, 0% false-qualified auto-routed.
2. **Bootstrapping** — ingests the SOP + past leads, lists known unknowns
   instead of guessing.
3. **Refining inbox** — 10 simulated decisions, the AE corrects 2, the
   preference is learned before go-live.
4. **Live lead webhook** — evidence checked before routing; citations travel
   with the decision.
5. **Trap lead** — TinyCo claims 500 staff, evidence shows 12. Valid form,
   wrong conclusion: escalated to a human, never auto-routed. This is the
   EvidenceTrace failure mode in Hone's domain.
6. **Permissions & audit** — least-privilege matrix (the Engine cannot send
   email or export contacts), data-boundary note, every decision logged.
7. **Replay gate** — proposed scoring v2 (trust claimed size) replayed on the
   50 past leads: fixes 3, regresses 11 → **PROMOTION BLOCKED**.

## Architecture

```
frontend/  React + TypeScript (Vite)
  src/App.tsx                 shell + screen navigation (?s=0..6 deep links)
  src/api.ts                  API client + labeled offline fallback data
  src/types.ts                API shapes
  src/components/             one component per screen + EvidenceList
backend/   FastAPI + SQLite
  main.py                     entry point (uvicorn main:app)
  app/main.py                 API routes
  app/models.py               Lead, Decision, Citation, ScoreBreakdown
  app/seed_data.py            50 fictional leads + bootstrap/inbox context
  app/scoring.py              score evidence, never the claim; contradiction cap
  app/evidence.py             citations + contradiction detection
  app/replay.py               replay gate for scoring changes
  app/permissions.py          least-privilege policy (can(actor, action))
  app/audit.py                audit log (every decision, with evidence)
  app/db.py                   SQLite seeding / loading
  tests/                      29 tests: scoring, replay, permissions, audit, API
docs/      video script, founder DM draft, packet summary, GitHub push steps
screenshots/  the seven screens
```

### Scoring rules an FDE would defend

- **Score the evidence, never the claim.** Claimed company size earns 0 points.
- **Contradiction caps the score at 22** and forces escalation, no matter how
  impressive the form looks (evidence < 20% of a claim of 100+ staff).
- **Borderline goes to a human inbox** (score 35–59), not to a coin flip.
- **Every decision carries citations** — source, claim, and whether it
  actually supports the conclusion.
- **Scoring changes are replay-gated**: any regression on past leads blocks
  promotion. Nobody can promote directly; the policy enforces it.

## Run it

Backend:
```bash
cd backend
python3 -m venv ../.venv
../.venv/bin/pip install -r requirements.txt
../.venv/bin/uvicorn main:app --port 8000
```

Frontend (proxies `/api` to :8000):
```bash
cd frontend
npm install
npm run dev        # http://127.0.0.1:5173  (deep-link screens with ?s=0..6)
```

Tests:
```bash
cd backend && ../.venv/bin/python -m pytest -q   # 29 passed
```

API: `GET /api/health|outcome|bootstrap|inbox|leads|trap|permissions|audit|replay`,
`POST /api/leads/webhook`.

## Honest scope

Fictional customer, simulated connectors, deterministic scoring (no LLM call
in the loop — the judgment being proven is deployment design: bootstrapping,
human correction, evidence, permissions, replay). Built with AI assistance.
