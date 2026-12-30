# Deploying Vera

Run a single worker and use persistent storage for `VERA_STATE_DIR` if the service must recover conversations after restart.

```powershell
python -m pytest -q
.\tools\verify.ps1
python -m uvicorn app:app --port 8080
```

## Settings

| Variable | Example | Notes |
|---|---|---|
| `VERA_TEAM_NAME` | `Example team` | exactly as registered |
| `VERA_TEAM_MEMBERS` | `Member1,Member2` | comma-separated |
| `VERA_CONTACT_EMAIL` | `you@example.com` | judge contact; never ship the placeholder |
| `VERA_VERSION` | `1.0.0` | bump per resubmission |
| `VERA_SUBMITTED_AT` | `2026-09-28T09:00:00Z` | set when you submit |
| `VERA_APPROACH` | one-liner | shown in metadata |
| `VERA_STATE_DIR` | `/data` (Fly volume) or default | journal + conversations |
| `VERA_LLM_PROVIDER` / `VERA_LLM_MODEL` / `VERA_LLM_API_KEY` | `gemini` / `gemini-2.5-flash` / key | **optional** — without them the bot runs the deterministic floor, which is fully scoreable |

Never leave `contact_email: not-provided@example.invalid` or
`submitted_at: "not submitted"` in the deployed metadata — the judge reads
them first.

## Fly.io

```bash
fly auth login
fly launch --no-deploy --now --dockerfile deploy/Dockerfile
fly volumes create vera_state --size 1 --region bom
fly secrets set VERA_TEAM_NAME=... VERA_TEAM_MEMBERS=... VERA_CONTACT_EMAIL=...
fly secrets set VERA_VERSION=1.0.0 VERA_SUBMITTED_AT=2026-09-28T09:00:00Z
fly deploy
```

Then in `fly.toml` **keep the machine always on** (in-memory conversation
state + the judge polls repeatedly):

```toml
[http_service]
  internal_port = 8080
  force_https = true
  [http_service.checks]
    interval = "15s"
    path = "/v1/healthz"

[vm]
  min_machines_running = 1
```

Mount the volume at `/data` and set `VERA_STATE_DIR=/data`. Verify:
`curl https://<app>.fly.dev/v1/healthz` → `{"status":"ok",...}`.

## Railway or Render

**This repo ships a Render blueprint (`render.yaml` at the root).** Fastest
path: Render dashboard → New → **Blueprint** → select your GitHub repo →
apply. It creates the Docker web service with health check `/v1/healthz`
and prompts for the secret values (`VERA_LLM_API_KEY`, team identity fields).

Manual setup, if you prefer:

1. New service → Deploy from repo → **Docker** (uses `deploy/Dockerfile`,
   which runs `deploy/run.sh`: `uvicorn app:app --workers 1 --timeout-keep-alive 75`).
2. Set the env vars from the table above in the dashboard.
3. Attach a persistent disk mounted at `/data` (`VERA_STATE_DIR=/data`).
4. **Disable scale-to-zero / use a paid always-on instance.** Render's free
   tier sleeps after 15 min idle — a sleeping bot misses healthz polls (−10)
   and ticks (−1 each). This is the #1 way submissions die.
5. Health check path: `/v1/healthz`, port 8080.

## Docker with Caddy

```bash
git clone https://github.com/ANDER0098/vera-render_magicpin.git /opt/vera && cd /opt/vera
docker build -f deploy/Dockerfile -t vera .
docker run -d --name vera --restart unless-stopped \
  -p 127.0.0.1:8080:8080 -v /opt/vera_state:/var/lib/vera \
  -e VERA_TEAM_NAME=... -e VERA_CONTACT_EMAIL=... vera
```

Caddyfile (automatic HTTPS, no cert fiddling):

```
your-domain.com {
        reverse_proxy 127.0.0.1:8080
}
```

Systemd/Caddy auto-starts on boot; `--restart unless-stopped` covers crashes.

## Submission checks

- [ ] `curl https://<host>/v1/healthz` returns 200 from a machine **outside** your network
- [ ] `/v1/metadata` shows real team name, members, contact email, submitted_at
- [ ] `/v1/context` idempotent on `(scope, context_id, version)` — same version replay → 409 `stale_version`
- [ ] `/v1/tick` returns `{"actions": []}` within budget even when idle (our cap: ~7.4s compose wait, well under 30s)
- [ ] `/v1/reply` answers any conversation (unknown/empty payloads degrade to `action: end`)
- [ ] State persists across calls in one process: single uvicorn worker (`deploy/run.sh` enforces `--workers 1`)
- [ ] `judge_simulator.py` against the deployed URL scores non-zero
- [ ] URL submitted via the portal; `submission.jsonl` (30 lines) + `README.md` attached
