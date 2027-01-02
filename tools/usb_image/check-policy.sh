#!/bin/bash
# Inspect the final, merged policy (including the original Duo vendor policy).
set -euo pipefail
policy=${1:?Pass the path to the compiled policy}
analyzer=${SEPOLICY_ANALYZE:-"$(dirname "$0")/../../../aosp/out/host/linux-x86/bin/sepolicy-analyze"}
test -s "$policy"
permissive=$("$analyzer" "$policy" permissive)
if [[ -n $permissive ]]; then echo "Permissive domains found" >&2; exit 1; fi

# A missing type can turn a negative assertion into a vacuous success.
# Confirm a real grant first and fail on warnings or parse errors.
for grant in 'system_server kuu_image_data:file create' 'system_server kuu_image_udc:file read' \
             'system_server kuu_image_udc:file open' 'system_server kuu_image_udc:file getattr' \
             'system_server kuu_image_lun:file open' 'system_server kuu_image_lun:file getattr' \
             'system_server kuu_image_lun:file read' 'system_server kuu_image_lun:file write' \
             'init kuu_image_udc:file setattr' 'vendor_init kuu_image_udc:file write' \
             'init kuu_image_link:lnk_file unlink' 'vendor_init kuu_image_link:lnk_file unlink' \
             'system_server kuu_image_link:lnk_file read' 'kernel kuu_image_data:file read'; do
    if result=$("$analyzer" "$policy" neverallow -w -n "neverallow $grant;" 2>&1) ||
            [[ $result != *"neverallow violated by allow $grant"* && \
               $result != *"neverallow violated by allow ${grant% *} { ${grant##* } }"* ]]; then
        echo "Could not verify $grant" >&2
        exit 1
    fi
done
while read -r rule; do
    if ! result=$("$analyzer" "$policy" neverallow -w -n "$rule" 2>&1) || [[ -n $result ]]; then
        echo "Failed policy check: $rule" >&2
        echo "$result" >&2
        exit 1
    fi
    echo "PASS $rule"
done <<'RULES'
neverallow { appdomain shell } configfs:file { read write };
neverallow { appdomain shell } configfs:lnk_file read;
neverallow { appdomain shell } kuu_image_data:{ dir file } { open read write };
neverallow kernel kuu_image_data:file { create open write append };
neverallow system_server configfs:lnk_file { create unlink };
neverallow system_server kuu_image_data:file { append map ioctl lock };
neverallow system_server configfs:{ file lnk_file } read;
neverallow system_server kuu_image_udc:file write;
neverallow system_server kuu_image_lun:file { create unlink setattr };
neverallow system_server kuu_image_link:lnk_file { create unlink };
neverallow { appdomain shell } { kuu_image_udc kuu_image_lun }:file { open read write };
neverallow { appdomain shell } kuu_image_link:lnk_file read;
RULES
