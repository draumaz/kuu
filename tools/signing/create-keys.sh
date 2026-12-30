#!/usr/bin/env bash
# One-time provisioning. Never replace a signing identity during a build.
set -euo pipefail
umask 077
dir=${1:?Specify an empty, private key directory outside the source tree}
mkdir -p -- "$dir"
[[ -O "$dir" && -d "$dir" && ! -L "$dir" ]]
cd -- "$dir"
[[ -z $(find . -mindepth 1 -print -quit) ]] || { echo "Refusing nonempty key directory" >&2; exit 1; }
chmod 700 .
for role in releasekey platform shared media networkstack bluetooth nfc sdk_sandbox; do
    openssl genrsa -out "$role.pem" 4096
    openssl req -new -x509 -sha256 -days 10000 -key "$role.pem" \
        -subj "/O=Kuu/CN=Kuu $role" -out "$role.x509.pem"
    openssl pkcs8 -topk8 -nocrypt -in "$role.pem" -outform DER -out "$role.pk8"
    rm -- "$role.pem"
    cmp <(openssl x509 -in "$role.x509.pem" -noout -pubkey) \
        <(openssl pkey -inform DER -in "$role.pk8" -pubout)
done
openssl genrsa -out avb-system.pem 4096
openssl pkey -in avb-system.pem -pubout -out avb-system.pub.pem
sha256sum *.x509.pem avb-system.pub.pem > SHA256SUMS
sha256sum -c SHA256SUMS
