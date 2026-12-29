#!/usr/bin/env bash
# Configure Soong certificate modules and product overrides outside the checkout.
set -euo pipefail
umask 077
here=$(dirname "$(realpath "$0")")
cd -- "${1:?Specify the provisioned key directory}"
[[ -O . && $(stat -c %a .) == 700 ]]
sha256sum -c SHA256SUMS APEX-SHA256SUMS >/dev/null
if [[ ${2:-} == --provision ]]; then
    [[ ! -e NESTED-SHA256SUMS ]]
    while read -r module id; do
        case $id in bluetooth|com.android.webapp) continue;; esac
        [[ $id =~ ^com\.android\.[a-z0-9_.]+$ ]]
        for ext in pem pk8 x509.pem; do [[ ! -e $id.$ext && ! -L $id.$ext ]]; done
        openssl genrsa -out "$id.pem" 4096
        openssl req -new -x509 -sha256 -days 10000 -key "$id.pem" \
            -subj "/O=Kuu/CN=$id" -out "$id.x509.pem"
        openssl pkcs8 -topk8 -nocrypt -in "$id.pem" -outform DER -out "$id.pk8"
        rm -- "$id.pem"
    done < "$here/nested-keys.txt"
    # Android's platform sepolicy uses the literal filename testkey for the default role.
    ln releasekey.x509.pem testkey.x509.pem
    ln releasekey.pk8 testkey.pk8
    sha256sum *.x509.pem > NESTED-SHA256SUMS
fi
sha256sum -c NESTED-SHA256SUMS >/dev/null
cmp testkey.pk8 releasekey.pk8
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
    while read -r id; do
        case $id in
            com.android.apex.cts.shim) continue;; # presigned CTS fixture
            com.android.hardware) echo "com.android.hardware.biometrics.fingerprint.virtual $id";;
            *) echo "$id $id";;
        esac
    done < "$here/apex-keys.txt"
    cat "$here/nested-keys.txt"
} > "$tmp/roles"
echo 'PRODUCT_DEFAULT_DEV_CERTIFICATE := vendor/kuu-signing/releasekey' > "$tmp/keys.mk"
while read -r module id; do
    [[ $module =~ ^[a-zA-Z0-9_.]+$ && $id =~ ^[a-z0-9_.]+$ ]]
    echo "PRODUCT_CERTIFICATE_OVERRIDES += $module:kuu.$id.cert" >> "$tmp/keys.mk"
done < "$tmp/roles"
awk '{print $2}' "$tmp/roles" | LC_ALL=C sort -u | while read -r id; do
    [[ -s $id.pk8 && -s $id.x509.pem ]]
    echo "android_app_certificate { name: \"kuu.$id.cert\", certificate: \"$id\", visibility: [\"//visibility:public\"] }"
done > "$tmp/Android.bp"
for f in Android.bp keys.mk; do
    cmp -s "$tmp/$f" "$f" || install -m 600 "$tmp/$f" "$f"
done
