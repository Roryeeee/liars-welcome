#!/bin/bash
# Starts a virtual Android phone on a GitHub Linux machine and waits until it answers.  bash tools/start-android.sh
# These machines are small and have no graphics chip, so this is Android without the Google apps, on a small screen: same layout as
# a normal phone, a quarter of the pixels.
set -uo pipefail
image="system-images;android-35;default;x86_64"; log="${1:-emulator.log}"
export ANDROID_AVD_HOME="$HOME/.android/avd"; mkdir -p "$ANDROID_AVD_HOME"      # or avdmanager and the emulator look in different folders
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm.rules >/dev/null
sudo udevadm control --reload-rules; sudo udevadm trigger --name-match=kvm
(yes 2>/dev/null || true) | sdkmanager --install "$image" emulator platform-tools > sdk.log 2>&1 || { tail -20 sdk.log; exit 1; }
echo no | avdmanager create avd -n phone -k "$image" -d medium_phone > avd.log 2>&1 || { cat avd.log; exit 1; }
nohup emulator -avd phone -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -cores "$(nproc)" -memory 4096 > "$log" 2>&1 & pid=$!
get() { timeout 5 adb shell "$@" 2>/dev/null | tr -d '\r'; }      # a phone that is still starting can leave adb hanging
until [ "$(get getprop sys.boot_completed)" = 1 ] && get pm path android | grep -q package; do
  kill -0 $pid 2>/dev/null && [ $SECONDS -lt 300 ] || { echo "the virtual phone did not start (${SECONDS}s)"; tail -40 "$log"; exit 1; }
  sleep 2
done
get wm size 540x1200; get wm density 210; get settings put secure immersive_mode_confirmations confirmed
for a in window_animation_scale transition_animation_scale animator_duration_scale; do get settings put global $a 0; done
for i in $(seq 30); do      # a phone that has just started is busy with itself: wait until half of it is idle
  idle=$(get top -b -n 1 -m 1 | grep -oE '[0-9]+%idle' | tr -dc 0-9); [ "${idle:-0}" -ge $(($(nproc) * 50)) ] && break; sleep 2
done
echo "the virtual phone is ready after ${SECONDS}s, ${idle:-?}% of $(nproc)00% idle"
