# Kuu Documentation

Kuu (formerly Duo-DE) is the rebranded Surface Duo Android 17 ROM, merged into the `dev-17` branch. The GitHub repository is `draumaz/kuu` (renamed from `draumaz/duo-de`); live workspace paths use `kuu` (legacy `duo-de` names remain in historical notes, patch contents, and upstream `Archfx/duo-de` references).

## Releases
- `releases/RELEASE_v2026.12.07.md` — initial AOSP 17 release notes.
- `releases/RELEASE_v2026.12.09.md` — release notes.
- `releases/RELEASE_v2026.12.13.md` — release notes.
- `releases/RELEASE_v2026.12.23.md` — current release notes, including native
  tiled freeform panels with App Handles, zero-redraw drag-to-split, Overview
  and split-select fixes, per-panel calibration, dual-IMU ML screen picker,
  fold-stable home, hinge-aware power menu, and updated 5.4 kernel boot image.
- `releases/RELEASE_v2026.12.18.md` — previous release notes, including the
  Kuu rebrand, nested multi-split, hinge/posture updates, auto-split, app-handle
  removal, and updated 5.4 kernel boot image.
- `releases/RELEASE_v2026.12.15.md` — earlier release notes, including the
  5.4 kernel packaging / first-boot auto-install flow and artifact hashes.

## Agent / development docs
- `agent/PROMPT.md` — starter brief for a fresh, context-less session:
  the short read order (targeted sections only), environment/build-device
  constraints, and the project's working rules.
- `agent/HANDOFF.md` — canonical current reference for the Kuu project:
  hard safety rules, workspace/build/flash recipes, **§1.1 5.4 kernel packaging
  & first-boot auto-install**, verified state, completed kernel/ROM fixes,
  debug recipes, and next steps.
- `agent/HISTORY.md` — sanitized chronological Kuu project log (formerly
  `PORT_HISTORY.md`), retaining early 5.4 kernel-port milestones and dead ends
  alongside later ROM/framework work.

These are session-continuity notes for development agents, not user-facing
documentation; the early kernel-port history now lives inside
`agent/HISTORY.md`.

The older `DEEPSEEK_HANDOFF.md` brief was a shorter summary with stale
remaining-work lists; its useful content is folded into `agent/HANDOFF.md`, so
it is not tracked separately.

## Sanitization
Tracked copies generally replace private details:
- device serial → `<serial>` (exception: the operator starter brief
  `agent/PROMPT.md` records the wired Duo serial intentionally so a
  fresh session never touches other connected devices)
- workstation absolute paths → `<workspace>` (except the copy-paste build
  command in `agent/PROMPT.md`)
- personal Wi-Fi SSID / IP → `<wifi-ssid>` / `<device-ip>`

Raw local handoff files in the workspace root may contain private details and
are intentionally untracked; sanitize before committing updates.

## Related tracked docs
- `prebuilts/boot/5.4/README.md` — tracked 5.4 boot image and packaging chain.
- `skills/kuu-system-image-build/SKILL.md` — AOSP 17 build/verify/flash/publish
  workflow, including staging the WLAN module and boot image.
