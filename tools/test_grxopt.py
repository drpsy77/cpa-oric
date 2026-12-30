#!/usr/bin/env python3
"""Contrôle de tools/grxopt.py : le programme allégé fait la même chose.

Chaque programme de tools/grapher_tests/*.grx (avec ses saisies .in et ses
variables .env), de files/*.grx et de tools/vitrine/*.grx est traduit par
GRXASM.COM (6502 simulé de tools/run_com.py, sans GRX.LIB), assemblé par
xa tel quel et après grxopt.py, puis les deux .COM sont exécutés avec les
mêmes entrées. Sont comparés : ce qui est affiché, la mémoire de $8000 à
$BFDF (tableaux, image, écran texte) et les variables (g_vars et V_xx,
d'après les étiquettes de xa).

  test_grxopt.py [NOM...] [-j N]     N exécutions à la fois (défaut 4)

Un programme qui lit l'horloge ou le clavier (TIMER, WAIT, RND, INKEY...)
différerait sans défaut : l'allégé va plus vite. Ceux-là sont exécutés avec
HORLOGE=0 (le compteur de 50 Hz avance à chaque lecture, pas avec les
cycles) et FINTOUCHES=200 (fin au 200e appel du clavier) : les deux
versions s'arrêtent au même point.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, 'tools'))
import grxopt

RUN = os.path.join(R, 'tools', 'run_com.py')
P = os.path.join(R, 'build', 'progs')
S = os.path.join(R, 'build', 'src')
D = os.path.join(R, 'tools', 'grapher_tests')
XA = grxopt.trouve_xa()
MAXSTEPS = '60000000'


def run(d, prog, args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run([sys.executable, RUN, d, prog] + args, cwd=d, env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    t = r.stdout.decode('latin-1')
    n = re.search(r'\[([0-9]*) instructions\]', t)
    return ''.join(l for l in t.splitlines(True)
                   if not re.match(r'\[[0-9]* instructions\]', l)), int(n.group(1)) if n else 0


def source(f):
    l = open(f, 'rb').read().replace(b'\r', b'').split(b'\n')
    return b'\r\n'.join(l)


def variables(adr, mem):
    v = {}
    if 'g_vars' in adr:
        v['g_vars'] = mem[adr['g_vars']:adr['g_vars'] + 52]
    for k, a in adr.items():
        if re.match(r'^V_\w\w+$', k):
            v[k] = mem[a:a + 2]
    return v


def un(f):
    n = os.path.splitext(os.path.basename(f))[0]
    N = n.upper()[:8]
    T = tempfile.mkdtemp()
    try:
        for x in ('GRXASM.COM',):
            shutil.copy(os.path.join(P, x), T)
        for x in (glob.glob(S + '/*.INC') + glob.glob(D + '/*.TXT') + glob.glob(D + '/*.SPR') + glob.glob(D + '/*.SFX')
                  + glob.glob(R + '/files/anim/*.ANI') + glob.glob(R + '/files/anim/*.HIZ')):
            shutil.copy(x, T)
        for x in glob.glob(R + '/files/*.spr'):
            shutil.copy(x, os.path.join(T, os.path.basename(x).upper()))
        open(os.path.join(T, N + '.GRX'), 'wb').write(source(f))
        o, _ = run(T, 'GRXASM.COM', [N])
        a = os.path.join(T, N + '.ASM')
        if not os.path.exists(a):
            return n, 'pas traduit', None        # erreur voulue (e_*.grx)
        brut = open(a, 'rb').read().decode('latin-1')
        try:
            L, cpt, avant, apres = grxopt.optimise(brut, XA, T)
        except grxopt.Erreur as e:
            return n, 'ECHEC grxopt : %s' % e, None
        l0 = brut.replace('\x1a', '').replace('\r', '').split('\n')
        c0, a0 = grxopt.assemble(XA, l0, T)
        c1, a1 = grxopt.assemble(XA, L, T)
        open(os.path.join(T, 'A.COM'), 'wb').write(c0)
        open(os.path.join(T, 'B.COM'), 'wb').write(c1)
        ev = {'MAXSTEPS': MAXSTEPS}
        e = os.path.join(D, n + '.env')
        if os.path.dirname(f) == D and os.path.exists(e):
            for w in open(e).read().split():
                k, _, v = w.partition('=')
                ev[k] = v
        i = os.path.join(D, n + '.in')
        ev['INPUT'] = open(i).read().rstrip('\n') if os.path.dirname(f) == D and os.path.exists(i) else ''
        horloge = re.search(rb'(?i)\b(TIMER|WAIT|RND|INKEY|KEY|PAUSE)\b', source(f)) is not None
        if horloge:
            ev['HORLOGE'] = '0'
            ev['FINTOUCHES'] = '200'
        res = []
        for x in ('A', 'B'):
            ev['DUMP'] = os.path.join(T, x + '.mem')
            res.append(run(T, x + '.COM', [], ev))
        m0 = open(os.path.join(T, 'A.mem'), 'rb').read()
        m1 = open(os.path.join(T, 'B.mem'), 'rb').read()
        err = []
        if res[0][0] != res[1][0]:
            err.append('affichage')
        if m0[0x8000:0xBFE0] != m1[0x8000:0xBFE0]:
            k = next(i for i in range(0x8000, 0xBFE0) if m0[i] != m1[i])
            err.append('memoire en $%04X' % k)
        v0, v1 = variables(a0, m0), variables(a1, m1)
        if v0 != v1:
            err.append('variables ' + ','.join(k for k in v0 if v0[k] != v1.get(k)))
        long = 'trop long' in res[0][0]
        d = '%d -> %d octets, %d -> %d instructions%s%s' % (
            avant, apres, res[0][1], res[1][1], ' (horloge par lecture)' if horloge else '',
            ' (arrete a la limite)' if long else '')
        return n, ('DIFFERENT : ' + ' ; '.join(err) + ' ; ' + d) if err else 'identique : ' + d, \
            (avant, apres, res[0][1], res[1][1], long)
    finally:
        shutil.rmtree(T)


def main():
    args = sys.argv[1:]
    j = 4
    if '-j' in args:
        k = args.index('-j')
        j = int(args[k + 1])
        del args[k:k + 2]
    liste = sorted(glob.glob(D + '/*.grx')) + sorted(glob.glob(R + '/files/*.grx') + glob.glob(R + '/files/*.GRX')
                                                   + glob.glob(R + '/tools/vitrine/*.grx'))
    if args:
        liste = [f for f in liste if os.path.splitext(os.path.basename(f))[0] in args]
    ko = 0
    tot = [0, 0, 0, 0]
    with ThreadPoolExecutor(j) as ex:
        for n, msg, m in ex.map(un, liste):
            print('%-10s %s' % (n, msg), flush=True)
            if not msg.startswith(('identique', 'pas traduit')):
                ko += 1
            if m and not m[4]:
                for k in range(4):
                    tot[k] += m[k]
    if tot[0]:
        print('total : %d -> %d octets (-%.1f %%), %d -> %d instructions (-%.1f %%)' % (
            tot[0], tot[1], 100.0 * (tot[0] - tot[1]) / tot[0],
            tot[2], tot[3], 100.0 * (tot[2] - tot[3]) / max(tot[2], 1)))
    print('GRXOPT : %d programme(s), %d différence(s)' % (len(liste), ko))
    sys.exit(1 if ko else 0)


if __name__ == '__main__':
    main()
