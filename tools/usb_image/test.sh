#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
aosp=$(realpath ../../../aosp)
tmp=$(mktemp -d "$aosp/out/kuu-usb.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
python3 -B check.py
usb=$aosp/frameworks/base/services/usb/java/com/android/server/usb
jdk=$aosp/prebuilts/jdk/jdk25/linux-x86/bin
"$jdk/javac" -d "$tmp" "$usb"/KuuImage{Copy,Links,Guard,Switch}.java KuuImageTest.java
"$jdk/java" -cp "$tmp" com.android.server.usb.KuuImageTest
echo "Guard, USB state, recovery and copy checks passed"
