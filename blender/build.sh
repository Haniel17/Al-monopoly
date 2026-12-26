#!/bin/bash
# Rebuild every 3D asset. Optional arguments limit it: blender/build.sh 0 2 camel
cd "$(dirname "$0")"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; L=${TMPDIR:-/tmp}
one(){ case $1 in salim|maryam|camel|oryx|leopard|turtle) f=characters.py;; *) f=places.py;; esac
  "$B" -b --python-exit-code 1 -P $f -- $1 > "$L/bilad-$1.log" 2>&1 || { echo "FAILED $1"; grep -E "Error|line [0-9]+, in" "$L/bilad-$1.log" | tail -5; }; grep BUILT "$L/bilad-$1.log"; }
export -f one; export B L
printf '%s\n' ${@:-mosque 0 1 2 3 palace town props hajar salim maryam camel oryx leopard turtle} | xargs -P 3 -I{} bash -c 'one {}'
