#!/usr/bin/env python3
"""Exécute un .COM de CP/A dans un 6502 simulé (py65), avec un BDOS
minimal sur un dossier du PC. Pour tester ASM.COM hors de l'émulateur.
  run_com.py DOSSIER PROG.COM [ARGS]
Variables :
  INPUT=l1|l2   lignes lues par la fonction 10
  KEYS=27,65    touches rendues par CONST et CONIN du BIOS, dans l'ordre
                (ensuite : CONST 0, CONIN 13)
                (MENUBAR du BIOS : accepté, sans effet ; LOGO.COM tourne)
  TENUE=1       après chaque CONIN, CONST rend 0 une fois : un INKEY de GRAPHER
                (qui vide le tampon) ne prend qu'une touche de KEYS
  Fonction 115 : une image SPLIT (240 x 128, $A000) est tenue en mémoire
                (CLS, MODE, PEN, PLOT, LINE, BOX, FBOX ; le reste ignoré) :
                à lire dans DUMP
  DUMP=fichier  mémoire (64 Ko) écrite à la fin
  SCREEN=1      écran texte ($BB80, 40 x 28) affiché à la fin, lignes non
                vides seulement : attribut 16 « . », autre code 0-31 « ^ »,
                caractère inversé (128 et plus) « * »
  FONT=1        police factice (octets calculés d'après l'adresse) dans
                les deux jeux de caractères, codes 32-127 ($B500, $B900)
  CHARS=91,s80  dessins de ces caractères affichés à la fin (s : jeu
                secondaire, $B800)
  PROF=adr      chronomètre la routine à cette adresse (hexa) : cycle de
                départ et durée de chaque appel, écrits dans PROF_OUT
                (défaut : prof.txt)
  HORLOGE=0     le compteur 50 Hz avance d'un cran à chaque lecture
                (lda $021B) au lieu de suivre les cycles ; FINTOUCHES=n : fin au n-ième appel
                de CONST ou CONIN du BIOS (pour comparer deux versions d'un
                programme au même point, tools/test_grxopt.py)
  TICKS=n       valeur de départ du compteur 50 Hz (graine de RND)
  SON=1         son : l'interruption du timer 1 est prise toutes les 20 000
                cycles par le vecteur $0206, et les registres de l'AY écrits
                par le VIA sont relevés ; à la fin, la suite des états
                différents (« ay n p p p bruit melangeur v v v env »), puis
                si le vecteur est rendu ; REMOTE=1 : la fonction 117 dit la
                console à distance active
Le compteur 50 Hz ($021B) avance toutes les 20 000 cycles (sans le coût
de l'interruption)."""
import sys, os
# py65 installé par tools/setup_linux.sh dans tools/pylib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pylib'))
from py65.devices.mpu6502 import MPU
from py65.memory import ObservableMemory

def main():
    d, prog = sys.argv[1], sys.argv[2]
    args = ' '.join(sys.argv[3:]).upper()
    mem = bytearray(65536)
    code = open(os.path.join(d, prog), 'rb').read()
    mem[0x500:0x500+len(code)] = code
    mem[0x20C] = 0x00; mem[0x20D] = 0xB4
    mem[0x200:0x203] = bytes([0x4C, 0xF0, 0xFF])     # WBOOT -> $FFF0 : fin
    mem[0x206:0x209] = bytes([0x4C, 0xF3, 0xFF])     # IRQ/BRK -> $FFF3 : fin
    mem[0xFFFE] = 0x06; mem[0xFFFF] = 0x02
    mem[0x210] = 2                                   # CON_CURX
    t = int(os.environ.get('TICKS', '0'))
    mem[0x21B] = t & 255; mem[0x21C] = (t >> 8) & 255
    lines = [l for l in os.environ.get('INPUT', '').split('|')]
    keys = [int(k) for k in os.environ.get('KEYS', '').split(',') if k]
    def setfcb(a, name):
        mem[a:a+36] = bytes(36)
        n, _, e = name.partition('.')
        if '*' in n: n = n[:n.index('*')].ljust(8, '?')      # jokers, comme le CCP
        if '*' in e: e = e[:e.index('*')].ljust(3, '?')
        mem[a+1:a+9] = n.ljust(8)[:8].encode(); mem[a+9:a+12] = e.ljust(3)[:3].encode()
    words = args.split()
    setfcb(0x45C, words[0] if words else '')
    f1 = bytes(mem[0x45C:0x46C])        # FCB2 : 16 octets, comme le CCP (vide : espaces)
    setfcb(0x46C, words[1] if len(words) > 1 else ''); mem[0x47C:0x480] = bytes(4); mem[0x45C:0x46C] = f1
    mem[0x480] = len(args); mem[0x481:0x481+len(args)] = args.encode()
    # ligne de commande d'origine ($F670, ORIG_LINE) : programme et paramètres
    orig = (os.path.splitext(os.path.basename(prog))[0] + ' ' + ' '.join(sys.argv[3:])).encode()
    mem[0xF670:0xF670+len(orig)+1] = orig + b'\0'
    if os.environ.get('FONT'):
        for a in list(range(0xB500, 0xB800)) + list(range(0xB900, 0xBB80)):
            mem[a] = (a * 37 + (a >> 8)) & 0x3F
    m = MPU(memory=mem)
    m.pc = 0x500; m.sp = 0xFD
    mem[0x1FE] = 0xFF; mem[0x1FF] = 0x01  # rts -> $0200
    files = {}   # fcb addr -> [name, data, pos, write]
    dma = 0x480
    out = []
    def fname(a):
        n = bytes(c & 127 for c in mem[a+1:a+9]).decode().strip()
        e = bytes(c & 127 for c in mem[a+9:a+12]).decode().strip()
        return os.path.join(d, n + ('.' + e if e else ''))
    def lookup(p):
        for f in os.listdir(d):
            if f.upper() == os.path.basename(p).upper(): return os.path.join(d, f)
        return None
    gpen = [1]
    def gpix(x, y):
        if not (0 <= x < 240 and 0 <= y < 128): return
        i = 0xA000 + 40 * y + x // 6; b = mem[i]
        if b & 0x40 == 0: return
        k = 0x20 >> (x % 6)
        mem[i] = (b & ~k) if gpen[0] == 0 else (b | k) if gpen[0] == 1 else (b ^ k)
    def gline(x1, y1, x2, y2):
        dx, dy = abs(x2 - x1), abs(y2 - y1); sx = 1 if x2 > x1 else -1; sy = 1 if y2 > y1 else -1
        e = dx - dy
        while True:
            gpix(x1, y1)
            if x1 == x2 and y1 == y2: break
            e2 = 2 * e
            if e2 > -dy: e -= dy; x1 += sx
            if e2 < dx: e += dx; y1 += sy
    def gfx(a):
        op, p = mem[a], mem[a+1:a+6]
        if op == 0 or (op == 10 and p[0] == 1):      # CLS, MODE SPLIT : image vide
            mem[0xA000:0xA000+40*128] = b'\x40' * (40 * 128)
        elif op == 1: gpen[0] = p[0]
        elif op == 2: gpix(p[0], p[1])
        elif op == 3: gline(p[0], p[1], p[2], p[3])
        elif op in (4, 5):
            xa, xb = sorted((p[0], p[2])); ya, yb = sorted((p[1], p[3]))
            if op == 5:
                for y in range(ya, yb + 1): gline(xa, y, xb, y)
            else:
                gline(xa, ya, xb, ya); gline(xa, yb, xb, yb); gline(xa, ya, xa, yb); gline(xb, ya, xb, yb)
    found = []                          # noms rendus par les fonctions 17 et 18
    def search(a):                      # fichiers du dossier qui répondent au FCB
        pat = bytes(mem[a+1:a+12]); res = []
        for f in sorted(os.listdir(d)):
            n, _, e = f.upper().partition('.')
            if len(n) > 8 or len(e) > 3 or not os.path.isfile(os.path.join(d, f)): continue
            k = (n.ljust(8) + e.ljust(3)).encode()
            if all(p in (63, c) for p, c in zip(pat, k)): res.append(k)
        return res
    def entry():                        # entrée de répertoire suivante dans le DMA
        if not found: return 0xFF
        mem[dma:dma+32] = bytes([0]) + found.pop(0) + bytes(20)
        return 0
    son = bool(os.environ.get('SON'))
    ay, sel, pcr, etats = [0] * 16, 0, 0, []
    mem[0x30D] = 0x40 if son else 0             # IFR : timer 1
    steps = 0
    prof = int(os.environ['PROF'], 16) if os.environ.get('PROF') else None
    calls = []
    pstart = None
    lastpc = 0
    irq = False
    nexttick = 20000
    horloge = os.environ.get('HORLOGE', '1') != '0'
    fintouches = int(os.environ.get('FINTOUCHES', '0'))
    ntouches = 0
    tenue, creux = bool(os.environ.get('TENUE')), False
    while True:
        if m.processorCycles >= nexttick:
            nexttick += 20000
            if not horloge: nexttick = 1 << 62
            t = (mem[0x21B] | mem[0x21C] << 8) + 1
            mem[0x21B] = t & 255; mem[0x21C] = (t >> 8) & 255
            if son: irq = True
        if irq and not m.p & 0x04:              # interruption permise
            irq = False
            e = (ay[0] | ay[1] << 8, ay[2] | ay[3] << 8, ay[4] | ay[5] << 8, ay[6],
                 ay[7] & 63, ay[8], ay[9], ay[10], ay[11] | ay[12] << 8, ay[13])
            if not etats or etats[-1] != e: etats.append(e)
            m.stPushWord(m.pc); m.stPush((m.p & 0xEF) | 0x20)
            m.p |= 0x04; m.pc = 0x206
        pc = m.pc
        if not horloge and mem[pc] == 0xAD and mem[pc+1] == 0x1B and mem[pc+2] == 0x02:
            t = (mem[0x21B] | mem[0x21C] << 8) + 1
            mem[0x21B] = t & 255; mem[0x21C] = (t >> 8) & 255
        if prof is not None:
            if pc == prof and pstart is None:
                pstart = (m.processorCycles, m.sp)
            if pstart is not None and m.sp == (pstart[1] + 2) & 255 and mem[lastpc] == 0x60:
                calls.append((pstart[0], m.processorCycles - pstart[0])); pstart = None
        if pc == 0xFFF0: break
        if pc == 0xFFF3 and son and not mem[0x101 + m.sp] & 0x10:    # le système : RTI
            m.p = m.stPop(); m.pc = m.stPopWord()
            continue
        if pc == 0xFFF3: print('\n*BRK* non intercepté'); break
        if fintouches and pc in (0xC006, 0xC009):
            ntouches += 1
            if ntouches >= fintouches: print('[fin des touches]'); break
        if pc in (0x203, 0xC006, 0xC009, 0xC00C, 0xC02D):
            a = m.a
            if pc == 0xC00C: out.append(chr(a))
            elif pc == 0xC02D: pass             # MENUBAR : rien
            elif pc in (0xC006, 0xC009):       # CONST, CONIN : drapeaux N et Z
                if pc == 0xC006:                # comme le BIOS
                    m.a = 0xFF if keys and not creux else 0
                    creux = False
                else:
                    m.a = keys.pop(0) if keys else 13
                    creux = tenue
                m.p = (m.p & ~0x82) | (0x80 if m.a & 0x80 else 0) | (0 if m.a else 0x02)
            else:
                x = m.x; adr = a | (m.y << 8); m.a = 0
                if x == 2: out.append(chr(a))
                elif x == 9:
                    while mem[adr] != 0x24: out.append(chr(mem[adr])); adr += 1
                elif x == 26: dma = adr
                elif x == 24: m.a = 0     # lecteurs lus : aucun autre
                elif x == 10:
                    if not lines or (len(lines) == 1 and lines[0] == ''): print('\n[fin des entrées]'); break
                    l = lines.pop(0)[:mem[adr]]
                    out.append(l + '\n')
                    mem[adr+1] = len(l); mem[adr+2:adr+2+len(l)] = l.encode()
                elif x == 15:
                    p = lookup(fname(adr))
                    if p: files[adr] = [p, open(p,'rb').read(), 0, None]
                    else: m.a = 0xFF
                elif x == 19:
                    p = lookup(fname(adr))
                    if p: os.remove(p)
                elif x == 22:
                    files[adr] = [fname(adr), b'', 0, bytearray()]
                elif x == 17: found[:] = search(adr); m.a = entry()
                elif x == 18: m.a = entry()
                elif x == 30: pass  # attributs : rien
                elif x == 23:       # renommage : ancien nom en FCB, nouveau en FCB+16
                    p = lookup(fname(adr))
                    if p: os.replace(p, fname(adr + 16))
                    else: m.a = 0xFF
                elif x == 20:
                    f = files[adr]; blk = f[1][f[2]:f[2]+128]
                    if not blk: m.a = 1
                    else:
                        blk = blk + b'\x1a' * (128 - len(blk))
                        mem[dma:dma+128] = blk; f[2] += 128
                elif x == 21:
                    files[adr][3] += mem[dma:dma+128]
                elif x == 35:       # taille en enregistrements -> R0-R2
                    n = (len(files[adr][1]) + 127) // 128
                    mem[adr+33] = n & 255; mem[adr+34] = n >> 8; mem[adr+35] = 0
                elif x == 33:       # lecture directe de l'enregistrement R0-R1
                    f = files[adr]; r = mem[adr+33] | mem[adr+34] << 8
                    blk = f[1][r*128:r*128+128]
                    if not blk: m.a = 6
                    else: mem[dma:dma+128] = blk + b'\x1a' * (128 - len(blk))
                elif x == 16:
                    f = files.get(adr)
                    if f and f[3] is not None: open(f[0], 'wb').write(f[3])
                elif x == 47:       # CHAIN : la ligne est affichée, puis fin
                    l = bytes(mem[adr:mem.index(0, adr)]).decode()
                    out.append('[CHAIN %s]\n' % l)
                    break
                elif x == 115:  # graphisme : image SPLIT tenue en mémoire
                    gfx(adr)    #   (CLS, MODE, PEN, PLOT, LINE, BOX, FBOX)
                elif x == 117:  # console à distance : état
                    m.a = 2 if os.environ.get('REMOTE') else 0xFF
                elif x == 116:
                    pass        # son : rien
                elif x == 25:
                    m.a = 0     # lecteur courant : A:
                else:
                    print('BDOS ?', x); break
                m.p = (m.p & ~0x82) | (0x80 if m.a & 0x80 else 0) | (0 if m.a else 0x02)  # N, Z
            # rts
            lo = mem[0x100 + ((m.sp + 1) & 255)]; hi = mem[0x100 + ((m.sp + 2) & 255)]
            m.sp = (m.sp + 2) & 255; m.pc = ((hi << 8) | lo) + 1
            continue
        lastpc = m.pc
        m.step(); steps += 1
        if son and mem[0x30C] != pcr:           # AY : registre, puis valeur
            pcr = mem[0x30C]
            if pcr == 0xFF: sel = mem[0x30F] & 15
            elif pcr == 0xFD: ay[sel] = mem[0x30F]
        if steps > int(os.environ.get("MAXSTEPS", "400000000")): print("trop long PC=%04X" % m.pc); break
    if os.environ.get('SCREEN'):
        out.append('\n[ecran]\n')
        for r in range(28):
            row = mem[0xBB80 + 40 * r:0xBB80 + 40 * r + 40]
            t = ''.join('.' if c == 16 else '^' if c < 32 else '*' if c >= 128 else chr(c) for c in row)
            if t.strip('.') != '': out.append('%2d|%s|\n' % (r, t))
    if os.environ.get('CHARS'):
        for c in os.environ['CHARS'].split(','):
            b = 0xB800 if c.startswith('s') else 0xB400
            a = b + 8 * int(c.lstrip('s'))
            out.append('[car %s] %s\n' % (c, ' '.join('%02X' % x for x in mem[a:a+8])))
    if son:
        for e in etats: out.append('ay %d %d %d b%d m%02X v%d %d %d e%d %d\n' % e)
        out.append('fin : v%d %d %d, IRQ %s\n' % (ay[8], ay[9], ay[10],
                   'rendue' if bytes(mem[0x206:0x209]) == b'\x4C\xF3\xFF' else 'GARDEE'))
    if os.environ.get('DUMP'):
        open(os.environ['DUMP'], 'wb').write(bytes(mem))
    if prof is not None:
        open(os.environ.get('PROF_OUT', 'prof.txt'), 'w').write(''.join('%d %d\n' % c for c in calls))
    sys.stdout.write(''.join(out).replace('\r', ''))
    print('[%d instructions]' % steps)
main()
