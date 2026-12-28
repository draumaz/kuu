package com.android.server.wm;

import android.view.SurfaceControl;
import android.view.SurfaceControl.Transaction;

// Replace the system server and native surfaces, keeping the real dimmer and animation helper.
class WindowManagerService {
    SurfaceAnimationRunner mSurfaceAnimationRunner;
}
class WindowContainer<T> {
    WindowManagerService mWmService = new WindowManagerService();
    SurfaceControl surface = new SurfaceControl();
    SurfaceControl getSurfaceControl() { return surface; }
    SurfaceControl.Builder makeChildSurface(WindowContainer<?> child) {
        return new SurfaceControl.Builder();
    }
    String getName() { return "test"; }
    boolean isVisible() { return true; }
}
class WindowState extends WindowContainer<WindowState> {
    boolean mRemoved;
    ActivityRecord mActivityRecord;
}
class EventLogTags {
    static int immediate;
    static void writeWmDimCreated(String host, int layer) {}
    static void writeWmDimExit(int layer, String window, int visible, int flag) {
        immediate = flag;
    }
}

public class DimExitTest extends Dimmer {
    DimExitTest() { super(new WindowContainer<>()); }

    class Probe extends DimState {
        int removes, updates;
        @Override void remove(Transaction t) { removes++; }
        @Override void setReady(Transaction t) { updates++; }
    }

    void check(boolean removed, boolean surface, boolean force, boolean immediate) {
        WindowState window = new WindowState();
        Probe probe = new Probe();
        mDimState = probe;
        adjustParent(null, window);
        if (force) dontAnimateExit();
        window.mRemoved = removed;
        if (!surface) window.surface = null;
        resetDimStates();
        EventLogTags.immediate = -1;
        updateDims(new Transaction());
        if (hasDimState() || probe.removes != (immediate ? 1 : 0)
                || probe.updates != (immediate ? 0 : 1) || EventLogTags.immediate != probe.removes) {
            throw new AssertionError("removed=" + removed + " surface=" + surface + " force=" + force);
        }
    }

    void checkHandover() {
        WindowState old = new WindowState();
        WindowState next = new WindowState();
        Probe probe = new Probe();
        mDimState = probe;
        adjustParent(null, old);
        resetDimStates();
        old.mRemoved = true;
        old.surface = null;
        adjustAppearance(next, 0.5f, 1);
        adjustParent(null, next);
        EventLogTags.immediate = -1;
        if (!updateDims(new Transaction()) || mDimState != probe || probe.removes != 0
                || probe.updates != 1 || EventLogTags.immediate != -1) {
            throw new AssertionError("Dim layer lost during handover");
        }
    }

    public static void main(String[] args) {
        DimExitTest test = new DimExitTest();
        test.check(true, false, false, true);
        test.check(false, true, false, false);
        test.check(false, false, false, false);
        test.check(true, true, false, false);
        test.check(false, true, true, true);
        test.checkHandover();
        System.out.println("Dim exit checks passed");
    }
}
