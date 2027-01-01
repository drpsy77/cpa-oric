#!/usr/bin/env python3
"""Version anglaise du donjon (docs/donjon.md, § 10) : écrit dans DOSSIER les
fichiers de files/donjon/ sous leurs noms anglais, programmes traduits
d'après files/donjon/en/textes.txt (format en tête de ce fichier).
  donjon_en.py DOSSIER
Arrêt (code 1) : texte sans traduction, traduction inutile, texte trop long."""
import os, re, sys

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'files', 'donjon')
CHAINE = r'"[^"]*"'
ENTREE = re.compile(r'(%s)(?: @(\d+))? > (%s)(?: @(\d+))?$' % (CHAINE, CHAINE))
TYPE = {'LOAD': 'TXT', 'SAVE': 'TXT', 'BLOAD': 'DAT', 'BSAVE': 'DAT', 'GLOAD': 'HIR', 'GSAVE': 'HIR'}


def lis(nom):
    return open(os.path.join(SRC, nom), encoding='utf-8').read().splitlines()


def table():
    t, s = {}, None
    for n, l in enumerate(lis('en/textes.txt'), 1):
        if not l.strip() or l.startswith('#'):
            continue
        if re.fullmatch(r'\[\w+\]', l):
            s = t.setdefault(l[1:-1], {})
            continue
        m = ENTREE.match(l)
        if m:
            k, v = (m[1], m[2] and int(m[2])), (m[3], m[4] and int(m[4]))
        elif l.count(' > ') == 1 and s is not None:
            k, v = l.split(' > ')
        else:
            sys.exit('textes.txt, ligne %d : illisible' % n)
        if k in s:
            sys.exit('textes.txt, ligne %d : en double' % n)
        s[k] = v
    return t


def separe(l):
    """code et commentaire d'une ligne"""
    m = re.match(r'((?:"[^"]*"|[^";])*)(.*)$', l)
    return m[1], m[2]


def fichiers(l, noms):
    """noms de fichiers : NOM.EXT partout, NOM seul après une commande"""
    l = re.sub(r'\b[A-Z]+\.[A-Z]{3}\b', lambda m: noms.get(m[0], m[0]), l)

    def seul(m):
        n = noms.get(m[3] + '.' + TYPE[m[2]])
        return m[1] + (n.split('.')[0] if n else m[3])
    return re.sub(r'^(\s*([BG]?LOAD|[BG]?SAVE)(?: \w\$?(?= \w))? )(\w+)(?=\s|$)', seul, l)


def largeur(code, larg):
    """colonnes prises par un PRINT, au pire : noms les plus longs, nombres de 3 chiffres"""
    n = 0
    for m in re.finditer(r'(%s)|((?:[^\s"()]|\((?:[^()"]|\([^()]*\))*\))+)' % CHAINE, code.split(None, 1)[1]):
        if m[1]:
            n += len(m[1]) - 2
        else:
            n += larg.get(m[2][:2], 3)
    return n


def programme(nom, t, noms, larg):
    err, vus, out, col = [], set(), [], None
    for n, l in enumerate(lis(nom + '.grx'), 1):
        code, com = separe(l)
        nu = code.strip()
        if nu in t:
            code = code.replace(nu, t[nu])
            vus.add(nu)

        def texte(m):
            x = col and int(col[1])
            for k in ((m[0], x), (m[0], None)):
                if k in t:
                    vus.add(k)
                    en, c = t[k]
                    if c is not None:
                        if not col:
                            err.append('%d : pas de LOCATE avant %s' % (n, m[0]))
                        else:
                            out[-1] = re.sub(r'(LOCATE )\d+', r'\g<1>%d' % c, out[-1])
                    return en
            if re.search('[A-Za-z]', m[0]):
                err.append('%d : sans traduction : %s' % (n, m[0]))
            return m[0]
        if not nu.startswith('TILESET'):
            code = re.sub(CHAINE, texte, code)
        mc = out and re.match(r'\s*LOCATE (\d+) ', out[-1])
        if re.match(r'\s*(PRINT|ECHO) ', code):
            w = (int(mc[1]) if mc else 2) + largeur(code, larg)
            if w > 40:
                err.append('%d : %d colonnes : %s' % (n, w, code.strip()))
        m = re.match(r'\s*A\$ = "(.*)"', code)
        if m and len(m[1]) > 39:
            err.append('%d : plus de 39 caractères : %s' % (n, m[1]))
        out.append(fichiers(code + com, noms))
        col = re.match(r'\s*LOCATE (\d+) ', code)
    err += ['traduction inutile : %s' % (k if isinstance(k, str) else k[0]) for k in t if k not in vus]
    return out, ['%s.grx, %s' % (nom, e) for e in err]


def main():
    dest = sys.argv[1]
    t = table()
    noms = t.pop('fichiers')
    larg, err = {}, []
    for v, f, nb, lmax in (('N$', 'monnames.txt', 10, 16), ('O$', 'items.txt', 14, 12)):
        L = lis('en/' + f)
        larg[v] = max(map(len, L))
        if len(L) != nb or larg[v] > lmax:
            err.append('%s : %d lignes, %d caractères' % (f, len(L), larg[v]))
        if f == 'monnames.txt' and not all(x.startswith('the ') for x in L):
            err.append(f + ' : « the » manque (DFIN le retire)')
    sortie = {}
    for f in sorted(os.listdir(SRC)):
        p = os.path.join(SRC, f)
        if os.path.isdir(p):
            continue
        b, e = f.split('.')
        en = noms.get(f.upper(), f.upper())
        if e == 'grx':
            L, er = programme(b, t.pop(b, {}), noms, larg)
            err += er
            sortie[en] = ''.join(x + '\r\n' for x in L).encode('ascii')
        elif os.path.exists(os.path.join(SRC, 'en', en.lower())):
            sortie[en] = ''.join(x + '\r\n' for x in lis('en/' + en.lower())).encode('ascii')
        elif e in ('txt', 'bat'):
            sortie[en] = ''.join(x + '\r\n' for x in lis(f)).encode('ascii')
        else:
            sortie[en] = open(p, 'rb').read()
    err += ['section inconnue : ' + k for k in t]
    if err:
        sys.exit('\n'.join(err))
    for n, d in sortie.items():
        open(os.path.join(dest, n), 'wb').write(d)


main()
