#!/bin/sh
# Non-régression de ASM.COM : chaque programme de progs/ est assemblé par
# ASM.COM (dans un 6502 simulé, tools/run_com.py, module Python py65) et
# comparé octet par octet avec le résultat de xa. Les programmes traduits
# (progs/msg/en) le sont une seconde fois avec leurs messages anglais.
# Les essais se font en parallèle (un dossier de travail par programme).
#   XA=chemin/vers/xa tools/test_asm.sh [NOM...]   (NOM : ceux-là seulement)
set -e
cd "$(dirname "$0")/.."
XA=${XA:-tools/xa}
case "$XA" in */*) XA="$(cd "$(dirname "$XA")" && pwd)/$(basename "$XA")";; esac
export XA

# essai (relancé par xargs) : --un T L p SOURCE : assemble SOURCE sous le nom
# p par ASM.COM et par xa, avec les messages de la langue L, puis compare
if [ "$1" = --un ]; then
  P=$(echo $4 | tr a-z A-Z)
  D="$2/$3-$P"
  mkdir "$D"
  cp "$2/commun/"* "$D/"
  [ $3 = fr ] || cp progs/msg/en/*.msg "$D/"
  cp "$5" "$D/$P.ASM"
  $XA -I progs -I progs/msg/$3 -I progs/msg/fr -o "$D/ref.bin" -e "$D/ref.err" "$5"
  python3 tools/run_com.py "$D" ASM.COM $4 >/dev/null 2>&1 || true
  n=$(wc -c < "$D/ref.bin")
  if [ "$P" = ASM ] && cmp -s "$D/ASM.COM" "$2/commun/ASM.COM"; then
    # (en français, identique attendu : l'ancien fichier est le même)
    [ $3 = fr ] || { echo "DIFFERENT : ASM ($3, pas réécrit)"; rm -rf "$D"; exit 0; }
  fi
  if [ -f "$D/$P.COM" ] && cmp -s -n $n "$D/ref.bin" "$D/$P.COM"; then
    echo "identique : $P ($3, $n octets)"
  else
    echo "DIFFERENT : $P ($3)"
  fi
  rm -rf "$D"
  exit 0
fi

T=$(mktemp -d)
mkdir "$T/commun"
cp progs/cpa.inc progs/hires.inc progs/anim.inc progs/arr.inc progs/fil.inc progs/spr.inc progs/snd.inc progs/*_tab.s progs/*_inc.s progs/msg/fr/*.msg "$T/commun/"
(cd progs && $XA -I msg/fr -o "$T/commun/ASM.COM" -e "$T/asm.err" asm.s)
{
  # les longs d'abord (les quatre cœurs restent occupés jusqu'au bout)
  for p in logo grapher grxasm cmder help edsprite edsound edit asm debug hello copy gtest hex logotr set poke go mem stat xdo export import txtascii usbdir usbmount format diskcopy type era ren voir vsync grxpack term xfer mktap untap dis; do
    echo "fr $p progs/$p.s"
    # en anglais : les programmes qui ont des messages dans progs/msg/en ;
    # ASM.COM reste celui de la passe française
    [ ! -f progs/msg/en/$p.msg ] || echo "en $p progs/$p.s"
  done
  for p in $(ls progs/msg/en | sed 's/\.msg$//'); do
    [ ! -f progs/$p.s ] || echo "en $p progs/$p.s"
  done
  # exemples traduits de la disquette anglaise (files/en/*.asm)
  for n in hello gtest; do echo "en $n files/en/$n.asm"; done
} | awk '!vu[$0]++' > "$T/liste"
if [ $# -gt 0 ]; then
  for n in "$@"; do grep -i " $n " "$T/liste" || { echo "$n : inconnu" >&2; exit 1; }; done > "$T/l2"
  mv "$T/l2" "$T/liste"
fi
xargs -P "$(nproc)" -L 1 sh tools/test_asm.sh --un "$T" < "$T/liste" | tee "$T/res"
ok=$(grep -c '^identique' "$T/res" || true)
ko=$(($(wc -l < "$T/liste") - ok))
rm -rf "$T"
echo "$ok identiques, $ko différents"
[ $ko -eq 0 ]
