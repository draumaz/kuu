#!/usr/bin/env bash
# Compile the two WM files against existing intermediates, then substitute host fixtures.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
aosp=$(cd "${1:?Usage: check_dim.sh AOSP_ROOT}" && pwd)
wm="$aosp/frameworks/base/services/core/java/com/android/server/wm"
libs="$aosp/out/soong/.intermediates/frameworks/base"
jdk="$aosp/prebuilts/jdk/jdk25/linux-x86/bin"
services="$libs/services/core/services.core.unboosted/android_common/combined/services.core.unboosted.jar"
framework="$libs/framework-minus-apex/android_common/combined/framework.jar"
flags="$libs/com.android.window.flags.window-aconfig-java/android_common/javac/com.android.window.flags.window-aconfig-java.jar"
for jar in "$services" "$framework" "$flags"; do
    test -r "$jar" || { echo "Missing $jar" >&2; exit 1; }
done
cp="$services:$framework:$flags"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cd "$out"
cat >ColorLong.java <<'JAVA'
package androidx.annotation; public @interface ColorLong {}
JAVA
cat >SurfaceControl.java <<'JAVA'
package android.view;
public class SurfaceControl {
    public int getLayerId() { return 1; }
    public static class Transaction {}
    public static class Builder {
        public Builder setParent(SurfaceControl parent) { return this; }
        public Builder setName(String name) { return this; }
        public Builder setCallsite(String name) { return this; }
        public Builder setColorLayer() { return this; }
        public SurfaceControl build() { return new SurfaceControl(); }
    }
}
JAVA
cat >Color.java <<'JAVA'
package android.graphics;
public class Color {
    public static long pack(int color) { return color; }
    public static long pack(float r, float g, float b, float a, ColorSpace cs) { return 0; }
    public static ColorSpace colorSpace(long color) { return null; }
    public static float red(long color) { return 0; }
    public static float green(long color) { return 0; }
    public static float blue(long color) { return 0; }
}
JAVA
javac=("$jdk/javac" -J-Xmx384m -proc:none --release 21 -d .)
"${javac[@]}" -cp "$cp" ColorLong.java "$wm"/Dimmer{,AnimationHelper}.java
"${javac[@]}" -cp ".:$cp" SurfaceControl.java Color.java "$here/DimExitTest.java"
"$jdk/java" -Xmx128m -cp ".:$cp" com.android.server.wm.DimExitTest
