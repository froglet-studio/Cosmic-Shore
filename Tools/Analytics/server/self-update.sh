#!/usr/bin/env bash
# Froglet Analytics nightly self-update (Shombith, 2026-11-06). Installed by setup-analytics-vm.sh as
# /usr/local/bin/froglet-analytics-update and run by the froglet-analytics-update.timer every night at 04:20 UTC (before
# the 05:00 nightly read), as root. Safe to run by hand at any time:  sudo froglet-analytics-update
#
#  1. Fetches the branch the server follows (/var/lib/froglet-analytics/branch, default bleeding-edge).
#  2. Once that branch has been merged into bleeding-edge (or deleted after its merge), it follows bleeding-edge from
#     then on, by itself.
#  3. If there is newer code, it checks it out and runs the server's own tests on it. Pass: it restarts the service.
#     Fail: it goes back to the code that was running and leaves the service untouched; it tries again the next night.
#  4. It never touches the data, the keys or the config.
#  5. It also runs on request (Shombith, 2026-12-23: updates through GitHub Actions, never a terminal): the "Analytics
#     update" workflow in Cosmic-Shore POSTs /v1/update with an admin key, the server writes $BASE/update-requested,
#     and froglet-analytics-update.path (installed here, so a VM set up before it gets it on its next update) starts
#     this script as root. Cosmic-Shore is public, so a missing or expired GitHub token never blocks the fetch.
set -uo pipefail
BASE=/var/lib/froglet-analytics
REPO="$BASE/repo"
SVC=froglet-analytics
SERVER="$REPO/Tools/Analytics/server"
log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*"; }
as() { sudo -u "$SVC" -H "$@"; }

BRANCH="$(cat "$BASE/branch" 2>/dev/null || echo bleeding-edge)"
FROM_BRANCH="$BRANCH"
rm -f "$BASE/update-requested"

# The request watcher: POST /v1/update leaves $BASE/update-requested; this path unit runs the update for it.
PATH_UNIT=/etc/systemd/system/froglet-analytics-update.path
WANT_PATH_UNIT="[Unit]
Description=Froglet Analytics update on request (POST /v1/update, from the Analytics update workflow)

[Path]
PathExists=$BASE/update-requested
Unit=froglet-analytics-update.service

[Install]
WantedBy=multi-user.target"
if [ "$(cat "$PATH_UNIT" 2>/dev/null)" != "$WANT_PATH_UNIT" ]; then
  printf '%s\n' "$WANT_PATH_UNIT" > "$PATH_UNIT"
  systemctl daemon-reload
  systemctl enable --now froglet-analytics-update.path >/dev/null 2>&1
  log "installed froglet-analytics-update.path (updates on request)"
fi

TOKEN="$(cat "$BASE/github-token" 2>/dev/null || true)"
PUBLIC="https://github.com/froglet-studio/Cosmic-Shore.git"
URL="$PUBLIC"
[ -n "$TOKEN" ] && URL="https://x-access-token:${TOKEN}@github.com/froglet-studio/Cosmic-Shore.git"
fetch() {
  as git -C "$REPO" fetch --quiet "$URL" "+refs/heads/$1:refs/remotes/origin/$1" 2>/dev/null && return 0
  [ "$URL" = "$PUBLIC" ] && return 1
  # An expired token (froglet-analytics-vm, 2026-12) must not stop updates: the repository is public.
  log "the GitHub token was refused; fetching without it"
  URL="$PUBLIC"
  as git -C "$REPO" fetch --quiet "$URL" "+refs/heads/$1:refs/remotes/origin/$1" 2>/dev/null
}

if ! fetch bleeding-edge; then
  log "could not reach GitHub; staying on $(as git -C "$REPO" rev-parse --short HEAD)"
  exit 0
fi
if [ "$BRANCH" != "bleeding-edge" ]; then
  if ! fetch "$BRANCH" || as git -C "$REPO" merge-base --is-ancestor "origin/$BRANCH" origin/bleeding-edge; then
    log "$BRANCH is merged into bleeding-edge (or gone): following bleeding-edge from now on"
    BRANCH="bleeding-edge"
  fi
fi

OLD="$(as git -C "$REPO" rev-parse HEAD)"
NEW="$(as git -C "$REPO" rev-parse "origin/$BRANCH")"
if [ "$OLD" = "$NEW" ]; then
  [ "$BRANCH" != "$FROM_BRANCH" ] && echo "$BRANCH" > "$BASE/branch"
  log "up to date on $BRANCH at ${NEW:0:9}"
  exit 0
fi

as git -C "$REPO" sparse-checkout set --no-cone /Tools/Analytics/server/ /Tools/Analytics/console/ /Docs/Analytics/EVENT_SCHEMA.json
as git -C "$REPO" checkout --quiet -B "$BRANCH" "$NEW"
if as env FROGLET_ANALYTICS_CONFIG="$BASE/config.json" "$BASE/venv/bin/python" "$SERVER/analytics_server.py" --self-test \
     > "$BASE/last-update-tests.log" 2>&1; then
  echo "$BRANCH" > "$BASE/branch"
  chown "$SVC:$SVC" "$BASE/branch"
  install -m 755 "$SERVER/self-update.sh" /usr/local/bin/froglet-analytics-update
  systemctl restart "$SVC"
  log "updated $BRANCH ${OLD:0:9} -> ${NEW:0:9}; tests passed; service restarted"
else
  as git -C "$REPO" checkout --quiet -B "$FROM_BRANCH" "$OLD"
  log "tests FAILED on ${NEW:0:9} ($BRANCH); kept ${OLD:0:9}. Details: $BASE/last-update-tests.log"
  exit 1
fi
