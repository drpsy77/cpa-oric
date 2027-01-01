#!/usr/bin/env python3
"""EDSOUND.COM (progs/edsound.s) dans un 6502 simulé (py65, tools/pylib),
sans émulateur : BIOS et BDOS réduits, frappe donnée d'avance.

  python3 tools/test_edsound.py [graine]

- frappes au hasard (chiffres, piano, + -, flèches, menus, couper, coller,
  annuler, sons ajoutés, déplacés, supprimés, transposés...) : le fichier
  en mémoire est comparé à un modèle après chaque touche ;
- affichage : l'écran refait en partie (une ligne) est le même que l'écran
  refait en entier ;
- écoute : voix, premier pas, reprise de la boucle, fond, note tapée ;
- fichiers : .SFX de tools/mksfx.py relu et réécrit à l'identique, fichiers
  abîmés refusés, noms des notes d'EDSOUND.CFG, console à distance.
Les disques pleins et le RESET : tools/test_fichiers.py. Durée : ~1 min.
Code de retour : 0 si tout est bon.
"""
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, os.path.join(ICI, "pylib"))
sys.path.insert(0, ICI)
from py65.devices.mpu6502 import MPU          # noqa: E402
import mksfx                                  # noqa: E402

VIDE = bytes([2, 0, 0x80, 0x80, 12, 0, 0, 0])
NOTES = [mksfx.PER1[n] >> o for o in range(8) for n in range(12)]
PIANO = "ZSXDCVGBHNJM"
CTRL = {c: ord(c) - 64 for c in "CNOQSVXZ"}
GA, DR, BA, HA, ZONE, ESC = 8, 9, 10, 11, 29, 27


def assembler():
    xa = os.environ.get("XA") or os.path.join(ICI, "xa")
    if not os.path.exists(xa):
        xa = "xa"
    d = tempfile.mkdtemp()
    b, l = os.path.join(d, "e.com"), os.path.join(d, "e.sym")
    subprocess.run([xa, "-I", "msg/fr", "-o", b, "-l", l, "-e", os.path.join(d, "err"),
                    "edsound.s"], check=True, cwd=os.path.join(RACINE, "progs"))
    sym = {}
    for ligne in open(l):
        a, nom = ligne.split()[:2]
        sym[nom.rstrip(",")] = int(a.rstrip(","), 16)
    return open(b, "rb").read(), sym


class Fini(Exception):
    pass


class Oric:
    """EDSOUND lancé avec un fichier ; touches() rend la main à la première
    lecture du clavier sans touche."""

    def __init__(self, prog, fichiers=None, nom="", distante=False):
        code, self.sym = prog
        self.f = dict(fichiers or {})
        self.m = m = [0] * 65536
        self.cpu = MPU(memory=m)
        m[0x500:0x500 + len(code)] = list(code)
        for i in range(len(code) + 0x500, 0xB400):
            m[i] = 0xA7                         # mémoire sale
        m[0x20C:0x20E] = [0, 0xB4]
        m[0x206:0x209] = [0x4C, 0, 0x30]
        m[0x45C:0x468] = [0] + list(nom.ljust(8).encode()) + [32] * 3
        m[0x210:0x213] = [2, 1, 0]
        m[0xBB80:0xBFE0] = [32] * (28 * 40)
        self.file, self.joues = [], []
        self.distante, self.dma = distante, 0x480
        self.ouverts, self.sortie, self.affiche = {}, "", True
        self.cpu.pc, self.cpu.sp = 0x500, 0xFD
        m[0x1FE:0x200] = [0xFF, 0x01]
        self.touches([])

    def fcb(self, a):
        return bytes(c & 127 for c in self.m[a + 1:a + 12]).decode()

    def bdos(self):
        c, m = self.cpu, self.m
        a, f = c.a | c.y << 8, c.x
        r = 0
        if f in (13, 25, 115):
            r = 0
        elif f == 117:
            r = 3 if self.distante else 0xFF
        elif f == 9:
            while m[a] != 36:
                self.sortie += chr(m[a])
                a += 1
        elif f == 2:
            if c.a == 12:
                m[0xBB80 + 40:0xBFE0] = [32] * (27 * 40)
        elif f == 26:
            self.dma = a
        elif f in (15, 17):
            r = 0 if self.fcb(a) in self.f else 0xFF
            if f == 15:
                self.ouverts[a] = 0
        elif f == 22:
            self.f[self.fcb(a)] = b""
        elif f == 19:
            r = 0 if self.f.pop(self.fcb(a), None) is not None else 0xFF
        elif f == 20:
            p = self.ouverts[a]
            d = self.f[self.fcb(a)][p:p + 128]
            r = 0 if d else 1
            if d:
                m[self.dma:self.dma + 128] = list(d.ljust(128, b"\x1a"))
                self.ouverts[a] = p + 128
        elif f == 21:
            self.f[self.fcb(a)] += bytes(m[self.dma:self.dma + 128])
        elif f == 23:
            self.f[self.fcb(a + 16)] = self.f.pop(self.fcb(a))
        elif f != 16:
            raise SystemExit("fonction %d du BDOS inattendue" % f)
        c.a = r
        c.x = c.y = 0xEE

    def touches(self, codes):
        c, m, s = self.cpu, self.m, self.sym
        self.file += [ord(k) if isinstance(k, str) else k for k in codes]
        crochets = {0x203, 0x200, 0xC006, 0xC009, 0xC02D, s["sx_play"], s["render"]}
        n = 0
        while True:
            pc = c.pc
            if pc in crochets:
                if pc == s["sx_play"]:
                    self.joues.append((c.a, c.x | c.y << 8))
                elif pc == s["render"]:
                    if not self.affiche:        # comme si une touche attendait
                        c.sp = (c.sp + 2) & 255
                        c.pc = s["getk"]
                        continue
                else:
                    if pc == 0x200:
                        raise Fini
                    if pc == 0x203:
                        self.bdos()
                    elif pc == 0xC006:
                        c.a = 0xFF if self.file else 0
                    elif pc == 0xC009:
                        if not self.file:
                            return
                        c.a = self.file.pop(0)
                        c.x = c.y = 0xEE
                    c.p = c.p & ~0x82 | (0x02 if c.a == 0 else c.a & 0x80)
                    c.sp = (c.sp + 2) & 255
                    c.pc = (m[0x100 + c.sp - 1] | m[0x100 + c.sp] << 8) + 1
                    continue
            c.step()
            n += 1
            if n > 6000000:
                raise SystemExit("boucle sans fin en %04X" % c.pc)

    def v(self, nom):
        return self.m[self.sym[nom]]

    def fichier(self):
        n = self.v("fsize") | self.m[self.sym["fsize"] + 1] << 8
        b = self.sym["BUF"]
        return bytes(self.m[b:b + n])

    def ligne(self, y):
        return "".join(chr(c & 127) if c & 127 >= 32 else "." for c in
                       self.m[0xBB80 + y * 40 + 2:0xBB80 + y * 40 + 40])

    def ecran(self):
        return self.m[0xBB80 + 40:0xBB80 + 28 * 40]


class Modele:
    def __init__(self, sons):
        self.s = [[n.ljust(4).encode(), [bytes(p) for p in pas], b] for n, pas, b in sons]
        self.cur = self.px = self.py = self.zone = 0
        self.oct, self.num, self.nd = 4, 0, 0
        self.neg = self.mns = 0
        self.clips = self.clipp = self.undo = None

    @property
    def son(self):
        return self.s[self.cur]

    def fichier(self):
        b = b"SFX" + bytes([1, len(self.s), 0, 0, 0])
        for n, pas, bcl in self.s:
            b += bytes([len(pas), 0, 0, 0]) + n + b"".join(pas)
            b += bytes([255 if bcl else 0]) + bytes(7)
        return b

    def garde(self):
        self.undo = (self.cur, [self.son[0], list(self.son[1]), self.son[2]])

    def aller(self, k):
        self.cur, self.py = k, 0

    def ajout(self):
        """Sur la ligne de fin : un pas de plus. Vrai si ajouté."""
        pas = self.son[1]
        if self.py < len(pas):
            return False
        self.garde()
        pas.append(pas[-1])
        return True

    def ecrire(self, off, octets):
        p = bytearray(self.son[1][self.py])
        p[off:off + len(octets)] = octets
        self.son[1][self.py] = bytes(p)

    def note(self, n):
        p = NOTES[(self.oct - 1) * 12 + n]
        self.ecrire(1, bytes([p & 255, p >> 8]))

    def valeur(self):
        if self.px == 0:
            self.ecrire(1, bytes([self.num & 255, self.num >> 8]))
        else:
            v = -self.num if self.neg else self.num
            if self.px == 3 and v == 0:
                v = 1
            self.ecrire((1, 3, 4, 0, 5, 6, 7)[self.px], bytes([v & 255]))

    def chiffre(self, d):
        if self.zone:
            return
        pas = self.son[1]
        if self.py == len(pas) and self.px == 0 and 1 <= d <= 8:
            self.oct = d
            return
        sauve = False
        if self.ajout():
            self.nd = 0
        elif self.nd == 0:
            sauve = not self.mns
        if self.nd == 0:
            self.neg, self.mns, self.num = self.mns, 0, 0
            self.sauve = sauve
        t = self.num * 10 + d
        if t > (4095, 31, 16, 254, 127, 127, 127)[self.px] + self.neg:
            return
        self.num = t
        self.nd += 1
        if self.px == 0 and self.nd == 1 and 1 <= d <= 8:
            self.oct = d
            p = pas[self.py]
            per = p[1] | p[2] << 8
            if per not in NOTES:
                return
            if self.sauve:
                self.garde()
                self.sauve = False
            self.note(NOTES.index(per) % 12)
            return
        if self.sauve:
            self.garde()
            self.sauve = False
        self.valeur()

    def plus(self, s):
        if self.zone:
            return
        self.garde()
        pas = self.son[1]
        if self.py == len(pas):
            self.son[2] = not self.son[2]
            return
        p, x = pas[self.py], self.px
        if x == 0:
            if p[2] & 0x80:
                self.note(0)
            else:
                v = (p[1] | p[2] << 8) + s
                if 0 <= v <= 4095:
                    self.ecrire(1, bytes([v & 255, v >> 8]))
            return
        off = (0, 3, 4, 0, 5, 6, 7)[x]
        v = p[off]
        if x == 1 and v >= 0x80:
            if s < 0:
                return
            v = 0
        elif x == 1 and v == 0 and s < 0:
            v = 0x80                            # - sur 0 : pas de bruit
        else:
            if x >= 4 and v > 127:
                v -= 256
            v += s
            if not (0, 0, 0, 1, -128, -128, -128)[x] <= v <= (0, 31, 16, 254, 127, 127, 127)[x]:
                return
        self.ecrire(off, bytes([v & 255]))

    def dele(self):
        if self.zone or self.py == len(self.son[1]):
            return
        if self.px < 2:
            self.nd = 0
            self.garde()
            self.ecrire(*((1, b"\0\x80") if self.px == 0 else (3, b"\x80")))
        elif self.nd:
            self.num //= 10
            self.nd -= 1
            self.valeur()
        else:
            self.garde()
            self.num = self.neg = 0
            self.valeur()

    def transpose(self, k):
        def une(p):
            per = p[1] | p[2] << 8
            if per & 0x8000:
                return p
            if per in NOTES:
                i = NOTES.index(per) + k
                if not 0 <= i < 96:
                    return p
                per = NOTES[i]
            elif abs(k) == 12:
                per = per >> 1 if k > 0 else per << 1
            else:
                per += -(per * 14 >> 8) if k > 0 else per * 15 >> 8
            return p if per > 4095 else p[:1] + bytes([per & 255, per >> 8]) + p[3:]
        pas = self.son[1]
        if self.zone:
            self.garde()
            pas[:] = [une(p) for p in pas]
        elif self.py < len(pas):
            self.garde()
            pas[self.py] = une(pas[self.py])

    def inserer(self, son):
        self.s.insert(self.cur + 1, son)
        self.undo = None
        self.aller(self.cur + 1)

    def copie(self):
        return [self.son[0], list(self.son[1]), self.son[2]]

    def suppr(self):
        del self.s[self.cur]
        self.undo = None
        self.aller(min(self.cur, len(self.s) - 1))

    def touche(self, k):
        pas = self.son[1]
        n = len(pas)
        if isinstance(k, str) and k.isdigit():
            return self.chiffre(int(k))
        if k == 127:
            self.mns = 0
            return self.dele()
        self.nd = self.mns = 0
        if k in ("+", "="):
            self.plus(1)
        elif k == "-":
            self.plus(-1)
            self.mns = int(not self.zone and self.px >= 4)
        elif isinstance(k, str) and k.upper() in PIANO:
            if not self.zone and self.px == 0:
                a = self.ajout()
                if not a:
                    self.garde()
                self.note(PIANO.index(k.upper()))
                self.py += a
        elif k == GA:
            self.px = max(0, self.px - (not self.zone))
        elif k == DR:
            self.px = min(6, self.px + (not self.zone))
        elif k in (HA, 0xF4):
            if self.zone or k == 0xF4:
                if self.cur:
                    self.aller(self.cur - 1)
            else:
                self.py = max(0, self.py - 1)
        elif k in (BA, 0xF5):
            if self.zone or k == 0xF5:
                if self.cur + 1 < len(self.s):
                    self.aller(self.cur + 1)
            else:
                self.py = min(n, self.py + 1)
        elif k == 0xF6:
            self.aller(len(self.s) - 1)
        elif k == 0xF7:
            self.aller(0)
        elif k in (0xF0, 0xF1):
            if not self.zone:
                self.px = 6 * (k & 1)
        elif k in (0xF2, 0xF3):
            s = 1 if k == 0xF2 else -1
            if self.zone:
                self.aller(max(0, min(len(self.s) - 1, self.cur + 17 * s)))
            else:
                self.py = max(0, min(n, self.py + 24 * s))
        elif k in (ZONE, 0x92):
            self.zone ^= 1
        elif k == CTRL["Z"]:
            if self.undo and self.undo[0] == self.cur:
                self.undo, self.s[self.cur] = (self.cur, self.copie()), self.undo[1]
                self.py = min(self.py, len(self.son[1]))
        elif k == CTRL["C"]:
            if self.zone:
                self.clips = self.copie()
            elif self.py < n:
                self.clipp = pas[self.py]
        elif k == CTRL["X"]:
            if self.zone:
                if len(self.s) > 1:
                    self.clips = self.copie()
                    self.suppr()
            elif self.py < n:
                self.clipp = pas[self.py]
                self.touche(0x94)
        elif k == CTRL["V"]:
            if self.zone:
                if self.clips:
                    self.inserer([self.clips[0], list(self.clips[1]), self.clips[2]])
            elif self.clipp:
                self.py = min(n, self.py + 1)
                self.garde()
                pas.insert(self.py, self.clipp)
        elif k == 0x8A:
            if self.zone:
                self.garde()
                self.s[self.cur] = [self.son[0], [VIDE], self.son[2]]
                self.py = 0
            elif self.py < n:
                self.garde()
                pas[self.py] = pas[self.py][:1] + VIDE[1:]
        elif k == 0x8C:
            c = self.copie()
            if b"0" <= c[0][3:] < b"9":
                c[0] = c[0][:3] + bytes([c[0][3] + 1])
            self.inserer(c)
        elif k in (0x8F, 0x90):
            j = self.cur + (1 if k == 0x8F else -1)
            if 0 <= j < len(self.s):
                self.s[self.cur], self.s[j] = self.s[j], self.s[self.cur]
                self.cur, self.undo = j, None
                # (le voisin est le son courant un instant)
                self.py = min(self.py, *(len(self.s[x][1]) for x in
                              ((j, j - 1) if k == 0x8F else (j, j + 1))))
        elif k == 0x91:
            self.garde()
            self.son[2] = not self.son[2]
        elif k == 0x93:
            self.zone = 0
            self.garde()
            pas.insert(self.py, VIDE)
        elif k == 0x94:
            if self.py < n and n > 1:
                self.garde()
                del pas[self.py]
        elif k in (0x95, 0x96, 0x97, 0x98):
            self.transpose((1, -1, 12, -12)[k - 0x95])


def sons_txt():
    r = []
    for nom, pas, b in mksfx.lire(os.path.join(ICI, "sons", "donjon.txt")):
        o = mksfx.octets_pas(pas, b)
        r.append((nom, [o[i:i + 8] for i in range(0, len(o) - 8, 8)], b))
    return r


def hasard(prog, graine, n=900):
    """Frappes au hasard, contre le modèle ; compte des touches jouées."""
    al = random.Random(graine)
    m = Modele(sons_txt())
    o = Oric(prog, {"DONJON  SFX": m.fichier()}, "DONJON")
    choix = (list("0123456789") * 3 + list("+-=zsxdcvgbhnjm") + [127] * 3 + [GA, DR, HA, BA] * 5
             + [0xF0, 0xF1, 0xF2, 0xF3, 0xF4, 0xF5, 0xF6, 0xF7] + [ZONE] * 2
             + [CTRL[c] for c in "ZCXV"] * 2 + [0x8A, 0x8C, 0x8F, 0x90, 0x91, 0x92, 0x94]
             + [0x93, 0x95, 0x96, 0x97, 0x98, " ", 13, ESC, "w", 0])
    hist = []
    for i in range(n):
        k = al.choice(choix)
        if k == 13 and m.zone:
            m.zone = 1 - m.zone
            m.nd = m.mns = 0
        elif k == ESC and m.zone and not any(o.m[o.sym["sx_act"]:o.sym["sx_act"] + 3]):
            m.zone = 0
            m.nd = m.mns = 0
        else:
            m.touche(k)
        hist.append(k)
        # l'affichage est long à simuler : fait une fois sur neuf
        o.affiche = i % 9 == 8
        o.touches([k])
        if o.fichier() != m.fichier() or (o.v("cur"), o.v("px"), o.v("py"), o.v("zone"),
                                          o.v("oct")) != (m.cur, m.px, m.py, m.zone, m.oct):
            return "graine %d, touche %d : écart après %s" % (graine, i, hist[-12:])
        if o.affiche:
            e = o.ecran()
            o.m[o.sym["dirty"]] = 1
            o.cpu.pc = o.sym["main"]
            o.touches([])
            if e != o.ecran():
                return "graine %d, touche %d : écran partiel faux après %s" % (graine, i, hist[-12:])
    return None


def verifie(prog):
    """Écoute, fichiers, noms des notes, console à distance."""
    faux = []

    def ok(nom, vrai):
        if not vrai:
            faux.append(nom)
    sons = sons_txt()
    sfx = Modele(sons).fichier()
    s = prog[1]
    plein = {"DONJON  SFX": sfx}

    # relu, réécrit à l'identique ; nom ajouté ; rien ne reste
    o = Oric(prog, plein, "DONJON")
    ok("chargement", o.fichier() == sfx)
    ok("écran", o.ligne(2).startswith("  --  20   6   1    0    0    0>PAS"))
    o.touches([CTRL["S"]])
    ok("réécriture", o.f == {"DONJON  SFX": sfx + bytes(-len(sfx) % 128)})
    ok("message", "Enregistre" in o.ligne(27))
    o.touches("+")
    ok("modifié", o.ligne(27).endswith("*"))
    o.touches([CTRL["Q"], "N"])                 # refusé, puis quitté
    try:
        o.touches([CTRL["Q"], "O"])
        ok("quitter", False)
    except Fini:
        ok("IRQ rendue", o.m[0x207:0x209] == [0, 0x30])

    # écoute : le son entier, à partir du pas, boucle, fond
    o = Oric(prog, plein, "DONJON")
    o.touches([0xF6, " "])                      # GOUT (boucle)
    pas = o.v("spp") + (o.m[s["spp"] + 1] << 8) + 8
    ok("ESPACE", o.joues == [(1, pas)])
    o.touches([BA, 13])
    ok("RETURN", o.joues[-1] == (1, pas + 8))
    ok("boucle au premier pas", o.m[s["sx_slo"] + 1] | o.m[s["sx_shi"] + 1] << 8 == pas)
    o.touches([0x9B, HA, 0xF7, " "])            # fond : ce son ; premier son
    ok("fond", o.joues[-2] == (2, pas) and o.joues[-1][0] == 1
       and "fd GOUT" in o.ligne(24))
    o.touches([" "])
    ok("fond déjà lancé", [j[0] for j in o.joues[-2:]] == [1, 1])
    o.touches([0x9A, " "])                      # voix d'essai 2 : fond sur la 1
    ok("voix", [j[0] for j in o.joues[-2:]] == [1, 2] and "voix 2" in o.ligne(23))
    o.touches([ESC])
    ok("ESC", o.m[s["sx_act"]:s["sx_act"] + 3] == [0, 0, 0])
    o.touches([0x8C])                           # son ajouté avant le fond
    ok("fond suivi", o.v("fondi") == len(sons))
    o.touches([0xF6, ZONE, CTRL["X"]])
    ok("fond retiré", o.v("fondi") == 0xFF)

    # note tapée : le pas seul, une demi-seconde au plus
    o = Oric(prog)
    o.touches("N")
    a = o.joues[-1][1]
    ok("note entendue", o.m[a:a + 9] == list(o.fichier()[16:24]) + [0])
    o.touches([DR, DR, "0", DR, *"200", GA, GA, GA, "Z"])
    ok("note bornée", (o.m[a], o.m[a + 4], o.m[a + 8]) == (25, 10, 0))
    # un nombre de la colonne Note se ferme après 1,5 s
    o.touches("4")
    o.m[0x21B] += 80
    o.touches("5")
    ok("nombre fermé", o.v("oct") == 5 and "DO 5" in o.ligne(2))
    o.touches("1")
    ok("période", " 51 " in o.ligne(2))

    # menus : nouveau son, renommer (et ^Z), supprimer, enregistrer sous
    o = Oric(prog)
    o.touches([0x8B, *"zap", 13])
    ok("nouveau son", o.fichier()[36:40] == b"ZAP " and o.v("cur") == 1)
    o.touches([0x8E, *"b!", 13])
    ok("nom refusé", "Nom : 1 a 4" in o.ligne(27))
    o.touches([0x8E, *"bang", 13])
    ok("renommé", o.fichier()[36:40] == b"BANG")
    o.touches([CTRL["Z"]])
    ok("nom annulé", o.fichier()[36:40] == b"ZAP ")
    o.touches([0x8D, "O", 0x8D])
    ok("supprimé", o.fichier()[4] == 1 and "Dernier son" in o.ligne(27))
    o.touches([CTRL["S"], *"essai", 13])
    ok("enregistrer sous", list(o.f) == ["ESSAI   SFX"])
    o.f["AUTRE   SFX"] = sfx
    o.touches([CTRL["O"], *"autre", 13])
    ok("ouvrir", o.fichier() == sfx)
    o.touches([CTRL["N"]])
    ok("nouveau fichier", o.fichier()[4] == 1 and not o.v("hasname"))

    # 255 pas, 255 sons
    long_ = Modele([("LONG", [VIDE] * 255, False)]).fichier()
    o = Oric(prog, {"X       SFX": long_}, "X")
    o.touches([0x93])
    ok("255 pas", "255 pas au plus" in o.ligne(27) and o.fichier() == long_)
    o.touches([HA, 0xF2] + [0xF2] * 11)
    ok("dernière page", o.ligne(25).startswith("fin"))
    o.touches([0x8C, ZONE] + [CTRL["C"]] + [CTRL["V"]] * 20)
    ok("mémoire pleine", "Memoire pleine" in o.ligne(27)
       and len(o.fichier()) == 8 + o.fichier()[4] * 2056)
    tous = Modele([("S", [VIDE], False)] * 255).fichier()
    o = Oric(prog, {"X       SFX": tous}, "X")
    o.touches([0x8C])
    ok("255 sons", "255 sons au plus" in o.ligne(27) and o.fichier() == tous)

    # fichiers refusés
    def abime(k, v):
        b = bytearray(sfx)
        b[k] = v
        return bytes(b)
    for nom, d in (("signature", abime(0, 65)), ("version", abime(3, 2)),
                   ("aucun son", abime(4, 0)), ("trop de sons", abime(4, 200)),
                   ("nombre de pas", abime(8, 2)), ("durée nulle", abime(40 + 0, 0)),
                   ("coupé", sfx[:128]), ("nom", abime(12, 7)), ("vide", b"")):
        try:
            Oric(prog, {"X       SFX": d}, "X")
            ok("refus : " + nom, False)
        except Fini:
            pass
    o = Oric(prog, {"X       SFX": sfx[:128]})
    o.touches([CTRL["O"], *"x", 13])
    ok("ouvrir refusé", "Pas un fichier" in o.ligne(27) and not o.v("hasname"))

    # EDSOUND.CFG
    noms = "C C# D D# E F F# G G# A A# B"
    for cfg, attendu in ((b"; notes\r\nautre x\r\nNotes " + noms.encode() + b"\r\n", "C  4"),
                         (b"NOTES " + noms.encode(), "C  4"),
                         (b"NOTES C C# D\r\n", "DO 4"), (b"", "DO 4")):
        o = Oric(prog, {"EDSOUND CFG": cfg})
        o.touches("Z")
        ok("EDSOUND.CFG %r" % cfg[:12], attendu in o.ligne(2))

    # console à distance : pas de son, message
    o = Oric(prog, plein, "DONJON", distante=True)
    o.touches(" ")
    ok("console à distance", "Pas de son" in o.ligne(27) and o.m[0x207:0x209] == [0, 0x30])
    return faux


def main():
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    prog = assembler()
    with ProcessPoolExecutor(3) as ex:
        h = [ex.submit(hasard, prog, g + i) for i in range(6)]
        v = ex.submit(verifie, prog)
        fautes = v.result() + [r for r in (f.result() for f in h) if r]
    for f in fautes:
        print("ECHEC :", f)
    print("test_edsound : " + ("%d échec(s)" % len(fautes) if fautes else
                               "écoute, fichiers, noms, frappes au hasard : OK"))
    sys.exit(bool(fautes))


if __name__ == "__main__":
    main()
