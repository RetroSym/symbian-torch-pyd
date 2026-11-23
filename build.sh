#!/bin/sh
# Builds torchhw.pyd (GCCE, release) into out/.
# Needs the Symbian toolchain from
# https://github.com/manojanasuri16/symbian-s60v3-toolchain (run its setup.sh once).
# Usage: TOOLCHAIN=/path/to/symbian-s60v3-toolchain sh build.sh
set -e
cd "$(dirname "$0")"
TC=${TOOLCHAIN:-$(cd ../symbian-s60v3-toolchain 2>/dev/null && pwd)}
[ -n "$TC" ] && [ -d "$TC/s60_32" ] || { echo "set TOOLCHAIN=/path/to/symbian-s60v3-toolchain (after its setup.sh)"; exit 1; }
export EPOCROOT=$TC/s60_32/
export PATH=$TC/gnupoc-bin:$TC/csl-gcc/bin:$PATH
cd group
bldmake bldfiles
abld build gcce urel
cd ..
mkdir -p out
cp "$EPOCROOT/epoc32/release/gcce/urel/torchhw.pyd" out/
ls -la out
