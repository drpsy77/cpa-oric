# Le donjon : rogue-like en GRAPHER

Le jeu qui montre ce que CP/A et GRAPHER savent faire (`docs/suite.md`). Sources et données :
`files/donjon/`. En cours d'écriture : on tire les étages, on
les explore, on combat les monstres et on descend ; pas encore d'objets à l'écran.

## 1. Programmes

| Programme | Rôle | Passe la main (`RUN`) à | État |
|---|---|---|---|
| `DONJON` | écran titre, nouvelle partie ou reprise | `DETAGE` ou `DJEU` | à écrire |
| `DETAGE` | tire un étage, le peuple, l'enregistre | `DJEU` (`DPLAN` si `E(16)` = 1) | fait |
| `DJEU` | le jeu | `DETAGE` (escalier) ou `DFIN` | exploration, monstres et combats |
| `DFIN` | mort ou victoire, meilleurs scores | `DONJON` | à écrire |
| `DPLAN` | outil : le plan entier d'un étage en HIRES | `DETAGE` | fait |

`tools/donjon.sh` traduit les programmes et fabrique `build/cpa-donjon.dsk` (CP/A, `.COM`,
`.GRX`, données). `DJEU` lance ou reprend la partie (il appelle `DETAGE` s'il n'y a pas
d'étage prêt). `DPLAN` affiche le plan de l'étage en cours (il dévoile tout) : héros en disque plein,
monstres en croix, objets en petits carrés, escalier en triangle, Amulette en cercle ; ESPACE :
un autre tirage, flèches haut et bas : un autre étage (la partie en cours est remplacée),
Q : fin.

Le jeu est fait pour être traduit : en interprété, `DETAGE` marche aussi, mais met une à deux
minutes (moins de 8 s traduit, chargement et écritures compris).

## 2. Règles décidées

- Tour par tour ; avancer sur un monstre l'attaque.
- 8 étages, on descend sans remonter ; la partie est gagnée en prenant l'Amulette, au
  dernier, gardée par le dragon.
- On ne voit que ce qu'on a exploré.
- Une arme et une armure (la meilleure est gardée), des potions, de l'or ; l'expérience
  augmente la vie et la force.
- Mort définitive : la sauvegarde sert à s'arrêter et à reprendre.

## 3. Étage : `NIVEAU.DAT`

`C$(48,32)` : un caractère par tuile, plus 128 tant que le héros ne l'a pas vue. Un octet
absent de la liste de `TILESET` s'affiche comme la tuile 0 : ce qui n'a pas été vu reste noir
sans rien faire de plus.

| Caractère | Tuile |
|---|---|
| espace | roche |
| `#` | mur |
| `.` | sol d'une salle |
| `:` | couloir |
| `+` | porte |
| `>` | escalier |

Tirage : neuf cases de 16 × 10 tuiles (3 × 3). Une promenade au hasard relie chaque case neuve à
la précédente, donc tout est accessible ; puis chaque autre lien est ajouté une fois sur
quatre. Trois cases au plus deviennent de simples croisements : 6 à 9 salles, de 4 × 3 à
12 × 6 tuiles.

## 4. Partie : `PARTIE.DAT`

`E(6,38)`, entiers. Un seul fichier pour la partie, les monstres et les objets : chaque fichier
écrit coûte plus d'une seconde.

| Élément | Contenu |
|---|---|
| `E(0)` | 0 pas de partie, 1 étage à tirer, 2 étage prêt, 3 mort (0 ou 3 : `DETAGE` commence une partie neuve) |
| `E(1)` | étage, 1 à 8 |
| `E(2)`, `E(3)` | vie, vie au plus |
| `E(4)` | force |
| `E(5)`, `E(6)`, `E(7)` | or, expérience, niveau |
| `E(8)`, `E(9)`, `E(10)` | arme, armure, potions |
| `E(11)`, `E(12)` | tuile du héros |
| `E(13)`, `E(14)` | nombre de monstres, d'objets |
| `E(15)` | tours joués |
| `E(16)` | 1 : `DETAGE` revient à `DPLAN` |
| `E(0..3,6+i)` | monstre i (16 au plus) : genre (ligne de `MONSTRES.TXT`, à partir de 0), colonne, ligne, vie (0 : mort) |
| `E(4,6+i)` | 1 : le monstre i est réveillé |
| `E(0..3,22+i)` | objet i (16 au plus) : genre (1 or, 2 potion, 3 arme, 4 armure, 5 Amulette), colonne, ligne, valeur |

## 5. Monstres : `MONSTRES.TXT`

Une ligne par monstre, modifiable dans EDIT : premier étage, dernier étage, vie, attaque,
défense, expérience, allure (0 normale, 1 volette au hasard, 2 lent : un tour sur deux,
3 rapide : deux fois par tour). Noms : `MONNOMS.TXT`, même ordre, 16 caractères au plus. Dans l'ordre : rat, chauve-souris, gobelin, squelette, orque, zombie, loup,
spectre, troll, dragon (étage 9 : jamais tiré, `DETAGE` le place près de l'Amulette). Il faut au
moins un monstre possible à chaque étage de 1 à 8. Valeurs de départ, à régler en jouant.

## 6. `DJEU`

- Écran (LORES) : ligne 0, étage, vie, or ; lignes 1 à 24, 19 × 12 tuiles de 2 × 2 caractères,
  le héros au milieu ; ligne 25, ce qu'il fait et ce qu'il y a sous ses pieds ; ligne 26, les
  coups reçus ; ligne 27, les touches.
- Touches : flèches ; `E` descend, sur l'escalier ; `S` enregistre et quitte.
- Découverte (`VOIR`) : les huit tuiles autour du héros ; la salle entière, murs compris, dès
  sa porte. Environ 0,15 s pour une salle.
- Rythme : un appui, un pas ; touche tenue, un pas tous les 6/50 s après un délai de 14/50 s.
  `INKEY` ne garde que la dernière touche : `TOUCHE` l'interroge pendant le pas, pour ne pas
  perdre une frappe rapide (sans cela, une touche refrappée pendant la découverte d'une salle
  passait pour une touche tenue).
- Dessins, provisoires, à refaire dans EDSPRITE (genre 1, 2 × 2 cases) ; leur source en texte
  est dans `tools/donjon/` (`tools/mkspr.py`). `DTUILES.SPR` : roche, mur, sol, couloir,
  porte, escalier, héros vers la droite, vers la gauche ; `DMONST.SPR` : les dix monstres, dans
  l'ordre de `MONSTRES.TXT`.
- Héros et monstres sont des **tuiles**, posées dans la carte le temps du `TMAP`, pas des
  sprites : tout se dessine d'un coup, sans clignotement (un sprite est à retirer avant
  chaque `TMAP`). Codes du jeu secondaire : 32-63 décor et héros, 64-91 les monstres de
  l'étage (sept genres au plus, copiés un par un), 92-111 les objets à venir.
- Ne passe plus en interprété (texte et tableaux : plus que les 13,6 Ko libres) : `DJEU.COM`.

### Monstres et combats

- **Vus** s'ils sont à côté du héros ou dans la même salle. Un monstre endormi qui est vu se
  réveille deux fois sur trois à chaque tour, ou quand il est frappé.
- **Poursuite** : dans la même salle, tout droit ; ailleurs, il suit la trace du héros
  (`Q(48,32)` : le tour où il est passé sur chaque tuile), donc aussi dans les couloirs. La
  trace n'est pas enregistrée.
- **Coup du héros** : f/2 + hasard de 0 à f, moins la défense du monstre, avec
  f = force + 2 × arme. **Coup d'un monstre** : hasard de 0 à attaque + 1, moins l'armure.
  Zéro ou moins : raté ou paré.
- **Niveau suivant** à 6 × niveau² points d'expérience : vie + 6, force + 1. Un point de vie
  revient tous les 12 tours ; `ESPACE` laisse passer un tour.
- Équilibre estimé par un modèle simple, sans objets : mort le plus souvent à l'étage 4. À
  reprendre avec les armes, les armures et les potions.
- Mort : `E(0)` = 3, enregistré tout de suite ; relancer `DJEU` commence une partie neuve.

## 7. Essai

    python3 tools/test_donjon.py [-n N] [-v] [DETAGE.COM]

Tire N étages de chaque profondeur dans le 6502 simulé et contrôle chacun : tout accessible à
pied, nombre de salles, rien l'un sur l'autre, monstres de l'étage, escalier ou Amulette loin
du héros. `-v` affiche les plans.
