import android.provider.Settings;
import com.thain.duo.PostureProcessorService;
import com.thain.duo.PostureProcessorService.PSValue;
import com.thain.duo.PostureProcessorService.Posture;
import com.thain.duo.PostureProcessorService.PostureMode;
import com.thain.duo.PostureTileService;
import java.lang.reflect.Field;
import java.util.List;
import vendor.surface.displaytopology.V1_2.IDisplayTopology;
import vendor.surface.touchpen.V1_0.ITouchPen;

/** Drive real tile clicks with fixed sensor readings and record both hardware calls. */
public final class TileTest {
    private static int count;

    private static Field field(Object receiver, String name) throws Exception {
        Field f = receiver.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    private static void set(Object receiver, String name, Object value) throws Exception {
        field(receiver, name).set(receiver, value);
    }

    private static void check(boolean ok, Object detail) {
        if (!ok) throw new AssertionError(detail);
    }

    private static void cycle(PSValue sensor, int angle, boolean smart, String lock,
            boolean hasSelection, int expected) throws Exception {
        var service = new PostureProcessorService();
        set(service, "instance", service);
        set(service, "postureMode", PostureMode.Automatic);
        set(service, "currentPosture", sensor == null ? null : new Posture(sensor));
        set(service, "lastSensorPosture", sensor);
        set(service, "lastHingeAngle", angle);
        set(service, "isHallOpen", true);
        set(service, "currentDisplayComposition", 2);
        System.setProperty("persist.sys.phh.duo.smart_panel", smart ? "1" : "0");
        System.setProperty("persist.sys.phh.duo.posture_lock", "0");
        IDisplayTopology.panels.clear();
        ITouchPen.panels.clear();
        Settings.Global.display = 2;
        var tile = new PostureTileService();
        tile.onTileAdded();
        tile.onStartListening();
        check("Active screen".equals(tile.tile.label), tile.tile.label);
        check("Active screen".equals(tile.tile.contentDescription), tile.tile.contentDescription);
        check("Automatic".equals(tile.tile.subtitle), tile.tile.subtitle);
        check("Automatic, follows posture".equals(tile.tile.stateDescription),
                tile.tile.stateDescription);
        var expectedSubtitles = List.of("Left screen", "Both screens", "Right screen");
        var expectedStates = List.of(
                "Left screen, temporary override",
                "Both screens, temporary override",
                "Right screen, temporary override");
        for (int i = 0; i < expectedSubtitles.size(); i++) {
            tile.onClick();
            check(expectedSubtitles.get(i).equals(tile.tile.subtitle), tile.tile.subtitle);
            check("Active screen".equals(tile.tile.contentDescription),
                    tile.tile.contentDescription);
            check(expectedStates.get(i).equals(tile.tile.stateDescription),
                    tile.tile.stateDescription);
            check("0".equals(System.getProperty("persist.sys.phh.duo.posture_lock")),
                    "Manual tile click mutated posture_lock");
        }
        check(IDisplayTopology.panels.equals(List.of(0, 2, 1)), IDisplayTopology.panels);
        check(ITouchPen.panels.equals(IDisplayTopology.panels), ITouchPen.panels);

        // Change the preference while Manual is active. Automatic must use the new value.
        if (!hasSelection) {
            var picker = field(service, "screenPickerEngine").get(service);
            set(picker, "activeSinglePanel", -1);
        }
        System.setProperty("persist.sys.phh.duo.posture_lock", lock);
        tile.onClick();
        var detail = List.of(String.valueOf(sensor), angle, smart, lock, hasSelection, expected,
                IDisplayTopology.panels, ITouchPen.panels, String.valueOf(tile.tile.subtitle));
        check("Automatic".equals(tile.tile.subtitle) && tile.tile.updates == 6, detail);
        check("Automatic, follows posture".equals(tile.tile.stateDescription),
                tile.tile.stateDescription);
        check(field(service, "postureMode").get(service) == PostureMode.Automatic, detail);
        check(Settings.Global.display == expected, detail);
        check(field(service, "currentDisplayComposition").get(service).equals(expected), detail);
        // Check the whole sequence so a one-frame jump followed by a correction fails too.
        var sequence = expected == 1 ? List.of(0, 2, 1) : List.of(0, 2, 1, expected);
        check(sequence.equals(IDisplayTopology.panels) && sequence.equals(ITouchPen.panels), detail);
        count++;
    }

    private static void firstPosture(PSValue sensor, int panel) throws Exception {
        var service = new PostureProcessorService();
        var process = PostureProcessorService.class.getDeclaredMethod("processPosture", Posture.class);
        process.setAccessible(true);
        IDisplayTopology.panels.clear();
        ITouchPen.panels.clear();
        process.invoke(service, new Posture(sensor));
        check(service.launcherBroadcasts == 1, sensor);
        check(Settings.Global.display == panel, sensor);
        check(IDisplayTopology.panels.equals(List.of(panel)), sensor);
        check(ITouchPen.panels.equals(List.of(panel)), sensor);
        service.processesReady = true;
        process.invoke(service, new Posture(PSValue.Book));
        process.invoke(service, new Posture(PSValue.FlipPRight));
        check(service.launcherBroadcasts == 2, sensor);
        check(Settings.Global.display == 1, sensor);
    }

    public static void main(String[] args) throws Exception {
        firstPosture(PSValue.FlatDualP, 2);
        firstPosture(PSValue.FlipPLeft, 0);
        firstPosture(PSValue.FlipPRight, 1);
        System.out.println("Dual, left and right startup broadcasts passed.");
        // Last sensor side disagrees with Manual Right. No extra display or touch call is needed.
        cycle(PSValue.FlipPLeft, 360, true, "0", true, 1);
        for (var sensor : new PSValue[] {
                PSValue.FlipPLeft, PSValue.FlipLLeft, PSValue.BrochureLeft, PSValue.TentLeft,
                PSValue.RampLeft, PSValue.FlipPRight, PSValue.FlipLRight, PSValue.BrochureRight,
                PSValue.TentRight, PSValue.RampRight, PSValue.FlatDualP, PSValue.Book, null}) {
            for (int angle : new int[] {330, 331, 355, 360}) {
                for (String lock : List.of("0", "1", "2", "99", "invalid")) {
                    cycle(sensor, angle, true, lock, true, lock.equals("2") ? 0 : 1);
                }
            }
        }
        for (int angle : new int[] {-1, 0, 170, 180, 300, 329}) {
            cycle(PSValue.Book, angle, true, "0", true, 2);
            cycle(PSValue.FlatDualL, angle, true, "2", true, 2);
            cycle(PSValue.FlipPLeft, angle, true, "0", true, 0);
        }
        cycle(PSValue.FlipLLeft, 360, true, "0", false, 0);
        cycle(PSValue.FlipLLeft, 360, false, "0", true, 0);
        cycle(PSValue.FlipPRight, 360, false, "2", true, 0);
        cycle(PSValue.FlipPLeft, 360, false, "1", true, 1);
        System.setProperty("persist.sys.phh.duo.dual_off_angle", "348");
        cycle(PSValue.FlipLLeft, 347, true, "0", true, 0);
        cycle(PSValue.FlipLLeft, 348, true, "0", true, 1);
        set(new PostureProcessorService(), "instance", null);
        var tile = new PostureTileService();
        tile.onClick();
        check("Automatic".equals(tile.tile.subtitle), "No running service");
        System.out.println(count + " Active Screen cycles passed. Detached service ignored safely.");
    }
}
