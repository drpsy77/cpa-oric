#!/usr/bin/env python3
"""Joueur de séquences sonores (progs/snd_inc.s) dans un 6502 simulé
(py65, tools/pylib), sans émulateur.

  python3 tools/test_snd.py

La bibliothèque est assemblée par xa avec une table de sauts en $0500 ;
l'AY est simulé derrière le VIA ($030C, $030F). Les registres de l'AY
sont comparés trame par trame à ceux du modèle de tools/mksfx.py (celui
qui fabrique les .WAV : ce qu'on écoute sur le PC est ce que joue l'Oric).
Essais :
- sx_on pose le vecteur de l'IRQ et coupe tout, une seule fois ; sx_off le
  rend ; l'IRQ du timer 1 fait une trame puis passe au système, un BRK ou
  une autre interruption y passe sans trame ;
- les sons de tools/sons/donjon.txt, un par un puis trois à la fois ;
- 300 sons tirés au hasard (glissements aux limites, enveloppe, boucles,
  boucle vide), lancés et coupés à des trames quelconques sur les trois
  voix ;
- sx_stop, sx_quiet, sx_env, sx_act ;
- console à distance active (fonction 117) : rien d'accroché, sx_play sans
  effet ; système sans port série ($FF) ou console coupée : son.
Code de retour : 0 si tout est bon.
"""
import os
import random
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, os.path.join(ICI, "pylib"))
sys.path.insert(0, ICI)
from py65.devices.mpu6502 import MPU          # noqa: E402
from py65.memory import ObservableMemory      # noqa: E402
import mksfx                                  # noqa: E402

ROUTINES = ("sx_on", "sx_off", "sx_play", "sx_stop", "sx_quiet", "sx_env",
            "sx_tick")
DONNEES = 0x4000
SYSIRQ = 0x3000         # faux gestionnaire du système : compte, puis RTI


def assembler():
    xa = os.environ.get("XA") or os.path.join(ICI, "xa")
    if not os.path.exists(xa):
        xa = "xa"
    d = tempfile.mkdtemp()
    src = os.path.join(d, "w.s")
    with open(src, "w") as f:
        f.write("* = $0500\n")
        for r in ROUTINES:
            f.write(" jmp %s\n" % r)
        f.write('#include "snd_inc.s"\n')
    binf, lab = os.path.join(d, "w.bin"), os.path.join(d, "w.lab")
    subprocess.run([xa, "-I", os.path.join(RACINE, "progs"), "-o", binf,
                    "-l", lab, src], check=True)
    sym = {}
    for ligne in open(lab):
        a, nom = ligne.split()[:2]
        sym[nom.rstrip(",")] = int(a.rstrip(","), 16)
    return open(binf, "rb").read(), sym


class Machine:
    def __init__(self, code, sym):
        self.sym = sym
        self.mem = ObservableMemory()
        self.cpu = MPU(memory=self.mem)
        self.mem[0x500:0x500 + len(code)] = list(code)
        self.reg = [0] * 16
        self.ora = self.sel = 0
        self.ifr = 0x40
        self.mem.subscribe_to_write([0x30C, 0x30F], self.ecrire)
        self.mem.subscribe_to_read([0x30D], lambda a: self.ifr)
        # système : JMP $3000 en $0206 ; $3000 : INC $3100 ; RTI
        self.mem[0x206:0x209] = [0x4C, SYSIRQ & 255, SYSIRQ >> 8]
        self.mem[SYSIRQ:SYSIRQ + 4] = [0xEE, 0x00, 0x31, 0x40]
        self.mem[0xFFFE:0x10000] = [0x06, 0x02]
        self.bdos(0xFF)

    def bdos(self, etat):
        """Fonction 117 : rend cet état ($FF : système sans port série)."""
        self.mem[0x203:0x206] = [0xA9, etat, 0x60]

    def ecrire(self, a, v):
        if a == 0x30F:
            self.ora = v
        elif v == 0xFF:
            self.sel = self.ora & 15
        elif v == 0xFD:
            self.reg[self.sel] = self.ora

    def appel(self, nom, a=0, x=0, y=0):
        c = self.cpu
        c.a, c.x, c.y, c.sp = a, x, y, 0xFD
        c.p &= ~0x04 & 0xFF                 # interruptions permises
        self.mem[0x1FE:0x200] = [0xFF, 0xEF]            # retour en $F000
        c.pc = 0x500 + 3 * ROUTINES.index(nom)
        n = 0
        while c.pc != 0xF000:
            c.step()
            n += 1
            assert n < 20000, nom + " ne revient pas"
        return n

    def irq(self, brk=False):
        """Une interruption prise en $0700 ; rend le nombre d'instructions."""
        c = self.cpu
        c.sp, c.pc = 0xFD, 0x0700
        self.mem[0x700] = 0xEA
        c.stPushWord(c.pc)
        c.stPush((c.p & 0xEF) | 0x20 | (0x10 if brk else 0))
        c.pc = 0x206
        n = 0
        while c.pc != 0x0700:
            c.step()
            n += 1
            assert n < 20000, "IRQ sans fin"
        return n

    def octet(self, nom, i=0):
        return self.mem[self.sym[nom] + i]


def son_au_hasard(rnd):
    pas = []
    for _ in range(rnd.randint(0, 6)):
        note = rnd.choice([None, rnd.randint(0, 4095), rnd.randint(0, 40),
                           rnd.randint(4000, 4095)])
        bruit = rnd.choice([None, rnd.randint(0, 31)])
        vol = rnd.choice([0, 15, 16, rnd.randint(0, 15)])
        glh = rnd.choice([0, 0, rnd.randint(-128, 127)])
        glv = rnd.choice([0, 0, rnd.randint(-128, 127)])
        glb = rnd.choice([0, 0, rnd.randint(-128, 127), rnd.randint(-16, 16)])
        pas.append((rnd.randint(1, 30), note, bruit, vol, glh, glv, glb))
    return pas, rnd.random() < 0.3


def main():
    code, sym = assembler()
    fautes = []

    def verif(cond, msg):
        if not cond:
            fautes.append(msg)

    m = Machine(code, sym)
    # --- accrochage -----------------------------------------------------
    m.reg[8:11] = [9, 9, 9]
    m.reg[7] = 0
    m.appel("sx_on")
    vec = m.mem[0x207] | m.mem[0x208] << 8
    verif(vec == sym["sx_irq"], "sx_on : vecteur")
    verif(m.reg[7] == 0x7F and m.reg[8:11] == [0, 0, 0], "sx_on : AY coupé")
    m.appel("sx_on")
    verif(m.octet("sx_old", 1) | m.octet("sx_old", 2) << 8 == SYSIRQ,
          "sx_on deux fois : ancien vecteur perdu")
    ton = mksfx.octets_pas([(3, 100, None, 10, 0, 0, 0)], False)
    m.mem[DONNEES:DONNEES + len(ton)] = list(ton)
    m.appel("sx_play", 1, DONNEES & 255, DONNEES >> 8)
    m.ifr = 0x40
    m.irq()
    verif(m.mem[0x3100] == 1 and m.reg[9] == 10 and m.reg[2] == 100,
          "IRQ du timer : trame puis système")
    m.irq(brk=True)
    verif(m.mem[0x3100] == 2 and m.octet("sx_cnt", 1) == 2, "BRK : pas de trame")
    m.ifr = 0
    m.irq()
    verif(m.mem[0x3100] == 3 and m.octet("sx_cnt", 1) == 2,
          "autre interruption : pas de trame")
    m.appel("sx_env", 10, 0x34, 0x12)
    verif(m.reg[11:14] == [0x34, 0x12, 10], "sx_env")
    m.appel("sx_off")
    verif(m.mem[0x207] | m.mem[0x208] << 8 == SYSIRQ, "sx_off : vecteur rendu")
    verif(m.reg[9] == 0 and m.reg[7] == 0x7F, "sx_off : AY coupé")
    m.appel("sx_off")
    verif(m.mem[0x207] | m.mem[0x208] << 8 == SYSIRQ, "sx_off deux fois")

    # --- console à distance active : pas de son ----------------------------
    for etat, son in ((0, True), (1, True), (3, False), (7, False), (0xFF, True)):
        m = Machine(code, sym)
        m.bdos(etat)
        m.appel("sx_on")
        m.appel("sx_play", 1, DONNEES & 255, DONNEES >> 8)
        m.mem[DONNEES:DONNEES + len(ton)] = list(ton)
        verif((m.mem[0x207] | m.mem[0x208] << 8 == sym["sx_irq"]) == son
              and m.octet("sx_act", 1) == son, "état %d de la console" % etat)
        m.appel("sx_quiet")
        m.appel("sx_off")
        verif(m.mem[0x207] | m.mem[0x208] << 8 == SYSIRQ, "état %d : vecteur" % etat)

    # --- comparaison au modèle -------------------------------------------
    def campagne(nom, sons, trames, rnd, coupes=False):
        m = Machine(code, sym)
        m.appel("sx_on")
        j = mksfx.Joueur()
        adr, libre, pire = {}, DONNEES, 0
        for i, (pas, boucle) in enumerate(sons):
            d = mksfx.octets_pas(pas, boucle)
            m.mem[libre:libre + len(d)] = list(d)
            adr[i] = (libre, d)
            libre += len(d)
        for t in range(trames):
            if rnd.random() < (0.15 if coupes else 0.05) or t == 0:
                k = rnd.randrange(3)
                a, d = adr[rnd.randrange(len(sons))]
                m.appel("sx_play", k, a & 255, a >> 8)
                j.play(k, d)
            if coupes and rnd.random() < 0.03:
                k = rnd.randrange(3)
                m.appel("sx_stop", 0, k)
                verif(m.cpu.x == k, nom + " : sx_stop garde X")
                j.stop(k)
            if coupes and rnd.random() < 0.01:
                m.appel("sx_quiet")
                for k in range(3):
                    j.stop(k)
            pire = max(pire, m.appel("sx_tick"))
            j.tick()
            if m.reg[:11] != j.reg[:11]:
                fautes.append("%s, trame %d : %s au lieu de %s"
                              % (nom, t, m.reg[:11], j.reg[:11]))
                return pire
            for k in range(3):
                if m.octet("sx_act", k) != j.v[k].act:
                    fautes.append("%s, trame %d : sx_act voix %d" % (nom, t, k))
                    return pire
        return pire

    rnd = random.Random(1984)
    donjon = [(pas, boucle) for _, pas, boucle in
              mksfx.lire(os.path.join(ICI, "sons", "donjon.txt"))]
    pire = 0
    for i, s in enumerate(donjon):
        pire = max(pire, campagne("donjon %d" % i, [s], 400, random.Random(i)))
    pire = max(pire, campagne("donjon, trois voix", donjon, 3000, rnd))
    for n in range(30):
        sons = [son_au_hasard(rnd) for _ in range(10)]
        sons.append(([], True))                         # boucle vide
        pire = max(pire, campagne("hasard %d" % n, sons, 1500, rnd, True))

    taille = sym["sx_nf"] + 3 - sym["sx_on"]
    print("snd_inc.s : %d octets, trame la plus longue : %d instructions"
          % (taille, pire))
    for f in fautes[:20]:
        print("FAUTE :", f)
    print("test_snd : %s" % ("%d faute(s)" % len(fautes) if fautes else "bon"))
    return 1 if fautes else 0


if __name__ == "__main__":
    sys.exit(main())
