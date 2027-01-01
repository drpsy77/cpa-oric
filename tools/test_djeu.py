#!/usr/bin/env python3
"""Jeu du donjon (files/donjon/djeu.grx, docs/donjon.md) : des étages tirés par
DETAGE, parcourus au hasard dans le 6502 simulé ; puis contrôle de la mémoire :
chaque monstre vivant est à sa place dans P$ et sur une case permise, toute
trace suivie case par case mène au héros (un zombie la rejoint par le côté), les salles vues sont découvertes.
  test_djeu.py [-n N] [-t TOUCHES] [DOSSIER]
N promenades (défaut 8) de TOUCHES frappes (défaut 2500) ; DOSSIER : celui de
DJEU.COM et DETAGE.COM (défaut build/donjon ; build/donjon2 : la suite ; à refaire par tools/donjon.sh)."""
import os, random, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(R, 'tools', 'run_com.py')
SRC = os.path.join(R, 'files', 'donjon')
LC, LL = 48, 32
PAS = {1: (-1, 0), 2: (1, 0), 3: (0, 1), 4: (0, -1)}


def source(com, f):
    """fichier du jeu : files/donjon2/ d'abord si COM est build/donjon2"""
    p = os.path.join(R, 'files', os.path.basename(os.path.normpath(com)), f)
    return p if os.path.exists(p) else os.path.join(SRC, f)


def adresses(com):
    """tableaux de DJEU : réservés sous $9D60 dans l'ordre des DIM (docs/grapher.md § 12)"""
    a, t = {}, 0x9D60
    for l in open(source(com, 'djeu.grx')):
        if l.startswith('DIM'):
            for n, d in re.findall(r'(\w\$?)\(([\d,]+)\)', l.split(';')[0]):
                k = 1 if '$' in n else 2
                for x in d.split(','):
                    k *= int(x)
                t -= k
                a[n] = (t, k)
    return a


def lance(d, prog, **env):
    return subprocess.run([sys.executable, RUN, d, prog], capture_output=True, text=True,
                          env=dict(os.environ, **{k: str(v) for k, v in env.items()})).stdout


def essai(T, com, g, nt, adr):
    al = random.Random(g)
    d = os.path.join(T, 'e%d' % g)
    os.mkdir(d)
    for p in ('DJEU.COM', 'DETAGE.COM'):
        shutil.copy(os.path.join(com, p), d)
    for f in os.listdir(SRC):
        if f.endswith('.txt'):
            s = open(os.path.join(SRC, f)).read()
            open(os.path.join(d, f.upper()), 'w', newline='').write(s.replace('\n', '\r\n'))
        elif f.endswith('.spr'):
            shutil.copy(source(com, f), os.path.join(d, f.upper()))
    e = [0] * 282
    e[:5] = 1, 1 + g % 7, 30000, 30000, 3
    e[7] = 1
    pd = os.path.join(d, 'PARTIE.DAT')
    open(pd, 'wb').write(struct.pack('<282h', *e))
    lance(d, 'DETAGE.COM', TICKS=g * 7919 + 5)
    if g % 2:                                       # monstres tous réveillés
        e = list(struct.unpack('<282h', open(pd, 'rb').read()[:564]))
        for i in range(6, 6 + e[13]):
            e[6 * i + 4] = 1
        e[18] = 20
        open(pd, 'wb').write(struct.pack('<282h', *e))
    touches = []
    if g % 2:                                       # le héros part d'un couloir
        c = open(os.path.join(d, 'NIVEAU.DAT'), 'rb').read()
        pris = {(e[6 * i + 1], e[6 * i + 2]) for i in range(6, 6 + e[13])}
        e[11], e[12] = al.choice([(k % LC, k // LC) for k in range(LC * LL)
                                  if c[k] & 127 == 58 and (k % LC, k // LC) not in pris])
        open(pd, 'wb').write(struct.pack('<282h', *e))
    if g == 0:                                      # poursuite : un couloir, un zombie (lent) sur le côté ;
                                                    # il joue quand le héros n'est plus en vue
        c = bytearray(b'\xa0' * (LC * LL))
        for x in range(4, 42):
            c[10 * LC + x] = 58 + 128
        c[11 * LC + 15] = 58 + 128
        open(os.path.join(d, 'NIVEAU.DAT'), 'wb').write(c)
        e = [0] * 282
        e[:5] = 2, 4, 30000, 30000, 3
        e[7], e[11], e[12], e[13], e[18], e[19], e[20] = 1, 12, 10, 1, 999, 70, 2
        e[36:41] = 5, 15, 11, 21, 1
        open(pd, 'wb').write(struct.pack('<282h', *e))
        touches = [9] * nt
    while len(touches) < nt:
        touches += [al.choice((8, 9, 10, 11, 8, 9, 10, 11, 32))] * al.randrange(15, 150)
    touches += [83] * 60                            # S : sauver, pour finir net
    o = lance(d, 'DJEU.COM', TICKS=g * 104729 & 65535, KEYS=','.join(map(str, touches)),
              TENUE=1, HORLOGE=0, REMOTE=1, DUMP=os.path.join(d, 'm'))
    if 'CHAIN' in o or 'trop long' in o or 'BRK' in o or not os.path.exists(os.path.join(d, 'm')):
        return g, ['fin inattendue : ' + o[-200:]], 0, 0, 0, 0
    m = open(os.path.join(d, 'm'), 'rb').read()
    lis = lambda n: m[adr[n][0]:adr[n][0] + adr[n][1]]
    e = struct.unpack('<282h', lis('E'))
    c, q = lis('C$'), lis('P$')
    err = []
    viv = {i: (e[6 * i + 1], e[6 * i + 2]) for i in range(6, 22) if e[6 * i + 3] > 0}
    qui = {(k % LC, k // LC): b & 31 for k, b in enumerate(q) if b & 31}
    if qui != {p: i for i, p in viv.items()}:
        err.append('P$ %s, monstres %s' % (qui, viv))
    if any(chr(c[y * LC + x] & 127) in (' #!' if e[6 * i] in (1, 7) else ' #!$') for i, (x, y) in viv.items()):
        err.append('monstre dans un mur, un pilier ou l\'eau')
    tr = {(k % LC, k // LC): b >> 5 for k, b in enumerate(q) if b > 31}
    heros = (e[11], e[12])
    for p0 in tr:
        p, n = p0, 0
        while p != heros and n <= len(tr):
            if tr.get(p) not in PAS or chr(c[p[1] * LC + p[0]] & 127) in ' #!$':
                err.append('la trace de %s se perd en %s' % (p0, p))
                break
            p, n = (p[0] + PAS[tr[p]][0], p[1] + PAS[tr[p]][1]), n + 1
        if n > len(tr):
            err.append('la trace de %s tourne en rond' % (p0,))
    if g == 0 and not (e[11] == 41 and viv[6][1] == 10 and viv[6][0] > 24):
        err.append('poursuite perdue : héros %s, zombie %s' % (heros, viv))
    for a in range(38, 47):
        r = e[6 * a:6 * a + 5]
        vu = all(c[y * LC + x] < 128 for y in range(r[2], r[3] + 1) for x in range(r[0], r[1] + 1))
        if r[1] and r[4] and not vu:
            err.append('salle %d marquée vue, pas découverte' % (a - 38))
    shutil.rmtree(d)
    return g, err, len(tr), e[15], sum(e[6 * a + 4] for a in range(38, 47)), 30000 - e[2]


def main():
    a = sys.argv[1:]
    v = {'-n': 8, '-t': 2500}
    for k in v:
        if k in a:
            i = a.index(k)
            v[k] = int(a[i + 1])
            del a[i:i + 2]
    com = a[0] if a else os.path.join(R, 'build', 'donjon')
    T = tempfile.mkdtemp()
    ko = 0
    try:
        with ThreadPoolExecutor(4) as ex:
            for g, err, n, t, s, v2 in ex.map(lambda g: essai(T, com, g, v['-t'], adresses(com)), range(v['-n'])):
                print('promenade %d : %s (%d tours, %d cases de trace, %d salles vues, %d points de vie perdus)'
                      % (g, ', '.join(err[:3]) or 'bon', t, n, s, v2))
                ko += bool(err)
    finally:
        shutil.rmtree(T)
    print('djeu : %d promenades, %d mauvaises' % (v['-n'], ko))
    return ko > 0


sys.exit(main())
