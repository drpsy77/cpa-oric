#!/usr/bin/env python3
"""grxopt.py : retire les instructions inutiles d'un NOM.ASM écrit par GRXASM.

  grxopt.py ENTREE.ASM SORTIE.ASM [-q] [-n]
      -q  pas de compte rendu ; -n  sans xa (pas de branchements raccourcis,
      pas de tailles)

L'entrée est le source complet (bibliothèques recopiées à la fin : GRXASM
sans GRX.LIB à côté ; un source terminé par #lib est refusé). La sortie
s'assemble par xa et fait la même chose, en moins d'octets et de cycles.

Ce qui est retiré ou remplacé, dans la partie du programme seulement
(jusqu'à la première bibliothèque) :
  zp      adresses de page zéro des bibliothèques (g_ev = $10...) définies en
          tête : chaque accès du programme prend 2 octets au lieu de 3
  pile    jsr g_push / opérande simple / jsr g_pop : l'opérande de gauche va
          droit dans g_et
  detour  valeur copiée dans g_ev puis de g_ev dans sa destination, en fin
          d'instruction GRAPHER : copie directe
  signe   comparaison signée avec 0 (cmp #0 / sbc #0 / bvc / eor) : octet haut
  const   lda #n répété devant un second sta
  mul     multiplication par 2 ou 4 : décalages
  add     addition d'une constante -256..255 : en ligne
  saut    jmp jamais exécuté (derrière un rts ou un jmp) ; WHILE au corps vide
  court   « bxx *+5 / jmp L » devient le branchement inverse quand L est à
          portée (mesuré par xa)
  morte   g_push, g_pop, g_add, g_mul et la pile des valeurs quand plus rien
          ne les appelle

Une frontière d'instruction GRAPHER est une ligne de commentaire : g_ev et
g_et n'y portent plus rien. xa : $XA, sinon à côté de ce fichier, sinon
celui du PATH.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

INV = {'beq': 'bne', 'bne': 'beq', 'bcc': 'bcs', 'bcs': 'bcc',
       'bmi': 'bpl', 'bpl': 'bmi', 'bvc': 'bvs', 'bvs': 'bvc'}
# après un calcul remplacé, A et les drapeaux ne sont plus les mêmes :
# la suite ne doit pas s'en servir
ARITH = ('g_push', 'g_pop', 'g_mul', 'g_add', 'g_div', 'g_mod', 'g_rsub',
         'g_neg', 'g_sdiv')
MORTES = ('g_push', 'g_pop', 'g_add', 'g_mul', 'g_vlo', 'g_vhi')


class Erreur(Exception):
    pass


def trouve_xa():
    x = os.environ.get('XA')
    if x:
        return x
    x = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xa')
    if os.path.isfile(x):
        return x
    return shutil.which('xa')


def est_instr(l):
    return l.startswith(' ') and l.strip() != ''


def est_rem(l):
    return l.startswith(';')


def est_etiq(l):
    return re.match(r'^\w+$', l) is not None


def op(l):
    """(mnémonique, opérande) d'une ligne d'instruction, sinon (None, None)."""
    if not est_instr(l):
        return None, None
    p = l.strip().split(None, 1)
    return p[0], (p[1] if len(p) > 1 else '')


def suite_libre(L, i):
    """La ligne i et les suivantes ne lisent ni A ni les drapeaux laissés
    par ce qui précède : étiquettes et commentaires sautés, puis un
    chargement ou un appel d'arithmétique."""
    while i < len(L) and (est_rem(L[i]) or est_etiq(L[i])):
        i += 1
    if i >= len(L):
        return False
    m, o = op(L[i])
    if m in ('lda', 'ldx', 'ldy'):
        return True
    if m == 'jsr' and o in ARITH:
        return True
    return False


def fin_instruction(L, i):
    """Rien ne lit plus g_ev à partir de la ligne i : des étiquettes au
    plus, puis un commentaire (la ligne suivante du programme GRAPHER)."""
    while i < len(L) and est_etiq(L[i]):
        i += 1
    return i < len(L) and est_rem(L[i])


def charge16(L, i, reg):
    """Chargement de 16 bits dans reg (g_ev ou g_et) à la ligne i : rend
    (nombre de lignes, opérande bas, opérande haut) ou None.
      lda B / sta reg / lda H / sta reg+1
      lda #n / sta reg / sta reg+1"""
    if i + 2 >= len(L):
        return None
    m0, b = op(L[i])
    if m0 != 'lda' or 'g_ev' in b or 'g_et' in b:
        return None
    if L[i + 1] != ' sta ' + reg:
        return None
    if L[i + 2] == ' sta ' + reg + '+1':
        return (3, b, b) if b.startswith('#') else None
    if i + 3 >= len(L):
        return None
    m2, h = op(L[i + 2])
    if m2 != 'lda' or 'g_ev' in h or 'g_et' in h:
        return None
    if L[i + 3] != ' sta ' + reg + '+1':
        return None
    return 4, b, h


def imm(o):
    """Valeur d'un opérande immédiat #$hh ou #n, sinon None."""
    m = re.match(r'^#\$([0-9A-Fa-f]{1,2})$', o)
    if m:
        return int(m.group(1), 16)
    m = re.match(r'^#(\d+)$', o)
    if m and int(m.group(1)) < 256:
        return int(m.group(1))
    return None


class Opt:
    def __init__(self, lignes):
        self.L = lignes
        self.n = {}
        self.zp = False

    def compte(self, k, n=1):
        self.n[k] = self.n.get(k, 0) + n

    def fin_prog(self):
        """Indice de la première ligne de bibliothèque."""
        for i, l in enumerate(self.L):
            if re.match(r'^; [A-Z]+\.INC ', l):
                return i
        raise Erreur("bibliothèques absentes du source (GRXASM sans GRX.LIB)")

    # ---- zp : adresses de page zéro en tête --------------------------
    def r_zp(self):
        L = self.L
        fin = self.fin_prog()
        deb = next((i for i, l in enumerate(L) if l.startswith('*=')), None)
        if deb is None:
            raise Erreur("ligne *= absente")
        connus = {}
        pris = []
        garde = L[:fin]
        for l in L[fin:]:
            m = re.match(r'^(\w+) = (\S+)$', l)
            v = None
            if m:
                e = m.group(2)
                if re.match(r'^\$[0-9A-Fa-f]{1,2}$', e):
                    v = int(e[1:], 16)
                elif re.match(r'^\w+$', e) and e in connus:
                    v = connus[e]
            if v is not None and m.group(1) not in connus:
                connus[m.group(1)] = v
                pris.append(l)
            else:
                garde.append(l)
        if 'g_ev' in connus and 'g_et' in connus:
            self.zp = True
        # un « bxx *+n » du programme saute une instruction dont la taille
        # ne doit pas changer : 3 octets (*+5), 2 octets immédiats (*+4)
        for i in range(deb, fin - 1):
            m, o = op(L[i])
            if m in INV and o.startswith('*'):
                m1, o1 = op(L[i + 1])
                if o == '*+5' and m1 is not None and not any(
                        re.search(r'\b%s\b' % s, o1) for s in connus):
                    continue
                if o == '*+4' and m1 is not None and o1.startswith('#'):
                    continue
                raise Erreur('ligne %d : %s devant %s' % (i + 1, L[i].strip(), L[i + 1].strip()))
        self.L = garde[:deb] + pris + garde[deb:]
        self.compte('zp', len(pris))

    # ---- pile : push / opérande simple / pop ---------------------------
    def r_pile(self):
        L = self.L
        i = 0
        while i < self.fin_prog():
            if L[i] == ' jsr g_push':
                c = charge16(L, i + 1, 'g_ev')
                if c and L[i + 1 + c[0]] == ' jsr g_pop' \
                        and suite_libre(L, i + 2 + c[0]):
                    k = c[0]
                    # l'opérande de gauche vient-il d'être chargé ?
                    g = None
                    for n in (4, 3):
                        if i - n >= 0:
                            g = charge16(L, i - n, 'g_ev')
                            if g and g[0] == n:
                                break
                            g = None
                    del L[i + 1 + k]                    # jsr g_pop
                    if g:
                        for j in range(i - g[0], i):
                            L[j] = L[j].replace('g_ev', 'g_et')
                        del L[i]                        # jsr g_push
                    else:
                        L[i:i + 1] = [' lda g_ev', ' sta g_et', ' lda g_ev+1', ' sta g_et+1']
                    self.compte('pile')
                    continue
            i += 1

    # ---- detour : copie par g_ev en fin d'instruction ------------------
    def r_detour(self):
        L = self.L
        i = 0
        while i < self.fin_prog():
            c = charge16(L, i, 'g_ev')
            if c and c[0] == 4:
                j = i + 4
                if j + 1 < len(L) and L[j] == ' lda g_ev':
                    m, d = op(L[j + 1])
                    if m == 'sta' and 'g_ev' not in d:
                        if j + 3 < len(L) and L[j + 2] == ' lda g_ev+1':
                            m2, d2 = op(L[j + 3])
                            if m2 == 'sta' and 'g_ev' not in d2 and fin_instruction(L, j + 4):
                                L[i:j + 4] = [' lda ' + c[1], ' sta ' + d, ' lda ' + c[2], ' sta ' + d2]
                                self.compte('detour')
                                continue
                        elif fin_instruction(L, j + 2):
                            L[i:j + 2] = [' lda ' + c[1], ' sta ' + d]
                            self.compte('detour')
                            continue
            i += 1

    # ---- signe : comparaison signée avec 0 -----------------------------
    def r_signe(self):
        L = self.L
        i = 0
        while i + 6 < self.fin_prog():
            m0, x = op(L[i])
            m2, x1 = op(L[i + 2])
            m6, _ = op(L[i + 6])
            if m0 == 'lda' and not x.startswith('#') and L[i + 1] == ' cmp #$00' \
                    and m2 == 'lda' and x1 == x + '+1' and L[i + 3] == ' sbc #$00' \
                    and L[i + 4] == ' bvc *+4' and L[i + 5] == ' eor #$80' \
                    and m6 in ('bmi', 'bpl'):
                L[i:i + 6] = [' lda ' + x1]
                self.compte('signe')
            i += 1

    # ---- const : lda #n répété ------------------------------------------
    def r_const(self):
        L = self.L
        a = None
        i = 0
        while i < self.fin_prog():
            m, o = op(L[i])
            if m == 'lda' and imm(o) is not None:
                v = imm(o)
                if a == v:
                    # ce qui suit les sta ne doit pas lire les drapeaux
                    j = i + 1
                    while j < len(L) and op(L[j])[0] == 'sta':
                        j += 1
                    mj = op(L[j])[0] if j < len(L) else None
                    if j > i + 1 and not (mj and mj in INV):
                        del L[i]
                        self.compte('const')
                        continue
                a = v
            elif m != 'sta':
                a = None
            i += 1

    # ---- mul, add : constante dans g_et puis jsr ------------------------
    def r_arith(self):
        if not self.zp:
            return                      # « *+4 » suppose g_ev en page zéro
        L = self.L
        i = 0
        while i < self.fin_prog():
            c = charge16(L, i, 'g_et')
            if c:
                k = c[0]
                b, h = imm(c[1]), imm(c[2])
                j = i + k
                if b is not None and h is not None and j < len(L) and suite_libre(L, j + 1):
                    v = b | h << 8
                    r = None
                    if L[j] == ' jsr g_mul' and v in (2, 4):
                        r = [' asl g_ev', ' rol g_ev+1'] * (1 if v == 2 else 2)
                        cle = 'mul'
                    elif L[j] == ' jsr g_add':
                        cle = 'add'
                        if v == 0:
                            r = []
                        elif v == 1:
                            r = [' inc g_ev', ' bne *+4', ' inc g_ev+1']
                        elif v == 0xFF00:
                            r = [' dec g_ev+1']
                        elif h == 0:
                            r = [' clc', ' lda g_ev', ' adc #$%02X' % b, ' sta g_ev',
                                 ' bcc *+4', ' inc g_ev+1']
                        elif h == 0xFF:
                            r = [' sec', ' lda g_ev', ' sbc #$%02X' % (256 - b), ' sta g_ev',
                                 ' bcs *+4', ' dec g_ev+1']
                    if r is not None:
                        L[i:j + 1] = r
                        self.compte(cle)
                        continue
            i += 1

    # ---- saut : jmp jamais exécuté, WHILE au corps vide ------------------
    def r_saut(self):
        L = self.L
        # bxx *+5 / jmp E / (commentaires) / jmp T / E   ->   b!xx *+5 / jmp T / E
        i = 0
        while i + 1 < self.fin_prog():
            m, o = op(L[i])
            if m in INV and o == '*+5':
                m1, e = op(L[i + 1])
                j = i + 2
                while j < len(L) and est_rem(L[j]):
                    j += 1
                if m1 == 'jmp' and j + 1 < len(L) and op(L[j])[0] == 'jmp' and L[j + 1] == e:
                    L[i] = ' ' + INV[m] + ' *+5'
                    L[i + 1] = L[j]
                    del L[j]
                    self.compte('saut')
            i += 1
        # jmp derrière un rts ou un jmp, sans étiquette entre les deux
        i = 1
        while i < self.fin_prog():
            if op(L[i])[0] == 'jmp':
                j = i - 1
                while j >= 0 and est_rem(L[j]):
                    j -= 1
                k = j - 1
                while k >= 0 and est_rem(L[k]):
                    k -= 1
                if j >= 0 and op(L[j])[0] in ('rts', 'jmp') \
                        and not (k >= 0 and '*+' in (op(L[k])[1] or '')):
                    del L[i]
                    self.compte('saut')
                    continue
            i += 1

    # ---- morte : routines que plus rien n'appelle ------------------------
    def r_morte(self):
        encore = True
        while encore:
            encore = False
            for nom in MORTES:
                L = self.L
                d = next((i for i, l in enumerate(L) if re.match(r'^%s( |$)' % nom, l)), None)
                if d is None or d < self.fin_prog():
                    continue
                if any(re.search(r'\b%s\b' % nom, l) for i, l in enumerate(L)
                       if i != d and not est_rem(l)):
                    continue
                # fin de la routine : la ligne avant la prochaine étiquette
                # de colonne 1 hors d'un bloc .( .)
                f = d + 1
                prof = 0
                while f < len(L):
                    s = L[f].strip()
                    if s == '.(':
                        prof += 1
                    elif s == '.)':
                        prof -= 1
                    elif prof == 0 and not L[f].startswith(' '):
                        break
                    f += 1
                corps = [l for l in L[d:f] if l.strip() not in ('.(', '.)')]
                donnee = re.match(r'^\w+ \.(dsb|byt|word) ', L[d]) is not None and f == d + 1
                if not donnee:
                    # on n'y tombe pas d'en haut, on n'en sort pas par le bas
                    p = d - 1
                    while p >= 0 and (est_rem(L[p]) or L[p].strip() == '.)'):
                        p -= 1
                    if op(L[p])[0] not in ('rts', 'jmp'):
                        continue
                    dern = corps[-1].strip().split()
                    if not (('rts' in dern) or ('jmp' in dern)):
                        continue
                del L[d:f]
                self.compte('morte')
                encore = True

    # ---- court : bxx *+5 / jmp L -> b!xx L, à portée ----------------------
    def r_court(self, xa, inc):
        L = self.L
        cand = []
        for i in range(self.fin_prog() - 1):
            m, o = op(L[i])
            if m in INV and o == '*+5' and op(L[i + 1])[0] == 'jmp':
                cand.append(i)
        if not cand:
            return
        T = list(L)
        for n, i in reversed(list(enumerate(cand))):
            T.insert(i, 'ZQQ%d' % n)
        adr = assemble(xa, T, inc)[1]
        faits = []
        for n, i in enumerate(cand):
            c = op(L[i + 1])[1]
            if c not in adr:
                continue
            d = adr[c] - (adr['ZQQ%d' % n] + 2)
            if -128 <= d <= 127:
                faits.append(i)
        for i in reversed(faits):
            L[i:i + 2] = [' ' + INV[op(L[i])[0]] + ' ' + op(L[i + 1])[1]]
        self.compte('court', len(faits))


def assemble(xa, lignes, inc):
    """Assemble par xa : rend (octets, {étiquette: adresse})."""
    T = tempfile.mkdtemp()
    try:
        open(os.path.join(T, 'p.s'), 'w', encoding='latin-1').write('\n'.join(lignes) + '\n')
        r = subprocess.run([xa, '-I', inc, '-o', 'p.o', '-l', 'p.lab', 'p.s'], cwd=T,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if r.returncode != 0:
            raise Erreur('xa : ' + r.stdout.decode('latin-1').strip())
        adr = {}
        for l in open(os.path.join(T, 'p.lab'), encoding='latin-1'):
            p = l.replace(',', ' ').split()
            if len(p) >= 2:
                try:
                    adr[p[1]] = int(p[0], 16)
                except ValueError:
                    try:
                        adr[p[0]] = int(p[1], 16)
                    except ValueError:
                        pass
        return open(os.path.join(T, 'p.o'), 'rb').read(), adr
    finally:
        shutil.rmtree(T)


def optimise(texte, xa=None, inc='.'):
    """Rend (lignes optimisées, comptes par règle, octets avant, octets après)."""
    lignes = texte.replace('\x1a', '').replace('\r', '').split('\n')
    while lignes and lignes[-1] == '':
        lignes.pop()
    if any(l.startswith('#lib') for l in lignes):
        raise Erreur("source terminé par #lib : traduire sans GRX.LIB à côté")
    avant = len(assemble(xa, lignes, inc)[0]) if xa else None
    o = Opt(list(lignes))
    o.r_zp()
    o.r_pile()
    o.r_detour()
    o.r_signe()
    o.r_arith()
    o.r_const()
    o.r_saut()
    o.r_morte()
    apres = None
    if xa:
        o.r_court(xa, inc)
        apres = len(assemble(xa, o.L, inc)[0])
    return o.L, o.n, avant, apres


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('-')]
    if len(a) != 2:
        print(__doc__)
        sys.exit(2)
    xa = None if '-n' in sys.argv else trouve_xa()
    if '-n' not in sys.argv and not xa:
        print("grxopt : xa introuvable ($XA, tools/xa, PATH) ; -n pour s'en passer")
        sys.exit(1)
    brut = open(a[0], 'rb').read().decode('latin-1')
    try:
        L, n, avant, apres = optimise(brut, xa, os.path.dirname(os.path.abspath(a[0])))
    except Erreur as e:
        print('grxopt : %s' % e)
        sys.exit(1)
    fin = '\r\n' if '\r\n' in brut else '\n'
    open(a[1], 'w', encoding='latin-1', newline='').write(fin.join(L) + fin)
    if '-q' not in sys.argv:
        print(' '.join('%s %d' % (k, v) for k, v in n.items()))
        if avant is not None:
            print('%s : %d -> %d octets (-%d, %.1f %%)' % (os.path.basename(a[1]), avant, apres,
                                                         avant - apres, 100.0 * (avant - apres) / avant))


if __name__ == '__main__':
    main()
