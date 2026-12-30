// Host fixtures for DuoAssistantPanel. Measurements are from the original Duo.
package com.android.internal.policy;

class ContentObserver {
    ContentObserver(Object h) {}

    public void onChange(boolean selfChange) {}
}

class Context {
    Context getContentResolver() {
        return this;
    }

    String getPackageName() {
        return "other";
    }

    void registerContentObserver(String a, boolean b, ContentObserver c) {}

    void unregisterContentObserver(ContentObserver c) {}
}

class Activity extends Context {
    String pkg = "com.google.android.googlequicksearchbox";

    String getPackageName() {
        return pkg;
    }

    Activity getComponentName() {
        return this;
    }

    String getClassName() {
        return "com.google.android.apps.search.assistant.surfaces.voice.robin.ui.floaty.activity.FloatyActivity";
    }
}

class Display {
    static final int DEFAULT_DISPLAY = 0;

    int getDisplayId() {
        return 0;
    }
}

class Settings {
    static class Global {
        static int side;

        static String getUriFor(String key) {
            return key;
        }

        static int getInt(Context c, String key, int def) {
            return side;
        }
    }
}

class ViewTreeObserver {
    interface OnPreDrawListener {
        boolean onPreDraw();
    }

    void addOnPreDrawListener(OnPreDrawListener o) {}

    void removeOnPreDrawListener(OnPreDrawListener o) {}
}

class Rect {
    int left;
    int w = 1350;

    int width() {
        return w;
    }

    int height() {
        return 1800;
    }
}

class View {
    int w = 1350, x = 0;
    boolean shown = true;
    View target, handle;
    float translation;

    float getTranslationX() {
        return translation;
    }

    void setTranslationX(float shift) {
        translation = shift;
    }

    float getX() {
        return x + translation;
    }

    Object parent;
    String className;
    Rect rect = new Rect();
    View windowConfiguration = this;

    Rect getMaxBounds() {
        return rect;
    }

    View getResources() {
        return this;
    }

    View getConfiguration() {
        return this;
    }

    Display getDisplay() {
        return new Display();
    }

    Object getHandler() {
        return null;
    }

    Context getContext() {
        return new Context();
    }

    ViewTreeObserver getViewTreeObserver() {
        return new ViewTreeObserver();
    }

    void invalidate() {}

    boolean isAttachedToWindow() {
        return true;
    }

    boolean isShown() {
        return shown;
    }

    int getLeft() {
        return x;
    }

    int getRight() {
        return x + w;
    }

    int getWidth() {
        return w;
    }

    Object getParent() {
        return parent;
    }

    View findViewByPredicate(java.util.function.Predicate<View> p) {
        return p.test(target) ? target : p.test(handle) ? handle : null;
    }
}

class FrameLayout extends View {}

public final class DuoAssistantPlacementTest {
    public static void main(String[] args) throws Exception {
        var root = new FrameLayout();
        var chat = new View();
        root.target = chat;
        var host = new FrameLayout();
        host.parent = root;
        chat.parent = host;
        host.target = chat;
        chat.className =
                "com.google.android.apps.search.assistant.surfaces.voice.robin.ui.common.maxsize.MaxSizeLinearLayout";
        chat.x = 498;
        chat.w = 852;
        assert "tokay".equals(android.os.Build.DEVICE);
        Activity activity = new Activity();
        activity.pkg = "other";
        assert DuoAssistantPanel.attach(root, activity) == null;
        activity.pkg = "com.google.android.googlequicksearchbox";
        var a = DuoAssistantPanel.attach(root, activity);
        assert a != null : "FloatyActivity skipped under Google app identity";
        Settings.Global.side = -1;
        a.onChange(false);
        assert a.onPreDraw() && chat.x == 498;
        Settings.Global.side = 0;
        a.onChange(false);
        root.rect.w = root.w = 1080;
        assert a.onPreDraw() && chat.x == 498;
        root.rect.w = root.w = 1350;
        var handle = new View();
        handle.w = 96;
        handle.x = 876;
        root.handle = handle;
        host.handle = handle;
        handle.parent = host;
        handle.className =
                "com.google.android.apps.search.assistant.surfaces.voice.robin.ui.floaty.ui.common.draghandle.DragHandleContainer";
        // Gemini targets the center by recomputing translation from its own layout.
        // Changing the child bounds on each draw used to make the next frame jump.
        for (int i = 0; i <= 60; i++) {
            chat.translation = (249 - chat.x) * (i / 60f);
            handle.translation = chat.translation;
            assert a.onPreDraw() && chat.x == 498 && handle.x == 876;
            assert Math.abs(chat.getX() + host.translation) < 0.01;
            assert Math.abs(handle.getX() + host.translation - 378) < 0.01;
        }
        Settings.Global.side = 1;
        a.onChange(false);
        assert a.onPreDraw() && host.translation == 0;
        Settings.Global.side = 2;
        a.onChange(false);
        root.rect.w = root.w = host.w = 2784;
        var row = new FrameLayout();
        row.parent = host;
        row.w = host.w;
        chat.parent = row;
        chat.x = 1760;
        chat.w = 1024;
        handle.x = 2224;
        chat.translation = handle.translation = 0;
        assert a.onPreDraw() && host.translation == 0;
        chat.translation = handle.translation = -880;
        for (int i = 0; i < 120; i++) {
            assert a.onPreDraw() && chat.getX() + host.translation == 1760;
            assert handle.getX() + host.translation == 2224;
            assert chat.x == 1760 && chat.translation == -880;
        }
        chat.translation = handle.translation = 0;
        assert a.onPreDraw() && host.translation == 0;
        chat.x = 0;
        handle.x = 464;
        assert a.onPreDraw();
        chat.translation = handle.translation = 880;
        assert a.onPreDraw() && chat.getX() + host.translation == 0;
        assert handle.getX() + host.translation == 464;
        host.translation = 40;
        assert a.onPreDraw() && host.translation == 40;
        host.translation = 0;
        assert a.onPreDraw() && host.translation == -880;
        a.detach();
        assert host.translation == 0 && chat.translation == 880;
        System.out.println(
                "Position, sibling handle, 120 translated IME frames, dismissal, previous side and"
                        + " detach passed");
    }
}
