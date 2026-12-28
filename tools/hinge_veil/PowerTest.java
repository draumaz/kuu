package com.android.server.power;

import static android.hardware.display.DisplayManagerInternal.DisplayPowerRequest.POLICY_DIM;
import static android.hardware.display.DisplayManagerInternal.DisplayPowerRequest.POLICY_DOZE;
import static android.hardware.display.DisplayManagerInternal.DisplayPowerRequest.POLICY_OFF;
import static android.os.PowerManager.GO_TO_SLEEP_REASON_LID_SWITCH;
import static android.os.PowerManager.GO_TO_SLEEP_REASON_POWER_BUTTON;
import static android.os.PowerManager.GO_TO_SLEEP_REASON_TIMEOUT;
import static android.os.PowerManager.WAKE_REASON_POWER_BUTTON;
import static android.os.PowerManagerInternal.WAKEFULNESS_ASLEEP;
import static android.os.PowerManagerInternal.WAKEFULNESS_AWAKE;
import static android.os.PowerManagerInternal.WAKEFULNESS_DOZING;
import static android.view.Display.DEFAULT_DISPLAY_GROUP;
import static android.view.Display.STATE_DOZE;
import static android.view.Display.STATE_OFF;
import static android.view.Display.STATE_ON;
import static android.view.Display.STATE_REASON_DEFAULT_POLICY;
import static android.view.Display.STATE_REASON_KEY;

import android.os.Build;

import com.android.server.display.DisplayPowerProximityStateController;
import com.android.server.display.state.DisplayStateController;

import java.lang.reflect.Method;

/** Follow real wakefulness changes through PowerGroup and the display policy used by ColorFade. */
public final class PowerTest {
    private static final Method UPDATE;
    static {
        try {
            UPDATE = PowerGroup.class.getDeclaredMethod("updateScreenPolicyLocked",
                    boolean.class, boolean.class, boolean.class, boolean.class, boolean.class,
                    boolean.class);
            UPDATE.setAccessible(true);
        } catch (ReflectiveOperationException e) {
            throw new AssertionError(e);
        }
    }

    private static PowerGroup sleep(int groupId, int sleepReason, int state) {
        var group = new PowerGroup(groupId, (a, b, c, d, e, f, g, h) -> {},
                null, null, WAKEFULNESS_AWAKE, true, true, 10, true);
        group.setWakefulnessLocked(state, 20, 1000, sleepReason, 0, null, null);
        return group;
    }

    private static void check(String label, PowerGroup group, boolean quiescent,
            boolean dozeAfterOff, int policy, int reason) throws ReflectiveOperationException {
        UPDATE.invoke(group, quiescent, dozeAfterOff, true, false, false, false);
        var request = group.mDisplayPowerRequest;
        var display = new DisplayStateController(new DisplayPowerProximityStateController(), false);
        var state = display.updateDisplayState(request, true, false);
        int target = switch (policy) {
            case POLICY_OFF -> STATE_OFF;
            case POLICY_DOZE -> STATE_DOZE;
            default -> STATE_ON;
        };
        if (request.policy != policy || request.policyReason != reason
                || state.state() != target || state.reason() != reason
                || display.shouldPerformScreenOffTransition() != (policy == POLICY_OFF)) {
            throw new AssertionError(label + " expected policy " + policy + " and reason " + reason
                    + ", got " + request.policy + " and " + request.policyReason
                    + ", display state " + state.state() + ", display reason " + state.reason());
        }
    }

    public static void main(String[] args) throws ReflectiveOperationException {
        int keyOff = args[0].equals("yes") ? STATE_REASON_KEY : STATE_REASON_DEFAULT_POLICY;
        int ordinary = STATE_REASON_DEFAULT_POLICY;
        int button = GO_TO_SLEEP_REASON_POWER_BUTTON;
        var group = sleep(DEFAULT_DISPLAY_GROUP, button, WAKEFULNESS_DOZING);
        check("key entering Doze", group, false, true, POLICY_OFF, keyOff);
        check("already quiescent", group, true, true, POLICY_OFF, ordinary);
        check("no off transition", group, false, false, POLICY_DIM, ordinary);
        group.setWakeLockSummaryLocked(PowerManagerService.WAKE_LOCK_DOZE);
        check("ambient display", group, false, true, POLICY_DOZE, ordinary);
        group.setWakeLockSummaryLocked(0);
        group.setWakefulnessLocked(WAKEFULNESS_AWAKE, 70, 1000,
                WAKE_REASON_POWER_BUTTON, 0, null, null);
        check("key wake", group, false, true, POLICY_DIM, STATE_REASON_KEY);
        group.setWakefulnessLocked(WAKEFULNESS_DOZING, 90, 1000,
                GO_TO_SLEEP_REASON_LID_SWITCH, 0, null, null);
        check("lid after key wake", group, false, true, POLICY_OFF, ordinary);
        check("timeout", sleep(DEFAULT_DISPLAY_GROUP, GO_TO_SLEEP_REASON_TIMEOUT,
                WAKEFULNESS_DOZING), false, true, POLICY_OFF, ordinary);
        check("adjacent display", sleep(DEFAULT_DISPLAY_GROUP + 1, button, WAKEFULNESS_DOZING),
                false, true, POLICY_OFF, ordinary);
        check("direct sleep", sleep(DEFAULT_DISPLAY_GROUP, button, WAKEFULNESS_ASLEEP),
                false, true, POLICY_OFF, STATE_REASON_KEY);
        System.out.println("Nine power and display checks passed for " + Build.DEVICE
                + " / " + Build.HARDWARE);
    }
}
