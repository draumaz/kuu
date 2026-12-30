# Testing the Duo split picker

Run the host checks against a patched Android tree from the Kuu repository.

```sh
tools/multitasking/check_multitasking.sh ../aosp
```

The tests cover drag feedback, panel bounds, the dock offset, the staged
icon and both destination rectangles. They exercise standard and gapless
geometry, each screen, both orientations and the single-screen fallback.
The interaction between Launcher and WindowManager Shell needs a real Duo.

## Original Surface Duo

Use four distinct, resizable tasks with recognizable titles. For pair
restore, choose two different apps. Android may reject a second instance
of the same package even if Shell could force those tasks into a split. Put A on the
left and B on the right, leaving C and D in Recents. Turn on **Split each
screen** in **Settings → Kuu**. Record the four task IDs so a replacement
can be distinguished from a successful split.

1. Tap B’s handle and choose **Split this screen**. Recents should open
   immediately. Look for the selection prompt and Cancel. A and B should
   be absent from the choices. Tap C directly, without pressing Recents a
   second time or sending a Shell command to place C.
2. Verify that A still occupies the left panel and that B and C share
   the right. Only A should have a whole-panel handle. Its menu should
   let you choose D from Recents. Expect A and D on the left and B and C
   on the right, with the original task IDs and two nested dividers.
3. Rotate both ways and return to the starting orientation. Check that
   the dividers stay between the panes, including their touch targets.
   Close one added app with Back, then close a base app on the other
   panel. Each survivor should expand to the panel and regain a handle.
4. Start again from two apps, choose the other panel and cancel before
   choosing an app. Reopen the original pair. Both IDs should return
   without an extra split, and a second attempt should offer C and D.
   Check an ordinary two-app launch as well.
5. Repeat in the other spanning mode. Follow the
   [Gapless spanning checks](../../docs/agent/GAPLESS_SPANNING.md) for
   the geometry and restart sequence. Restore the original settings.

Launcher logs `Duo nested picker` on entry. Shell logs `Duo nested split`
when it accepts a task from Recents. Match the selected base ID across
both messages, then verify the final visible task bounds. A selection
event alone also occurred on 2026122804 when C silently replaced B.

## Gemini floating panel

The host test exercises the attachment and placement logic with simulated
views and the device name the Google app sees. It uses the real Duo's
measured coordinates, including a keyboard translation of −880 px.
It cannot check app lifecycle, permissions, rendering or touch delivery.

On a Duo, open the Gemini overlay in left-only mode and check that the
composer, chat and drag handle line up at the left edge. Flip to the
right and check that normal positioning returns. Open both panels and
tap the typing box. The composer and handle should stay together clear
of the hinge. Check keyboard dismissal, typing, Minimize and outside
dismissal. Record bounds only. Keep conversation contents private.
