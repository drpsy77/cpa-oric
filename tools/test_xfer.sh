#!/bin/sh
# XFER.COM et tools/xfer_server.py, de bout en bout dans Oricutron : le
# modem d'Oricutron (serial = 'modem', ACIA en $031C) se connecte en TCP
# au serveur lancé ici ; XFER compose le numéro (@ORIC, pris dans un
# fichier HOSTS mis sur la disquette), puis transfère.
#   - E puis R d'un texte de cpa.dsk : identique dans les deux sens (^Z de
#     fin retirés sur le serveur) ;
#   - fichier de 40 Ko (plus de 255 blocs : numéros qui reviennent à 0)
#     vers B:, et retour : identique ;
#   - /T : LF, tabulation, accents (UTF-8) du serveur -> CR LF, espace,
#     ASCII sur l'Oric (Ç -> C, œ -> oe, « -> "), et retour en LF ;
#   - refus : fichier absent du serveur, fichier absent de CP/A, jokers,
#     fichier protégé (R/O) gardé tel quel ;
#   - ESC pendant une réception : annulé, ni NOM ni NOM.$$$ sur le disque ;
#   - erreurs simulées par le serveur (--fautes) à chaque transfert : bloc
#     abîmé (NAK, renvoyé), bloc répété (ignoré), bloc refusé, acquit perdu
#     (l'Oric renvoie le bloc au bout de 10 s) ;
#   - seconde passe en temps réel (le +++ du modem compte en secondes
#     vraies), sans HOSTS : adresse tapée (@127.0.0.1:port), nouvel appel
#     sur une liaison restée ouverte (+++, ATH0), TERM vers un hôte
#     inconnu (BUSY) ; le premier appel trouve des caractères laissés dans
#     la ligne de commande du modem (tapés dans TERM, sans RETURN), et un
#     serveur occupé par une connexion morte (un client muet ouvert avant :
#     le nouvel appel la remplace).
#   tools/test_xfer.sh
set -e
cd "$(dirname "$0")/.."
R=$(pwd)
T=$(mktemp -d)
PORT=${PORT:-2399}
mkdir "$T/srv"
python3 - "$T/srv" <<'E'
import sys, random
d = sys.argv[1]
random.seed(7)
open(d + "/gros.bin", "wb").write(bytes(random.randrange(256) for _ in range(40000)))
open(d + "/mac.txt", "wb").write("ligne 1\n\tÇa : cœur, Lætitia, « élève »\nfin\n".encode())
E
python3 tools/xfer_server.py --port $PORT --dir "$T/srv" --once --fautes > "$T/srv.log" 2>&1 &
SRV=$!
sleep 1
cp build/cpa.dsk "$T/a.dsk"
printf '; essai\n  blanc ignore\nautre 10.0.0.1\nORIC 127.0.0.1:%s\n' $PORT > "$T/hosts"
python3 tools/mkdisk.py era "$T/a.dsk" HOSTS > /dev/null
python3 tools/mkdisk.py put "$T/a.dsk" "$T/hosts" HOSTS > /dev/null
K="xfer e readme.txt \0172oric\n||||||"
K="${K}xfer r copie.txt readme.txt\n||||||"
K="${K}xfer r b:gros.bin\n||||||||||||||||||||||||||||||||||||||||||||||||||"
K="${K}xfer e b:gros.bin retour.bin\n||||||||||||||||||||||||||||||||||||||||||||||||||"
K="${K}xfer r mac.txt /t\n|||"
K="${K}xfer e mac.txt mac2.txt /t\n|||"
K="${K}xfer r rien.txt\n||"
K="${K}xfer e rien.txt\n|"
K="${K}xfer e *.txt\n|"
K="${K}xfer r readme.txt\n||||"
K="${K}xfer r b:stop.bin gros.bin\n||\033||||"
K="${K}dir b:\n|"
KEYS=$(printf "$K")
DSK="$T/a.dsk" DSKB=build/cpa-projet.dsk ORIC_KEYS_AT=400 ORIC_WARP=1 ORIC_ATTENTE=6000 \
  ORIC_CFG="serial = 'modem'" tools/run_test.sh "$KEYS" 60000 "$T/o" >/dev/null 2>&1 || true
kill $SRV 2>/dev/null || true
python3 tools/screen.py "$T/o.mem" > "$T/screen.txt" 2>/dev/null || true
# seconde passe, en temps réel, sans HOSTS
python3 tools/mkdisk.py era "$T/a.dsk" HOSTS > /dev/null
python3 tools/xfer_server.py --port $PORT --dir "$T/srv" > "$T/srv2.log" 2>&1 &
SRV=$!
sleep 1
python3 -c "import socket,time; s=socket.create_connection(('127.0.0.1',$PORT)); time.sleep(150)" &
MUET=$!
sleep 1
K="term\n|xyz\034q|"
K="${K}xfer r h.txt readme.txt \0172127.0.0.1:$PORT\n||||"
K="${K}xfer r h2.txt readme.txt \0172127.0.0.1:$PORT\n||||||||"
K="${K}term pasla\n|||||"
KEYS=$(printf "$K")
DSK="$T/a.dsk" ORIC_KEYS_AT=400 ORIC_CFG="serial = 'modem'" \
  tools/run_test.sh "$KEYS" 4100 "$T/p" >/dev/null 2>&1 || true
kill $SRV $MUET 2>/dev/null || true
python3 tools/screen.py "$T/p.mem" > "$T/screen2.txt" 2>/dev/null || true
rc=0
python3 - "$T" "$R" <<'E' || rc=1
import sys, subprocess
T, R = sys.argv[1], sys.argv[2]
def get(dsk, name):
    out = T + "/got"
    r = subprocess.run(["python3", R + "/tools/mkdisk.py", "get", dsk, name, out],
                       capture_output=True)
    return open(out, "rb").read() if r.returncode == 0 else None
def rd(f):
    try:
        return open(f, "rb").read()
    except OSError:
        return None
def strip(b):
    return b.rstrip(b"\x1a")
srv = T + "/srv/"
screen = open(T + "/screen.txt").read()
screen2 = open(T + "/screen2.txt").read()
ko = 0
def check(ok, what):
    global ko
    print(("ok    : " if ok else "ECHEC : ") + what)
    ko += 0 if ok else 1
readme = get(R + "/build/cpa.dsk", "README.TXT")
check(rd(srv + "readme.txt") == strip(readme), "E : texte identique sur le serveur")
check(get(T + "/o.dsk", "COPIE.TXT") == readme, "R : texte identique sur l'Oric")
gros = rd(srv + "gros.bin")
g = get(T + "/o.b.dsk", "GROS.BIN")
check(g is not None and strip(g) == gros and len(g) % 128 == 0, "R : 40 Ko vers B:, identique")
check(rd(srv + "retour.bin") == gros, "E : 40 Ko depuis B:, identique")
check(get(T + "/o.dsk", "MAC.TXT") is not None and
      strip(get(T + "/o.dsk", "MAC.TXT")) == b'ligne 1\r\n Ca : coeur, Laetitia, " eleve "\r\nfin\r\n', "R /T : CR LF, espace, accents")
check(rd(srv + "mac2.txt") == b'ligne 1\n Ca : coeur, Laetitia, " eleve "\nfin\n', "E /T : LF")
check("Serveur : fichier absent" in screen, "R : absent du serveur")
check("Fichier absent" in screen, "E : absent de CP/A")
check("pas de jokers" in screen, "jokers refuses")
check("protege" in screen and get(T + "/o.dsk", "README.TXT") == readme, "R/O garde")
check("Annule (ESC)" in screen and get(T + "/o.b.dsk", "STOP.BIN") is None
      and get(T + "/o.b.dsk", "STOP.$$$") is None, "ESC : rien d'ecrit")
check("connexion de" in open(T + "/srv.log").read() and rd(srv + "readme.txt") is not None,
      "@ORIC : appel par HOSTS (premier transfert, sans TERM)")
check(get(T + "/p.dsk", "H.TXT") == readme, "@adresse:port : appel sans HOSTS, malgre "
      "un reste dans la ligne de commande du modem et une connexion morte sur le serveur")
check(get(T + "/p.dsk", "H2.TXT") == readme, "nouvel appel sur une liaison ouverte (+++, ATH0)")
check("Appel de pasla:23" in screen2 and "BUSY" in screen2, "TERM : hote inconnu")
log = open(T + "/srv.log").read()
for f in ("bloc 3 abime", "bloc 4 repete", "bloc 2 refuse", "acquit du bloc 5 perdu"):
    check("faute : " + f in log, "erreur simulee : " + f)
if ko:
    print(screen)
    print(screen2)
    print(open(T + "/srv.log").read())
sys.exit(1 if ko else 0)
E
[ $rc = 0 ] && rm -rf "$T" || echo "garde : $T"
exit $rc
