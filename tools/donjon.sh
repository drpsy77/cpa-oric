#!/bin/sh
# Disquette du jeu en cours d'écriture (docs/donjon.md) : build/cpa-donjon.dsk,
# copie de build/cpa.dsk avec files/donjon/ : programmes traduits (.COM),
# sources (.GRX) et données (.TXT). Traduction dans le 6502 simulé (GRXASM,
# puis xa) : plusieurs minutes par programme sur le Pi, en parallèle ; seuls
# les programmes changés sont retraduits (les autres : build/donjon/, avec la
# somme de la source et du traducteur).
#   tools/donjon.sh [DOSSIER]    (DOSSIER : .COM déjà traduits, pris tels quels)
set -e
cd "$(dirname "$0")/.."
R=$(pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir "$T/f"
for f in files/donjon/*; do
  case "$f" in
    *.spr|*.hir|*.sfx) cp "$f" "$T/f/$(basename "$f" | tr a-z A-Z)";;
    *) sed 's/$/\r/' "$f" > "$T/f/$(basename "$f" | tr a-z A-Z)";;
  esac
done
if [ -n "$1" ]; then cp "$1"/*.COM "$T/f/"
else
  C=build/donjon
  mkdir -p "$C"
  O=$(cat build/src/*.INC build/progs/GRXASM.COM tools/xa | md5sum | cut -c1-32)
  for f in "$T"/f/*.GRX; do
    (
      N=$(basename "$f" .GRX)
      M="$O $(md5sum < "$f" | cut -c1-32)"
      if [ -f "$C/$N.COM" ] && [ "$(cat "$C/$N.md5" 2> /dev/null)" = "$M" ]; then
        cp "$C/$N.COM" "$T/f/"; exit 0
      fi
      mkdir "$T/$N"; cd "$T/$N"
      cp "$R"/build/src/*.INC "$R/build/progs/GRXASM.COM" "$f" .
      python3 "$R/tools/run_com.py" . GRXASM.COM "$N" > g.log
      [ -f "$N.ASM" ] || { cat g.log; exit 1; }
      tr -d '\032' < "$N.ASM" > x.s
      "$R/tools/xa" -o "$T/f/$N.COM" x.s
      cp "$T/f/$N.COM" "$R/$C/"; echo "$M" > "$R/$C/$N.md5"
    ) &
  done
  wait
fi
for f in "$T"/f/*.GRX; do [ -f "${f%.GRX}.COM" ] || { echo "$f : pas traduit"; exit 1; }; done
cp build/cpa.dsk "$T/d.dsk"
for f in "$T"/f/*; do python3 tools/mkdisk.py put "$T/d.dsk" "$f" > /dev/null; done
python3 tools/mkdisk.py check "$T/d.dsk" > /dev/null
cp "$T/d.dsk" build/cpa-donjon.dsk
python3 tools/mkdisk.py ls build/cpa-donjon.dsk | tail -1
