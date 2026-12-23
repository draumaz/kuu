# Legacy upstream buildbot scripts

These scripts were inherited from the upstream Archfx/ponces `duo-de` buildbot
and are kept only for historical reference. They are not part of the current
Kuu workflow and assume the old workspace layout (`$PWD/kuu/builds`,
`treble_aosp`, `../archfx-priv/keys`, etc.).

Current workflow replacements:

- Build/stage/verify: `skills/kuu-system-image-build/scripts/` (`build-image.sh`,
  `stage-boot-image.sh`, `stage-wifi-module.sh`, `unpack-gms.sh`,
  `verify-image.sh`).
- Fresh sync and patch application: `skills/kuu-system-image-build/SKILL.md`
  Steps 1–2.
- Release packaging and upload: `skills/kuu-system-image-build/SKILL.md`
  Steps 6–7 and `docs/agent/PROMPT.md`.

Archived files:

- `build.sh` — old full buildbot; superseded.
- `clean-and-clone.sh` — old repo reset/apply-patches helper; superseded by
  SKILL Steps 1–2.
- `sign.sh` — old `sign_target_files_apks` release-signing wrapper; only
  relevant if target-files signing returns.
- `upload.sh` — old GitHub release/OTA uploader; release publishing is
  currently handled manually with `gh release`.

`patch.sh` stays at the repository root because the current workflow still
uses it.

Related upstream leftovers in the tree: `.github/workflows/build.yml`,
`.github/workflows/release.yml`, and `build/Dockerfile` still describe the old
ponces CI/Docker build and are not part of the current Kuu workflow.
