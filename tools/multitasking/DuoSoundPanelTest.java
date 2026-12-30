package com.android.soundpicker;

import com.android.internal.policy.DuoPanelGeometry;
import com.android.internal.policy.DuoPanelGeometry.Spec;

public final class DuoSoundPanelTest {
    public static void main(String[] args) {
        for (Spec spec : new Spec[] {DuoPanelGeometry.DUO, DuoPanelGeometry.DUO2}) {
            for (int r = 0; r < 4; r++) {
                boolean stacked = (r & 1) != 0;
                int h = spec.height;
                int p = spec.panel;
                assert DuoSoundPanel.bounds(stacked ? h : p, stacked ? p : h, r) == null;
                for (int gap : new int[] {0, spec.hinge}) {
                    int span = 2 * p + gap;
                    int width = stacked ? h : span;
                    int height = stacked ? span : h;
                    int[] panel = DuoSoundPanel.bounds(width, height, r);
                    assert panel[0] == (stacked ? 0 : p + gap);
                    assert panel[1] == (stacked ? p + gap : 0);
                    assert panel[2] == width && panel[3] == height;
                    assert DuoSoundPanel.bounds(width, height, r ^ 1) == null;
                }
            }
        }
        assert DuoSoundPanel.bounds(2560, 1600, 0) == null;
        System.out.println("Sound picker panel checks passed");
    }
}
