#!/bin/bash
# Compiles nova/gamemode/fmrp.pwn -> dist/fmrp.amx. The real MySQL password comes from the NOVA_MYSQL_PASS secret.
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
tmp=$(mktemp -d)
cp -r nova/gamemode/* "$tmp/"
if [ -n "$NOVA_MYSQL_PASS" ]; then python3 - "$tmp/fmrp.pwn" <<'P'
import os,sys; p=sys.argv[1]; s=open(p,encoding='latin-1').read(); open(p,'w',encoding='latin-1').write(s.replace('__MYSQL_PASS__',os.environ['NOVA_MYSQL_PASS']))
P
fi
P=pawn/pawnc-3.10.10-linux
LD_LIBRARY_PATH=$P/lib $P/bin/pawncc "$tmp/fmrp.pwn" -i"$tmp/inc2" -odist/fmrp.amx -d0 -O1 -Z -\;+ -\(+ 2>&1 | grep -E "error|Warnings|Errors" || true
rm -rf "$tmp"
test -f dist/fmrp.amx && echo "BUILD OK: dist/fmrp.amx"
