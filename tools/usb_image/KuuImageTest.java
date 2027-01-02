// SPDX-License-Identifier: Apache-2.0
package com.android.server.usb;

import static com.android.server.usb.KuuImageSwitch.Phase.*;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** Standalone tests of the production state machine and copy loop. No Android, USB or root. */
public final class KuuImageTest {
    static void check(boolean ok) { if (!ok) throw new AssertionError(); }
    static final class Fake implements KuuImageSwitch.Backend {
        String config = "mtp", bits = "010", medium = "", journal;
        boolean stalled, deny, denyLun, locked, mounted;
        final List<String> writes = new ArrayList<>();
        public String config() { return config; }
        public boolean ready(String c) throws IOException {
            if (deny) throw new IOException();
            return !stalled && c.equals(config);
        }
        public boolean owned() { return medium.equals("image"); }
        public boolean empty() { return medium.isEmpty(); }
        public String attributes() throws IOException {
            if (denyLun) throw new IOException();
            return bits;
        }
        public void save(String c, String b) { journal = c + ":" + b; }
        public void select(String c) {
            if (c.startsWith("mass_storage")) check(owned() && bits.startsWith("1"));
            else if (!c.equals("none")) check(empty());
            writes.add(c);
            config = c;
        }
        public void attributes(String value) {
            check(empty() && config.equals("none"));
            bits = value;
        }
        public void mount() {
            check(config.equals("none") && empty() && bits.startsWith("11"));
            medium = "image";
            mounted = true;
        }
        public void eject() throws IOException {
            check(owned() && config.equals("none"));
            if (locked) throw new IOException();
            medium = "";
        }
        public void finish(String c) {
            check(empty() && config.equals(c) && bits.equals("010"));
            journal = null;
        }
    }

    static void copy() throws Exception {
        check(!KuuImageCopy.space(1L << 30, 512));
        check(KuuImageCopy.space((1L << 30) + 512, 512));
        for (int length : new int[]{511, 512, 513, -1}) {
            KuuImageCopy job = new KuuImageCopy();
            job.size = 512;
            job.cancelled = length < 0;
            byte[] data = new byte[length < 0 ? 512 : length];
            Arrays.fill(data, (byte) 73);
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            try {
                job.copy(new ByteArrayInputStream(data), out);
                check(length == 512 && Arrays.equals(data, out.toByteArray()));
            } catch (IOException e) {
                check(length != 512);
                check(out.size() <= 512 && (!job.cancelled || out.size() == 0));
            }
        }
    }

    static void cancelDuringCopy() throws Exception {
        KuuImageCopy job = new KuuImageCopy();
        byte[] source = new byte[512 * 1024];
        job.size = source.length;
        ByteArrayOutputStream out = new ByteArrayOutputStream() {
            @Override public void write(byte[] data, int offset, int count) {
                super.write(data, offset, count);
                job.cancelled = true;
            }
        };
        try {
            job.copy(new ByteArrayInputStream(source), out);
            throw new AssertionError("Cancelled copy completed");
        } catch (java.io.InterruptedIOException expected) {
            check(job.bytes > 0 && job.bytes < source.length && out.size() == job.bytes);
        }
    }

    static void options() {
        check(KuuImageSwitch.validCommand(new String[]{"status"}));
        check(!KuuImageSwitch.validCommand(new String[]{"stop", "now"}));
        check(!KuuImageSwitch.validCommand(new String[]{"request", "/dev/block/sda"}));
        check(!KuuImageSwitch.validCommand(new String[]{"request", "mass_storage,adb"}));
        check(!KuuImageSwitch.valid(0, false) && !KuuImageSwitch.valid(513, false));
        check(KuuImageSwitch.valid(512, false) && !KuuImageSwitch.valid((8L << 30) + 512, false));
        check(!KuuImageSwitch.valid(299 * 2048, true));
        check(KuuImageSwitch.valid(300 * 2048, true));
        check(KuuImageSwitch.valid(2359293952L, true));
        check(!KuuImageSwitch.valid(2359296000L, true));
        Fake f = new Fake();
        KuuImageSwitch s = new KuuImageSwitch(f);
        check("POLICY_BLOCKED".equals(s.probe(false)));
        f.deny = true;
        check("CONTROLLER_ACCESS".equals(s.probe(true)));
        f.deny = false;
        f.denyLun = true;
        check("LUN_ACCESS".equals(s.probe(true)));
        f.denyLun = false;
        f.bits = "";
        check("NO_LUN".equals(s.probe(true)));
        f.bits = "010";
        f.medium = "foreign";
        check("USB_IN_USE".equals(s.probe(true)));
        f.medium = "";
        f.config = "rndis";
        check("USB_MODE".equals(s.probe(true)));
        f.config = "mtp";
        f.stalled = true;
        check("USB_NOT_READY".equals(s.probe(true)));
        f.stalled = false;
        check(s.probe(true) == null);
        f.medium = "foreign";
        check(f.writes.isEmpty());
        s.phase = PICKING;
        check(!s.accepts(5, 4) && s.accepts(5, 5));
        s.phase = STAGING;
        check(!s.accepts(5, 5));
    }

    static void cycle(boolean adb, boolean cd) throws Exception {
        Fake f = new Fake();
        String previous = f.config = adb ? "mtp,adb" : "mtp";
        KuuImageSwitch s = new KuuImageSwitch(f);
        s.start(0, cd, adb);
        check(s.phase == SWITCHING && !f.mounted);
        s.tick(1, true, false, false, previous);
        check(f.bits.equals(cd ? "111" : "110"));
        s.tick(2, true, false, false, previous);
        check(s.phase == ACTIVE && !s.enumerated);
        s.tick(3, true, true, true, previous);
        check(s.enumerated);
        s.tick(4, true, true, false, previous);
        s.tick(6000, true, true, false, previous);
        check(s.phase == ACTIVE && !s.enumerated); // Bus reset, cable still present.
        s.tick(7000, true, false, false, previous);
        s.tick(9000, true, true, true, previous); // Brief reconnect resets grace.
        check(s.phase == ACTIVE && s.enumerated);
        s.tick(10000, true, false, false, previous);
        s.tick(12499, true, false, false, previous);
        check(s.phase == ACTIVE && !s.enumerated);
        s.tick(12500, true, false, false, previous);
        check(s.phase == RESTORING);
        s.tick(12501, true, false, false, previous);
        s.tick(12502, true, false, false, previous);
        check(f.writes.equals(List.of("none", adb ? "mass_storage,adb" : "mass_storage",
                "none", previous)));
        check(s.phase == IDLE && f.journal == null && !s.ownsUsb());
    }

    // Reuse the service across both sessions, as on a Duo connected to a PC.
    static void consecutiveEjects() throws Exception {
        Fake f = new Fake();
        f.config = "adb";
        KuuImageSwitch s = new KuuImageSwitch(f);
        long now = 0;
        for (boolean cd : new boolean[]{false, true}) {
            check(s.probe(true) == null);
            s.start(now, cd, true);
            s.tick(now += 400, true, true, false, "adb");
            check(s.phase == SWITCHING && f.bits.equals(cd ? "111" : "110"));
            s.tick(now += 400, true, true, true, "adb");
            check(s.phase == ACTIVE && s.enumerated);
            s.restore(++now, null);
            s.tick(now += 400, true, true, false, "adb");
            check(s.phase == RESTORING && f.empty() && f.config.equals("adb"));
            s.tick(now += 400, true, true, true, "adb");
            check(s.phase == IDLE && !s.enumerated && s.error == null);
            check(f.journal == null && !s.ownsUsb() && f.bits.equals("010"));
        }
    }

    static void nodeGuards() {
        String image = "/data/system_ce/0/kuu_usb/image";
        String root = "/config/usb_gadget/g1/";
        String lun = root + "functions/mass_storage.0/lun.0/";
        String udc = root + "UDC";
        String controller = "u:object_r:kuu_image_udc:s0";
        String storage = "u:object_r:kuu_image_lun:s0";
        String generic = "u:object_r:configfs:s0";
        check(KuuImageGuard.expectedLabel(udc, controller));
        check(!KuuImageGuard.expectedLabel(udc, null));
        check(!KuuImageGuard.expectedLabel(udc, storage));
        check(!KuuImageGuard.expectedLabel(udc, generic));
        check(KuuImageGuard.allowedNode(udc, false));
        check(!KuuImageGuard.allowedNode(udc, true));
        check(KuuImageGuard.safeNode(udc, 0, 1000, 0100640));
        check(!KuuImageGuard.safeNode(udc, 0, 1000, 0660));
        for (String field : List.of("file", "ro", "removable", "cdrom")) {
            String path = lun + field;
            check(KuuImageGuard.expectedLabel(path, storage));
            check(!KuuImageGuard.expectedLabel(path, controller));
            check(!KuuImageGuard.expectedLabel(path, generic));
            check(!KuuImageGuard.expectedLabel(path, null));
            check(!KuuImageGuard.expectedLabel(path + "extra", storage));
            check(KuuImageGuard.allowedNode(path, true));
            check(KuuImageGuard.allowedNode(path, false));
            check(KuuImageGuard.safeNode(path, 0, 1000, 0100660));
            check(!KuuImageGuard.safeNode(path, 1000, 1000, 0660));
            check(!KuuImageGuard.safeNode(path, 0, 2000, 0660));
            check(!KuuImageGuard.safeNode(path, 0, 1000, 0664));
            check(!KuuImageGuard.safeNode(path, 0, 1000, 04660));
            check(KuuImageGuard.allowedStore(field, "1", image) != field.equals("file"));
            check(KuuImageGuard.allowedStore(field, "", image) == field.equals("file"));
            check(KuuImageGuard.allowedStore(field, image, image) == field.equals("file"));
            for (String bad : List.of("/sdcard/image", image + "\n", "1\n", "2", "00")) {
                check(!KuuImageGuard.allowedStore(field, bad, image));
            }
        }
        for (String name : List.of("", "UDC", "../file", "lun.1/file", "nofua", "file\n")) {
            check(!KuuImageGuard.allowedNode(lun + name, false));
            check(!KuuImageGuard.allowedNode(lun + name, true));
            check(!KuuImageGuard.allowedStore(name, "1", image));
        }
    }

    static void vendorLinks() {
        String root = "../../../../usb_gadget/g1/functions/";
        String adb = root + "ffs.adb";
        String storage = root + "mass_storage.0";
        String combo = "mass_storage,adb";
        check(KuuImageLinks.idleMtp("mtp", "", true, null));
        check(KuuImageLinks.idleMtp("mtp", "", true, root + "ffs.mtp"));
        check(KuuImageLinks.idleMtp("mtp", "", true, root + "mtp.gs0"));
        check(!KuuImageLinks.idleMtp("mtp", "", true, storage));
        check(!KuuImageLinks.idleMtp("mtp", "", true, adb));
        check(!KuuImageLinks.idleMtp("mtp", "", false, null));
        check(!KuuImageLinks.idleMtp("mtp", "other", true, null));
        check(!KuuImageLinks.idleMtp("mass_storage", "", true, null));
        check(!KuuImageLinks.idleMtp("mtp,adb", "", true, null));
        check(KuuImageLinks.matches(combo, adb, storage));
        check(KuuImageLinks.matches(combo, "../../functions/ffs.adb",
                "/config/usb_gadget/g1/functions/mass_storage.0"));
        check(KuuImageLinks.matches("mass_storage", storage, null));
        check(!KuuImageLinks.matches("mass_storage", storage, adb));
        check(!KuuImageLinks.matches(combo, storage, adb));
        check(!KuuImageLinks.matches(combo, adb, null));
        check(!KuuImageLinks.matches(combo, null, storage));
        check(!KuuImageLinks.matches(combo, adb, storage.replace("/g1/", "/g2/")));
        check(!KuuImageLinks.matches(combo, adb, root + "mass_storage.1"));
    }

    static void recovery() throws Exception {
        Fake f = new Fake();
        KuuImageSwitch s = new KuuImageSwitch(f);
        f.config = "mtp,adb";
        s.start(0, false, true);
        s.tick(1, true, true, false, "mtp,adb");
        // Simulate process death after mount. Only journal and ConfigFS survive.
        s = new KuuImageSwitch(f);
        String[] saved = f.journal.split(":");
        s.recover(2, saved[0], saved[1]);
        f.locked = true;
        for (int i = 3; i < 7; i++) s.tick(i, false, false, false, "none");
        check(s.phase == ERROR && f.owned() && f.journal != null);
        f.locked = false;
        s.restore(8, null);
        s.tick(9, false, false, false, "none");
        s.tick(10, false, false, false, "none");
        check(s.phase == IDLE && f.config.equals("none") && f.empty());
        f.medium = "foreign";
        s.recover(11, "mtp", "010");
        s.tick(12, true, false, false, "mtp");
        check(s.phase == ERROR && f.medium.equals("foreign"));
    }

    static void timeout(int step) throws Exception {
        Fake f = new Fake();
        KuuImageSwitch s = new KuuImageSwitch(f);
        s.start(0, false, false);
        if (step > 0) s.tick(1, true, true, false, "mtp");
        if (step > 1) s.restore(2, null);
        if (step > 2) s.tick(3, true, true, false, "mtp");
        f.stalled = true;
        s.tick(20000, true, true, false, "mtp");
        check(step < 2 ? s.phase == RESTORING && "USB_TIMEOUT".equals(s.error)
                : s.phase == ERROR && "RESTORE_FAILED".equals(s.error));
        check(f.journal != null);
    }

    static void lockDuringShare(boolean optical, boolean beforeBind) throws Exception {
        Fake f = new Fake();
        f.config = "adb";
        KuuImageSwitch s = new KuuImageSwitch(f);
        s.start(0, optical, true);
        s.tick(400, true, true, false, "adb");
        if (!beforeBind) s.tick(800, true, true, true, "adb");
        s.tick(1200, false, true, true, "adb");
        check(s.phase == RESTORING && !s.enumerated && f.config.equals("none"));
        check("POLICY_BLOCKED".equals(s.error));
        s.tick(1600, false, true, false, "adb");
        s.tick(2000, true, true, true, "adb");
        check(s.phase == IDLE && f.empty() && f.journal == null);
        check(f.config.equals("adb") && !s.ownsUsb());
    }

    static void revoked() throws Exception {
        Fake f = new Fake();
        KuuImageSwitch s = new KuuImageSwitch(f);
        f.config = "mtp,adb";
        s.start(0, false, true);
        s.tick(1, true, true, false, "mtp,adb");
        s.tick(2, true, true, true, "mtp,adb");
        s.tick(3, false, true, true, "mtp"); // ADB revoked mid-session.
        check(s.phase == RESTORING);
        s.tick(4, false, true, false, "mtp");
        s.tick(5, false, true, false, "mtp");
        check(s.phase == IDLE && f.config.equals("mtp") && f.empty());
        s.start(6, false, false);
        s.restore(7, "CANCELLED");
        s.tick(8, true, true, false, "mtp");
        s.tick(9, true, true, false, "mtp");
        check(s.phase == IDLE && f.empty());
    }

    public static void main(String[] args) throws Exception {
        options();
        cancelDuringCopy();
        copy();
        for (boolean adb : new boolean[]{true, false}) {
            for (boolean cd : new boolean[]{true, false}) cycle(adb, cd);
        }
        for (int i = 0; i < 4; i++) timeout(i);
        nodeGuards();
        vendorLinks();
        consecutiveEjects();
        recovery();
        for (boolean optical : new boolean[]{false, true}) {
            lockDuringShare(optical, true);
            lockDuringShare(optical, false);
        }
        revoked();
    }
}
