# Deploy pipeline: GitHub builds, Coolify swaps

## How it works

1. Push to `main` in either repo runs `.github/workflows/deploy.yml`.
2. GitHub builds the Docker image and pushes it to GHCR:
   - `ghcr.io/omarelemam49141/alforqan-backend:<commit-sha>` (and `:latest`)
   - `ghcr.io/omarelemam49141/alforqan-frontend:<commit-sha>` (and `:latest`)
3. The workflow sets the Coolify app's image tag to that commit SHA and calls Coolify's deploy API.
4. Coolify pulls the image (seconds), starts a new container next to the old one, waits for the health check, moves traffic, then stops the old container.

The live site keeps serving during the whole build. Nothing is compiled on the production server.

| App      | Health check     | Port |
| -------- | ---------------- | ---- |
| Backend  | `GET /health`     | 8080 |
| Frontend | `GET /api/health` | 3000 |

The backend applies migrations and seeding **before** it starts listening, so `/health` only answers once the new container is ready.

## Rules that keep deploys zero-downtime

- **Migrations must be backward compatible.** For a few seconds the old container runs against the already-migrated database. Add columns/tables in one deploy; drop or rename them in a later deploy.
- **Never** set a custom container name or a host port mapping on either Coolify app. Both disable rolling updates.
- `NEXT_PUBLIC_*` values are baked into the frontend at build time. Change them in GitHub (repo variables), not in Coolify, then re-run the workflow.

## Rollback

Either re-run the workflow for an older commit (Actions → Build & deploy → pick the run → *Re-run jobs*), or in Coolify set the app's image tag to an older commit SHA and press *Deploy*.

---

## One-time setup

Do these in order. The live site keeps running until step 6.

### 1. Coolify API token

1. Coolify → **Settings → Advanced → API access** → *Enabled* → Save.
2. Coolify → **Keys & Tokens → API Tokens → New token**. Give it **write** and **deploy** permissions. Copy it.

### 2. Merge the pipeline

Push the commits that add `deploy.yml` and the health endpoints. The workflow builds and pushes the image, then logs *"Coolify secrets not set yet; deploy skipped"*. Expected.

The old Coolify apps also rebuild this push one last time (auto-deploy is still on). That is fine.

### 3. Let the server pull from GHCR

GHCR packages are private by default. Pick one:

- Make the two packages public (GitHub → your profile → Packages → package → Package settings → Change visibility), **or**
- Create a GitHub classic token with only `read:packages`, then in the Coolify **Terminal** on `localhost` run:
  `docker login ghcr.io -u omarelemam49141` (paste the token as the password).

### 4. Create the new Coolify apps (Docker Image)

Coolify's *Docker Image* is a separate resource type, so create new resources next to the old ones:
**Project → production → New Resource → Docker Image**.

**Backend**

| Setting | Value |
| --- | --- |
| Image | `ghcr.io/omarelemam49141/alforqan-backend:latest` |
| Ports exposes | `8080` |
| Environment variables | Copy every variable from the old backend (Environment Variables → *Developer View*, copy/paste) |
| Persistent storage | Add volume: name `tfcvmb1u6akclolwymw6cm99-alforqan-backend-wwwroot`, path `/app/wwwroot` (same volume as today, so existing uploads stay) |
| Healthcheck | Enabled, path `/health`, port `8080`, interval 5s, timeout 5s, retries 10, start period 60s |
| Advanced → Rolling update drain time | 10 seconds |
| Domain | leave empty for now |

**Frontend**

| Setting | Value |
| --- | --- |
| Image | `ghcr.io/omarelemam49141/alforqan-frontend:latest` |
| Ports exposes | `3000` |
| Environment variables | none needed at runtime |
| Healthcheck | Enabled, path `/api/health`, port `3000`, interval 5s, timeout 5s, retries 10, start period 10s |
| Advanced → Rolling update drain time | 10 seconds |
| Domain | leave empty for now |

Deploy both. In *Deployment Logs* confirm they reach **healthy**.

### 5. GitHub secrets and variables

In **each** repo → Settings → Secrets and variables → Actions:

Secrets:

| Name | Value |
| --- | --- |
| `COOLIFY_URL` | `http://5.75.165.143:8000` |
| `COOLIFY_API_TOKEN` | token from step 1 |
| `COOLIFY_APP_UUID` | the **new** app's UUID (the id after `/application/` in its Coolify URL) |

Frontend repo only. Variables (copy the values from the old frontend app in Coolify):

- `NEXT_PUBLIC_TENANT_API_BASE_URL`
- `NEXT_PUBLIC_HOST_API_BASE_URL`
- `NEXT_PUBLIC_MULTI_TENANCY_MODE`
- `NEXT_PUBLIC_DEFAULT_TENANT_SLUG`

Then re-run the frontend workflow once so the image is built with these values.

### 6. Move the domains (the only switch moment, a few seconds)

For backend then frontend:

1. Old app → **Advanced → Auto deploy** → off. (Otherwise every push rebuilds it on the server again.)
2. Old app → Domains → remove the domain (`api.alforqan.vip` / `alforqan.vip`) → save.
3. New app → Domains → add the same domain → save → *Redeploy* so the proxy picks it up.
4. Check the site. Stop the old app; keep it (stopped) for a week as a fallback, then delete it.

### 7. Verify

Push a small change. Watch Actions finish, then Coolify's deployment log should show the image pull, a healthy new container, and the old one removed, with the site answering throughout.

## Security note

`COOLIFY_URL` is plain HTTP, so the API token travels unencrypted from GitHub to the server. Put the Coolify dashboard behind an HTTPS domain (Settings → General → Instance domain) and update `COOLIFY_URL` when you can.
