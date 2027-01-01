#!/usr/bin/env python3
"""Équilibre du donjon (docs/donjon.md) : parties entières jouées par un joueur
automatique, avec les étages de DETAGE, les règles de DJEU et les prix de
DMARCH, refaits ici (à tenir à jour avec eux), et MONSTRES.TXT.
  equilibre.py [-n PARTIES] [NOM=VALEUR...]
Réglages (défaut : ceux du jeu) : nb0, nbr (monstres : nb0 + étage + hasard de
0 à nbr-1), regen (un point de vie tous les N tours, 0 : jamais), rod, rodi,
rodm (premier rôdeur, intervalle suivant, intervalle minimal ; rod=0 : aucun),
march (0 : pas de marchand), pp0, ppe (potion : pp0 + ppe x étage), pa (arme ou
armure : pa x valeur), piste (1 : les monstres suivent la dernière sortie du héros
de chaque case ; 0 : la case voisine la plus fraîche, avant le 01/01/2027), formes (1 : DONJON 2, docs/donjon2.md :
coins coupés, piliers, eau).
Deux joueurs : « fonceur » explore tout et se bat où il se trouve ; « prudent »
attend les monstres dans une porte ou un couloir et descend dès qu'il va mal."""
import os, random, sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
R = random.randrange
ICI = os.path.dirname(os.path.abspath(__file__))
T = [list(map(int, l.split())) for l in open(os.path.join(ICI, '../../files/donjon/monstres.txt'))]
JEU = dict(nb0=5, nbr=4, regen=0, rod=180, rodi=70, rodm=30, march=1, pp0=20, ppe=5, pa=25, piste=1, formes=0)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def forme(C, eau, x, y, w, h):
    """salle en L, piliers ou eau (FORMES de DETAGE) : cases retirées de C"""
    if w < 5: return
    k = R(6)
    if k < 2 and h > 3:
        u, v = 1+R((w-2)//2), 1+R((h-1)//2)
        for q in range(4):
            if R(3):
                X, s = (x+w, -1) if q % 2 else (x-1, 1); Y, z = (y+h, -1) if q > 1 else (y-1, 1)
                if not any((X+i*s, Y) in C for i in range(u+1)) and not any((X, Y+j*z) in C for j in range(v+1)):
                    for i in range(u+1):
                        for j in range(v+1): C.pop((X+i*s, Y+j*z), None)
    if k == 2:
        s = 3 if w % 3 == 0 else 2 if w % 2 else w-3
        for i in range(x+1, x+w-1, s):
            for j in range(y+1, y+h-1, 3 if h == 6 else 2): del C[i, j]
    if k == 3:
        u, v = 2+R(w-3), 1+R(h-2); X, Y = x+1+R(w-1-u), y+1+R(h-1-v)
        for i in range(u):
            for j in range(v):
                if i not in (0, u-1) or j not in (0, v-1) or u < 3 or v < 2 or R(2): del C[X+i, Y+j]; eau.add((X+i, Y+j))


def etage(et, o):
    """carte {(x,y): c}, héros, escalier, monstres [genre,x,y,vie,éveillé,rôdeur], objets"""
    while True:
        G = [0]*9; L = set(); a = R(9); G[a] = 1
        def vois(a, k):
            return a+1 if k == 0 and a % 3 < 2 else a-1 if k == 1 and a % 3 else a+3 if k == 2 and a < 6 else a-3 if k == 3 and a > 2 else a
        while sum(G) < 9:
            q = vois(a, R(4))
            if not G[q]: G[q] = 1; L.add((min(a, q), max(a, q)))
            a = q
        for a in range(9):
            if a % 3 < 2 and not R(4): L.add((a, a+1))
            if a < 6 and not R(4): L.add((a, a+3))
        for _ in range(3):
            a = R(9)
            if sum(a in l for l in L) > 1: G[a] = 0
        C = {}; S = []
        for a in range(9):
            w, h = (4+R(9), 3+R(4)) if G[a] else (1, 1)
            x = a % 3*16+2+R(13-w); y = a//3*10+3+R(7-h); S.append((x, y, w, h))
            for i in range(x, x+w):
                for j in range(y, y+h): C[i, j] = '.' if G[a] else ':'
        for p, q in sorted(L):
            (x, y, w, h), (X, Y, W, H) = S[p], S[q]
            if q == p+1:
                x1, y1, x2, y2 = x+w, y+R(h), X-1, Y+R(H); m = x1+1+R(x2-x1-1)
                ch = [(i, y1) for i in range(x1, m+1)]+[(m, j) for j in range(min(y1, y2), max(y1, y2)+1)]+[(i, y2) for i in range(m, x2+1)]
            else:
                x1, y1, x2, y2 = x+R(w), y+h, X+R(W), Y-1; m = y1+1+R(y2-y1-1)
                ch = [(x1, j) for j in range(y1, m+1)]+[(i, m) for i in range(min(x1, x2), max(x1, x2)+1)]+[(x2, j) for j in range(m, y2+1)]
            for c in ch: C[c] = ':'
            if G[p]: C[x1, y1] = '+'
            if G[q]: C[x2, y2] = '+'
        salles = [a for a in range(9) if G[a]]
        eau = set()
        for a in salles if o['formes'] else []: forme(C, eau, *S[a])
        pris = set()
        def case(a):
            for _ in range(1000):
                x, y, w, h = S[a]; c = (x+R(w), y+R(h))
                if c not in pris and C.get(c) == '.': pris.add(c); return c
                if not R(40): a = random.choice(salles)
        rh = random.choice(salles); he = case(rh)
        loin = [a for a in salles if abs(a % 3-rh % 3)+abs(a//3-rh//3) > 1]
        if not loin: continue
        rs = random.choice(loin); esc = case(rs); ms = []; ob = {}
        if et == 8:
            ob[esc] = (5, 1); c = case(rs); ms.append([9, *c, T[9][2], 0, 0]); esc = None
        ks = [k for k in range(9) if T[k][0] <= et <= T[k][1]]
        for _ in range(min(15, o['nb0']+et+R(o['nbr']))):
            k = random.choice(ks); c = case(random.choice([a for a in salles if a != rh])); ms.append([k, *c, T[k][2], 0, 0])
        for _ in range(3+R(3)): ob[case(random.choice(salles))] = (1, 5+R(10*et))
        for _ in range(1+R(2)): ob[case(random.choice(salles))] = (2, 1)
        for k in (3, 4):
            if R(2): ob[case(random.choice(salles))] = (k, 1+et//2+R(2))
        piece = {}
        for a in salles:
            x, y, w, h = S[a]; piece[a] = (x-1, x+w, y-1, y+h)
        return C, he, esc, ms, ob, piece, eau


def partie(o, prudent):
    vie = vmax = 20; force = 3; niv = 1; xp = pot = arme = arm = gold = 0; tours = 0; st = []
    for et in range(1, 9):
        C, (px, py), esc, ms, ob, piece, eau = etage(et, o)
        entree = (px, py); vu = set(); Q = {(px, py): 0}; P = {}; t = 0; salle = None; ks = sorted({m[0] for m in ms} - {9})
        rod = o['rod']; ri = o['rodi']; fait = set(); nrod = 0; fui = 0
        def voir():
            nonlocal salle
            salle = next((p for p in piece.values() if p[0] <= px <= p[1] and p[2] <= py <= p[3]), None) if C[px, py] != ':' else None
            if salle: vu.update(c for c in C if salle[0] <= c[0] <= salle[1] and salle[2] <= c[1] <= salle[3])
            vu.update((px+i, py+j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (px+i, py+j) in C)
            fait.add((px, py))
        def visible(m):
            return bool(salle and salle[0] <= m[1] <= salle[1] and salle[2] <= m[2] <= salle[3]) or abs(m[1]-px) < 2 and abs(m[2]-py) < 2
        def chemin(*buts):
            """cases à suivre vers la plus proche du premier but atteignable, None sinon"""
            occ = {(m[1], m[2]) for m in ms if visible(m)}
            d = {(px, py): None}; f = deque(d); tr = [None]*len(buts)
            while f and tr[0] is None:
                c = f.popleft()
                if c != (px, py):
                    for i, b in enumerate(buts):
                        if tr[i] is None and b(c): tr[i] = c
                for i, j in V4:
                    n = (c[0]+i, c[1]+j)
                    if n in vu and n not in d and n not in occ: d[n] = c; f.append(n)
            c = next((c for c in tr if c), None)
            if not c: return None
            l = []
            while c != (px, py): l.append(c); c = d[c]
            return l
        def pas(but):
            l = chemin(but); return l and l[-1]
        neuf = lambda c: C[c] in ':+' and c not in fait
        utile = lambda c: c in ob and not (ob[c][0] == 3 and ob[c][1] <= arme or ob[c][0] == 4 and ob[c][1] <= arm)
        route = []; nvu = 0
        voir()
        while True:
            t += 1; tours += 1
            if t > 3000: return et, tours, st
            pres = [m for m in ms if abs(m[1]-px)+abs(m[2]-py) == 1]
            ev = [m for m in ms if m[4] and visible(m)]
            mal = vie <= vmax*0.4 and not pot
            act = None
            if pot and vie <= vmax//3: act = 'p'
            elif prudent and mal and esc in vu and (px, py) != esc and not fui > 40:
                act = pas(lambda c: c == esc); fui += 1
            if (px, py) == esc and (mal and prudent or not chemin(lambda c: utile(c) or neuf(c))):
                break
            if act is None and pres: act = min(pres, key=lambda m: m[3])
            if act is None and prudent and len(ev) > 1 and salle and C[px, py] != '+':
                act = pas(lambda c: C[c] == '+')          # se battre dans une porte
            if act is None and prudent and ev and any(abs(m[1]-px)+abs(m[2]-py) < 4 for m in ev): act = 'w'
            if act is None:
                if not route or len(vu) != nvu or any(visible(m) for m in ms):
                    route = chemin(utile, neuf, lambda c: c == esc) or []; nvu = len(vu)
                act = route.pop() if route else 'w'
            else: route = []
            if act == 'p': pot -= 1; vie = min(vmax, vie+10+R(11))
            elif isinstance(act, list):
                F = force+arme; d = F//2+R(F+1)-T[act[0]][4]
                act[4] = 1
                if d > 0: act[3] -= d
                if act[3] <= 0:
                    ms.remove(act)
                    if not act[5]: xp += T[act[0]][5]
                    if xp >= 6*niv*niv: niv += 1; vmax += 6; vie += 6; force += 1
            else:
                if act != 'w':
                    m = next((m for m in ms if (m[1], m[2]) == act), None)
                    if m: m[4] = 1
                    else: P[px, py] = act; px, py = act
                Q[px, py] = t; voir()
                if (px, py) in ob:
                    g, w = ob.pop((px, py))
                    if g == 1: gold += w
                    if g == 2: pot += 1
                    if g == 3: arme = max(arme, w)
                    if g == 4: arm = max(arm, w)
                    if g == 5: return 9, tours, st
            occ = {(m[1], m[2]) for m in ms}
            for m in ms:
                v = visible(m)
                if not m[4]:
                    if v: m[4] = int(R(3) > 0)
                    continue
                al = T[m[0]][6]
                if al == 2 and t % 2 == 0: continue
                for _ in range(2 if al == 3 else 1):
                    x, y = m[1], m[2]; dx = px-x; dy = py-y
                    if abs(dx)+abs(dy) == 1 and (al != 1 or R(3)):
                        vie -= max(0, R(T[m[0]][3]+2)-R(arm+1)); continue
                    cand = []
                    if al == 1 and R(2): cand = [random.choice([(x+1, y), (x-1, y), (x, y+1), (x, y-1)])]
                    else:
                        if v:
                            sx = (x+(dx > 0)-(dx < 0), y); sy = (x, y+(dy > 0)-(dy < 0))
                            cand = [sx, sy] if abs(dx) > abs(dy) else [sy, sx]
                            if o['formes']: cand.append((x, y+R(2)*2-1) if abs(dx) > abs(dy) else (x+R(2)*2-1, y))
                        if o['piste']:
                            s = P.get((x, y))
                            cand += [s] if s else [(x+i, y+j) for i, j in ((-1, 0), (1, 0), (0, 1), (0, -1)) if (x+i, y+j) in P]
                        else:
                          b = max(V4, key=lambda d: Q.get((x+d[0], y+d[1]), 0))
                          n = (x+b[0], y+b[1])
                          if Q.get(n, 0) > Q.get((x, y), 0): cand.append(n)
                    for n in cand:
                        if n != (x, y) and (n in C or n in eau and m[0] in (1, 7)) and n not in occ and n != (px, py):
                            occ.discard((x, y)); occ.add(n); m[1], m[2] = n; break
            if o['rod']:
                rod -= 1
                if rod <= 0 and len(ms) < 16 and entree not in occ and entree != (px, py) and ks:
                    ms.append([k := random.choice(ks), *entree, T[k][2], 1, 1]); nrod += 1
                    rod = ri; ri = max(o['rodm'], ri*3//4)
            if o['regen'] and t % o['regen'] == 0 and vie < vmax: vie += 1
            if o.get('repos') and not any(m[4] for m in ms): vie = vmax
            if vie <= 0: return et, tours, st+[(t, nrod)]
        st.append((t, nrod))
        if o['march']:
            pp = o['pp0']+o['ppe']*et
            if pot < 1 and gold >= pp: gold -= pp; pot += 1
            while True:                                   # équipement, puis potions
                k = [x for x in ((arme, 0), (arm, 1)) if x[0] < 6 and gold >= o['pa']*(x[0]+1)]
                if not k: break
                x, g = min(k); gold -= o['pa']*(x+1)
                if g: arm += 1
                else: arme += 1
            while gold >= pp: gold -= pp; pot += 1


def lot(a):
    o, p, n, g = a
    random.seed(g); return [partie(o, p) for _ in range(n)]


def main():
    a = sys.argv[1:]; n = 400
    if a[:1] == ['-n']: n = int(a[1]); a = a[2:]
    o = dict(JEU); o.update((k, int(v)) for k, v in (x.split('=') for x in a))
    with ProcessPoolExecutor(3) as ex:
        for nom, p in (('fonceur', False), ('prudent', True)):
            r = sum(ex.map(lot, [(o, p, n//4, g) for g in range(4)]), [])
            c = [100*sum(x[0] == e for x in r)/len(r) for e in range(1, 10)]
            et = [s for x in r for s in x[2]]
            print('%s : mort par étage %s | gagne %d %% | %d tours et %.1f rôdeurs par étage'
                  % (nom, ' '.join('%2d' % x for x in c[:8]), c[8], sum(s[0] for s in et)//len(et), sum(s[1] for s in et)/len(et)))


if __name__ == '__main__':
    main()
