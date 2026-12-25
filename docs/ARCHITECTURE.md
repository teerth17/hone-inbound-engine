# Architecture

## Request flow

1. Vite builds the seven-screen React application. Compose serves the bundle and API from one FastAPI process. Development uses the existing Vite proxy. Cross-origin API access receives no CORS grants.
2. The engine posts JSON to /api/leads/webhook with a bearer token, Idempotency-Key and optional Simulation header (success, timeout or failure). The form supplies both the claimed headcount and simulated enrichment. No independent verification occurs.
3. Pydantic validates company, title, email shape, optional industry and bounded integer counts. SQLite serializes writers with BEGIN IMMEDIATE. The requests table binds a unique event key to normalized input and simulation mode. A matching retry returns current state. Changed input returns 409. Distinct keys represent distinct events even for one company.
4. Scoring awards up to 60 points for observed size, 25 for title and 15 for consistency. Claims of at least 100 with evidence below 20% trigger escalation and a score cap of 22. Otherwise 60+ qualifies, 35 to 59 needs approval and lower scores are rejected.
5. The decisions table retains the original score JSON, citations and recommendation (decision), current disposition (state) and delivery status. Audit writes and CRM effects share the transaction. Unexpected exceptions roll back all writes. A simulated negative delivery result commits as recoverable work.

| Current state | Actor and action | Result |
|---|---|---|
| approval | AE approves, rejects or escalates | routed, rejected or escalated |
| escalated without contradiction | AE approves or rejects | routed or rejected |
| contradictory escalation | AE rejects | rejected |
| routed with failure or timeout | FDE retries | delivered |

Routed means authorized for routing. Only delivered has a simulated CRM receipt. The CRM table has one primary key per lead. The simulation models failures before acceptance and a successful manual retry. A real remote service would need an outbox, downstream idempotency and reconciliation for ambiguous timeouts. No network I/O belongs inside this SQLite write lock.

## Persistence and measurement

Startup creates missing tables and populates the lead table only when it did not exist. Existing original-schema leads receive missing snapshots once. Exact matches to the original fixtures count as seed. Other pre-existing rows count as legacy and remain accessible through GET /api/leads outside both dashboard cohorts. Old audit entries are retained verbatim. Historical routed recommendations generate no deliveries.

GET /api/outcome keeps seed metrics at the top level and runtime counts under runtime. Contradiction leakage divides initial automatic routes of contradictory leads by all contradictions. The replay endpoint always uses the 50 labeled fixtures in code, separately from the mutable store. Its fixes count includes hypothetical upgrades of borderline cases, which lack sales validation.

## Security and limits

All three roles can read demo data. The API checks action permissions on every write. Health, static assets and API schema are public. Tokens are environment values held in browser memory while connected. A shared role cannot identify an individual. Keep the service on loopback. No tenant separation, TLS termination, rate limits or enterprise identity provider are included.

Request logs allow only a generated correlation ID, role, route template and status. The response X-Correlation-ID links to audit details. Audit records contain fictional company names and local SQLite retains raw submissions including email. Access to the volume grants access to these records. There is no tamper protection or expiry. The UI refreshes on demand and after writes, fetching the whole lead list. This suits a small single-writer demo.
