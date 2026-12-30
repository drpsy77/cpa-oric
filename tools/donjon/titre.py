#!/usr/bin/env python3
"""Image provisoire de l'écran titre du donjon : files/donjon/titre.hiz.

  titre.py SORTIE.HIZ [APERCU.png]

Lignes 0 à 163 : le titre, la porte et ses deux torches ; en dessous, DONJON
écrit le menu. La première colonne d'octets porte la couleur de chaque ligne ;
les colonnes 9 et 30 la changent autour de la porte. Module Pillow."""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lzhir

L, H = 240, 200
ROUGE, VERT, JAUNE, BLEU, CYAN, BLANC = 1, 2, 3, 4, 6, 7
random.seed(7)

# Lettres à la plume large (gothique) : chemins suivis par un bec incliné
LETTRES = {
    "D": [[(3, 5), (17, 4), (27, 12), (27, 33), (16, 44), (4, 44)], [(8, 5), (8, 43)]],
    "O": [[(16, 3), (5, 11), (5, 35), (16, 45)], [(16, 3), (27, 11), (27, 35), (16, 45)]],
    "N": [[(2, 7), (6, 4), (6, 42), (10, 45)], [(7, 13), (18, 4), (26, 10), (26, 40), (31, 45)]],
    "J": [[(8, 6), (14, 4), (25, 6), (25, 37), (16, 45), (8, 40)]],
}


def lettre(d, c, x0, y0):
    bx, by = 4.2, -3.4                      # demi-bec
    for ch in LETTRES[c]:
        for (xa, ya), (xb, yb) in zip(ch, ch[1:]):
            n = int(4 * math.hypot(xb - xa, yb - ya))
            for i in range(n + 1):
                x, y = x0 + xa + (xb - xa) * i / n, y0 + ya + (yb - ya) * i / n
                d.line([x - bx, y - by, x + bx, y + by], fill=1, width=2)


def torche(d, cx, y):
    flamme = [(0, -26), (4, -17), (8, -9), (7, -2), (3, 2), (-3, 2), (-7, -2), (-7, -8), (-3, -13)]
    d.polygon([(cx + a, y + b) for a, b in flamme], fill=1)
    d.polygon([(cx + a, y + b) for a, b in [(0, -11), (3, -4), (0, 0), (-3, -4)]], fill=0)
    d.rectangle([cx - 7, y + 4, cx + 7, y + 7], fill=1)
    d.polygon([(cx - 5, y + 9), (cx + 5, y + 9), (cx + 2, y + 34), (cx - 2, y + 34)], fill=1)
    for _ in range(90):                     # lueur
        a, r = random.random() * 2 * math.pi, 13 + 13 * random.random() ** 1.5
        d.point([cx + r * math.cos(a), y - 9 + r * math.sin(a) * 1.1], fill=1)


def porte(d, cx, haut, bas):
    re, ri = 54, 38
    yc = haut + re
    d.pieslice([cx - re, yc - re, cx + re, yc + re], 180, 360, fill=1)
    d.rectangle([cx - re, yc, cx + re, bas], fill=1)
    for k in range(1, 9):                   # joints des claveaux
        a = math.pi * k / 9
        d.line([cx - ri * math.cos(a), yc - ri * math.sin(a),
                cx - re * math.cos(a), yc - re * math.sin(a)], fill=0, width=2)
    for i, y in enumerate(range(yc, bas, 13)):
        d.line([cx - re, y, cx + re, y], fill=0, width=2)
    for _ in range(260):                    # grain de la pierre
        d.point([cx + random.randint(-re, re), random.randint(haut, bas)], fill=0)
    d.pieslice([cx - ri, yc - ri, cx + ri, yc + ri], 180, 360, fill=0)
    d.rectangle([cx - ri, yc, cx + ri, bas], fill=0)
    y, demi, h = bas, ri - 2, 9             # marches qui descendent dans le noir
    while h > 2:
        d.rectangle([cx - demi, y - h + 2, cx + demi, y - h + 3], fill=1)
        for x in range(int(cx - demi), int(cx + demi), int(11 - h)):
            d.point([x, y - h + 5], fill=1)
        y, demi, h = y - h, demi - 5, h - 1.5
    for s in (-1, 1):                       # les yeux du dragon
        d.polygon([(cx + s * 4, yc + 5), (cx + s * 15, yc - 2), (cx + s * 13, yc + 5), (cx + s * 7, yc + 8)], fill=1)
        d.line([cx + s * 10, yc - 1, cx + s * 10, yc + 7], fill=0)


im = Image.new("1", (L, H))
d = ImageDraw.Draw(im)
for i, c in enumerate("DONJON"):
    lettre(d, c, 14 + 37 * i, 4)
porte(d, 122, 58, 163)
torche(d, 34, 104)
torche(d, 208, 104)

b = bytearray(64 for _ in range(L // 6 * H))
for y in range(H):
    for c in range(40):
        for k in range(6):
            if im.getpixel((6 * c + k, y)):
                b[40 * y + c] |= 32 >> k


def attribut(c, y, v):
    b[40 * y + c] = v


for y in range(H):
    if y < 56:
        attribut(0, y, JAUNE if y < 26 or y < 34 and y % 2 else ROUGE)
        continue
    t = ROUGE if y < 88 else JAUNE if y < 107 else CYAN
    attribut(0, y, t if y < 164 else BLANC)
    if y < 164:
        attribut(9, y, BLANC)
        attribut(31, y, t)
        if 108 <= y <= 121:                 # les yeux, en rouge, dans le noir
            attribut(15, y, ROUGE)
            attribut(25, y, BLANC)

if __name__ == "__main__":
    b = bytes(b)
    open(sys.argv[1], "wb").write(lzhir.compress(b))
    if len(sys.argv) > 2:
        RVB = [(255 * (c & 1), 255 * (c >> 1 & 1), 255 * (c >> 2)) for c in range(8)]
        ap = Image.new("RGB", (L, H))
        for y in range(H):
            encre = 7
            for c in range(40):
                v = b[40 * y + c]
                if v < 8:
                    encre = v
                elif v & 64:
                    for k in range(6):
                        if v & (32 >> k):
                            ap.putpixel((6 * c + k, y), RVB[encre])
        ap.resize((3 * L, 3 * H), 0).save(sys.argv[2])
