#!/usr/bin/env python3
"""Étages du donjon (files/donjon/detage.grx) : tire des étages dans le 6502
simulé (programme traduit) et contrôle chacun, d'après les fichiers écrits :
tout est accessible à pied depuis le héros, 6 à 9 salles, héros, escalier,
monstres et objets sur des cases de sol différentes, monstres de l'étage,
Amulette et dragon au dernier.
  test_donjon.py [-n N] [-v] [DETAGE.COM]
N étages de chaque profondeur (défaut 6) ; -v : affiche les plans.
DETAGE.COM : la version française, l'anglaise (build/donjon/en/) ou la suite
(build/donjon2/ : docs/donjon2.md, avec eau, piliers et coins coupés).
Sans DETAGE.COM, le programme est d'abord traduit (~5 min sur le Pi)."""
import os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(R, 'tools', 'run_com.py')
SRC = os.path.join(R, 'files', 'donjon')
LC, LL = 48, 32


def traduit(T):
    d = os.path.join(T, 'trad')
    shutil.copytree(os.path.join(R, 'build', 'src'), d, ignore=lambda _, n: [x for x in n if not x.endswith('.INC')])
    shutil.copy(os.path.join(R, 'build', 'progs', 'GRXASM.COM'), d)
    s = open(os.path.join(SRC, 'detage.grx')).read()
    open(os.path.join(d, 'DETAGE.GRX'), 'w', newline='').write(s.replace('\n', '\r\n'))
    o = subprocess.run([sys.executable, RUN, d, 'GRXASM.COM', 'DETAGE'], capture_output=True, text=True).stdout
    if not os.path.exists(os.path.join(d, 'DETAGE.ASM')):
        sys.exit(o)
    a = open(os.path.join(d, 'DETAGE.ASM'), 'rb').read().replace(b'\x1a', b'')
    open(os.path.join(d, 'x.s'), 'wb').write(a)
    c = os.path.join(d, 'DETAGE.COM')
    subprocess.run([os.path.join(R, 'tools', 'xa'), '-o', c, 'x.s'], cwd=d, check=True)
    return c


def mots(p):
    b = open(p, 'rb').read()
    return struct.unpack('<%dh' % (len(b) // 2), b)


def essai(T, com, et, g, table):
    d = os.path.join(T, 'e%d_%d' % (et, g))
    os.mkdir(d)
    shutil.copy(com, os.path.join(d, 'DETAGE.COM'))
    s = open(os.path.join(SRC, 'monstres.txt')).read()
    en = b'MONSTERS' in open(com, 'rb').read()         # version anglaise : autres noms
    monstres, partie, niveau = (('MONSTERS.TXT', 'GAME.DAT', 'FLOOR.DAT') if en else
                                ('MONSTRES.TXT', 'PARTIE.DAT', 'NIVEAU.DAT'))
    open(os.path.join(d, monstres), 'w', newline='').write(s.replace('\n', '\r\n'))
    e = [0] * 228
    e[0] = 1
    e[1:5] = et, 20, 20, 3
    open(os.path.join(d, partie), 'wb').write(struct.pack('<228h', *e))
    env = dict(os.environ, TICKS=str((et * 7919 + g * 104729 + 77) & 65535))
    o = subprocess.run([sys.executable, RUN, d, 'DETAGE.COM'], capture_output=True, text=True, env=env).stdout
    err = []
    if 'CHAIN' not in o:
        return et, g, ['pas de RUN : ' + o[-200:]], [], 0
    n = int(re.search(r'(\d+) instructions', o).group(1))
    c = open(os.path.join(d, niveau), 'rb').read()[:LC * LL]
    e = mots(os.path.join(d, partie))
    ch = [[chr(c[y * LC + x] & 127) for x in range(LC)] for y in range(LL)]
    if any(b < 128 for b in c):
        err.append('case déjà vue')
    if set(''.join(map(''.join, ch))) - set(' #.:+>!$abcde'):
        err.append('case inconnue')
    if e[0] != 2 or e[1] != et:
        err.append('partie : %s' % (e[:3],))
    # accessible à pied (quatre directions)
    vu = {(e[11], e[12])}
    pile = list(vu)
    while pile:
        x, y = pile.pop()
        for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= u < LC and 0 <= v < LL):
                err.append('bord atteint')
            elif ch[v][u] in '.:+>abcde' and (u, v) not in vu:
                vu.add((u, v))
                pile.append((u, v))
    libres = {(x, y) for y in range(LL) for x in range(LC) if ch[y][x] in '.:+>abcde'}
    if libres - vu:
        err.append('%d cases inaccessibles' % len(libres - vu))
    # salles : zones de sol
    reste = {p for p in libres if ch[p[1]][p[0]] in '.>abcde'}
    salle = {}
    ns = 0
    while reste:
        ns += 1
        pile = [reste.pop()]
        while pile:
            x, y = pile.pop()
            salle[x, y] = ns
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in reste:
                    reste.remove(q)
                    pile.append(q)
    if not 6 <= ns <= 9:
        err.append('%d salles' % ns)
    # salles de PARTIE.DAT (lignes 38 à 46 de E) == zones de sol de la carte
    zones = {}
    for (x, y), k in salle.items():
        a, b, c1, d1 = zones.get(k, (99, 0, 99, 0))
        zones[k] = (min(a, x - 1), max(b, x + 1), min(c1, y - 1), max(d1, y + 1))
    liste = {}
    for a in range(9):
        q = e[6 * (38 + a):6 * (38 + a) + 6]
        if q[1]:
            liste[a] = tuple(q[:4])
            if (q[0] // 16 + q[2] // 10 * 3, q[1] // 16 + q[3] // 10 * 3) != (a, a) or q[4]:
                err.append('salle %d hors de sa case, ou déjà vue' % a)
        elif any(q):
            err.append('salle %d : %s' % (a, q))
    if sorted(zones.values()) != sorted(liste.values()) or e[20] != 2:
        err.append('salles de la partie : %s' % liste)
    nm, no = e[13], e[14]
    if not 4 <= nm <= 16 or not 4 <= no <= 16:
        err.append('monstres %d, objets %d' % (nm, no))
    mm = [e[6 * i:6 * i + 6] for i in range(6, 6 + nm)]
    oo = [e[6 * i:6 * i + 4] for i in range(22, 22 + no)]
    pos = [(e[11], e[12])] + [q[1:3] for q in mm + oo]
    esc = [(x, y) for (x, y) in libres if ch[y][x] == '>']
    if len(set(pos + esc)) != len(pos) + len(esc):
        err.append('deux choses sur une case')
    if any(ch[y][x] != '.' for x, y in [pos[0]] + [q[1:3] for q in mm]):
        err.append('chose hors du sol')
    if any(ch[q[2]][q[1]] != 'abcde'[q[0] - 1] for q in oo if 1 <= q[0] <= 5) or \
            sum(c in 'abcde' for l in ch for c in l) != no:
        err.append('objets : la carte ne suit pas la liste')
    if len(esc) != (1 if et < 8 else 0):
        err.append('escaliers : %d' % len(esc))
    but = esc + [q[1:3] for q in oo if q[0] == 5]
    if len(but) != 1:
        err.append('but : %s' % but)
    elif salle.get(but[0]) == salle.get(pos[0]):
        err.append('but dans la salle du héros')
    for t, x, y, v, *_ in mm:
        a, b = table[t][:2]
        if t == 9:
            a = b = 8
        if not a <= et <= b:
            err.append('monstre %d hors de son étage' % t)
        if v != table[t][2]:
            err.append('vie du monstre')
        if salle.get((x, y)) == salle.get(pos[0]):
            err.append('monstre dans la salle du héros')
    if any(not 1 <= q[0] <= 5 or q[3] < 1 for q in oo):
        err.append('objet')
    if (sum(q[0] == 9 for q in mm) == 1) != (et == 8):
        err.append('dragon')
    ch = [[{'!': 'I', '$': '~'}.get(c, c) for c in l] for l in ch]     # plan : pilier I, eau ~
    for i, q in enumerate(oo):
        ch[q[2]][q[1]] = '$!/['[q[0] - 1] if q[0] < 5 else '&'
    for q in mm:
        ch[q[2]][q[1]] = 'RCGSOZLPTD'[q[0]]
    ch[e[12]][e[11]] = '@'
    shutil.rmtree(d)
    return et, g, err, [''.join(l).rstrip() for l in ch], n


def main():
    a = sys.argv[1:]
    n = 6
    if '-n' in a:
        i = a.index('-n')
        n = int(a[i + 1])
        del a[i:i + 2]
    v = '-v' in a
    a = [x for x in a if x != '-v']
    T = tempfile.mkdtemp()
    ko = 0
    durees = []
    try:
        com = a[0] if a else traduit(T)
        table = [[int(x) for x in l.split()] for l in open(os.path.join(SRC, 'monstres.txt'))]
        with ThreadPoolExecutor(2) as ex:
            for et, g, err, plan, ni in ex.map(lambda p: essai(T, com, *p, table),
                                               [(et, g) for et in range(1, 9) for g in range(n)]):
                durees.append(ni)
                if err:
                    ko += 1
                if v or err:
                    print('étage %d, tirage %d : %s' % (et, g, ', '.join(err) or 'bon'))
                    print('\n'.join(plan))
    finally:
        shutil.rmtree(T)
    print('donjon : %d étages, %d mauvais ; instructions : %d au plus, %d en moyenne'
          % (len(durees), ko, max(durees), sum(durees) // len(durees)))
    return ko > 0


sys.exit(main())
