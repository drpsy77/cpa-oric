# EDSOUND — référence

Éditeur plein écran des fichiers `.SFX` : les bruitages et courtes séquences d'un jeu, joués
par `progs/snd_inc.s` (format et joueur : `docs/son.md` § 1). Un `.COM` (8 648 octets ;
8 533 en anglais), rien de résident. L'éditeur joue les sons avec la même bibliothèque que
les programmes. Sur `cpa.dsk`, `cpa-exemples.dsk`, `cpa-anim.dsk` et leurs jumelles
anglaises ; `DUN.SFX` (`cpa.dsk`) contient dix sons d'exemple.

## 1. Appel

    EDSOUND              nouveau fichier (sans nom : demandé à l'enregistrement)
    EDSOUND DUN          ouvre DUN.SFX (le type est ajouté), ou le crée

Un nouveau fichier a un son `SN01` d'un pas vide. Un fichier qui n'est pas un `.SFX`
(signature, version, longueurs, durées des pas, noms) est refusé : `Pas un fichier .SFX`.
Lancé en mode SPLIT, EDSOUND passe en texte et y revient en sortant, l'image intacte.

## 2. Écran

     0|  Fichier Edit Son Pas Vue            A
     1|  Note Brt Vol Dur Gl-h Gl-v Gl-b  DUN
     2|  DO 5  --  12   2    0    0    0  PAS
     3|  MI 5  --  12   2    0    0    0  EPEE
     4|  SOL5  --  12   2    0    0    0  TOUC
     5|  DO 6  --  12   9    0  -24    0  BLES
     6|  fin                             >OR
    20|                                 5/10
    21|                                 4 pas
    22|                                 0,30 s
    23|                                 voix 1
    24|                                 fd GOUT
    26|  ESP:jouer RET:d'ici Z-M:notes ^I:liste
    27|  pas 2 Note  octave 5                 *

- **Grille** (24 pas visibles, elle défile) : une ligne par pas, puis `fin` ou `boucle`. La
  case du curseur est en vidéo inverse ; le numéro du pas est dans la ligne d'état.

  | Colonne | Contenu |
  |---|---|
  | Note | nom et octave (1 à 8, `DO 4` = do central) si la période est exactement celle d'une note, sinon la période (0 à 4095) ; `--` : pas de note |
  | Brt | période du bruit, 0 à 31 (0 : le plus aigu) ; `--` : pas de bruit |
  | Vol | volume, 0 à 15 ; 16 : l'enveloppe de l'AY |
  | Dur | durée, 1 à 254 cinquantièmes de seconde |
  | Gl-h | glissement de la hauteur : ajouté à la période à chaque cinquantième (-128 à 127 ; positif : vers le grave) |
  | Gl-v | glissement du volume, en seizièmes de cran par cinquantième (-16 : un cran de moins à chaque fois) |
  | Gl-b | glissement du bruit, en seizièmes de cran par cinquantième (positif : vers le grave ; arrêt à 0 et 31) ; sans effet si Brt est `--` |

- **Liste** des sons (17 visibles) ; `>` : le son courant. Au-dessus, le nom du fichier (6
  caractères ; en entier sur la ligne d'état quand on est dans la liste).
- **En dessous** : rang et nombre de sons, nombre de pas, durée totale, voix d'essai, son de
  fond.
- **Ligne d'état** : le pas, ce que la colonne accepte, l'octave du piano, `*` si le fichier
  a changé ; les questions et messages.

## 3. Touches

Deux zones : la grille et la liste ; `^I` passe de l'une à l'autre.

| Touche | Grille | Liste |
|---|---|---|
| flèches | pas, colonne | ↑ ↓ : son précédent / suivant |
| SHIFT + flèches | ↑ ↓ : 24 pas ; ← → : première / dernière colonne | ↑ ↓ : 17 sons |
| CTRL ← / CTRL → | son précédent / suivant | idem |
| CTRL ↑ / CTRL ↓ | premier / dernier son | idem |
| ESPACE | joue le son entier | idem |
| RETURN | joue à partir du pas du curseur | va à la grille |
| ESC | coupe le son | coupe le son ; rien ne joue : va à la grille |
| `^Z` `^X` `^C` `^V` | annuler, couper, copier, coller le pas | le son entier |
| `^N` `^O` `^S` `^Q` | nouveau fichier, ouvrir, enregistrer, quitter | idem |

**Colonne Note** :

- `Z S X D C V G B H N J M` : do, do#, ré, ré#, mi, fa, fa#, sol, sol#, la, la#, si (un
  piano sur la rangée du bas), dans l'octave de la ligne d'état ;
- un chiffre de 1 à 8 : l'octave, et la note du pas y passe ; deux chiffres ou plus tapés à
  la suite : une période quelconque (`0` d'abord pour une période d'un chiffre). Après une
  seconde et demie, ou une autre touche, un nouveau chiffre est de nouveau une octave ;
- `+` et `-` : la période change d'une unité (désaccorder ; `+` : plus grave) ;
- DEL : pas de note.

**Autres colonnes** : le nombre se tape (un chiffre qui dépasserait le maximum est ignoré ;
DEL retire le dernier chiffre), `+` et `-` l'ajustent. Pour un glissement négatif, `-` puis le
nombre. DEL : pas de bruit, ou 0 (durée : 1). Bruit : `-` sur 0 donne
`--` (pas de bruit), `+` sur `--` donne 0.

**Ligne de fin** : une note du piano, ou un nombre, ajoute un pas (copie du dernier). Après
une note, le curseur reste sur la fin : les notes se tapent à la suite. `+` ou `-` : `fin`
devient `boucle`, et l'inverse.

**Ce qu'on entend** : la note ou le bruit changé est joué aussitôt, avec le reste de son pas
(une demi-seconde au plus ; un volume 0 est joué à 10). Pendant qu'un son joue, les valeurs
changées sans effet sonore immédiat (volume, durée, glissements) s'entendent à son prochain
passage sur le pas : pratique avec une boucle. Ajouter ou retirer un pas coupe le son.

## 4. Menus (FUNCT)

- **Fichier** : Nouveau `^N`, Ouvrir... `^O`, Enregistrer `^S`, Enreg. sous..., Quitter `^Q`.
  Un fichier modifié demande confirmation avant d'être abandonné.
- **Edit** : Annuler `^Z`, Couper `^X`, Copier `^C`, Coller `^V` (après le pas ou le son
  courant), Effacer (le pas : ni note, ni bruit, ni glissement ; le son : un seul pas vide).
  Annuler reprend le son d'avant la dernière modification (un niveau ; pas les ajouts, les
  suppressions ni les déplacements de sons). Le pas et le son copiés sont gardés chacun de
  leur côté ; ils passent d'un fichier à l'autre par `^O`.
- **Son** : Nouveau... (nom de 1 à 4 lettres ou chiffres ; il se place après le courant),
  Dupliquer (`PAS1` → `PAS2`), Supprimer (confirmation), Renommer..., Avancer / Reculer d'un
  rang dans le fichier (le rang est ce que le programme donne au joueur), Fin / boucle,
  Liste/pas `^I`.
- **Pas** : Insérer (un pas vide, devant le curseur), Supprimer, Demi-ton + / -, Octave + / -.
  La transposition porte sur le pas dans la grille, sur le son entier dans la liste. Une note
  qui sortirait des octaves 1 à 8 reste comme elle est (message) ; une période qui n'est pas
  une note est multipliée.
- **Vue** : Jouer, Voix d'essai (0, 1, 2 à tour de rôle), Fond: ce son, Sans fond. Le son de
  fond part avec le prochain son joué, sur la voix 2 (la 1 si la voix d'essai est la 2), et
  continue : le bruitage s'entend comme dans le jeu. ESC coupe les deux.

## 5. EDSOUND.CFG : noms des notes

Sans ce fichier, les notes s'appellent `DO`, `RE`... sur les disquettes françaises, `C`, `D`...
sur les anglaises. Un texte `EDSOUND.CFG` (fait dans EDIT), cherché au lancement sur le lecteur
du `.SFX` puis sur `A:`, en donne d'autres : le mot `NOTES` et douze noms de quatre caractères
au plus.

    ; noms des notes
    NOTES C C# D D# E F F# G G# A A# B

`;` commence un commentaire. Une liste incomplète est ignorée. Le `.SFX` ne garde que des
périodes : il ne dépend pas des noms.

## 6. Fichiers et sûreté

- Tout le fichier est en mémoire : environ 28 Ko (23 Ko lancé en mode SPLIT) ; 255 sons au
  plus, 255 pas au plus par son. Au-delà : `Memoire pleine`, `255 pas au plus`.
- Enregistrement comme EDIT : `NOM.$$$` écrit en entier, puis l'ancien effacé et le nouveau
  renommé. Disque plein, répertoire plein, fichier protégé : message, l'ancien reste intact.
  Le dernier enregistrement est complété par des zéros.
- Le son est coupé avant tout accès au disque.
- Console à distance active (`REMOTE ON` avant de lancer) : tout marche sauf l'écoute
  (`Pas de son : console a distance`).

## 7. Mise en œuvre

- `progs/edsound.s`, messages dans `progs/msg/fr/edsound.msg` et `progs/msg/en/edsound.msg`.
  Mémoire, questions et enregistrement viennent d'EDSPRITE.
- Le joueur lit les pas dans la mémoire du fichier : `mem_ins` et `mem_del`, qui déplacent des
  octets, coupent d'abord le son. RETURN lance le joueur au pas du curseur puis remet
  l'adresse de reprise (`sx_slo`, `sx_shi`) au premier pas.
- Affichage : une touche qui ne change que le curseur ou son pas ne refait que deux lignes
  (`dirty` à 0) ; pendant une rafale de touches, rien n'est redessiné.
- Volume 16 : l'enveloppe est celle du programme (elle n'est pas dans le `.SFX`) ; l'éditeur
  met une forme 0 (elle tombe) de période 3000, soit 0,8 s.
- À l'octave 8 les périodes sont si courtes que des notes voisines ont la même (do et do#) :
  la grille montre la première.
- Essais : `python3 tools/test_edsound.py` (6502 simulé : frappes au hasard contre un modèle,
  affichage, écoute, fichiers abîmés, `EDSOUND.CFG`), `tools/test_fichiers.py` (disque plein,
  répertoire plein, R/O, RESET).
