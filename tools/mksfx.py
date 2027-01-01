#!/usr/bin/env python3
"""Fabrique un fichier .SFX (sons joués par progs/snd_inc.s) à partir d'un
texte, en attendant l'éditeur de sons, et le rend en .WAV pour l'écouter
sur le PC.

  mksfx.py SOURCE.txt SORTIE.SFX          le fichier de sons
  mksfx.py SOURCE.txt --wav SORTIE.wav    tous les sons à la suite
  mksfx.py SOURCE.txt --wav S.wav --fond GOUT   chaque son sur le fond GOUT

Format de la source :

  ; commentaire (ligne ignorée, comme les lignes vides)
  SON NOM            un son : nom de 4 caractères au plus ; suivent ses pas
  note bruit volume durée gl-h gl-v gl-b
     note    DO4, FA#5, C4, A#3 (octaves 1 à 8, DO4 = do central),
             ou la période de l'AY (0 à 4095 : fréquence = 62 500 / période),
             ou - : pas de note
     bruit   période 0 à 31, ou - : pas de bruit
     volume  0 à 15 (16 : enveloppe de l'AY)
     durée   1 à 254 cinquantièmes de seconde
     gl-h    glissement de la hauteur, ajouté à la période à chaque trame
             (-128 à 127 ; facultatif, 0)
     gl-v    glissement du volume, en seizièmes de cran par trame
             (-128 à 127 ; facultatif, 0)
     gl-b    glissement du bruit, en seizièmes de cran par trame
             (-128 à 127 ; positif : plus grave ; facultatif, 0)
  FIN                fin du son, ou BOUCLE : reprise au premier pas

Fichier .SFX : en-tête de 8 octets (SFX, version 1, nombre de sons, trois
octets à 0), puis chaque son : 8 octets (nombre de pas, trois octets à 0,
nom de 4 caractères complété par des espaces), ses pas de 8 octets (voir
progs/snd_inc.s) et un pas de fin (durée 0) ou de boucle (durée 255).
"""
import struct
import sys
import wave

PER1 = (1911, 1804, 1703, 1607, 1517, 1432, 1351, 1276, 1204, 1136, 1073, 1012)
NOMS = {"DO": 0, "RE": 2, "MI": 4, "FA": 5, "SOL": 7, "LA": 9, "SI": 11,
        "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def periode(mot):
    """Période de l'AY d'une note (DO4, C#5) ou d'un nombre ; None pour -."""
    if mot == "-":
        return None
    if mot.isdigit():
        p = int(mot)
        if p > 4095:
            raise ValueError("période de 0 à 4095")
        return p
    m = mot.upper()
    if not m[-1].isdigit():
        raise ValueError("note sans octave")
    octave = int(m[-1])
    m = m[:-1].rstrip("-")
    diese = m.endswith("#")
    if diese:
        m = m[:-1]
    if m not in NOMS or not 1 <= octave <= 8:
        raise ValueError("note inconnue")
    return PER1[(NOMS[m] + diese) % 12] >> (octave - 1 + (NOMS[m] + diese) // 12)


def lire(chemin):
    """Liste de (nom, pas, boucle) ; pas : (durée, note, bruit, vol, glh, glv, glb)."""
    sons, cour, clos = [], None, True
    for n, l in enumerate(open(chemin, encoding="utf-8"), 1):
        l = l.split(";")[0].strip()
        if not l:
            continue
        t = l.split()

        def faute(msg):
            sys.exit(f"{chemin}:{n} : {msg}")
        if t[0].upper() == "SON":
            if not clos:
                faute("FIN ou BOUCLE attendu avant ce son")
            if len(t) != 2 or len(t[1]) > 4:
                faute("« SON NOM », nom de 4 caractères au plus")
            cour = [t[1].upper(), [], False]
            sons.append(cour)
            clos = False
            continue
        if clos:
            faute("« SON NOM » attendu")
        if t[0].upper() in ("FIN", "BOUCLE"):
            if not cour[1]:
                faute("son sans pas")
            cour[2] = t[0].upper() == "BOUCLE"
            clos = True
            continue
        if not 4 <= len(t) <= 7:
            faute("« note bruit volume durée [gl-h [gl-v [gl-b]]] » attendu")
        try:
            note = periode(t[0])
            bruit = None if t[1] == "-" else int(t[1])
            vol, dur = int(t[2]), int(t[3])
            glh = int(t[4]) if len(t) > 4 else 0
            glv = int(t[5]) if len(t) > 5 else 0
            glb = int(t[6]) if len(t) > 6 else 0
        except ValueError as e:
            faute(str(e))
        if (bruit is not None and not 0 <= bruit <= 31) or not 0 <= vol <= 16 \
                or not 1 <= dur <= 254 or not -128 <= glh <= 127 \
                or not -128 <= glv <= 127 \
                or not -128 <= glb <= 127:
            faute("valeur hors limites")
        cour[1].append((dur, note, bruit, vol, glh, glv, glb))
    if not sons or len(sons) > 255 or not clos:
        sys.exit(f"{chemin} : 1 à 255 sons, chacun fini par FIN ou BOUCLE")
    for nom, pas, _ in sons:
        if len(pas) > 255:
            sys.exit(f"{chemin} : {nom} a plus de 255 pas")
    return sons


def octets_pas(pas, boucle):
    """Les pas d'un son et son pas de fin, comme les lit snd_inc.s."""
    b = bytearray()
    for dur, note, bruit, vol, glh, glv, glb in pas:
        p = 0x8000 if note is None else note
        b += struct.pack("<BHBBbbb", dur, p, 0x80 if bruit is None else bruit,
                         vol, glh, glv, glb)
    return bytes(b + bytes([255 if boucle else 0]) + bytes(7))


def fichier(sons):
    b = bytearray(b"SFX" + bytes([1, len(sons), 0, 0, 0]))
    for nom, pas, boucle in sons:
        b += bytes([len(pas), 0, 0, 0]) + nom.ljust(4).encode("ascii")
        b += octets_pas(pas, boucle)
    return bytes(b)


# ---------------------------------------------------------------------
# Modèle du joueur (snd_inc.s) : registres de l'AY trame par trame
# ---------------------------------------------------------------------
class Voix:
    def __init__(self):
        self.act = 0


class Joueur:
    """Même calcul que snd_inc.s ; reg : les 14 registres de l'AY."""

    def __init__(self):
        self.reg = [0] * 14
        self.reg[7] = 0x7F
        self.mix = 0x7F
        self.v = [Voix(), Voix(), Voix()]

    def play(self, k, donnees):
        v = self.v[k]
        v.d, v.pos, v.cnt, v.act = donnees, 0, 0, 1

    def stop(self, k):
        v = self.v[k]
        v.act, v.vol = 0, 0
        self.reg[8 + k] = 0
        self.mix |= (1 << k) | (8 << k)
        self.reg[7] = self.mix

    def _wper(self, k):
        v = self.v[k]
        if v.hi < 0x80:
            self.reg[2 * k], self.reg[2 * k + 1] = v.lo, v.hi

    def _wvol(self, k):
        v = self.v[k]
        self.reg[8 + k] = 16 if v.vol >= 0xF1 else v.vol >> 4

    def _load(self, k):
        v = self.v[k]
        essais = 2
        while True:
            dur = v.d[v.pos]
            if dur == 255:
                essais -= 1
                if essais:
                    v.pos = 0
                    continue
                dur = 0
            if dur == 0:
                self.stop(k)
                return
            break
        _, v.lo, v.hi, v.nz, vol, v.gh, v.gv, v.gb = v.d[v.pos:v.pos + 8]
        v.cnt, v.nf = dur, 0
        v.vol = 0xFF if vol >= 16 else vol << 4
        v.pos += 8
        m = self.mix | (1 << k) | (8 << k)
        if v.hi < 0x80:
            m ^= 1 << k
        if v.nz < 0x80:
            m ^= 8 << k
        self.mix = self.reg[7] = m
        if v.nz < 0x80:
            self.reg[6] = v.nz
        self._wper(k)
        self._wvol(k)

    def _glide(self, k):
        v = self.v[k]
        if v.gh and v.hi < 0x80:
            p = (v.hi << 8 | v.lo) + (v.gh - 256 if v.gh > 127 else v.gh)
            if 0 <= p <= 4095:
                v.lo, v.hi = p & 255, p >> 8
                self._wper(k)
        if v.gb and v.nz < 0x80:                # bruit : v.nf, seizièmes
            s = v.nz * 16 + v.nf + (v.gb - 256 if v.gb > 127 else v.gb)
            n, v.nf = divmod(max(0, min(31 * 16, s)), 16)
            if n != v.nz:
                v.nz = self.reg[6] = n
        if v.vol < 0xF1 and v.gv:
            s = v.vol + (v.gv - 256 if v.gv > 127 else v.gv)
            v.vol = max(0, min(0xF0, s))
            self._wvol(k)

    def tick(self):
        for k in (2, 1, 0):
            v = self.v[k]
            if not v.act:
                continue
            if v.cnt == 0:
                self._load(k)
                if not v.act:
                    continue
            else:
                self._glide(k)
            v.cnt -= 1


# ---------------------------------------------------------------------
# Rendu : l'AY-3-8912 de l'Oric (horloge 1 MHz), sans l'enveloppe
# ---------------------------------------------------------------------
FE = 22050
NIVEAU = [0] + [2 ** ((i - 15) / 2) for i in range(1, 16)]   # 3 dB par cran


class AY:
    def __init__(self):
        self.ph = [0.0, 0.0, 0.0]
        self.haut = [1, 1, 1]
        self.nph = 0.0
        self.lfsr = 1
        self.bruit = 1

    def trame(self, reg, n):
        """n échantillons (-1 à 1) avec ces registres."""
        out = []
        per = [max(1, reg[2 * k] | (reg[2 * k + 1] & 15) << 8) for k in range(3)]
        pas = [62500.0 / p / FE for p in per]            # demi-périodes / éch.
        npas = 62500.0 / max(1, reg[6] & 31) / FE
        vol = [NIVEAU[min(reg[8 + k], 15)] for k in range(3)]
        mix = reg[7]
        for _ in range(n):
            self.nph += npas
            while self.nph >= 1:
                self.nph -= 1
                bit = (self.lfsr ^ (self.lfsr >> 3)) & 1
                self.lfsr = (self.lfsr >> 1) | (bit << 16)
                self.bruit = self.lfsr & 1
            s = 0.0
            for k in range(3):
                self.ph[k] += 2 * pas[k]
                while self.ph[k] >= 1:
                    self.ph[k] -= 1
                    self.haut[k] ^= 1
                t = self.haut[k] | (mix >> k & 1)
                b = self.bruit | (mix >> (3 + k) & 1)
                if t & b:
                    s += vol[k]
            out.append(s / 3)
        return out


def duree(pas):
    return sum(p[0] for p in pas)


def rendre(sons, fond=None):
    """Échantillons : chaque son (voix 0), 1,5 s de silence entre deux ;
    fond : nom d'un son joué pendant ce temps sur la voix 2."""
    j, ay, ech = Joueur(), AY(), []
    par = {nom: (pas, boucle) for nom, pas, boucle in sons}
    if fond:
        if fond not in par:
            sys.exit(f"son {fond} absent")
        j.play(2, octets_pas(*par[fond]))
    for nom, pas, boucle in sons:
        if nom == fond:
            continue
        print(f"{len(ech) / FE:5.1f} s : {nom}")
        j.play(0, octets_pas(pas, boucle))
        trames = (2 * duree(pas) if boucle else duree(pas) + 1) + 75
        for _ in range(trames):
            j.tick()
            ech += ay.trame(j.reg, FE // 50)
        j.stop(0)
    return ech


def ecrire_wav(chemin, ech):
    # on retire la composante continue (comme le condensateur de sortie)
    y, x0, out = 0.0, 0.0, bytearray()
    for x in ech:
        y = 0.995 * (y + x - x0)
        x0 = x
        out += struct.pack("<h", int(max(-1, min(1, y * 1.6)) * 30000))
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FE)
        w.writeframes(bytes(out))


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    sons = lire(a[0])
    if a[1] == "--wav":
        fond = a[4].upper() if len(a) > 4 and a[3] == "--fond" else None
        ecrire_wav(a[2], rendre(sons, fond))
    else:
        with open(a[1], "wb") as f:
            f.write(fichier(sons))
    for nom, pas, boucle in sons:
        print(f"{nom:4} {len(pas):3} pas {duree(pas) / 50:5.2f} s"
              + (" en boucle" if boucle else ""))


if __name__ == "__main__":
    main()
