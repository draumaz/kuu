#!/bin/sh -e
# Record a compact, aspect-preserving bug-repro clip from a Surface Duo over ADB.
#
# Usage:
#   LIM=5 sh tools/duo-record.sh 'brief-bug-description'
#
# Environment overrides:
#   LIM     Recording duration in seconds (default: 5)
#   DUO_ID  Explicit ADB serial (default: auto-detects Surface Duo, wired USB first)

if [ -z "${DUO_ID:-}" ]; then
    # Prefer wired USB Surface Duo, then fall back to wireless ADB Surface Duo.
    DUO_ID="$(adb devices -l | awk '
        $2 == "device" && ($0 ~ /device:duo( |$)/ || $0 ~ /product:duo( |$)/ || $0 ~ /model:Surface_Duo( |$)/) {
            if ($1 !~ /^adb-.*_tcp$/) { wired = $1; exit }
            if (wireless == "") wireless = $1
        }
        END {
            if (wired != "") print wired
            else if (wireless != "") print wireless
        }
    ')"
fi

if [ -z "${DUO_ID:-}" ]; then
    echo "Error: No Surface Duo found in 'adb devices -l'. Set DUO_ID=<serial> to override." >&2
    exit 1
fi

show_touch() { adb -s "$DUO_ID" shell settings put system show_touches "$1" >/dev/null 2>&1 || true; }

F_TITLE="${1:-sr}"
LIM="${LIM:-5}"
REMOTE_PATH="/sdcard/${F_TITLE}.mp4"
TMP_OUT="${F_TITLE}.tmp.mp4"

cleanup() {
    show_touch 0
    adb -s "$DUO_ID" shell rm -f "$REMOTE_PATH" >/dev/null 2>&1 || true
    rm -f "$TMP_OUT"
}
trap cleanup EXIT INT TERM

show_touch 1
cat << EOF
Device: $DUO_ID
Time limit: $LIM seconds
Output: $PWD/${F_TITLE}.mp4
EOF

adb -s "$DUO_ID" shell screenrecord --time-limit "$LIM" "$REMOTE_PATH"
adb -s "$DUO_ID" pull "$REMOTE_PATH" "./${F_TITLE}.mp4"

# Half-scale preserving aspect ratio (even dims for yuv420p across landscape, portrait, and folded).
ffmpeg -y -loglevel error -stats -i "./${F_TITLE}.mp4" \
    -map 0:v:0 \
    -vf "fps=30,scale=trunc(iw/4)*2:trunc(ih/4)*2:flags=lanczos" \
    -c:v libx264 -crf 23 -preset fast -pix_fmt yuv420p -movflags +faststart \
    "$TMP_OUT"

mv -f "$TMP_OUT" "./${F_TITLE}.mp4"
ls -lh "./${F_TITLE}.mp4"
