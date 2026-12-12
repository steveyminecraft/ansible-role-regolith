#!/bin/sh
# Keep X idle/DPMS off. When Firefox or Jellyfin is playing audio, also
# call the freedesktop screensaver inhibit so xss-lock does not fire.
set -eu

DISPLAY="${DISPLAY:-:0}"
export DISPLAY

PYTHON="${PYTHON:-/usr/bin/python3}"
INTERVAL="${INTERVAL:-15}"

firefox_media_active() {
  if ! command -v pactl >/dev/null 2>&1; then
    return 1
  fi
  pactl --format=json list sink-inputs 2>/dev/null | "$PYTHON" -c '
import json
import sys

try:
    data = json.load(sys.stdin)
except Exception:
    raise SystemExit(1)

for sink in data:
    if sink.get("corked"):
        continue
    props = sink.get("properties") or {}
    blob = " ".join(
        str(props.get(key, ""))
        for key in (
            "application.name",
            "application.process.binary",
            "media.name",
        )
    ).lower()
    if "firefox" in blob or "jellyfin" in blob:
        raise SystemExit(0)
raise SystemExit(1)
'
}

apply_idle_off() {
  if command -v xset >/dev/null 2>&1; then
    xset s off || true
    xset -dpms || true
    xset s noblank || true
  fi
}

ensure_xssproxy() {
  if command -v xssproxy >/dev/null 2>&1; then
    pgrep -x xssproxy >/dev/null 2>&1 || xssproxy >/dev/null 2>&1 &
  fi
}

inhibit_screensaver() {
  if command -v xdg-screensaver >/dev/null 2>&1; then
    xdg-screensaver reset || true
    xdg-screensaver suspend "$DISPLAY" || true
  fi
}

apply_idle_off
ensure_xssproxy

while true; do
  apply_idle_off
  ensure_xssproxy
  if firefox_media_active; then
    inhibit_screensaver
  fi
  sleep "$INTERVAL"
done
