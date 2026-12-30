import com.android.wm.shell.common.split.DuoDragHapticHelper;

/** Exercises drag target haptic transitions and boundary-jitter suppression on a host JVM. */
public final class DragHapticTest {
    private static void check(boolean ok, String msg) {
        if (!ok) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var h = new DuoDragHapticHelper();
        // Entering invalid/empty target never vibrates.
        check(!h.onTargetChanged(DuoDragHapticHelper.TARGET_NONE, false, 100), "none target");
        // Initial valid target entry fires once.
        check(h.onTargetChanged(1, true, 200), "initial valid target");
        // Hovering in the same target never repeats.
        check(!h.onTargetChanged(1, true, 210), "hover same");
        check(!h.onTargetChanged(1, true, 500), "long hover same");
        // Rapid switch within MIN_TRANSITION_INTERVAL_MS is suppressed.
        check(!h.onTargetChanged(2, true, 230), "rapid switch < 65ms");
        // Switching to a distinct target after >= 65ms fires.
        check(h.onTargetChanged(3, true, 270), "distinct switch >= 65ms");
        // Leaving to empty/own-panel target does not vibrate.
        check(!h.onTargetChanged(DuoDragHapticHelper.TARGET_NONE, false, 300), "leave valid");
        // Re-entering the same target inside BOUNDARY_REENTRY_COOLDOWN_MS (180ms) is suppressed.
        check(!h.onTargetChanged(3, true, 360), "boundary jitter re-entry < 180ms");
        // Leaving again and re-entering after cooldown expires fires cleanly.
        check(!h.onTargetChanged(DuoDragHapticHelper.TARGET_NONE, false, 400), "leave again");
        check(h.onTargetChanged(3, true, 460), "re-entry after cooldown");
        // Own-panel no-op target updates state without vibrating.
        check(!h.onTargetChanged(4, false, 600), "own-panel no-op");
        check(h.onTargetChanged(3, true, 700), "return from no-op");
        // Reset clears cooldown so the next drag session starts fresh.
        h.reset();
        check(h.onTargetChanged(3, true, 705), "after reset");
        System.out.println("Duo drag haptic throttling checks passed");
    }
}
