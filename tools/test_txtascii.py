#!/usr/bin/env python3
"""TXTASCII.COM (progs/asc_inc.s, aussi dans IMPORT /T et CMDER) contre
ascii_oric de tools/xfer_server.py.

  python3 tools/test_txtascii.py [nombre de textes au hasard, défaut 40]

TXTASCII.COM (build/progs) tourne dans le 6502 simulé de tools/run_com.py.
1. Caractères couverts (Latin-1, Windows-1252, signes de SPECIAL, accents
   séparés), en UTF-8 puis en Windows-1252 : même texte que to_oric du
   serveur XFER. Tout signe de SPECIAL doit être couvert, sauf les lettres
   d'Europe centrale (laissées en « ? »).
2. Caractères hors de la couverture : un « ? » par caractère.
3. Fins de ligne, tabulations, ^Z, suites UTF-8 coupées, mélange des deux
   codages, textes au hasard : même texte que le modèle écrit ici (UTF-8
   d'abord, sinon Windows-1252, caractère par caractère).
4. La commande : fichier remplacé, laissé s'il n'y a rien à changer,
   destination, jokers, compte des changements.
"""
import os
import random
import shutil
import subprocess
import sys
import tempfile

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import xfer_server as X                      # noqa: E402

COM = os.path.join(R, "..", "build", "progs", "TXTASCII.COM")
# caractères traités hors du Latin-1 (table asc_ul / asc_uh de asc_inc.s)
AUTRES = ("ŒœŠšŸŽž˜   ‐‑–—‘’‚"
          "“”„•… ′″‹›€™−﻿")
CENTRE = "đĐłŁ"                              # Europe centrale : pas traitée
ko = 0


def car(cp):
    """Un caractère (numéro Unicode) -> ASCII, comme asc_inc.s."""
    if cp < 0x80:
        return chr(cp)
    if 0xA0 <= cp <= 0xFF or (cp < 0x10000 and chr(cp) in AUTRES):
        return X.ascii_oric(chr(cp))
    if 0x300 <= cp < 0x370:
        return ""
    return "?"


def modele(data):
    """(texte en ASCII, nombre de changements) attendus de asc_inc.s."""
    data = data.split(b"\x1a")[0]
    out = []
    n = i = 0
    while i < len(data):
        b = data[i]
        if b < 0x80:
            i += 1
            if b == 9:
                out.append(" ")
                n += 1
            elif b == 10 and (not out or out[-1] != "\r"):
                out += ["\r", "\n"]
                n += 1
            else:
                out.append(chr(b))
            continue
        k = 1 if 0xC2 <= b < 0xE0 else 2 if 0xE0 <= b < 0xF0 else 3 if 0xF0 <= b < 0xF5 else 0
        suite = data[i + 1:i + 1 + k]
        if k and len(suite) == k and all(0x80 <= c < 0xC0 for c in suite):
            if k == 1:
                t = car((b & 0x1F) << 6 | suite[0] & 0x3F)
            elif k == 2:
                t = car((b & 0x0F) << 12 | (suite[0] & 0x3F) << 6 | suite[1] & 0x3F)
            else:
                t = "?"
            i += k + 1
        else:                                # pas de l'UTF-8 : Windows-1252
            t = car(ord(bytes([b]).decode("cp1252", "replace")))
            if bytes([b]).decode("cp1252", "replace") == "�":
                t = "?"
            i += 1
        out += list(t)
        n += 1
    return "".join(out).encode("ascii"), min(n, 65535)


def lance(d, *args):
    p = subprocess.run([sys.executable, os.path.join(R, "run_com.py"), d, COM] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lignes = p.stdout.decode("latin-1").replace("\r", "").split("\n")
    return [x for x in lignes if x and not x.startswith("[")]


def plein(t):
    """Texte complété par des ^Z jusqu'à un enregistrement entier."""
    return t + b"\x1a" * (-len(t) % 128)


def essai(nom, data, attendu=None, compte=None):
    """data converti sur place : texte attendu (défaut : le modèle)."""
    global ko
    t, n = modele(data)
    if attendu is not None and attendu != t:
        ko += 1
        print("KO %s : le modele ne donne pas le texte du serveur XFER" % nom)
        print("   serveur %r\n   modele  %r" % (attendu[:300], t[:300]))
        return
    if compte is not None and compte != n:
        ko += 1
        print("KO %s : %d changements dans le modele, %d attendus" % (nom, n, compte))
        return
    d = tempfile.mkdtemp()
    try:
        f = os.path.join(d, "T.TXT")
        open(f, "wb").write(data)
        sortie = lance(d, "T.TXT")
        lu = open(f, "rb").read()
        if n == 0:
            bon = lu == data and sortie[:1] == ["A:T.TXT : rien a changer"]
        else:
            bon = lu == plein(t) and sortie[:1] == ["A:T.TXT : %d changement(s)" % n]
        if not bon or os.path.exists(os.path.join(d, "T.$$$")):
            ko += 1
            print("KO %s\n   lu      %r\n   attendu %r\n   %s" % (nom, lu[:300], plein(t)[:300], sortie))
    finally:
        shutil.rmtree(d)


def commande():
    """Destination, jokers, fichier laissé, ^Z."""
    global ko
    d = tempfile.mkdtemp()
    try:
        a = "été\n".encode("utf-8")
        b = b"deja en ASCII\r\n"
        for n, t in (("A.TXT", a), ("B.TXT", b), ("C.DOC", a)):
            open(os.path.join(d, n), "wb").write(plein(t))
        s = lance(d, "*.TXT")
        vu = {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d))}
        if (s != ["A:A.TXT : 3 changement(s)", "A:B.TXT : rien a changer", "1 fichier(s) converti(s)"]
                or vu != {"A.TXT": plein(b"ete\r\n"), "B.TXT": plein(b), "C.DOC": plein(a)}):
            ko += 1
            print("KO jokers : %s %s" % (s, sorted(vu)))
        s = lance(d, "C.DOC", "D.ASC")       # destination : la source reste
        vu = {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d))}
        if (s != ["A:C.DOC : 3 changement(s)", "1 fichier(s) converti(s)"]
                or vu.get("D.ASC") != plein(b"ete\r\n") or vu["C.DOC"] != plein(a)):
            ko += 1
            print("KO destination : %s %s" % (s, sorted(vu)))
        s = lance(d, "B.TXT", "*.BIS")       # rien à changer : copié quand même
        if (s != ["A:B.TXT : 0 changement(s)", "1 fichier(s) converti(s)"]
                or open(os.path.join(d, "B.BIS"), "rb").read() != plein(b)):
            ko += 1
            print("KO modele de destination : %s" % s)
        s = lance(d, "ABSENT.TXT")
        if s != ["Aucun fichier"]:
            ko += 1
            print("KO fichier absent : %s" % s)
        s = lance(d)
        if not s or not s[0].startswith("TXTASCII fic [dest]"):
            ko += 1
            print("KO sans parametre : %s" % s)
    finally:
        shutil.rmtree(d)


def main():
    global ko
    nb = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    if not os.path.exists(COM):
        sys.exit("build/progs/TXTASCII.COM absent : ./build.sh d'abord")
    # 1. caractères couverts : comme le serveur XFER
    manque = [c for c in X.SPECIAL if ord(c) > 0xFF and c not in AUTRES and c not in CENTRE]
    if manque:
        ko += 1
        print("KO signes de SPECIAL absents de asc_inc.s : %r" % manque)
    latin = "".join(chr(c) for c in range(0xA0, 0x100))
    texte = "".join("%s:%s\n" % (c, c) for c in latin + AUTRES.replace("﻿", ""))
    essai("couverts, UTF-8", texte.encode("utf-8"), X.to_oric(texte.encode("utf-8")))
    w = "".join("%s:%s\n" % (c, c) for c in latin) + "é"
    w += "".join("%s;" % c for c in AUTRES if c.encode("cp1252", "ignore"))
    essai("couverts, Windows-1252", w.encode("cp1252"), X.to_oric(w.encode("cp1252")))
    tout = bytes(b for c in range(0x80, 0x100) for b in (c, 0x2E)) + b"\xe9"
    essai("Windows-1252, $80-$FF", tout, X.to_oric(tout))
    nfd = "Élève, garçon, Noël, où ça ? naïf\n"
    import unicodedata
    nfd = unicodedata.normalize("NFD", nfd).encode("utf-8")
    essai("accents separes (Mac)", nfd, X.to_oric(nfd), compte=8)
    bom = "﻿l’été « chaud » — 20 €… cœur\n".encode("utf-8")
    essai("marque de debut, signes", bom, b"l'ete \" chaud \" - 20 EUR... coeur\r\n")
    # 2. hors de la couverture
    essai("hors couverture", "čŁЖ中​😀x".encode("utf-8"), b"??????x", compte=6)
    # 3. fins de ligne, tabulations, ^Z, suites coupées
    essai("ASCII, CR LF", b"deja\r\nen ASCII\r\n", compte=0)
    essai("vide", b"", compte=0)
    essai("LF, TAB", b"a\tb\nc\r\nd\n\ne\r", b"a b\r\nc\r\nd\r\n\r\ne\r", compte=4)
    essai("^Z", "é\x1aé".encode("utf-8"), b"e", compte=1)
    essai("suite coupee a la fin", b"abc\xe2\x80", b"abcaEUR", compte=2)
    essai("suite coupee par un LF", b"\xc3\n\xe2\x82\n\xf0\x9f\x98\n", b"A\r\na'\r\ndY \r\n")
    essai("octets de suite seuls", b"\x80\xbf\xa9x")
    essai("premiers octets refuses", b"\xc0\x80\xc1\xbf\xf5\x80\xff")
    essai("deux codages", "é".encode("utf-8") + "é".encode("cp1252") + "é\n".encode("utf-8"), b"eee\r\n")
    for k in range(120, 136):                # suite à cheval sur deux enregistrements
        essai("a cheval %d" % k, b"x" * k + "é€😀\n".encode("utf-8") + b"y" * 200)
    essai("65 535 changements au plus", b"\t" * 70000, compte=65535)
    # textes au hasard
    rnd = random.Random(1987)
    morceaux = [c.encode("utf-8") for c in latin + AUTRES + "čЖ中😀é"] + \
               [bytes([c]) for c in range(0x80, 0x100)] + [b"\n", b"\r\n", b"\t", b" ", b"mot", b"\r"]
    for k in range(nb):
        data = b"".join(rnd.choice(morceaux) for _ in range(rnd.randint(1, 400)))
        if rnd.random() < 0.3:
            data = bytes(rnd.choice(range(256)) for _ in range(rnd.randint(1, 600))).replace(b"\x1a", b"")
        essai("hasard %d" % k, data)
    # 4. la commande
    commande()
    print("TXTASCII : %s" % ("OK" if not ko else "%d ERREUR(S)" % ko))
    sys.exit(1 if ko else 0)


main()
