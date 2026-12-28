# HingeVeil on Surface Duo

Open **Settings → Kuu** and choose **HingeVeil** under **Displays & posture**.
Tap **Preview opening and closing** or **Preview folding one screen** to try
the effects without moving the phone. These controls are available on the
original Duo in Kuu development builds starting with `2026122802` (with the
updated navigation and curl preview queued for the next build after `2026122803`).

Open the Duo slowly and the screens come into focus as the hinge moves.
Pause halfway and the view clears. Fold one screen behind the other and
only the moving side curls away. The screen you keep facing you stays
usable. **Active Screen** still decides which display stays on.

**Use HingeVeil**, **Fold back one screen** and **Power button** start on.
Changes take effect immediately. Android's **Remove animations** setting
takes precedence. If you used the [standalone prototype](https://github.com/draumaz/hingeveil),
turn off its accessibility service before switching to the built-in version.
Kuu needs no companion app, Shizuku, root or accessibility grant.

## Controls

| Control | Default | Range |
| --- | ---: | ---: |
| Blur strength | 300 px | 20–500 px |
| Pause before clearing | 600 ms | 120–1,200 ms |
| Fade duration | 260 ms | 80–800 ms |

**Reset appearance and timing** resets these three values and keeps the
switches as you set them. It is disabled when all three values already match
their defaults. Sliders update their displayed values continuously as you drag
and commit when you release. The timing controls apply when you stop partway.
They do not delay Android's sleep request.

With **Power button** on, a short press folds the screens to black.
Press again to reveal the lock screen. On build `2026122802`, the Duo
can use Android's usual fade as it enters Doze. Build `2026122803`
preserves the reason for the screen turning off at that point.

## How it works

- PostureProcessor uses the existing Hall switch, hinge angle, paired
  motion sensors and display composition changes. HingeVeil adds no
  sensor registrations or wake locks. The two-screen effect uses live
  blur and shading, including over the lock screen.
- An unlocked fold-back can use one half-resolution frame in memory.
  Android redacts protected and secure content. If no usable frame arrives,
  the panel continues with live shading. The frame stays below the lock
  screen and is discarded when the transition ends or the screen goes off.
- For power-button sleep, the display service uses Android's ColorFade
  texture and animator. On wake, the posture service reveals the live
  screen. Android handles the physical key, long presses and shortcuts.
  There is no key grab or injected sleep command.
- The original Duo's display overlay holds sensor rotation during a
  fold-back. It leaves the user's rotation setting alone.

The drawing code and posture model come from
[HingeVeil at a2fae2a](https://github.com/draumaz/hingeveil/tree/a2fae2a34c0f3293288deae7b09fc9aec24ecc7f).
The ROM uses Kuu's existing posture service and Settings app.

## Regression checks

Run these from the Kuu checkout after applying the patches. The last
three commands use existing Android build outputs.

```sh
tools/hinge_veil/check.sh ../aosp
tools/hinge_veil/check_power.sh ../aosp
tools/hinge_veil/check_dim.sh ../aosp
python3 tools/screen_picker/check_tile.py ../aosp
```

The first command compiles the production motion controller with the
AOSP JDK. It checks partial folds, reversals, missing and stale readings,
all four rotations and cancellation. It also replays the five recordings
in [screen_picker/data](../screen_picker/data). Additional HingeVeil
recording paths can follow the AOSP directory. The tests never send
events to a device.

The power test follows a button press through Android's power and
display policies. It checks that the key reason survives entry to Doze
on the original Duo. It also covers the lid, a timeout, ambient display,
another display group and other hardware identities.

The dim test compiles the current WindowManager dimmer and animation
helper against the Android jars. It substitutes host fixtures for the
system server and graphics, then checks which exit path runs and what
Android records. It covers dismissal, normal fades, unexpected surface
loss, a removed window that still has a surface, forced removal and
handover to another window.

On the next Duo build, run the preview and a Power sleep and wake cycle.
Check that the missing surface warning for HingeVeil is gone. When the
window disappears before the dim exit, expect the last field of
`wm_dim_exit` to be 1 and a single `wm_dim_removed` for that layer ID.
Confirm that a normal dialog still fades out.

On an original Duo, check the preview, stop halfway through opening,
fold back each side, reverse without going flat and tap the power button
to sleep and wake. Check that touch recovers on both sides and that no
HingeVeil window remains after the fade. Repeat with the main switch off.
Use the same [image build and verification workflow](../../skills/kuu-system-image-build/SKILL.md)
as other Kuu changes. Rebuild and stage TrebleApp before building Android.

After a button cycle, check for `ColorFade: HingeVeil screen-off shader ready`
and the `POWER` transition returning to `IDLE`. The **Color Fade State**
section of `dumpsys display` retains mode 3 after the fold. Mode 1 means
Android drew the ordinary fade. A successful wake alone cannot distinguish
the two.
