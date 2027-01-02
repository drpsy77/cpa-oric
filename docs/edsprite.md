# EDSPRITE — référence

Éditeur plein écran des fichiers `.SPR` de GRAPHER (format : `grapher.md` § 10.1) : sprites
(genre 0 : dessin et silhouette) et tuiles ou caractères (genre 1 : dessin seul, copiés dans
la police par `TFONT`). Il remplace HEX et `tools/mkspr.py` pour fabriquer ces fichiers sur
l'Oric. Un `.COM` (10 714 octets ; 10 527 en anglais), rien de résident. Avec un LOCI,
la souris USB sert aussi (§ 3.1) ; tout se fait au clavier. Sur les disquettes qui
ont GRAPHER : `cpa.dsk`, `cpa-exemples.dsk`, `cpa-anim.dsk` et leurs jumelles
anglaises.

## 1. Appel

    EDSPRITE             nouveau fichier (sans nom : demandé à l'enregistrement)
    EDSPRITE HEROS       ouvre HEROS.SPR (le type est ajouté), ou le crée
                         (question : Sprites ou Tuiles, S/T)

Un nouveau fichier a un sprite `SP01` de 2 × 2 caractères (genre 0) ou un caractère `CAR1`
(genre 1) ; une autre touche que `T` donne des sprites. Un fichier qui n'est pas un `.SPR` (signature `SPR`, version 1, genre 0 ou 1,
tailles de 1 à 4, longueur juste) est refusé : `Pas un fichier .SPR`. Lancé en mode SPLIT,
EDSPRITE passe en texte et y revient en sortant, l'image intacte.

## 2. Écran

     0|  Fichier Edit Sprite Dessin Vue     A
     1|     1  :  2  :  3  :  4  : HEROS.SPR
     2|   ....####...:.....:.....:>HER1 2x2 S
     3|   ...######..:.....:.....: HER2 2x2 S
     4|   ...# ## #..:.....:.....: MSTR 2x2 M
     5|  1...######..:.....:.....: BOSS 4x4 S
     6|   ....####...:.....:.....:
     7|   .....##....:.....:.....:
     8|   ..########.:.....:.....:
     9|   _##########+_____+_____+
    10|   .#..####..#:.....:.....:
    11|   .#..####..#:.....:.....:
    12|   ....####...:.....:.....:
    13|  2....#:.#...:.....:.....:
    14|   ...##:.##..:.....:.....:
    15|   ...#.:..#..:.....:.....: 1/4
    16|   ..##.:..##.:.....:.....: sprites
    17|   _____+_____+_____+_____+
    18|   .....:.....:.....:.....: Reel
    19|   .....:.....:.....:.....:
    20|   .....:.....:.....:.....:::::::::
    21|  3.....:.....:.....:.....:::::::::
    22|   .....:.....:.....:.....:::::@@::
    23|   .....:.....:.....:.....:::::@@::
    24|   .....:.....:.....:.....:::::::::
    25|   _____+_____+_____+_____+::::::::
    26|  ESP:plein M:masque P:crayon ^I:liste
    27|  x7 y12 car 2,2 plein  crayon      *

- **Grille** (colonnes 3-26, lignes 2-25) : un point du sprite par case de l'écran, 4 × 3
  caractères visibles (24 × 24 points) ; un sprite de 4 caractères de haut défile d'un
  caractère quand le curseur sort de la grille. Colonne 2 : numéro de la ligne de caractères ;
  ligne 1 : numéros des colonnes de caractères. Le curseur clignote.
- **Trois états**, dessinés par des caractères redéfinis : point plein (case entièrement
  allumée, `#` ci-dessus), masque (point éteint qui cache le décor : case vide), transparent
  (case grisée d'un point sur quatre, sombre pour que le curseur ressorte, `.`). Genre 1 :
  deux états, plein et vide.
- **Limites des caractères** : sur la 6e colonne de points d'un caractère, un trait à droite
  de la case ; sur la 8e ligne, un trait en bas ; au coin, les deux (`:`, `_`, `+` ci-dessus).
  Le trait se superpose à l'état : allumé sur une case vide ou grisée, éteint sur une pleine.
- **Mode `S` ou `M`** (sprite ou masque), propre à chaque sprite, affiché dans la liste ;
  il vaut pour la grille, les codes et « Réel ». `S` : les trois états, les octets du dessin,
  le sprite. `M` : la silhouette ; plein et masque sont pleins tous les deux, le transparent
  reste grisé ; les octets de la silhouette ; la silhouette dans « Réel ». Ce mode sert à
  l'affichage : il n'est pas enregistré.
- **Liste** (ligne 1 : le fichier ; lignes 2-13 : un sprite par ligne, nom, taille, `S` ou
  `M`, défilement au-delà de 12) ; `>` montre le sprite courant. Lignes 15-16 : rang, nombre,
  genre.
- **Réel** (lignes 20-25, colonnes 28-33) : le sprite en taille réelle au milieu d'un décor
  (vide, damier, briques, herbe), avec les vrais caractères redessinés ; il suit chaque point
  posé. Genre 1 : la tuile répétée sur toute la zone, pour voir le motif qu'elle fait.
- **Codes** (`^H` ou menu Vue) : à la place de la liste et de « Réel », en face de chaque ligne
  de points de la grille, ses octets en hexadécimal (deux chiffres par caractère de largeur) :
  ceux du dessin en mode `S`, de la silhouette en mode `M`. `^H` de nouveau : la liste.
- **Aide** (ligne 26) : les touches de la zone (`ESP:plein M:masque P:crayon ^I:liste` dans
  la grille, `S:sprite  M:masque  RETURN:dessiner` dans la liste).
- **Ligne d'état** (27) : position du curseur (point), caractère, état du point, `crayon`
  s'il est baissé, `*` si le fichier a changé ; les questions et messages s'y affichent aussi.

## 3. Touches

Deux zones : la **saisie** (la grille) et la **sélection** (la liste des sprites). `^I` passe
de l'une à l'autre (ou menu Sprite, Select / Saisie).

| Touche | Saisie | Sélection |
|---|---|---|
| flèches | déplacer le curseur d'un point | ↑ ↓ : sprite précédent / suivant |
| SHIFT + flèches | au bord du caractère, puis caractère suivant | page de 12 |
| CTRL ← / CTRL → | sprite précédent / suivant | sprite précédent / suivant |
| CTRL ↑ / CTRL ↓ | premier / dernier sprite | premier / dernier sprite |
| ESPACE | point plein / transparent | — |
| `M` | masque / transparent (genre 0) | mode masque |
| `S` | — | mode sprite |
| DEL | point transparent (genre 1 : vide) | — |
| `P` | crayon : en se déplaçant, le curseur pose le dernier état choisi ; `P` de nouveau, ou ESC, le lève | — |
| RETURN | — | passer à la saisie |
| `^H` | codes hexadécimaux / liste et « Réel » | idem |
| `^Z` `^X` `^C` `^V` | annuler, couper, copier, coller le caractère sous le curseur | le sprite entier |
| `^N` `^O` `^S` `^Q` | nouveau fichier, ouvrir, enregistrer, quitter | idem |

### 3.1 Souris (LOCI)

Une souris USB branchée sur le LOCI est prise au lancement ; sans LOCI (ou dans un
émulateur sans souris), rien ne change.

- **Pointeur** : la case de l'écran sous la souris, en vidéo inverse (en vidéo normale sur la
  ligne en inverse de la liste). Dans la grille, en saisie, le curseur le suit.
- **Bouton gauche** : pose l'état choisi au clavier (ESPACE : plein, `M` : masque ; plein
  au départ) ; **droit** : transparent (gomme ; tuiles : vide) ; **milieu** : masque (sprites
  seulement). Un clic pose un point ; bouton tenu, la souris trace (deux positions lues de
  suite sont reliées par un trait, sans trou) ; « Réel » et les codes suivent au
  relâchement. Un clic dans la grille passe à la saisie. `^Z` annule le trait entier.
- **Clic gauche dans la liste** : ce sprite devient le courant (sélection). **Dans
  « Réel »** : décor suivant.
- **Molette** : sans effet (sur bien des souris, elle est le bouton du milieu et tourne quand
  on clique) ; un sprite se choisit d'un clic dans la liste.
- **Défilement** (sprite de 4 caractères de haut) : le pointeur posé sur la ligne des numéros,
  au-dessus de la grille, la fait remonter d'un caractère ; sur la ligne d'aide, en dessous,
  descendre.
- **Vitesse** : menu Vue, Souris... ; de 1 (lente) à 5 (rapide), 2 au départ (32 pas de la
  souris par case). Elle est gardée par le LOCI (fichier `0:CPA.MOU` de sa mémoire), pour les
  lancements suivants et pour les autres programmes qui se serviront de la souris.

## 4. Menus (FUNCT)

- **Fichier** : Nouveau `^N` (question : sprites ou tuiles), Ouvrir... `^O` (un nom nouveau : même
  question), Enregistrer `^S`, Enreg. sous..., En tuiles... (tout le fichier passe de sprites à
  tuiles : les dessins restent, les masques sont perdus ; confirmation, pas d'annulation, mais le
  fichier du disque ne change qu'à l'enregistrement), Quitter `^Q`. Un fichier modifié demande confirmation avant d'être
  abandonné.
- **Edit** : Annuler `^Z`, Couper `^X`, Copier `^C`, Coller `^V`, Effacer. Dans la sélection,
  ils agissent sur le sprite entier (couper le retire, sauf s'il est le dernier ; coller
  insère la copie après le courant ; effacer le rend tout transparent) ; dans la saisie, sur le
  caractère sous le curseur. Annuler reprend le dessin du sprite d'avant la dernière
  modification (un niveau ; pas les ajouts ni les suppressions de sprites).
- **Sprite** : Nouveau... (taille de 1 à 4 × 1 à 4, tapée `2X2`, puis nom de 1 à 4 lettres ou
  chiffres ; il se place après le courant), Dupliquer (la copie prend le nom avec le dernier
  chiffre augmenté : `HER1` → `HER2`), Supprimer (confirmation), Renommer..., Taille... (le
  dessin garde son coin haut-gauche), Avancer / Reculer d'un rang dans le fichier, Select,
  Saisie.
- **Dessin** : Inverser (plein ↔ masque, le transparent reste ; genre 1 : plein ↔ vide),
  Miroir horizontal, Miroir vertical, Quart de tour (sprite carré en points : 4 × 3 caractères seulement), Décaler d'un
  point dans les 4 sens (ce qui sort rentre de l'autre côté), Silhouette = dessin, Détourer
  (chaque point transparent qui touche un point plein, coins compris, devient masque : le
  sprite gagne un contour noir qui le détache du décor ; genre 0). Genre 1 :
  Prendre police.. copie le dessin des caractères du jeu standard à partir d'un code (32 à
  127) comme point de départ. Chaque transformation s'annule par `^Z`.
- **Vue** : Codes hexa `^H`, Décor (vide, damier, briques, herbe, à tour de rôle), Animer :
  fait défiler dans « Réel » les sprites de même taille dont le nom commence pareil (sans les
  chiffres de la fin : `HER1`, `HER2`...), un toutes les 12/50 s ; une touche arrête.
  Souris... : vitesse de 1 à 5 (§ 3.1) ; sans souris, `Pas de souris (LOCI)`.

## 5. Fichiers et sûreté

- Tout le fichier est en mémoire : environ 34 Ko (29 Ko lancé en mode SPLIT), soit plus de
  120 sprites de 4 × 4 ; 255 sprites au plus. Au-delà : `Memoire pleine`.
- Enregistrement comme EDIT : `NOM.$$$` écrit en entier, puis l'ancien effacé et le nouveau
  renommé. Disque plein, répertoire plein, fichier protégé : message, l'ancien reste intact.
  Le dernier enregistrement est complété par des zéros. Essais : `tools/test_fichiers.py`
  (normal, disque plein, répertoire plein, R/O, enregistrer sous, remplacer, RESET).
- Enreg. sous un fichier qui existe : `Remplacer ce fichier (O/N) ?`.

## 6. Mise en œuvre

- Les 12 caractères de la grille (3 états × sans trait, à droite, en bas, les deux) prennent
  des codes de la police standard qu'aucun texte du programme ni du système n'affiche
  (``@ # [ \ ] _ ` { | } ~`` et DEL) : les menus déroulants s'écrivent dans la police de la ligne, la
  police secondaire n'y est pas possible. L'aperçu prend les codes 64-79 (sprite) et 80
  (décor) du jeu secondaire (attribut 9 en colonne 27, 8 en colonne 34), plus bas que tout
  menu déroulant. Les dessins d'origine des 12 codes sont gardés (pour « Prendre police ») ;
  en sortant, le démarrage à chaud rend la police. Le jeu secondaire est tout pris par le
  système (`docs/systeme.md`) : les codes 64-79 recouvrent la ligne en cours d'édition
  (`$BA00`), libre pendant EDSPRITE ; le code 80 recouvre les 8 premiers octets de
  l'historique (`$BA80`), gardés au lancement et remis en sortant. Après un RESET dans
  EDSPRITE, l'historique peut garder des lignes abîmées (sans danger : longueurs bornées).
- La grille est redessinée case par case (une lecture du sprite par caractère et par ligne
  de points, puis ses 6 points).
- Souris : bibliothèque `progs/mou_inc.s` (lecture par la fenêtre 0 de la XRAM, rapport en
  `$FF00`, rien sous interruption ; essai `tools/test_mou.py`). EDSPRITE la lit dans sa
  boucle d'attente et à chaque ligne de la grille pendant un réaffichage (environ un dixième
  de seconde) : la bibliothèque cumule boutons et déplacements, rien n'est perdu.
  Un déplacement seul ne refait que le curseur et la ligne d'état ; pendant un trait, seules
  les cases posées sont redessinées ; un clic ou la fin d'un trait refont tout l'écran. Après une touche, le mouvement fait pendant est oublié (`mo_sync`). Position en
  cases du texte (colonnes 2-39, lignes 1-27 : jamais sur les attributs ni sur la barre des
  menus). En sortant, le LOCI cesse d'écrire la souris. Essai dans Oricutron : `ORIC_MOUSE`
  (`docs/atelier.md`).

## 7. Plus tard

- Sprites en HIRES plein écran : le format `.SPR` (6 points par octet) convient déjà ; il
  manque l'affichage dans GRAPHER (bibliothèque), pas l'éditeur.
- Caractères animés au 50 Hz (`suite.md` point 1).
