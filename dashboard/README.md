# Studio Command Dashboard

Local-first analytics, queue calendar, and 1440p review theater for all 10 Instagram Reels accounts.

## Quick Start

```bash
cd dashboard
npm install
npm run build
npm start
```

Open [http://localhost:3000](http://localhost:3000).

- Binds strictly to `127.0.0.1:3000` (local-only, zero login friction).
- Reads live 10-account metrics from `../stats/dashboard-data.json` (auto-refreshed every 6 hours by `.github/workflows/stats-sync.yml` or on demand via **Sync Live Stats**).
- Streams local 1440p staging `.mp4` Reels with HTTP `206` seeking and persists Approve / Needs Fix / Reject notes locally.
