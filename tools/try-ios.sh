#!/bin/bash
# Plays the whole game on a virtual iPhone, closes and reopens it, and takes pictures.  tools/try-ios.sh LiarsWelcome.app pictures-folder
set -euo pipefail
app="$1"; out="$2"; id=com.liarswelcome.game; mkdir -p "$out"; log="$out/log.txt"; : > "$log"
phone=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
all=[d for k,v in sorted(json.load(sys.stdin)['devices'].items()) if 'iOS' in k for d in v if d['name'].startswith('iPhone')]
print((next((d for d in reversed(all) if 'Pro' in d['name']), all[-1]))['udid'])")
xcrun simctl boot "$phone"; xcrun simctl bootstatus "$phone" -b >/dev/null; xcrun simctl install "$phone" "$app"
start() { xcrun simctl launch --console-pty "$phone" $id >> "$log" 2>&1 & }
seen() { for i in $(seq "$2"); do grep -q "LIARS-TEST $1" "$log" && return; sleep 1; done; echo "never saw: $1"; }
shot() { xcrun simctl io "$phone" screenshot "$out/$1.png" 2>/dev/null; }
start; seen screen 90; shot 1-home; seen table 40; shot 2-table; seen "table 1" 40; shot 3-solved; seen "mirror" 90; shot 4-mirror; seen "ending" 40; shot 5-ending; seen "done" 30
sleep 3; xcrun simctl terminate "$phone" $id || true; start; seen saved 60; shot 6-reopened; xcrun simctl terminate "$phone" $id || true
grep "LIARS-TEST" "$log" || { tail -40 "$log"; exit 1; }
for want in "fonts true" "pictures missing 0" "sound running" "vibration true" "buttons fit true" "guide hands over true" "table 1 Next table" "unsolved 0, fit true, then One chair is still empty" "daily true" "endless true" "ending Liars welcome" "saved 30 tables, host 2"; do grep -q "$want" "$log" || { echo "WRONG: expected $want"; bad=1; }; done
grep -q "LIARS-TEST error" "$log" && bad=1
[ -z "${bad:-}" ] && echo "played the whole game on a virtual iPhone"
