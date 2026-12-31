#!/usr/bin/env bash
# Linux host entry point. The build sees private material only at a read-only mount.
set -euo pipefail
umask 077
here=$(dirname "$(realpath "$0")")
kuu=$(realpath "$here/../..")
tree=$(realpath "${1:?AOSP root}")
keys=$(realpath -e -- "${KUU_SIGNING_DIR:?Set KUU_SIGNING_DIR for private signing}")
mode=${2:-}
[[ -O "$keys" && $(stat -c %a "$keys") == 700 ]]
[[ "$keys/" != "$tree/"* && "$keys/" != "$kuu/"* ]]
[[ -z $(find "$keys" \( -type l -o ! -user "$(id -un)" -o -perm /077 \) -print -quit) ]]
[[ ! -L "$tree/vendor/kuu-signing" ]]
mkdir -p "$tree/vendor/kuu-signing" "$tree/out"
[[ -z $(ls -A "$tree/vendor/kuu-signing") ]]
[[ ${LUNCH:-treble_arm64_bgN-cp4a-user} == treble_arm64_bgN-cp4a-user ]]
exec 9>"$tree/out/.kuu-private-lock"
flock -n 9
bash "$here/configure.sh" "$keys"
python3 "$here/check-keys.py" "$keys" "$tree"
identity=$(sha256sum "$keys"/{SHA256SUMS,APEX-SHA256SUMS,NESTED-SHA256SUMS,keys.mk,Android.bp} | sha256sum | cut -d' ' -f1)
marker="$tree/out/.kuu-private"
if [[ $mode == fast || $mode == siso ]]; then
    [[ -f "$marker" && $(cat "$marker") == "$identity" ]] || {
        echo 'Run a full private build before using fast mode.' >&2; exit 1; }
fi
echo pending > "$marker"
# Leave the checked-in Android sources free of signing keys. Do not publish this container.
docker run --rm --network=none --cap-drop ALL --security-opt=no-new-privileges \
    --user "$(id -u):$(id -g)" --memory 23g --memory-swap 43g --cpus 12 --pids-limit 700 \
    -e KUU_USB_IMAGE_TEST="${KUU_USB_IMAGE_TEST:-false}" \
    -e JOBS="${JOBS:-4}" -e GOMAXPROCS=6 -e GOMEMLIMIT=16100MiB -e GOGC=65 \
    -e JAVA_TOOL_OPTIONS=-XX:ActiveProcessorCount=6 -e KUU_SIGNING_DIR="$tree/vendor/kuu-signing" \
    -v "$tree:$tree" -v "$kuu:$kuu:ro" --mount "type=bind,src=$keys,dst=$tree/vendor/kuu-signing,readonly" \
    -w "$tree" kuu-a17-builder bash "$kuu/skills/kuu-system-image-build/scripts/build-image.sh" "$tree" "$mode"
bash "$kuu/skills/kuu-system-image-build/scripts/verify-image.sh" "$tree"
echo "$identity" > "$marker"
