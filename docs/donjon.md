# Le donjon : rogue-like en GRAPHER

Le jeu qui montre ce que CP/A et GRAPHER savent faire (`docs/suite.md`). Sources et données :
`files/donjon/`. Jouable de bout en bout : on explore les étages, on combat, on ramasse le
butin, on passe chez le marchand, on monte, on gagne ou on meurt, et les meilleurs scores sont
gardés. Le jeu existe en français et en anglais (§ 10).

## Modifier le jeu sans recompiler

Le jeu relit ses données à chaque lancement : monstres, noms, dessins et sons se changent sur
l'Oric, avec les outils de la disquette du jeu,
[`cpa-donjon.dsk`](https://github.com/drpsy77/cpa-oric/raw/main/build/cpa-donjon.dsk)
(travailler sur une copie). À l'écran titre, `Q` rend le prompt ; par exemple :

    EDIT MONSTRES.TXT      les monstres
    EDSPRITE DTUILES       le décor et le héros
    EDSOUND DSONS          les sons
    DONJON                 rejouer

| À changer | Fichier | Outil |
|---|---|---|
| monstres : étages, vie, attaque, défense, expérience, allure (§ 5) | `MONSTRES.TXT` | EDIT |
| noms des monstres, 16 caractères au plus, article compris (`le`, `la`, `l'`) | `MONNOMS.TXT` | EDIT |
| noms des 7 armes, puis des 7 armures, 12 caractères au plus | `OBJETS.TXT` | EDIT |
| roche, mur, sol, couloir, porte, escalier, héros à droite, à gauche | `DTUILES.SPR` | EDSPRITE |
| les dix monstres | `DMONST.SPR` | EDSPRITE |
| or, potion, arme, armure, Amulette | `DOBJETS.SPR` | EDSPRITE |
| stèle et Amulette de la fin | `DFIN.SPR` | EDSPRITE |
| lettres, accents et symboles (§ 7) | `POLICE.SPR` | EDSPRITE |
| sons (§ 6) | `DSONS.SFX` | EDSOUND |
| image du titre, HIRES (lignes 164 à 199 : le menu) | `TITRE.HIR` | GRAPHER (`GSAVE`) |

À respecter :

- **L'ordre et le nombre** : le jeu trouve tout par son rang. Le rat peut devenir une araignée
  (sa ligne, son nom, son dessin), mais pas de onzième monstre, ni de ligne déplacée. Le
  dragon reste le dernier.
- **La taille des dessins** : 2 × 2 cases pour le décor, les monstres et les objets, 1 × 1 pour
  les lettres ; ailleurs, celle d'origine.
- **Les étages** : au moins un monstre possible à chaque étage, de 1 à 8.
- **Les sons** 3 à 8 jamais en boucle (le jeu attendrait sans fin) ; 109 pas en tout.
- **Les accents** : `{` donne é, `}` donne è, dans les noms aussi (`{p{e`) ; table au § 7.

Dans une partie en cours, les monstres déjà placés gardent leur genre et leur vie ; le reste
change tout de suite.

Demandent de recompiler (`GRXASM DJEU /C` sur l'Oric, ou `tools/donjon.sh`) : les règles
(combat, nombre de monstres, rôdeurs), la valeur des armes et des armures (leur rang, +1 à
+6), les prix du marchand, les textes, les couleurs et les touches.

## 1. Programmes

| Programme | Rôle | Passe la main (`RUN`) à | État |
|---|---|---|---|
| `DONJON` | écran titre, nouvelle partie ou reprise | `DETAGE`, `DJEU` ou `DFIN` (scores) | fait |
| `DETAGE` | tire un étage, le peuple, l'enregistre | `DJEU` (`DPLAN` si `E(16)` = 1) | fait |
| `DJEU` | le jeu | `DMARCH` (escalier), `DETAGE` (pas d'étage prêt) ou `DFIN` | fait |
| `DMARCH` | le marchand, entre deux étages | `DETAGE` | fait |
| `DFIN` | mort ou victoire, meilleurs scores | `DONJON` | fait (dessins provisoires) |
| `DTITRE` | outil : dessine l'image du titre, `TITRE.HIR` | — | fait |
| `DPLAN` | outil : le plan entier d'un étage en HIRES | `DETAGE` | fait |

`tools/donjon.sh` traduit les programmes et fabrique `build/cpa-donjon.dsk` et
`build/cpa-donjon-en.dsk`, versionnées : à refaire et à commiter avec le jeu (CP/A, `.COM`,
`.GRX`, données) ; il ne retraduit que ce qui a changé (`build/donjon/`). `AUTO.BAT`
lance le jeu au démarrage ; après `Q`, `DONJON` le relance. `DJEU` appelle `DETAGE` s'il n'y a pas d'étage prêt. `DPLAN` affiche le plan de l'étage en cours (il dévoile tout) : héros en disque plein,
monstres en croix, objets en petits carrés, escalier en triangle, Amulette en cercle ; ESPACE :
un autre tirage, flèches haut et bas : un autre étage (la partie en cours est remplacée),
Q : fin.

Le jeu est fait pour être traduit : en interprété, `DETAGE` marche aussi, mais met une à deux
minutes (moins de 8 s traduit, chargement et écritures compris).

## 2. Règles décidées

- Tour par tour ; avancer sur un monstre l'attaque.
- 8 étages, on monte sans redescendre ; la partie est gagnée en prenant l'Amulette, au
  dernier, gardée par le dragon.
- On ne voit que ce qu'on a exploré.
- Une arme et une armure (la meilleure est gardée), des potions, de l'or ; l'expérience
  augmente la vie et la force.
- Pas de repos : la vie ne revient que par les potions et les niveaux ; qui traîne voit
  arriver des rôdeurs.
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
| `a` à `e` | objet posé sur le sol : or, potion, arme, armure, Amulette |

Tirage : neuf cases de 16 × 10 tuiles (3 × 3). Une promenade au hasard relie chaque case neuve à
la précédente, donc tout est accessible ; puis chaque autre lien est ajouté une fois sur
quatre. Trois cases au plus deviennent de simples croisements : 6 à 9 salles, de 4 × 3 à
12 × 6 tuiles.

## 4. Partie : `PARTIE.DAT`

`E(6,47)`, entiers. Un seul fichier pour la partie, les monstres, les objets et les salles : chaque fichier
écrit coûte plus d'une seconde.

| Élément | Contenu |
|---|---|
| `E(0)` | 0 pas de partie, 1 étage à tirer, 2 étage prêt, 3 mort, 4 gagné (0, 3 ou 4 : `DETAGE` commence une partie neuve) |
| `E(1)` | étage, 1 à 8 |
| `E(2)`, `E(3)` | vie, vie au plus |
| `E(4)` | force |
| `E(5)`, `E(6)`, `E(7)` | or, expérience, niveau |
| `E(8)`, `E(9)`, `E(10)` | valeur de l'arme, de l'armure (0 à 6), nombre de potions |
| `E(11)`, `E(12)` | tuile du héros |
| `E(13)`, `E(14)` | nombre de monstres, d'objets |
| `E(15)` | tours joués |
| `E(16)` | 1 : `DETAGE` revient à `DPLAN` |
| `E(17)` | monstre qui a tué le héros (ligne de `MONSTRES.TXT`) |
| `E(18)`, `E(19)` | tours avant le prochain rôdeur, puis avant le suivant |
| `E(20)` | 2 : version du fichier, avec les salles (sinon `DJEU` fait retirer l'étage, le héros est gardé) |
| `E(0..3,6+i)` | monstre i (16 au plus) : genre (ligne de `MONSTRES.TXT`, à partir de 0), colonne, ligne, vie (0 : mort) |
| `E(4,6+i)` | 1 : le monstre i est réveillé ; 2 : c'est un rôdeur |
| `E(0..3,22+i)` | objet i (16 au plus) : genre (1 or, 2 potion, 3 arme, 4 armure, 5 Amulette ; 0 ramassé), colonne, ligne, valeur |
| `E(0..3,38+a)` | salle de la case a (0 à 8) : colonnes de gauche et de droite, lignes du haut et du bas, murs compris ; 0 : pas de salle |
| `E(4,38+a)` | 1 : salle découverte |

La case d'une tuile est colonne/16 + 3 × (ligne/10) : `DJEU` lit la salle du héros dans la
liste au lieu de la chercher dans la carte, qui peut donc avoir des piliers ou de l'eau.
`DONJON`, `DMARCH`, `DFIN` et `DPLAN` ne lisent et n'écrivent que les 38 premières lignes : ils
passent ensuite la main à un nouveau tirage.

## 5. Monstres : `MONSTRES.TXT`

Une ligne par monstre, modifiable dans EDIT : premier étage, dernier étage, vie, attaque,
défense, expérience, allure (0 normale, 1 volette au hasard, 2 lent : un tour sur deux,
3 rapide : deux fois par tour). Noms : `MONNOMS.TXT`, même ordre, 16 caractères au plus. Dans l'ordre : rat, chauve-souris, gobelin, squelette, orque, zombie, loup,
spectre, troll, dragon (étage 9 : jamais tiré, `DETAGE` le place près de l'Amulette). Il faut au
moins un monstre possible à chaque étage de 1 à 8. Valeurs de départ, à régler en jouant.

## 6. `DJEU`

- Écran (LORES) : ligne 0, étage, vie, or ; lignes 1 à 24, 19 × 12 tuiles de 2 × 2 caractères,
  le héros au milieu ; ligne 25, ce qu'il fait et ce qu'il y a sous ses pieds ; ligne 26, les
  coups reçus ; ligne 27, les potions, l'arme
  et l'armure.
- Touches : flèches ; `ESPACE` attend un tour ; `P` boit une potion ; `E` monte, sur l'escalier ; `S` enregistre et quitte.
- Découverte (`VOIR`) : les huit tuiles autour du héros ; la salle entière, murs compris, dès
  sa porte. Environ 0,15 s pour une salle.
- Rythme : un appui, un pas ; touche tenue, un pas tous les 7/50 s (140 ms) après un délai de
  10/50 s, sans délai si on change de flèche sans lâcher ; 20/50 s quand un monstre paraît ou
  frappe. Un tour dure 70 ms sans monstre, 85 avec neuf endormis, 155 avec neuf réveillés
  (6502 simulé ; avant : 85, 147, 310).
- Les monstres vivants sont toujours dans les premières lignes (6 à `MF`) : `RETIRE` met le
  dernier à la place du mort. `P$(48,32)` dit quel monstre est sur chaque tuile (bits 0 à 4) ; `X$`, `Y$`
  doublent leur place en octets, plus vite lus que `E`.
  `INKEY` ne garde que la dernière touche : `TOUCHE` l'interroge pendant le pas, pour ne pas
  perdre une frappe rapide (sans cela, une touche refrappée pendant la découverte d'une salle
  passait pour une touche tenue).
- Dessins, provisoires, à refaire dans EDSPRITE (genre 1, 2 × 2 cases) ; leur source en texte
  est dans `tools/donjon/` (`tools/mkspr.py`). `DTUILES.SPR` : roche, mur, sol, couloir,
  porte, escalier, héros vers la droite, vers la gauche ; `DMONST.SPR` : les dix monstres, dans
  l'ordre de `MONSTRES.TXT` ; `DOBJETS.SPR` : or, potion, arme, armure, Amulette.
- Héros et monstres sont des **tuiles**, posées dans la carte le temps du `TMAP`, pas des
  sprites : tout se dessine d'un coup, sans clignotement (un sprite est à retirer avant
  chaque `TMAP`). Codes du jeu secondaire : 32-63 décor et héros, 64-91 les monstres de
  l'étage (sept genres au plus, copiés un par un), 92-111 les objets.
- Ne passe plus en interprété (texte et tableaux : plus que les 13,6 Ko libres) : `DJEU.COM`.

### Monstres et combats

- **Vus** s'ils sont à côté du héros ou dans la même salle. Un monstre endormi qui est vu se
  réveille deux fois sur trois à chaque tour, ou quand il est frappé.
- **Poursuite** : dans la même salle, tout droit ; ailleurs, il suit la trace du héros,
  donc aussi dans les couloirs : les bits 5 à 7 de `P$` gardent par où il est sorti de chaque
  tuile la dernière fois. Chaque pas mène à une tuile quittée plus tard : la trace ne tourne
  pas en rond. Un monstre à côté de la trace y entre. Elle n'est pas enregistrée.
- **Coup du héros** : f/2 + hasard de 0 à f, moins la défense du monstre, avec
  f = force + arme. **Coup d'un monstre** : hasard de 0 à attaque + 1, moins un hasard de 0 à
  l'armure.
  Zéro ou moins : raté ou paré.
- **Niveau suivant** à 6 × niveau² points d'expérience : vie + 6, force + 1. La vie ne
  revient pas toute seule ; `ESPACE` laisse passer un tour.
- **Nombre** : 5 + étage + hasard de 0 à 3, 15 au plus (et le dragon).
- **Rôdeurs** (`RODEUR`) : au bout de 180 tours sur un étage, un monstre réveillé arrive par où
  le héros est entré (« Des pas derrière toi... ») et suit sa trace ; le suivant 70 tours après, puis un
  quart de moins à chaque fois, 30 au moins. 16 monstres vivants au plus. Un rôdeur est d'un
  genre déjà présent (tuiles chargées), jamais un dragon, et ne rapporte pas d'expérience.
  La trace n'étant pas enregistrée, ils arrivent, après une reprise, par la case de reprise.
- **Équilibre** : `tools/donjon/equilibre.py` joue des parties entières (étages, règles et prix
  refaits en Python, à tenir à jour avec le jeu) avec deux joueurs automatiques. But choisi :
  environ 5 victoires sur 10. Mesuré sur 600
  parties chacun : 30 % pour le joueur qui fonce, 79 % pour le joueur prudent (avant le marchand,
  les rôdeurs et la fin du repos : 77 % et 92 %, sur 40 parties).
- Mort : `E(0)` = 3, enregistré tout de suite ; puis `DFIN`.

### Objets

- Un objet est dans la carte (`a` à `e`) : il s'affiche dès que sa case a été vue, sans rien
  coûter à chaque tour. On le ramasse en marchant dessus.
- Arme et armure : prises si elles valent mieux que celle du héros, laissées sinon. Leur
  valeur (1 à 6) croît avec l'étage. Noms : `OBJETS.TXT`, 7 armes puis 7 armures, 12 caractères
  au plus ; les premières (`poignard`, `tunique`) sont celles du départ.
- Potion : 10 à 20 points de vie, sans dépasser le maximum ; la boire prend un tour ;
  une par appui, et aucune si la vie est au maximum.
- **Marchand** (`DMARCH`), à chaque escalier : `P` potion, 20 + 5 par étage fini ; `A` arme,
  `R` armure, un cran au-dessus de celle du héros, 25 × leur valeur ; `ESPACE` monte. L'or dépensé
  ne compte plus dans le score. `PARTIE.DAT` n'est écrit que s'il y a eu un achat ; machine
  éteinte chez lui : la partie reprend à l'étage suivant, sans marchand.
- L'Amulette : `E(0)` = 4, partie gagnée, tout de suite (les monstres ne jouent plus).

### Sons : `DSONS.SFX`

Hors du programme, comme les monstres : `EDSOUND DSONS` les change sans rien recompiler. Le jeu
les appelle par leur **rang** : on peut les modifier et les renommer, pas les déplacer.

| Rang | Nom | Moment | Voix |
|---|---|---|---|
| 0 | `PAS` | un pas | 0 |
| 1 | `EPEE` | coup manqué | 0 |
| 2 | `TOUC` | monstre touché ou tué | 0 |
| 3 | `BLES` | héros blessé (rien s'il pare) | 1 |
| 4 | `OR` | objet pris (or, potion, arme, armure, Amulette) ; achat chez le marchand | 1 |
| 5 | `POTI` | potion bue | 1 |
| 6 | `PORT` | passage d'une porte (à la place du pas) | 1 |
| 7 | `ESCA` | montée à l'étage suivant | 1 |
| 8 | `MORT` | mort | 1 |

- Deux voix pour le héros : le coup donné et le coup reçu s'entendent ensemble, et un pas ne
  coupe pas un son plus long. L'AY n'a qu'un bruit pour les trois voix : pas et porte ne se
  jouent pas ensemble.
- Avant chaque écriture, `SILENCE` attend la fin du son de la voix 1, puis coupe tout (une note
  serait tenue pendant l'accès au disque) : un son 7 ou 8 plus long retarde d'autant la suite,
  et **les sons 3 à 8 ne doivent pas être en boucle** (le jeu attendrait sans fin).
- Tableau de 1 024 octets : avec neuf sons, 109 pas en tout. Un fichier plus long serait coupé.
  Sans `DSONS.SFX`, ou console à distance active, le jeu est muet. Première version : la copie de
  `DUN.SFX`, sans les gouttes d'eau : pas de fond sonore (la voix 2 est libre).

## 7. Titre, fin, police

- **`DONJON`** : image `TITRE.HIR` (HIRES), vœux sur la ligne de points 166, menu sur 177 et 188.
  `ESPACE` commence ou reprend la partie, `N` en commence une autre (demande confirmation :
  celle en cours est perdue), `C` montre les commandes et les règles (page d'office au tout
  premier lancement, sans `PARTIE.DAT` ; à tenir à jour avec `DJEU`), `S` montre les scores,
  `Q` quitte.
- **`DTITRE`** dessine l'image sous les yeux et l'enregistre (`GSAVE`) ; à relancer seulement
  quand on change le dessin (une touche pour finir). Les lettres sont des traits à la plume
  large, décrits dans `LETTRES.TXT` : un trait par ligne, `lettre x1 y1 x2 y2` (0 D, 1 O,
  2 N, 3 J), dans une case de 37 points sur 50. Les lignes 164 à 199 restent libres pour le
  menu. Le grain de la pierre et les lueurs sont tirés au hasard à chaque fois.
- **`DFIN`** : mort, une stèle où s'écrit le nom tapé ; victoire, l'Amulette. Nom de 10
  caractères au plus (lettres, chiffres, espace, tiret). Puis les huit meilleurs scores, le
  nouveau en jaune. Dessins : `DFIN.SPR` (crâne, Amulette, coins de la stèle, plein, herbe),
  source `tools/donjon/dfin.txt`.
- **Étoiles** du Nouvel An, magenta, sans texte, sur tous les écrans sauf le titre (« Bonne
  année 2027 » en dégradé, `DONJON` après `GLOAD`) : toujours en nombre impair, espacées, 7 au
  plus par ligne. Sept dans `DFIN` (`ETOILES`), sept puis trois dans `DETAGE` (`*` de la police du système), trois dans `DJEU`
  (`ETAT`, en haut à droite ; la ligne d'état les recouvre si elle est trop longue).
- **Score** : or + expérience + 100 par étage monté + 1 000 pour l'Amulette.
- **`HEROS.DAT`** : `H$(16,9)`, une ligne par héros (la neuvième ne sert pas) : nom (0 à 10,
  fini par 0), score (11 haut, 12 bas), étage (13), monstre qui l'a tué (14 ; 10 :
  Amulette). Le fichier est écrit avant `E(0)` = 0 : une partie n'est comptée qu'une fois.
- **Police** `POLICE.SPR` : caractères 33 à 126, un par tuile de 1 × 1, à retoucher dans
  EDSPRITE ; première version dans `tools/donjon/police.txt` (`tools/mkspr.py`). Des codes
  sans usage dans les textes du jeu portent les accents et des dessins :

| Code | Affiché | Code | Affiché | Code | Affiché |
|---|---|---|---|---|---|
| `{` | é | `[` | â | `*` | cœur (vie) |
| `}` | è | `]` | ô | `$` | pièce (or) |
| `^` | ê | `~` | î | `%` | potion |
| `@` | à | `` ` `` | û | `&` | épée |
| <code>&#124;</code> | ù | `\` | ç | `#` | bouclier |
| `_` | É | `=` | étoile | `<` | case pleine |

  `OBJETS.TXT` et `MONNOMS.TXT` suivent la même règle (`{p{e courte`).

## 8. Essai

    python3 tools/test_donjon.py [-n N] [-v] [DETAGE.COM]
    python3 tools/test_djeu.py [-n N] [-t TOUCHES] [DOSSIER]

Tire N étages de chaque profondeur dans le 6502 simulé et contrôle chacun : tout accessible à
pied, nombre de salles, rien l'un sur l'autre, monstres de l'étage, escalier ou Amulette loin
du héros, liste des salles conforme à la carte. `-v` affiche les plans.

Le second joue `DJEU` : N promenades au hasard, puis contrôle de la mémoire (monstres à leur
place, trace qui mène au héros, salles découvertes), et un zombie qui doit rejoindre la trace
par le côté (environ 1 min 30 pour 8 promenades).

## 9. Ce que le jeu a appris sur GRAPHER

À reprendre dans `docs/suite.md` quand le jeu sera fini (méthode : écrire avec l'existant, noter
chaque gêne).

- `INKEY` ne rend que la dernière touche : deux frappes pendant un calcul long n'en font
  qu'une. Il manque une lecture touche par touche qui n'attende pas.
- Un sprite est à retirer avant chaque `TMAP` : il clignote. Contourné par des tuiles posées
  dans la carte le temps du dessin.
- `TFONT` copie un fichier entier : choisir quelques tuiles demande de reconstruire un `.SPR` en
  mémoire (`TUILES` de `DJEU`).
- `GTEXT` garde la police qu'avait le système au lancement du programme, et `TFONT` demande
  le LORES : pas de police à soi dans l'image. Contourné dans `DONJON` (`ECRIT`) : les
  caractères sont mis dans un tableau, posé par `PASTE`.
- `&` et `|` ont le même rang, lus de gauche à droite : `A | B & C` vaut `(A | B) & C`. Mettre
  des parenthèses dès qu'ils sont mêlés.
- Défaut trouvé et corrigé dans `GRX.INC` : un programme traduit qui faisait `GSAVE` d'un HIRES sans aucun
  `GLOAD` écrivait `TITRE.Err`, vide, au lieu de `TITRE.HIR`
  (`tools/grapher_tests/gsave.grx`).
- Pas de constantes ni de noms longs : `E(8)`, `E(9)` se lisent mal.
- Défaut trouvé et corrigé dans GRXASM : au-delà de 100 étiquettes, un zéro pouvait manquer
  dans un numéro, d'où un saut au mauvais endroit (`tools/grapher_tests/etiq.grx`).
- Traduire `DJEU` (12 Ko) dans le 6502 simulé prend environ 5 minutes sur le Pi.

## 10. Version anglaise

Un seul jeu de programmes, en français : `files/donjon/*.grx`. L'anglais est mis à la
construction, pas chargé par le jeu : ni mémoire ni temps de chargement en plus.

- `files/donjon/en/textes.txt` donne l'anglais de chaque texte, des touches et des noms de
  fichiers (format en tête du fichier) ; `monnames.txt` et `items.txt`, les noms.
- `tools/donjon_en.py` écrit les programmes anglais. Il s'arrête si un texte n'a pas de
  traduction, si une traduction ne sert plus, ou si une ligne dépasse l'écran : un texte changé
  dans un programme se change donc aussi dans `textes.txt`.
- Touches différentes : `C` monte (`E`), `Y` confirme (`O`) ; chez le marchand, `W` arme (`A`),
  `A` armure (`R`).
- Les noms de monstres commencent par `the ` : `DFIN` retire ces quatre caractères.
- Les commentaires des `.GRX` restent en français. Les programmes gardent leur nom,
  sauf `DTITRE` ; les fichiers de données en changent :

| Disquette française | Disquette anglaise |
|---|---|
| `DTITRE.GRX`, `DTITRE.COM` | `DTITLE.GRX`, `DTITLE.COM` |
| `MONSTRES.TXT` | `MONSTERS.TXT` |
| `MONNOMS.TXT` | `MONNAMES.TXT` |
| `OBJETS.TXT` | `ITEMS.TXT` |
| `LETTRES.TXT` | `LETTERS.TXT` |
| `DTUILES.SPR` | `DTILES.SPR` |
| `DOBJETS.SPR` | `DITEMS.SPR` |
| `DFIN.SPR` | `DEND.SPR` |
| `POLICE.SPR` | `FONT.SPR` |
| `DSONS.SFX` | `DSOUNDS.SFX` |
| `TITRE.HIR` | `TITLE.HIR` |
| `NIVEAU.DAT` | `FLOOR.DAT` |
| `PARTIE.DAT` | `GAME.DAT` |
| `HEROS.DAT` | `HEROES.DAT` |
