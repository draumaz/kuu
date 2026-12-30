package com.thain.duo.veil;

import static com.thain.duo.veil.VeilMotion.State.*;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/** Exercises the production controller without Android, sensor injection or a running device. */
public final class MotionTest {
    private final VeilMotion motion = new VeilMotion();
    private final List<Integer> curls = new ArrayList<>();
    private final List<Integer> returns = new ArrayList<>();
    private int reveals;
    private int closes;

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private void idle() {
        check(motion.state == IDLE && !motion.isPanel() && !motion.needsFrame()
                && motion.progress == 1f, "unfinished " + motion.state);
    }

    private void angle(float degrees, long time) {
        motion.hinge(degrees, time, time);
    }

    private void book() {
        motion.composition(2, true, 0);
        angle(180f, 100);
        angle(177f, 150);
        angle(175f, 200);
        motion.frame(259);
        check(motion.state == IDLE, "close before confirmation");
        angle(179f, 260);
        idle();
        motion.hinge(10f, 50, 270);
        motion.hinge(10f, 1000, 270);
        motion.hinge(10f, 500, 2000);
        angle(Float.NaN, 290);
        angle(361f, 300);
        check(motion.angle == 179f, "invalid hinge data changed the angle");
        angle(169f, 320);
        motion.frame(380);
        check(motion.state == CLOSE, "confirmed close");
        angle(70f, 480);
        motion.frame(560);
        check(motion.progress > 0 && motion.progress < 1f, "close sweep");
        angle(10f, 660);
        motion.frame(1400);
        check(motion.state == CLOSE, "near-closed hold");
        motion.reset();
        idle();
        motion.open(2000);
        motion.powerWake(2010);
        check(motion.state == OPEN, "lid has priority over power");
        angle(2f, 2020);
        motion.frame(3100);
        check(motion.state == OPEN && motion.progress == 0f, "initial closed sample");
        angle(90f, 3150);
        motion.frame(3250);
        check(motion.progress > 0f && motion.progress < 1f, "partial open");
        motion.frame(3750);
        check(motion.state == FINISH, "stopped partway");
        motion.frame(4010);
        idle();
        motion.open(4100);
        angle(177f, 4110);
        idle();
        motion.open(4300);
        motion.frame(6500);
        motion.frame(6760);
        idle();
        motion.powerWake(7000);
        motion.frame(7230);
        check(motion.progress == 0.5f, "power midpoint");
        motion.frame(7460);
        idle();
        motion.stopMs = 120;
        motion.fadeMs = 80;
        motion.preview(8000);
        motion.frame(8850);
        check(motion.progress == 0f, "preview dark frame");
        motion.frame(9640);
        motion.frame(9660);
        check(motion.state == PREVIEW && motion.progress == 0.68f,
                "preview hold must clamp at 0.68 instead of stopping early: " + motion.progress);
        motion.frame(9770);
        motion.frame(9850);
        idle();

        // Curl preview lifecycle, disabled guard, and safe cancellation on composition change.
        motion.curlEnabled = false;
        motion.previewCurl(10000);
        idle();
        motion.curlEnabled = true;
        motion.previewCurl(10100);
        check(motion.state == PREVIEW_CURL && motion.isPanel(), "curl preview started");
        motion.frame(11000);
        check(motion.state == PREVIEW_CURL && Math.abs(motion.progress - 0.12f) < 0.001f,
                "curl preview peak depth: " + motion.progress);
        angle(180f, 11050);
        check(motion.state == PREVIEW_CURL, "flat angle must not end curl preview");
        motion.frame(11120);
        check(motion.state == PREVIEW_CURL && motion.progress == 0.12f, "curl preview hold");
        motion.frame(11920);
        check(motion.state == PREVIEW_CURL, "preview fade must not request a live panel");
        angle(180f, 11940);
        motion.frame(11960);
        check(motion.state == PREVIEW_CURL && motion.progress > 0.85f && motion.progress < 1f,
                "preview stays synthetic until dismissed");
        motion.frame(12000);
        idle();
        motion.previewCurl(12100);
        motion.composition(1, true, 12150);
        idle();
    }

    private void continuity() {
        // 1. OPEN -> FINISH -> CURL continuous fold past flat.
        motion.composition(2, true, 0);
        motion.open(100);
        angle(90f, 200);
        angle(178f, 300);
        check(motion.state == FINISH && !motion.isPanel(), "open entered finish");
        angle(205f, 340);
        check(motion.state == CURL && motion.isPanel(), "open finish transitioned directly to curl");
        check(motion.progress < 1f && motion.progress > 0f, "curl starts near physical depth");

        // 2. CURL -> FINISH -> drops panel immediately and confirms CLOSE on continued closing.
        angle(180f, 500);
        check(motion.state == FINISH && motion.isPanel(), "curl entered finish");
        angle(162f, 540);
        check(motion.state == IDLE && !motion.isPanel(), "curl finish dropped panel immediately");
        angle(154f, 600);
        motion.frame(665);
        check(motion.state == CLOSE && !motion.isPanel(), "close confirmed on continued fold");

        // 3. CLOSE -> FINISH -> CLOSE resume mid-fade without dropping to IDLE.
        motion.stopMs = 120;
        motion.fadeMs = 260;
        angle(120f, 700);
        motion.frame(750);
        motion.frame(900);
        check(motion.state == FINISH && !motion.isPanel(), "paused close entered finish");
        float finishProgress = motion.progress;
        angle(105f, 940);
        check(motion.state == CLOSE && Math.abs(motion.progress - finishProgress) < 0.001f,
                "resumed close kept progress without jump");

        // 4. Paused predict() must not reverse direction before stopMs expires.
        motion.reset();
        motion.stopMs = 600;
        motion.composition(2, true, 2000);
        motion.open(2000);
        angle(40f, 2100);
        angle(90f, 2200);
        float prev = -1f;
        for (long t = 2216; t <= 2780; t += 16) {
            motion.frame(t);
            check(motion.progress + 0.0005f >= prev,
                    "open progress reversed while paused at t=" + t + ": " + prev + " -> " + motion.progress);
            prev = motion.progress;
        }

        // 5. Active IMU motion refreshes curl idle timer.
        motion.reset();
        motion.composition(2, true, 3000);
        angle(195f, 3050);
        angle(220f, 3150);
        check(motion.state == CURL, "curl started for imu keepalive");
        for (long t = 3200; t <= 5300; t += 100) {
            motion.imu(t, 0f, 0.5f, 0f, 0f, -0.5f, 0f, 9.8f, 9.8f);
            motion.frame(t);
        }
        check(motion.state == CURL, "active gyro motion kept curl alive past idle timeout");
        motion.frame(7400);
        motion.frame(7700);
        idle();
    }

    private void panels() {
        for (int rotation = 0; rotation < 4; rotation++) {
            boolean rightFirst = rotation == 1 || rotation == 2;
            check(VeilMotion.movingFirst(0, rotation) == rightFirst, "right moves");
            check(VeilMotion.movingFirst(1, rotation) != rightFirst, "left moves");
        }
        motion.composition(1, true, 0);
        angle(360, 100);
        motion.composition(2, true, 101);
        idle();
        motion.composition(1, false, 110);
        angle(250, 200);
        motion.composition(2, false, 201);
        idle();
        motion.composition(1, true, 210);
        motion.composition(2, true, 220);
        check(motion.state == UNCURL && motion.stationary == 1, "return from right screen");
        angle(195, 330);
        motion.frame(350);
        float before = motion.progress;
        angle(225, 450);
        check(motion.state == CURL && motion.progress == before, "reverse without a jump");
        angle(333, 610);
        motion.composition(1, true, 625);
        motion.frame(715);
        check(motion.state == REVEAL && motion.progress == 0f, "resize hold");
        motion.frame(1095);
        idle();
        motion.reset();
        motion.composition(2, true, 1200);
        angle(179, 1210);
        motion.curlEnabled = false;
        angle(195, 1250);
        idle();
        motion.curlEnabled = true;
        angle(215, 1300);
        check(motion.state == CURL && motion.isPanel(), "curl with no IMU data");
        motion.frame(3300);
        motion.frame(3560);
        idle();
        motion.reset();
        angle(178, 4000);
        for (int t = 4020; t <= 4220; t += 20) {
            motion.imu(t, 4f, 2f, 3f, 4f, 2f, 3f, 9f, 9f);
        }
        angle(211, 4230);
        idle();
    }

    private void changed(VeilMotion.State previous) {
        check(motion.progress >= 0f && motion.progress <= 1f, "invalid progress");
        if (motion.state == previous) {
            if (previous == CURL) curls.set(curls.size() - 1, motion.stationary);
            return;
        }
        switch (motion.state) {
            case CURL -> curls.add(motion.stationary);
            case UNCURL -> returns.add(motion.stationary);
            case REVEAL -> reveals++;
            case CLOSE -> closes++;
        }
    }

    private static float value(String[] row, int column) {
        return Float.parseFloat(row[column]);
    }

    private void replay(Path file) throws IOException {
        List<String> lines = Files.readAllLines(file);
        check(lines.get(0).startsWith("t_ms,label,event,angle,vel,comp,"), "unexpected CSV");
        long frame = 0;
        for (String line : lines.subList(1, lines.size())) {
            String[] row = line.split(",");
            long now = Long.parseLong(row[0]);
            if (frame == 0) frame = now;
            for (; frame < now; frame += 16) {
                if (!motion.needsFrame()) continue;
                var old = motion.state;
                motion.frame(frame);
                changed(old);
            }
            var old = motion.state;
            motion.composition(Integer.parseInt(row[5]), true, now);
            switch (row[2]) {
                case "start", "hinge" -> angle(value(row, 3), now);
                case "tick" -> motion.imu(now, value(row, 16), value(row, 17), value(row, 18),
                        value(row, 19), value(row, 20), value(row, 21), value(row, 12), value(row, 15));
            }
            changed(old);
        }
        for (int i = 0; i < 250; i++, frame += 16) motion.frame(frame);
        idle();
        String name = file.getFileName().toString();
        if (name.contains("flips_") || name.contains("hold_jostle") || name.contains("idle_flat")) {
            check(curls.isEmpty() && returns.isEmpty() && closes == 0, "false trigger in " + name);
        } else if (name.endsWith("_fold_back_dual_to_single.csv")) {
            check(returns.size() == 5 && curls.equals(List.of(0, 0, 1, 1, 0)) && reveals == 5
                    && closes == 0,
                    "missed reversal, incorrect moving screen, or false close");
        } else if (name.endsWith("_live_curls_1.csv")) {
            check(curls.equals(List.of(0, 0, 1, 1)) && curls.equals(returns) && reveals == 4,
                    "incorrect side or reveal");
        } else if (name.endsWith("_jostle_and_close_1.csv")) {
            check(curls.isEmpty() && closes > 0, "jostle or closing regression");
        }
        System.out.printf("%s  %d rows, curl %s, return %s, reveal %d, close %d%n",
                name, lines.size() - 1, curls, returns, reveals, closes);
    }

    public static void main(String[] args) throws IOException {
        new MotionTest().book();
        new MotionTest().panels();
        new MotionTest().continuity();
        for (String arg : args) new MotionTest().replay(Path.of(arg));
        System.out.println("HingeVeil motion checks passed");
    }
}
