#!/usr/bin/env bash
# Run from any directory with an AOSP checkout, optionally followed by more IMU captures.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
aosp=$(cd "$1" && pwd)
shift
src=$aosp/packages/thain/services/PostureProcessor/src/main/java/com/thain/duo/veil
jdk=$aosp/prebuilts/jdk/jdk25/linux-x86/bin
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
"$jdk/javac" -J-Xmx192m --release 17 -d "$out" "$src"/{PostureClassifier,VeilMotion}.java \
    "$here/MotionTest.java"
"$jdk/java" -Xmx128m -cp "$out" com.thain.duo.veil.MotionTest \
    "$here"/../screen_picker/data/*.csv "$@"
