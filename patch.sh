#!/bin/bash
set -e
root="$(readlink -f -- "$1")"
queue="$root/patches/$2"
if [[ "$2" == duo ]]; then
    tmp=$(mktemp -d "$root/.kuu-patches.XXXXXXXX")
    trap 'rm -rf -- "$tmp"' EXIT
    cp -rs "$queue" "$tmp/duo"
    queue="$tmp/duo"
    python3 "$root/components/prepare.py" "$queue"
fi

for dir in "$queue"/*; do
    project=${dir##*/}
    p="$(tr _ / <<<"$project" | sed -e 's;platform/;;g')"
    [ "$p" == build ] && p=build/make
    [ "$p" == system/fs/fs/mgr ] && p=system/fs/fs_mgr
    [ "$p" == treble/app ] && p=treble_app
    [ "$p" == vendor/hardware/overlay ] && p=vendor/hardware_overlay
    for patch in "$dir"/*.patch; do
        git -C "$p" am -3 "$patch"
    done
done
