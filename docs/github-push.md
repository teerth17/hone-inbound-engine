# Push this repo to GitHub (run on your machine)

The local repo already has step-by-step commits. You only create the empty
GitHub repo and push — no code changes needed.

1. Create a new **empty** repository named `hone-inbound-engine` under your
   account (github.com/new — no README, no .gitignore, no license, so the
   push is clean).
2. Copy this folder to your machine (or work in it directly), then paste:

```bash
cd hone-inbound-engine
git remote add origin https://github.com/teerth17/hone-inbound-engine.git
git branch -M main
git push -u origin main
```

3. Check the commit history reads step by step:

```bash
git log --oneline --reverse
```

Expected history (oldest first):

```
chore: project scaffold and gitignore
feat(backend): modular FastAPI engine — models, scoring, evidence, replay, permissions, audit
feat(backend): seed 50 fictional leads with trap/borderline/qualified mix
test(backend): 29 tests for scoring, replay gate, permissions, audit, API
feat(frontend): React/TS app with one component per screen
docs: architecture README, video script, founder DM, packet summary
docs: refreshed screenshots of all seven screens
```

If GitHub asks for credentials, use your normal GitHub login / personal
access token on your machine — never paste a token into chat.
