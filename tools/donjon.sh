#!/bin/sh
# Disquettes du jeu (docs/donjon.md) : build/cpa-donjon.dsk et sa version
# anglaise build/cpa-donjon-en.dsk, copies de build/cpa.dsk et build/cpa-en.dsk
# avec files/donjon/ : programmes traduits (.COM), sources (.GRX) et données.
# L'anglais vient de files/donjon/en/ par tools/donjon_en.py. Traduction dans
# le 6502 simulé (GRXASM, puis xa) : plusieurs minutes par programme sur le Pi,
# quatre à la fois ; seuls les programmes changés sont retraduits (les autres :
# build/donjon/ et build/donjon/en/, avec la somme de la source et du traducteur).
#   tools/donjon.sh [fr|en]      (sans rien : les deux)
#   tools/donjon.sh 2            la suite (docs/donjon2.md), en français :
#                                build/cpa-donjon2.dsk, cache build/donjon2/ ;
#                                files/donjon/, recouvert par files/donjon2/
set -e
cd "$(dirname "$0")/.."
R=$(pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
JEU=donjon
if [ "$1" = 2 ]; then JEU=donjon2; set -- fr; fi
LANGUES=${1:-fr en}
case "$LANGUES" in fr|en|"fr en") ;; *) echo "donjon.sh [fr|en|2]"; exit 1;; esac
O=$(cat build/src/*.INC build/progs/GRXASM.COM tools/xa | md5sum | cut -c1-32)

# traduit SOURCE.GRX CACHE : le .COM à côté de la source
cat > "$T/traduit" <<'FIN'
set -e
N=$(basename "$1" .GRX); D=$(dirname "$1"); C=$2
M="$O $(md5sum < "$1" | cut -c1-32)"
if [ -f "$C/$N.COM" ] && [ "$(cat "$C/$N.md5" 2> /dev/null)" = "$M" ]; then
  cp "$C/$N.COM" "$D/"; exit 0
fi
W=$(mktemp -d -p "$T"); cd "$W"
cp "$R"/build/src/*.INC "$R/build/progs/GRXASM.COM" "$1" .
python3 "$R/tools/run_com.py" . GRXASM.COM "$N" > g.log
[ -f "$N.ASM" ] || { echo "$1"; cat g.log; exit 1; }
tr -d '\032' < "$N.ASM" > x.s
"$R/tools/xa" -o "$D/$N.COM" x.s
cp "$D/$N.COM" "$C/"; echo "$M" > "$C/$N.md5"
FIN
export R T O

for l in $LANGUES; do
  mkdir "$T/$l"
  if [ $l = en ]; then mkdir -p build/donjon/en; python3 tools/donjon_en.py "$T/en"
  else
    mkdir -p build/$JEU
    for f in files/donjon/*.* $([ $JEU = donjon ] || ls files/$JEU/*.*); do
      case "$f" in
        *.spr|*.hir|*.sfx) cp "$f" "$T/fr/$(basename "$f" | tr a-z A-Z)";;
        *) sed 's/$/\r/' "$f" > "$T/fr/$(basename "$f" | tr a-z A-Z)";;
      esac
    done
  fi
done
for l in $LANGUES; do
  C=$R/build/$JEU; [ $l = fr ] || C=$C/en
  for f in "$T/$l"/*.GRX; do echo "$f $C"; done
done | xargs -P 4 -L 1 sh "$T/traduit"

for l in $LANGUES; do
  S=; [ $l = fr ] || S=-en
  cp build/cpa$S.dsk "$T/$l.dsk"
  for f in "$T/$l"/*.*; do python3 tools/mkdisk.py put "$T/$l.dsk" "$f" > /dev/null; done
  python3 tools/mkdisk.py check "$T/$l.dsk" > /dev/null
  cp "$T/$l.dsk" build/cpa-$JEU$S.dsk
  echo "build/cpa-$JEU$S.dsk : $(python3 tools/mkdisk.py ls build/cpa-$JEU$S.dsk | tail -1)"
done
