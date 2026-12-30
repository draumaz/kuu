#!/usr/bin/env python3
"""Run the built Active Screen tile and posture service on Linux without a phone.

Build PostureProcessor first, then run python3 check_tile.py /path/to/aosp.
Only the Android services, sensors and display/touch hardware are stand-ins.
The state transitions and panel selection come from the product classes.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as xml


# Provide the narrow Android API used by the click path. Leave uncalled Android
# types on the product framework classpath and fail if the path logs a HAL error.
STUBS = {
    "android.app.Service": "extends android.content.Context {}",
    "android.content.Context": """{
        public boolean processesReady;
        public int launcherBroadcasts;
        public void sendBroadcastAsUser(Intent i, android.os.UserHandle u) {
            if (!"com.thain.duo.LAUNCHER_RESTART".equals(i.action)) throw new AssertionError(i.action);
            if (!processesReady && (i.flags & Intent.FLAG_RECEIVER_REGISTERED_ONLY_BEFORE_BOOT) == 0)
                throw new IllegalStateException("Cannot broadcast before boot completed");
            if ((i.flags & Intent.FLAG_RECEIVER_REGISTERED_ONLY) != 0)
                throw new AssertionError("Post-boot delivery must remain unrestricted");
            launcherBroadcasts++;
        }
        public ContentResolver getContentResolver() { return null; }
        public String getString(int id) {
            // STRINGS
            throw new AssertionError(id);
        }
    }""",
    "android.content.Intent": """{
        public static final int FLAG_RECEIVER_REGISTERED_ONLY_BEFORE_BOOT = 0x04000000;
        public static final int FLAG_RECEIVER_REGISTERED_ONLY = 0x40000000;
        public final String action;
        public int flags;
        public Intent(String action) { this.action = action; }
        public Intent addFlags(int value) { flags |= value; return this; }
    }""",
    "android.os.UserHandle": "{ public UserHandle(int id) {} }",
    "android.os.SystemClock": "{ public static long elapsedRealtime() { return 8000L; } }",
    "android.os.SystemProperties": """{
        public static String get(String k, String v) { return System.getProperty(k, v); }
        public static int getInt(String k, int v) { return Integer.getInteger(k, v); }
    }""",
    "android.os.Looper": "{ public static Looper getMainLooper() { return new Looper(); } }",
    "android.os.Handler": """{
        public Handler(Looper l) {}
        public void removeCallbacksAndMessages(Object o) {}
    }""",
    "android.util.Log": """{
        public static int d(String t, String s) { return 0; }
        public static int e(String t, String s, Throwable x) { throw new AssertionError(s, x); }
        public static int w(String t, String s, Throwable x) { throw new AssertionError(s, x); }
        public static int e(String t, String s) { throw new AssertionError(s); }
    }""",
    "android.service.quicksettings.Tile": """{
        public String subtitle, label, contentDescription, stateDescription;
        public int updates;
        public CharSequence getLabel() { return label; }
        public void setLabel(CharSequence text) { label = text.toString(); }
        public void setSubtitle(CharSequence text) { subtitle = text.toString(); }
        public void setContentDescription(CharSequence text) {
            contentDescription = text == null ? null : text.toString();
        }
        public void setStateDescription(CharSequence text) {
            stateDescription = text == null ? null : text.toString();
        }
        public void setState(int state) {}
        public void updateTile() { updates++; }
    }""",
    "android.service.quicksettings.TileService": """extends android.app.Service {
        public final Tile tile = new Tile();
        public Tile getQsTile() { return tile; }
        public void onTileAdded() {}
        public void onStartListening() {}
        public void onClick() {}
    }""",
    "android.hardware.devicestate.DeviceStateManagerGlobal": """{
        public static DeviceStateManagerGlobal getInstance() { return null; }
    }""",
    "android.provider.Settings": """{
        public static class Global {
            public static int display;
            public static boolean putInt(android.content.ContentResolver r, String key, int value) {
                if (!key.equals("duo_display_composition")) throw new AssertionError(key);
                display = value;
                return true;
            }
        }
    }""",
    "vendor.surface.displaytopology.V1_2.IDisplayTopology": """{
        java.util.List<Integer> panels = new java.util.ArrayList<>();
        static IDisplayTopology getService(boolean retry) {
            return panel -> { panels.add(panel); return 0; };
        }
        int setComposition(int panel);
        default boolean linkToDeath(android.os.IHwBinder.DeathRecipient c, long id) { return true; }
    }""",
    "vendor.surface.touchpen.V1_0.ITouchPen": """{
        java.util.List<Integer> panels = new java.util.ArrayList<>();
        static ITouchPen getService(boolean retry) { return panel -> panels.add(panel); }
        void setDisplayState(int panel);
        default boolean linkToDeath(android.os.IHwBinder.DeathRecipient c, long id) { return true; }
    }""",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aosp", type=Path, help="Built Kuu Android source tree")
    parser.add_argument("--classes", type=Path, default=None,
                        help="Optional directory of freshly compiled PostureProcessor classes")
    parsed = parser.parse_args()
    root = parsed.aosp.resolve()
    classes = parsed.classes.resolve() if parsed.classes else None
    jdk = root / "prebuilts/jdk/jdk25/linux-x86/bin"
    out = root / "out/soong/.intermediates"
    project = Path("packages/thain/services/PostureProcessor")
    jars = [
        out / project / "PostureProcessor/android_common/combined/PostureProcessor.jar",
        out / "frameworks/base/framework-minus-apex/android_common/combined/framework.jar",
    ]
    for jar in jars:
        if not jar.is_file():
            parser.error(f"Build PostureProcessor first. Missing {jar}")
    strings = xml.parse(root / project / "src/main/res/values/strings.xml")
    labels = "\n".join(
        f'if (id == com.thain.duo.R.string.{item.get("name")}) return {json.dumps(item.text)};'
        for item in strings.findall("string") if item.get("name").startswith("active_screen")
    )
    with TemporaryDirectory() as td:
        sources = [Path(__file__).with_name("TileTest.java")]
        for name, body in STUBS.items():
            pkg, cls = name.rsplit(".", 1)
            kind = "interface" if pkg.startswith("vendor.") else "class"
            body = body.replace("// STRINGS", labels)
            path = Path(td) / f"{cls}.java"
            path.write_text(f"package {pkg}; public {kind} {cls} {body}\n")
            sources.append(path)
        entries = [td]
        if classes is not None:
            entries.append(classes)
        entries.extend(jars)
        cp = os.pathsep.join(map(str, entries))
        subprocess.run([jdk / "javac", "-proc:none", "-cp", cp, "-d", td, *sources], check=True)
        subprocess.run([jdk / "java", "-cp", cp, "TileTest"], check=True)


if __name__ == "__main__":
    main()
