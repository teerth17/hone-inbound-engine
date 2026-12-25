# Local deployment and recovery

## Compose

Use Docker Desktop with Linux containers or Docker Engine with Compose v2, plus Python 3.12 for token creation. First build requires package and image registry access.

```sh
python demo_tokens.py
docker compose up --build -d --wait
docker compose ps
curl http://127.0.0.1:8080/api/health
```

Run the generator only once. It refuses to overwrite .env. Keep that file private and out of source control. If configuring manually, set ENGINE_TOKEN, AE_TOKEN and FDE_TOKEN to distinct random alphanumeric strings of at least 16 characters. Recreate the service after changes with docker compose up -d --force-recreate --wait. Set DEMO_PORT in .env if 8080 is busy.

The non-root process stores /data/engine.db in the project records volume. Keep the same Compose project name. Use docker compose down to stop and docker compose up -d --wait to resume. Avoid down -v because it deletes records. The host backend/engine.db is separate.

## Development with PowerShell

From the root after generating .env, load just the token assignments into the API process environment.

```powershell
Get-Content .env | ForEach-Object {
  if ($_ -match '^(ENGINE_TOKEN|AE_TOKEN|FDE_TOKEN)=([A-Za-z0-9]+)$') {
    Set-Item "Env:$($Matches[1])" $Matches[2]
  }
}
Set-Location backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --no-access-log
```

In another terminal from the root run the following and open http://127.0.0.1:5173.

```powershell
Set-Location frontend
npm ci
npm run dev
```

DB_PATH overrides the local SQLite file. Back up any existing database before first use. Use the SQLite backup API or copy a cleanly stopped database with its sidecar files. Restore while stopped and preserve write permissions for UID 10001 in Compose.

## Troubleshooting

- Check docker compose logs --tail 50 engine for startup configuration and database errors. Health reads the decisions table. Inspect X-Correlation-ID in the browser network panel to match a request to logs.
- A 401 requires the token value alone in the UI. A 403 indicates the wrong role. A 422 indicates invalid input or a missing event key.
- For 409 refresh current state. Reuse the original key and input after an uncertain result. Select New event only for a distinct submission. Leaving Live lead regenerates the browser event key, so inspect saved rows before resubmitting.
- For a timeout or failure, connect as FDE and retry the saved row. There is no background retry. If the server is unavailable, reconnect and refresh before acting.
- For a locked database, stop competing writers and replay the original event after recovery. Never delete the database to resolve a lock.

## Optional container smoke check

Use a dedicated, initially fresh Compose project with an available port. Run in PowerShell from the root. The script writes one fictional review and expects one runtime record.

```powershell
$env:DEMO_PORT='18088'
docker compose -p honesmoke up -d --build --wait
Get-Content smoke.py | docker compose -p honesmoke exec -T engine python -
docker compose -p honesmoke restart engine
docker compose -p honesmoke up -d --wait
Get-Content smoke.py | docker compose -p honesmoke exec -T engine python - verify
docker compose -p honesmoke down
Remove-Item Env:DEMO_PORT
```
