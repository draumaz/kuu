import com.android.internal.policy.DuoPanelGeometry;
import com.android.internal.policy.DuoPanelGeometry.Spec;
import java.util.Arrays;

/** Verifies Surface Duo panel, hinge, gapless, folded, and nested 4-pane split invariants. */
public final class DuoLayoutInvariantTest {
    private static void check(boolean ok, String msg) {
        if (!ok) throw new AssertionError(msg);
    }

    private static boolean overlaps(int[] a, int[] b) {
        return a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
    }

    public static void main(String[] args) {
        Spec duo = DuoPanelGeometry.forDevice("duo");
        check(DuoPanelGeometry.floatingPanelEdge(duo, 1350, 1800, 0, 498, 1350, -1) == 0,
                "left panel conversation");
        check(DuoPanelGeometry.floatingPanelEdge(duo, 1350, 1800, 1, 498, 1350, -1) == -1,
                "right panel unchanged");
        check(DuoPanelGeometry.floatingPanelEdge(duo, 1800, 1350, 0, 948, 1800, -1) == 0,
                "rotated left panel");
        // With IME visible the app leaves the frame at 1760 but translates by -880.
        check(DuoPanelGeometry.floatingPanelEdge(duo, 2784, 1800, 2, 880, 1904, 1) == 1,
                "translated 1024px Gemini composer returns to right panel");
        for (int w : new int[] {2784, 2700}) {
            int x = (w - 852) / 2;
            check(DuoPanelGeometry.floatingPanelEdge(duo, w, 1800, 2, x, x + 852, -1) == 1,
                    "centered composer clears the seam");
            for (int side : new int[] {0, 1}) {
                check(DuoPanelGeometry.floatingPanelEdge(duo, w, 1800, 2, x, x + 852, side) == side,
                        "keyboard preserves previous side");
                int start = side == 0 ? 0 : w - 852;
                check(DuoPanelGeometry.floatingPanelEdge(duo, w, 1800, 2, start, start + 852, side)
                        == -1, "already clear of hinge");
            }
            check(DuoPanelGeometry.floatingPanelEdge(duo, w, 1800, 2, 0, w, 0) == -1,
                    "full-width scrim unchanged");
            check(DuoPanelGeometry.floatingPanelEdge(duo, 1800, w, 2, 474, 1326, 0) == -1,
                    "stacked screens have no vertical seam");
        }
        check(DuoPanelGeometry.floatingPanelEdge(null, 1350, 1800, 0, 498, 1350, -1) == -1,
                "unrelated displays unchanged");
        check(duo != null && duo == DuoPanelGeometry.DUO, "duo spec");
        check(DuoPanelGeometry.spannedWidth(duo) == 2784, "duo spanned width");
        check(DuoPanelGeometry.mode(duo, 2784, 1800) == DuoPanelGeometry.MODE_SPANNED, "landscape spanned");
        check(DuoPanelGeometry.mode(duo, 1800, 2784) == DuoPanelGeometry.MODE_SPANNED, "portrait spanned");
        check(DuoPanelGeometry.mode(duo, 2700, 1800) == DuoPanelGeometry.MODE_GAPLESS, "gapless");
        check(DuoPanelGeometry.mode(duo, 1350, 1800) == DuoPanelGeometry.MODE_SINGLE, "folded portrait");
        check(DuoPanelGeometry.mode(duo, 1800, 1350) == DuoPanelGeometry.MODE_SINGLE, "folded landscape");

        for (int rot = 0; rot < 4; rot++) {
            boolean portrait = (rot == 1 || rot == 3);
            int w = portrait ? 1800 : 2784;
            int h = portrait ? 2784 : 1800;
            int[][] layout = DuoPanelGeometry.layout(duo, w, h, rot);
            check(layout != null, "layout non-null rot=" + rot);
            int[] p0 = layout[DuoPanelGeometry.PANEL_0];
            int[] p1 = layout[DuoPanelGeometry.PANEL_1];
            int[] hinge = layout[DuoPanelGeometry.HINGE];
            check(!overlaps(p0, p1), "panels must not overlap rot=" + rot);
            check(!DuoPanelGeometry.intersectsHinge(layout, p0[0], p0[1], p0[2], p0[3]),
                    "panel0 must not intersect hinge rot=" + rot);
            check(!DuoPanelGeometry.intersectsHinge(layout, p1[0], p1[1], p1[2], p1[3]),
                    "panel1 must not intersect hinge rot=" + rot);
            int hingeThick = portrait ? (hinge[3] - hinge[1]) : (hinge[2] - hinge[0]);
            check(hingeThick == 84, "hinge thickness must be 84px rot=" + rot);

            // Check nested 2x2 pane partitions at 25%, 50%, 75% ratios never overlap each other
            // or the hinge band.
            for (float ratio : new float[] {0.25f, 0.5f, 0.75f}) {
                int[][] panes = new int[4][];
                for (int pi = 0; pi < 2; pi++) {
                    int[] p = layout[pi];
                    if (portrait) {
                        int splitX = p[0] + Math.round((p[2] - p[0]) * ratio);
                        panes[pi * 2] = new int[] {p[0], p[1], splitX, p[3]};
                        panes[pi * 2 + 1] = new int[] {splitX, p[1], p[2], p[3]};
                    } else {
                        int splitY = p[1] + Math.round((p[3] - p[1]) * ratio);
                        panes[pi * 2] = new int[] {p[0], p[1], p[2], splitY};
                        panes[pi * 2 + 1] = new int[] {p[0], splitY, p[2], p[3]};
                    }
                }
                for (int i = 0; i < 4; i++) {
                    check(!DuoPanelGeometry.intersectsHinge(layout,
                            panes[i][0], panes[i][1], panes[i][2], panes[i][3]),
                            "nested pane intersects hinge rot=" + rot + " ratio=" + ratio);
                    for (int j = i + 1; j < 4; j++) {
                        check(!overlaps(panes[i], panes[j]),
                                "nested panes overlap: " + Arrays.toString(panes[i])
                                + " vs " + Arrays.toString(panes[j]));
                    }
                }
            }
        }
        System.out.println("Duo panel and nested split layout invariant checks passed");
    }
}
