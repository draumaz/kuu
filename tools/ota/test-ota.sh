#!/bin/bash
# Offline tests against the updater sources in the patched Android workspace.
set -euo pipefail
if (( $# > 1 )); then
    echo "usage: $0 [candidate.json]" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/../.." && pwd)
app="${AOSP_ROOT:-$root/../aosp}/treble_app"
if (( $# == 1 )); then
    test -s "$1"
    KUU_CANDIDATE_FEED=$(realpath "$1")
    KUU_CANDIDATE_BUILD=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["build"])' "$1")
    export KUU_CANDIDATE_FEED KUU_CANDIDATE_BUILD
fi
if [[ ${KUU_TEST_PREFLIGHT:-0} == 1 ]]; then
    KUU_PREFLIGHT_FIXTURES=$(mktemp -d)
    export KUU_PREFLIGHT_FIXTURES
    trap 'python3 -c "import os, shutil; shutil.rmtree(os.environ[\"KUU_PREFLIGHT_FIXTURES\"])"' EXIT
    (cd "$root/tools/ota" && python3 -B -c 'import os, pathlib, test_preflight; test_preflight.fixtures(pathlib.Path(os.environ["KUU_PREFLIGHT_FIXTURES"]))')
fi
cd "$app"
export ANDROID_HOME="${ANDROID_HOME:-$PWD/sdk}"
./gradlew --offline --no-daemon --max-workers=2 testDebugUnitTest \
    --tests me.phh.treble.app.KuuUpdateTest --rerun-tasks
