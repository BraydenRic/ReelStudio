# Studio Command Dashboard

Private analytics, queue calendar, and 1440p local review theater for all 10 Instagram Reels accounts.

## Local Studio Mode (Zero Login + 1440p Review Theater)

```bash
cd dashboard
npm install
npm run build
npm run start:local
```

Open [http://localhost:3000](http://localhost:3000). Local mode binds strictly to `127.0.0.1`, streams local 1440p staging `.mp4` files with full seeking, persists Approve / Needs Fix / Reject notes locally, and triggers live GitHub Actions stats syncs in one click.

## Private Vercel Cloud Mode (Firebase Google Sign-In)

- Secured by Firebase Google Sign-In + server-side cryptographic JWKS verification (`jose`) against Google's Firebase public keys.
- Fail-closed email allowlist (`ALLOWED_EMAILS`) enforced on every route and API via Edge middleware (`src/middleware.ts`) and `HttpOnly` JWT session cookies.
- Automatically refreshes every 6 hours when `.github/workflows/stats-sync.yml` commits updated live stats to `main`.
