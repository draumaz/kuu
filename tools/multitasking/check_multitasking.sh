#!/usr/bin/env bash
# Host-side checks for Duo drag haptic throttling and panel/nested split layout invariants.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
aosp=$(cd "$1" && pwd)
jdk=$aosp/prebuilts/jdk/jdk25/linux-x86/bin
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
# DuoPanels uses only the Build.DEVICE field from Android.
cat > "$out/Build.java" <<'JAVA'
package android.os;
public class Build {
    public static final String DEVICE = System.getProperty("device");
}
JAVA
"$jdk/javac" -J-Xmx192m --release 17 -d "$out" \
    "$aosp/frameworks/base/libs/WindowManager/Shell/src/com/android/wm/shell/common/split/DuoDragHapticHelper.java" \
    "$aosp/frameworks/base/core/java/com/android/internal/policy/DuoPanelGeometry.java" \
    "$out/Build.java" "$aosp/packages/apps/Launcher3/src/com/android/launcher3/util/DuoPanels.java" \
    "$here/DuoPickerTest.java" \
    "$here/DragHapticTest.java" \
    "$here/DuoLayoutInvariantTest.java"
"$jdk/java" -Xmx128m -cp "$out" DragHapticTest
"$jdk/java" -Xmx128m -cp "$out" DuoLayoutInvariantTest
for device in duo generic; do
    "$jdk/java" -Xmx128m -Ddevice="$device" -cp "$out" DuoPickerTest
done
