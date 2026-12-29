import com.android.launcher3.util.DuoPanels;
import java.util.Arrays;

/** Exercises the same physical-panel and animation bounds as the Launcher3 picker. */
public final class DuoPickerTest {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }

    private static void checkRect(int[] actual, int... expected) {
        check(Arrays.equals(actual, expected),
                Arrays.toString(actual) + " differs from " + Arrays.toString(expected));
    }

    private static void checkPicker(int span, boolean stacked, int side) {
        int width = stacked ? 1800 : span;
        int height = stacked ? span : 1800;
        int origin = side == 0 ? 0 : span - 1350;
        int end = origin + 1350;
        check(DuoPanels.panelOffsetX(width, height, side) == (stacked ? 0 : origin),
                "dock must align with the visible panel");
        int[][] targets = DuoPanels.nestedTargets(width, height, side, 10);
        int[] marker = DuoPanels.nestedMarker(width, height, side, 144, 32);
        if (stacked) {
            checkRect(DuoPanels.splitPanel(width, height, side), 0, origin, 1800, end);
            checkRect(targets[0], 0, origin, 890, end);
            checkRect(targets[1], 910, origin, 1800, end);
            checkRect(marker, 32, origin + 603, 176, origin + 747);
        } else {
            checkRect(DuoPanels.splitPanel(width, height, side), origin, 0, end, 1800);
            checkRect(targets[0], origin, 0, end, 890);
            checkRect(targets[1], origin, 910, end, 1800);
            int left = side == 0 ? 32 : span - 176;
            checkRect(marker, left, 828, left + 144, 972);
        }
        // Both 2804 reproductions tapped the updater card in the right-hand column.
        if (!stacked && span == 2784) {
            check(marker[0] > 2100 || marker[2] < 1547, "marker overlaps updater card");
        }
    }

    private static void checkFallback(int width, int height, int position) {
        check(DuoPanels.panelOffsetX(width, height, position) == 0, "dock");
        check(DuoPanels.nestedMarker(width, height, position, 144, 32) == null, "marker");
        check(DuoPanels.nestedTargets(width, height, position, 10) == null, "targets");
    }

    public static void main(String[] args) {
        if ("duo".equals(android.os.Build.DEVICE)) {
            for (int span : new int[]{2784, 2700}) {
                for (int side : new int[]{0, 1}) {
                    checkPicker(span, false, side);
                    checkPicker(span, true, side);
                }
            }
            checkFallback(1350, 1800, 0);
            checkFallback(1800, 1350, 1);
            checkFallback(2784, 1800, -1);
            checkFallback(1800, 2700, 2);
            checkFallback(2000, 1800, 0);
        } else {
            checkFallback(2784, 1800, 0);
            checkFallback(1800, 2700, 1);
        }
        System.out.println("Duo nested picker bounds passed for " + android.os.Build.DEVICE);
    }
}
