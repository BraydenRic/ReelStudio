# Studio Command Dashboard

Private analytics, queue calendar, and 1440p local review theater for all 10 Instagram Reels accounts.

## Local Studio Mode (Zero Login + 1440p Review Theater)

```bash
cd dashboard
npm install
npm run build
npm run start:local
```

Open [http://localhost:3000](http://localhost:3000). Local mode binds strictly to `127.0.0.1`, streams local 1440p staging `.mp4` files with full seeking, persists Approve / Needs Fix / Reject notes to disk, and lets you trigger live GitHub Actions stats syncs in one click.

## Private Vercel Cloud Deploy (Locked Strictly to Your Email)

1. Import `BraydenRic/BibleVerseDaily` in Vercel and set **Root Directory** to `dashboard`.
2. Add these Environment Variables in Vercel:
   - `AUTH_SECRET` — generate with `openssl rand -base64 32`
   - `ALLOWED_EMAILS` — your email address (comma-separated if you want more than one)
   - `GOOGLE_CLIENT_ID` & `GOOGLE_CLIENT_SECRET` (or `GITHUB_ID` & `GITHUB_SECRET`)
3. Set your OAuth callback URL to `https://<your-vercel-domain>/api/auth/callback/google` (or `/github`).
4. Deploy! Every 6 hours `.github/workflows/stats-sync.yml` refreshes `stats/dashboard-data.json`, triggering a fresh automatic update on Vercel.
