# Son : bruitages, EDSOUND, commandes de GRAPHER — spécification de travail

Le son d'un jeu est fait de **bruitages et de courtes séquences** (hauteur qui glisse,
volume qui tombe, arpège rapide, bruit), pas d'une mélodie à une note. Trois pièces : un
joueur de séquences sous l'interruption (`progs/snd_inc.s`), un éditeur sur l'Oric
(EDSOUND) et des commandes de GRAPHER. Ordre de travail : le joueur (fait), EDSOUND, les
commandes de GRAPHER, puis `RUN` et le rogue-like (`docs/suite.md`).

## 1. Fait : le joueur de séquences (`progs/snd_inc.s`)

Bibliothèque incluse par un programme (686 octets, ni page zéro ni tampon), essayée par
`python3 tools/test_snd.py` (6502 simulé) : les registres de l'AY sont comparés trame par
trame au modèle de `tools/mksfx.py`. Elle n'est encore incluse par aucun programme.

- Un son est une suite de **pas de 8 octets**, joués à 50 Hz sous l'IRQ pendant que le
  programme continue ; une voix de l'AY par son (0 à 2), un nouveau son sur une voix
  remplace celui en cours.

  | Octet | Contenu |
  |---|---|
  | 0 | durée en 1/50 s (1 à 254) ; 0 : fin du son ; 255 : reprise au premier pas (boucle) |
  | 1, 2 | période de la note (0 à 4095, fréquence = 62 500 / période) ; bit 7 de l'octet 2 : pas de note |
  | 3 | période du bruit (0 à 31) ; bit 7 : pas de bruit |
  | 4 | volume 0 à 15 (16 : la voix suit l'enveloppe de l'AY) |
  | 5 | glissement de la hauteur : ajouté à la période à chaque trame (signé ; hors de 0-4095, la hauteur reste) |
  | 6 | glissement du volume, en seizièmes de cran par trame (signé ; -16 : un cran par trame ; arrêt à 0 et 15) |
  | 7 | réservé (0) |

  Note et bruit peuvent être ensemble dans un pas. Le glissement de hauteur ne touche pas
  le bruit (un souffle qui change se fait en plusieurs pas). Le fichier ne garde que des
  périodes : le joueur n'a pas de table de notes.
- Appels : `sx_on` (accroche le joueur au vecteur d'IRQ `$0206`), `sx_off`, `sx_play`
  (A = voix, X/Y = premier pas), `sx_stop`, `sx_quiet`, `sx_env`, `sx_tick` ; `sx_act,x`
  dit si la voix joue (un son en boucle reste à 1).
- **Console à distance active** (`REMOTE ON`, fonction 117 lue par `sx_on`) : rien n'est
  accroché, `sx_play` ne fait rien, `sx_act` reste à 0 ; le programme tourne sans son,
  sans rien changer. L'état est lu une fois, à `sx_on`.
- Le programme ne passe pas par la fonction 116 du BDOS tant que le joueur est en place
  (deux copies du mélangeur). Pendant un accès au disque les interruptions sont coupées :
  `sx_quiet` avant. Le démarrage à chaud rend le vecteur et coupe l'AY.
- Charge : 536 instructions au pire par trame (trois voix qui changent de pas ensemble,
  environ 2 ms).

**Fichier `.SFX`** (aligné sur 8 octets, comme un `.SPR`) : en-tête `SFX`, version 1,
nombre de sons (1 à 255), trois octets à 0 ; puis chaque son : 8 octets (nombre de pas,
trois octets à 0, nom de 4 caractères complété par des espaces), ses pas, et un pas de fin
(durée 0) ou de boucle (durée 255).

**Sur le PC** : `tools/mksfx.py SOURCE.txt SORTIE.SFX` fabrique un `.SFX` d'après un texte
(un bloc-notes d'atelier, pas du GRAPHER : `SON NOM`, une ligne par pas « note bruit volume
durée gl-h gl-v », `FIN` ou `BOUCLE` ; note par son nom, `DO4`, `C#5`, ou par sa période) ;
`--wav SORTIE.wav [--fond NOM]` rend les sons pour les écouter (modèle de l'AY sans
l'enveloppe). `tools/sons/donjon.txt` : dix sons pour le rogue-like (pas, épée, monstre
touché, blessure, or, potion, porte, escalier, mort, gouttes en boucle), à régler à
l'oreille.

## 2. Décidé, pas encore fait

### 2.1 EDSOUND.COM (même nom en français et en anglais)

Éditeur plein écran des `.SFX`, sur le modèle d'EDSPRITE (`docs/edsprite.md`) : un son à
la fois, sur une voix.

     0|  Fichier Edit Son Pas Vue            A
     1|  Pas Note Brt Vol Dur Gl-h Gl-v DONJON
     2|   1  DO 5  --  12   2    0    0 >OR
     3|   2  MI 5  --  12   2    0    0  EPEE
     4|   3  SOL5  --  12   2    0    0  PORTE
     5|   4  DO 6  --  12   6    0   -2  MORT
     6|   5  fin                         GOUT
    20|                                  1/5
    21|                                  4 pas
    22|                                  0,24 s
    23|                                  voix 1
    26|  ESP:jouer RET:d'ici Z-M:notes ^I:liste
    27|  pas 2 Note  octave 5                 *

- **Deux zones** : la grille des pas (saisie) et la liste des sons (sélection), `^I` de
  l'une à l'autre.
- **Colonne Note** : clavier de piano sur la rangée du bas (`Z S X D C V G B H N J M` =
  do, do#, ré... si), chiffres de l'octave, DEL : pas de note ; la note tapée s'entend
  aussitôt. Des chiffres posent une période quelconque, `+` et `-` désaccordent d'une
  unité. La colonne affiche le nom si la période est exactement celle d'une note, sinon le
  nombre.
- **Colonne Brt** : période 0 à 31, DEL : pas de bruit. **Autres colonnes** : nombre tapé,
  ou `+` / `-`.
- **Écoute** : ESPACE joue le son entier, RETURN à partir du pas du curseur ; voix d'essai
  (0 à 2) au choix. Le dernier pas est `fin` ou `boucle`.
- **Touches communes** : `^Z ^X ^C ^V` sur le pas (grille) ou le son entier (liste),
  `^N ^O ^S ^Q`, menus par FUNCT.
- **Menus** : Fichier (comme EDSPRITE) ; Edit ; Son (nouveau, dupliquer, renommer,
  supprimer, avancer, reculer) ; Pas (insérer, supprimer, transposer d'un demi-ton ou
  d'une octave) ; Vue (jouer avec un fond : un autre son en boucle sur une autre voix).
- **Sûreté** : enregistrement par `NOM.$$$` puis renommage, comme EDIT et EDSPRITE.
- **`EDSOUND.CFG`**, en texte comme `EDIT.CFG`, cherché sur le lecteur du `.SFX` puis sur
  `A:` : la ligne `NOTES DO DO# RE RE# MI FA FA# SOL SOL# LA LA# SI` donne les douze noms
  (trois caractères au plus). Sans le fichier : `DO` sur les disquettes françaises, `C`
  sur les anglaises. Surcoût prévu : 0,6 à 0,9 Ko (la lecture d'`EDIT.CFG` fait environ
  600 octets dans EDIT).
- Le joueur est `snd_inc.s`, le même que dans les jeux : ce qu'on entend dans l'éditeur est
  ce que joue le programme.
- Taille prévue : 9 à 12 Ko (EDSPRITE : 10,5 Ko).
- **Mise en œuvre prévue** : reprendre d'`progs/edsprite.s` le démarrage (mode SPLIT
  quitté et rendu, adresses des lignes, `B_MENUBAR`), la boucle et l'aiguillage des touches
  (`dispatch`, tables `cv_`, `av_`, `mv_`, codes de menu `$81`...), la ligne d'état et les
  questions (`st_*`, `ask`, `ask_yn`, `parse_num`, `ask_name`), la mémoire (`mem_ins`,
  `mem_del`, `copy_to`), les fichiers (`load_file`, `save_file`, `parse_name`, `k_open`,
  `k_saveas`, `k_quit`), le curseur (`blink`, `cur_off`, `cur_hide`) ; messages dans
  `progs/msg/fr/edsound.msg` et `progs/msg/en/edsound.msg`. `./build.sh` assemble tout
  `progs/*.s` ; une commande nouvelle doit avoir son mot dans HELP
  (`tools/gen_readme_txt.py`, contrôlé par `build.sh`) et sa place sur les disquettes ;
  essais de fichiers dans `tools/test_fichiers.py`, comme EDSPRITE.

### 2.2 Commandes de GRAPHER

| Commande | Effet |
|---|---|
| `SOUND v p vol d` | son de période p (celle de l'AY, comme le `SOUND` du BASIC), durée en 1/50 s |
| `NOISE v p vol d` | bruit de période 0 à 31 |
| `ENV f p` | enveloppe de l'AY (volume 16 : la voix la suit) |
| `SFX v S$ n` | joue sur la voix v le son de rang n du fichier `.SFX` chargé dans `S$` par `BLOAD` (comme `SSHOW k S$ n`) |
| `QUIET [v]` | coupe une voix, ou tout |
| `PLAYING(v)` | fonction : 1 si la voix joue encore |
| `NOTE(octave, note)` | fonction : période d'une note, pour `SOUND` |

- Tout passe par `snd_inc.s` (`SOUND` et `NOISE` : un son d'un pas), pas par la fonction
  116 du BDOS ; de même dans un programme traduit, et pour un Oric seul (`GRXASM /O`), où
  le joueur se branche sur l'interruption du socle `ORIC.INC` (`o_irq`) : à étudier.
- Dans un jeu, une voix par rôle : 0 le héros, 1 les monstres et les objets, 2 l'ambiance
  et les jingles.

### 2.3 Plus tard : un éditeur de partition

Un autre programme, où les trois voix se lisent ensemble comme sur une partition. Les sons
d'EDSOUND y servent d'instruments : l'octet réservé de chaque pas dira « tant de demi-tons
au-dessus de la note jouée » (un arpège se transpose) ; les percussions (bruit) se jouent
telles quelles. Le joueur de partition est `snd_inc.s` et, par-dessus, un séquenceur avec
une table des notes. Dans EDSOUND : une colonne « relatif », et le piano joue le son entier
à la hauteur de la touche. Les `.SFX` de la première version restent lisibles (octet
réservé à 0).

## 3. Questions ouvertes

- Partition : une note plus courte ou plus longue que le son de l'instrument le coupe-t-elle,
  ou le dernier pas tient-il jusqu'à la note suivante ?
- Les dix sons de `tools/sons/donjon.txt` sont à régler à l'oreille, sur l'Oric.
