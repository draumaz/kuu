# Starting a fresh Kuu session

Kuu is an Android 17 GSI ROM + Linux 5.4 kernel port for the **Surface Duo 1**
(Surface Duo 2 / other devices are unsupported). This workspace has the patch
repo at `kuu/`, the AOSP tree at `aosp/`, and the kernel tree at
`kernel_sm8150_54/` (see `HANDOFF.md` §1 for live paths and build machines).

## 1. Read these first (targeted, in order)

1. **This file (`docs/agent/PROMPT.md`)** — rules and environment
   constraints; read it before anything else.
2. **`docs/agent/HANDOFF.md`** — canonical current state, but **do not
   read it end-to-end**. Load only:
   - the **Current snapshot** at the top and **§0 Hard Rules / Safety**,
   - **§1 / §1.1** workspace paths, build recipes, 5.4 kernel packaging and
     first-boot auto-install,
   - the newest **"Kuu ... system image"** bullet under "Key paths" (top of
     the list = newest),
   - the newest entries in **§5 ROM commits**,
   - **§11 Suggested Next Action** for pending work.
3. **`skills/kuu-system-image-build/SKILL.md`** — authoritative build,
   verify, flash, patch-export and publish workflow (use its helper scripts;
   the legacy upstream buildbot scripts are archived under
   `legacy/buildbot/`).
4. **`docs/agent/HISTORY.md`** — **reference-only**; never load it
   end-to-end. Search/read the latest section only when you need deeper
   history or rationale for a specific subsystem.
5. **`docs/README.md`** and `docs/releases/` — only when touching docs or
   releases.

## 2. How to read the docs effectively

- The docs are continuously appended and both `HANDOFF.md` and
  `HISTORY.md` are large. **Do not load them end-to-end**; use
  `grep -n`, section reads, or `tail` on the latest section to keep the
  context window focused on the code task.
- **Recency wins**: the `HANDOFF.md` "Current snapshot", the top of its "Key
  paths" image list, the newest entries in §5, and the last section of
  `HISTORY.md` describe current state; older sections (e.g. §2 "final
  state 2026-12-15", old release image bullets) are historical.
- Always cross-check the real tree and device before trusting a note:
  ```bash
  git -C kuu log --oneline -8
  git -C aosp/frameworks/base log --oneline -5
  git -C aosp/packages/apps/Launcher3 log --oneline -5
  ls -lat kuu/patches/duo/platform_frameworks_base/ | head
  ```
  Check whether the latest patch is actually in the image on the device
  (image in `kuu/builds/`, or a local `aosp/out/target/product/.../system.img`
  flash that may not have been exported yet).
- `HANDOFF.md` has hard safety rules and proven recipes; `SKILL.md` has the
  non-negotiable build/flash/publish rules. Treat both as authoritative.

## 3. Environment constraints (do not rediscover)

- **Workspace:** `/mnt/external/duo-de-a17` (legacy host directory name; use as-is);
  patch repo `kuu/`, AOSP tree
  `aosp/`, 5.4 kernel tree `kernel_sm8150_54/`.
- **Device:** wired Surface Duo 1 serial is `900225303067`; other devices
  (Pixel 9, etc.) may be attached. Always pass `-s 900225303067` to `adb` and
  `fastboot`, and confirm with `adb devices -l` first.
- **Incremental ROM build (default for `.java`/XML edits):** use the Docker
  builder with JDK 25 and these env vars; `--local_jobs 4` keeps the host
  responsive. Do not run full Soong/lunch unless `.bp`/`.mk`/file lists
  changed.

  ```bash
  WORKSPACE=/mnt/external/duo-de-a17
  nice -n 10 docker run --rm \
    -v "$WORKSPACE:$WORKSPACE" -w "$WORKSPACE/aosp" kuu-a17-builder bash -c '
  set -e
  export ALLOW_MISSING_DEPENDENCIES=true
  export JAVA_HOME=/mnt/external/duo-de-a17/aosp/prebuilts/jdk/jdk25/linux-x86
  export ANDROID_JAVA_HOME="$JAVA_HOME"
  export PATH="$JAVA_HOME/bin:$PATH"
  export OUT_DIR=out
  export ANDROID_BUILD_TOP=/mnt/external/duo-de-a17/aosp
  export TARGET_PRODUCT=treble_arm64_bgN
  export TARGET_BUILD_VARIANT=user
  prebuilts/siso/linux-x86/siso ninja -f out/combined-treble_arm64_bgN.ninja \
    --config_repo_dir=out/siso_config --local_jobs 4 systemimage
  '
  ```

- **Swap on Thalassa** · Check `free -h` and `swapon --show` before Soong.
  Systemd enables 8 GiB zram plus two persistent NVMe files,
  `/swapfile-duo` (16 GiB) and `/swapfile-builds` (32 GiB). Leave both
  enabled after builds. The external disk is unnecessary for swap.
- **Build output:** `aosp/out/target/product/tdgsi_arm64_ab/system.img`.
  Verify with `skills/kuu-system-image-build/scripts/verify-image.sh
  /mnt/external/duo-de-a17/aosp` and require `IMAGE_OK` before flashing.
- **Flash safety:** dirty-flash `system` only via fastbootd; `/data` is
  preserved. Never flash `dtbo`, never `fastboot -w`/erase userdata, and never
  unlock or flash if `fastboot -s 900225303067 getvar unlocked` is not `yes`.
- **AOSP tree is intentionally trimmed:** deleted test directories appear in
  `git status` as ` D` entries; leave them alone (never restore, stage, or
  commit them). Never `git add -A` or `git commit -a` in `aosp/`; stage only
  the exact files you changed.
- **Repos/remotes:** push only `kuu` `dev-17` to `origin` (`draumaz/kuu`),
  never `upstream` (`Archfx/duo-de`). AOSP projects such as
  `aosp/frameworks/base` have no user-controlled remote; commit locally and
  export the git-format patch into `kuu/patches/duo/<project>/`.

## 4. Working rules (non-negotiable)

- **Always pass `-s 900225303067`** to every `adb`/`fastboot` command. Other
  devices (Pixel 9, watch, another adb device) are connected; confirm the Duo
  serial with `adb devices -l` and never touch the others.
- **Boot images:** prefer non-destructive `fastboot -s 900225303067 boot` for
  kernel tests; persistent installs use **fastbootd** (`adb -s ... reboot
  fastboot` → `fastboot -s ... flash ...`). Bootloader-mode
  `fastboot flash boot_a` fails/wedges. **Never flash `dtbo`, never
  `fastboot -w` / erase userdata** unless explicitly requested and confirmed.
- **Verify before flashing:** run
  `skills/kuu-system-image-build/scripts/verify-image.sh <aosp>` and confirm
  `IMAGE_OK`. Dirty-flash `system` only; `/data` is preserved.
- **Never push to `upstream`** (`Archfx/duo-de`); push only `origin`
  (`draumaz/kuu`).
- **Never `git add -A`/`commit -a` in `aosp/`:** the tree intentionally has
  trimmed `tests/`; stage only the files you changed.
- Use the `SKILL.md` helper scripts with `--local_jobs 4` / `-j4` and `nice`;
  the legacy upstream buildbot is archived under `legacy/buildbot/` and is not
  part of the current workflow.
- No `xz` during the dev loop; compress only at publish time after device
  verification.

## 5. How to do a fix end-to-end

1. **Investigate read-only first on the live device**: `adb -s 900225303067
   shell dumpsys ...`, `logcat -d`, `screencap`/`screenrecord`, pull
   screenshots; confirm reproduction and find the root cause in the relevant
   AOSP project (`frameworks/base` Shell/SystemUI/WM, Launcher3, etc.) or the
   kernel. Check existing Duo patches under `kuu/patches/duo/` so you extend
   rather than duplicate.
2. **Edit in the AOSP/kernel tree**, keeping changes minimal and gated to
   Duo/feature where appropriate. Build incrementally (`build-image.sh <aosp>
   fast` for system image, or the kernel `make` recipe in `HANDOFF.md` §1).
3. **Verify on hardware** after flashing: confirm the fix and relevant
   regressions with `dumpsys`, logs, screenshots or recordings. Don't claim
   verified unless you actually saw it on the device.
4. **Export and commit**:
   - Kernel/ROM changes: commit in the AOSP project, export a git-format patch
     to `kuu/patches/duo/<project>/NNNN-<slug>.patch` (check the highest number
     first; use `patch.sh`/the skill's export loop conventions).
   - `kuu` repo commit message summarizes each patch and any image/hash;
     commit AOSP and `kuu` separately unless one change spans both (normally
     the patch file + docs live in `kuu`).
5. **Record it in the docs**: add/update the image/commit bullet in
   `HANDOFF.md` "Key paths" (plus §5 for the `kuu` commit), append a section to
   `HISTORY.md` for milestones, update `_Last updated_`, and state
   pending verification honestly. If you built an image, copy it to
   `kuu/builds/` with a `.sha256` and record the hash.
6. **Push `dev-17` to `origin`** (never `upstream`); leave the device in a
   sane state (restore rotation/settings/home if you changed them).

## 6. Useful facts

- **Screen-recording helper (`kuu/tools/duo-record.sh`):** Official sanitized
  bug-repro recorder. Run `LIM=5 sh kuu/tools/duo-record.sh '<brief-bug-description>'`
  to auto-detect a connected Surface Duo via `adb devices -l` (prefers wired USB
  over wireless ADB; pass `DUO_ID=900225303067` or the wireless TLS serial
  `DUO_ID=adb-900225303067-HgY6Yp._adb-tls-connect._tcp` on this host if needed),
  enable `show_touches 1` with `trap` cleanup on exit/Ctrl-C, record `$LIM`
  seconds (default `5s`), pull and clean up `/sdcard/<desc>.mp4`, and transcode
  via `ffmpeg` (`30 fps`, aspect-preserving half-scale `trunc(iw/4)*2:trunc(ih/4)*2`
  across landscape/portrait/folded, `libx264 -crf 23 -movflags +faststart`) into
  `$PWD/<brief-bug-description>.mp4` for compact, fast agent frame inspection.
- Duo 1 kernel: `5.4.302-kuu-5.4+`, branch `duo-5.4`; boot image is bundled in
  `system.img` and auto-installed to `boot_a` on first boot (see HANDOFF
  §1.1). Update `prebuilts/boot/5.4/boot.img`, `EXPECTED_SHA` in
  `stage-boot-image.sh`, `EXPECTED_BOOT` in `verify-image.sh`, and docs when
  changing the kernel.
- Duo nested multi-split is gated by `persist.sys.phh.duo.multisplit=1`; debug
  command `wm shell splitscreen moveToDuoPane <taskId> <basePosition>
  [extraFirst]`.
- Local scratch/outputs often live in `/tmp/opencode/`; AOSP build output is
  `aosp/out/target/product/tdgsi_arm64_ab/system.img`.
- Keep screenshots and user-facing release notes sanitized (`<wifi-ssid>`,
  etc.); the workspace path and wired Duo serial above are recorded
  intentionally for operator safety.
