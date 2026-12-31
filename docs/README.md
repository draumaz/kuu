# Kuu documentation

Kuu brings Android 17 to the original Microsoft Surface Duo. For an overview,
screenshots and installation guidance, start with the [README](../README.md).

[Moving to Kuu’s release keys](MIGRATION.md) · Check whether you need a one-time factory reset before updating.

## Releases

- [December 31](releases/RELEASE_v2026.12.31.md) · Fixes long app launches after opening Chrome or a link in another app. Updates from December 30 keep your data.
- [December 30](releases/RELEASE_v2026.12.30.md) · First release signed with Kuu’s keys. Includes HingeVeil, improvements to multitasking and SELinux enforcement. Earlier public builds require a one-time reset to upgrade.
- [December 27](releases/RELEASE_v2026.12.27.md) · Swap or span apps with the top handle, check for Kuu updates, recover touch after waking and charge after switching from PC USB. Includes the startup fixes and both download checksums.
- [December 23](releases/RELEASE_v2026.12.23.md) · Tiled panels, drag to split, Overview, per-panel calibration and the dual-IMU screen picker.
- [December 18](releases/RELEASE_v2026.12.18.md) · Kuu branding, nested split layouts and posture changes.
- [December 15](releases/RELEASE_v2026.12.15.md) · Bundled 5.4 kernel and automatic installation at first startup.
- [December 13](releases/RELEASE_v2026.12.13.md)
- [December 9](releases/RELEASE_v2026.12.09.md)
- [December 7](releases/RELEASE_v2026.12.07.md) · Initial Android 17 release.

## Testing and maintenance

- [HingeVeil controls and fold tests](../tools/hinge_veil/README.md) for the original Duo on `dev-17`
- [Startup investigation](agent/STARTUP_CRASHES.md) and [release checks](agent/STARTUP_RELEASE_PLAN.md)
- [USB charging measurements](agent/USB_CHARGING.md) and [idle power follow-up](agent/NEXT_AGENT_POWERFIX.md)
- [Update design and recovery prerequisites](agent/KUU_OTA_PLAN.md) and [publishing a stable update](../tools/ota/README.md)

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
- [Kernel and boot image](../prebuilts/boot/5.4/README.md) · Matching source, checksum and installation details.
- [Android 17 build, verification and release](../skills/kuu-system-image-build/SKILL.md)
  workflow, including staging the WLAN module and boot image.
