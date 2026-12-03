#!/bin/sh
# Guna: sh bina.sh <folder-output kosong>
set -e
S=$(cd "$(dirname "$0")" && pwd); O=$1; mkdir -p "$O"; O=$(cd "$O" && pwd)
cp -r "$S"/_headers "$S"/style.css "$S"/home.css "$S"/app.js "$S"/fonts "$S"/img "$S"/privasi "$S"/bayaran-balik "$S"/hubungi "$S"/terima-kasih "$O"/
(cd "$O" && python3 "$S/build_rd.py" >/dev/null && rm -f pitch.txt)
