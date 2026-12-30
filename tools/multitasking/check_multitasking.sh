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

# Compile the real placement logic with small host views. The Google app has
# a different Build.DEVICE from the real display. Keep that distinction here.
assistant="$aosp/frameworks/base/core/java/com/android/internal/policy/DuoAssistantPanel.java"
sed -e '/^import android\./{ /import android.os.Build;/!d; }' \
    -e 's/v.getClass().getName()/v.className/g' "$assistant" > "$out/DuoAssistantPanel.java"
"$jdk/javac" -J-Xmx128m --release 17 -cp "$out" -d "$out" \
    "$out/DuoAssistantPanel.java" "$here/DuoAssistantPlacementTest.java"
"$jdk/java" -ea -Xmx128m -Ddevice=tokay -cp "$out" \
    com.android.internal.policy.DuoAssistantPlacementTest

"$jdk/javac" -J-Xmx128m --release 17 -cp "$out" -d "$out" \
    "$aosp/frameworks/base/packages/SoundPicker/src/com/android/soundpicker/DuoSoundPanel.java" \
    "$here/DuoSoundPanelTest.java"
"$jdk/java" -ea -Xmx128m -cp "$out" com.android.soundpicker.DuoSoundPanelTest
