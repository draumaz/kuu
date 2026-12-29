#!/usr/bin/env bash
# Run once for the reviewed original Duo APEX list. VNDK versions share one key ID.
set -euo pipefail
umask 077
list=$(realpath "$(dirname "$0")/apex-keys.txt")
tool=$(realpath "${2:?Specify the AOSP root}/external/avb/avbtool.py")
cd -- "${1:?Specify the existing Kuu key directory}"
[[ -O . && $(stat -c %a .) == 700 && ! -e APEX-SHA256SUMS ]]
sha256sum -c SHA256SUMS >/dev/null
while read -r id; do
    [[ $id =~ ^com\.android\.[a-z0-9_.]+$ ]]
    for ext in pem pk8 x509.pem avbpubkey pubkey container.pem; do
        [[ ! -e $id.$ext && ! -L $id.$ext ]]
    done
    openssl genrsa -out "$id.pem" 4096
    python3 "$tool" extract_public_key --key "$id.pem" --output "$id.avbpubkey"
    ln "$id.avbpubkey" "$id.pubkey"
    openssl genrsa -out "$id.container.pem" 4096
    openssl req -new -x509 -sha256 -days 10000 -key "$id.container.pem" \
        -subj "/O=Kuu/CN=$id" -out "$id.x509.pem"
    openssl pkcs8 -topk8 -nocrypt -in "$id.container.pem" -outform DER -out "$id.pk8"
    rm -- "$id.container.pem"
    cmp <(openssl x509 -in "$id.x509.pem" -noout -pubkey) \
        <(openssl pkey -inform DER -in "$id.pk8" -pubout)
    echo "Created $id"
done < "$list"
sha256sum com.android.*.{x509.pem,avbpubkey,pubkey} > APEX-SHA256SUMS
