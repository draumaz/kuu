#!/usr/bin/env bash
# Run the compiled power and display policy without an Android runtime or a connected phone.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
aosp=$(cd "${1:?Usage: check_power.sh AOSP_ROOT}" && pwd)
jdk="$aosp/prebuilts/jdk/jdk25/linux-x86/bin"
intermediates="$aosp/out/soong/.intermediates/frameworks/base"
services="$intermediates/services/core/services.core.unboosted/android_common/combined/services.core.unboosted.jar"
framework="$intermediates/framework-minus-apex/android_common/combined/framework.jar"
test -r "$services" && test -r "$framework" || { echo 'Build services and framework first.' >&2; exit 1; }
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cd "$out"
# The identity varies per JVM. Android normally reads it from the boot properties.
cat >Build.java <<'JAVA'
package android.os;
public final class Build {
    public static final String DEVICE = System.getProperty("device");
    public static final String HARDWARE = System.getProperty("hardware");
}
JAVA
cat >Slog.java <<'JAVA'
package android.util;
public final class Slog {
    public static int i(String tag, String text) { return 0; }
}
JAVA
cat >DisplayPowerProximityStateController.java <<'JAVA'
package com.android.server.display;
import android.hardware.display.DisplayManagerInternal.DisplayPowerRequest;
public final class DisplayPowerProximityStateController {
    public void updateProximityState(DisplayPowerRequest request, int state) {}
    public boolean isScreenOffBecauseOfProximity() { return false; }
}
JAVA
cp="$services:$framework"
"$jdk/javac" -J-Xmx256m -proc:none --release 21 -d . -cp "$cp" \
    ./*.java "$here/PowerTest.java"
check() {
    "$jdk/java" -Xmx128m -cp ".:$cp" -Ddevice="$1" -Dhardware="$2" \
        com.android.server.power.PowerTest "$3"
}
check duo surfaceduo yes
check duo surfaceduo2 no
check duo2 surfaceduo no
check generic generic no
