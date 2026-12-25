# Five-minute deployment demo

Start Compose as described in [Deployment](DEPLOYMENT.md). Open http://127.0.0.1:8080 and keep .env private. To switch roles replace the password field with the relevant token value and click **Connect / Refresh**. Use a fresh project or note the starting runtime counts.

### 0:00 to 1:00 | Intake and evidence

Connect with ENGINE_TOKEN. Show **Outcome** and distinguish seed history from runtime. Open **Live lead**, leave success selected and click **Harbor Foods**. A manager claims 150 employees and the simulated enrichment shows 140. The score is 44 and the state is approval. Read the three citations and note the ID.

Click **Harbor Foods** again without changing the event. The same ID remains and the count stays flat. Changing the sample under the same key produces 409.

### 1:00 to 2:00 | Contradiction

Click **New event**, then **TinyCo**. The claim of 500 conflicts with evidence of 12. The score is capped at 22 and the row is escalated. Open **Refining inbox**. TinyCo has no approve action. Try approving Harbor Foods with the engine token to demonstrate backend denial.

### 2:00 to 3:00 | Human review and routing

Switch to AE_TOKEN. Reject the TinyCo row and approve the Harbor Foods row. In **Live lead**, show Harbor Foods with the original approval recommendation, current routed state and delivered receipt. TinyCo has no delivery. For an optional manual escalation, submit another Harbor Foods event as engine and choose escalate as AE.

### 3:00 to 4:00 | Recover a timeout

Switch to ENGINE_TOKEN on **Live lead**. Click **New event**, select timeout and click **Northwind Logistics**. The lead qualifies but the CRM shows timeout. Switch to FDE_TOKEN and click **Retry as FDE** on that row. The delivery becomes delivered. The retry control disappears.

### 4:00 to 5:00 | Audit and regression gate

In **Permissions & audit**, trace the Northwind ID through timeout, retry and delivery. Find the Harbor review and its receipt. On **Outcome**, without the optional event, expect three more runtime leads, two deliveries and one additional contradiction escalated at intake. State that downstream conversion is unknown.

Open **Replay gate**. The proposed rule trusts claimed headcount and would route traps including TinyCo. Promotion is blocked on the fixed historical cohort. This scoring regression check is independent of webhook duplicate protection.
