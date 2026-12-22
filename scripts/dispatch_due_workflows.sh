#!/usr/bin/env bash
# Exact-minute GitHub Actions workflow_dispatch trigger for ReelStudio.
# Eliminates GitHub Actions' 3-10 hour `on: schedule` cron drops while keeping
# posting 100% idempotent (GitHub's runner posts ONLY if a slot is genuinely due).
# Never touches the local git working tree.
set -euo pipefail

export PATH="/home/lm1/.local/bin:/usr/local/bin:/usr/bin:/bin:${PATH:-}"
REPO_DIR="/home/lm1/BibleVerseDaily"
LOG_DIR="/home/lm1/.local/state/reelstudio-dispatch"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/dispatch.log"

PT_HM="$(TZ=America/Los_Angeles date +%H:%M)"
PT_H="$(TZ=America/Los_Angeles date +%H)"
PT_M="$(TZ=America/Los_Angeles date +%M)"
NOW_ISO="$(date -Iseconds)"

log() {
  echo "[$NOW_ISO PT=$PT_HM] $*" >> "$LOG_FILE"
}

cd "$REPO_DIR"

# 1. Trigger reels.yml (mode=scheduled) during active posting hours 10:00..20:35 PT
#    (covers every :00 and :30 account slot plus a catch-up sweep at 20:31 PT).
HOUR_NUM=$((10#$PT_H))
if [ "$HOUR_NUM" -ge 10 ] && [ "$HOUR_NUM" -le 20 ]; then
  ACTIVE_STATUS="$(gh run list --workflow=reels.yml --limit 1 --json status --jq '.[0].status // ""' 2>/dev/null || echo "")"
  if [ "$ACTIVE_STATUS" = "in_progress" ] || [ "$ACTIVE_STATUS" = "queued" ]; then
    log "reels.yml already $ACTIVE_STATUS — skipping dispatch"
  else
    if gh workflow run reels.yml -f mode=scheduled >/dev/null 2>&1; then
      log "Dispatched reels.yml (mode=scheduled)"
    else
      log "ERROR: failed to dispatch reels.yml"
    fi
  fi
fi

# 2. Trigger softspots.yml (scheduled=true) on its 12:00 and 19:00 PT slots (with :31 retry)
if [ "$HOUR_NUM" -eq 12 ] || [ "$HOUR_NUM" -eq 19 ]; then
  SS_STATUS="$(gh run list --workflow=softspots.yml --limit 1 --json status --jq '.[0].status // ""' 2>/dev/null || echo "")"
  if [ "$SS_STATUS" = "in_progress" ] || [ "$SS_STATUS" = "queued" ]; then
    log "softspots.yml already $SS_STATUS — skipping dispatch"
  else
    if gh workflow run softspots.yml -f scheduled=true >/dev/null 2>&1; then
      log "Dispatched softspots.yml (scheduled=true)"
    else
      log "ERROR: failed to dispatch softspots.yml"
    fi
  fi
fi
