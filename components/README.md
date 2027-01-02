# Kuu components

Keep Kuu beside the Android checkout. Putting a second copy inside Android
can cause Soong to discover duplicate modules. From the Kuu root, run
`git submodule update --init` after cloning or changing branches. A source
archive alone lacks these Git checkouts.

| Pinned source | Used in Kuu | Maintained in Kuu |
| --- | --- | --- |
| [Host Image](https://github.com/draumaz/kuu-hostimage) | App, assets, USB service and hooks, Duo init rules and SELinux policy | Product gate, original Duo paths, link order and UI wording |
| [HingeVeil](https://github.com/draumaz/hingeveil) | Posture classifier and trained weights | PostureProcessor, rendering, Settings and power integration |

The standalone HingeVeil app, Accessibility service, Shizuku and root
helpers stay out of Android. The original Duo GApps user product includes Host Image from build 2027010103.
Kuu controls release eligibility separately from the component import.

## How patching works

The Duo pass of [patch.sh](../patch.sh) copies the series to a temporary
directory. [prepare.py](prepare.py) reads tracked blobs from the revisions
recorded in Kuu’s Git index. It applies the small local diffs here and adds
three patches to that temporary series before any Duo project changes.
The usual Git patch workflow then records the imports in Android. No
network access is needed once both pins are present. The APK, framework
service and policy come from the same Host Image commit.

## Updating a component

1. Commit and publish the upstream change first. In Kuu, fetch the
   corresponding submodule and check out the reviewed commit detached.
2. Stage the submodule path with `git add components/<name>`. Review
   `git diff --cached --submodule=log` and any affected local diffs.
3. Run the preparation check below and apply the series to a fresh tree.
   Review the generated source changes before building. A changed board
   profile or new hook requires review of Kuu’s explicit Duo adaptations.
4. Commit the pin and any adaptations together. Use
   `git push --recurse-submodules=check` to catch unpublished pins.

Changing the pin alone does not update an already patched Android tree.
Avoid replaying the full series on top of it. Use a clean project baseline
for the affected series. Keep signed test images off the stable feed.

Run this offline check from Kuu to inspect the generated patches without
touching Android.

```bash
(
  set -e
  tmp=$(mktemp -d "$PWD/.kuu-patches.XXXXXXXX")
  trap 'rm -rf -- "$tmp"' EXIT
  cp -rs "$PWD/patches/duo" "$tmp/duo"
  python3 components/prepare.py "$tmp/duo"
  git apply --stat "$tmp"/duo/*/*-{classifier,hostimage}.patch
)
```
