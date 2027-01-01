# Son : bruitages, EDSOUND, commandes de GRAPHER — spécification de travail

Le son d'un jeu est fait de **bruitages et de courtes séquences** (hauteur qui glisse,
volume qui tombe, arpège rapide, bruit), pas d'une mélodie à une note. Trois pièces : un
joueur de séquences sous l'interruption (`progs/snd_inc.s`), un éditeur sur l'Oric
(EDSOUND) et des commandes de GRAPHER, tous trois faits. Ensuite :
le rogue-like (`docs/suite.md`).

## 1. Fait : le joueur de séquences (`progs/snd_inc.s`)

Bibliothèque incluse par un programme (781 octets, ni page zéro ni tampon), essayée par
`python3 tools/test_snd.py` (6502 simulé) : les registres de l'AY sont comparés trame par
trame au modèle de `tools/mksfx.py`. EDSOUND et GRAPHER l'incluent.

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
  | 7 | glissement du bruit, en seizièmes de cran par trame (signé ; positif : plus grave ; arrêt à 0 et 31) |

  Note et bruit peuvent être ensemble dans un pas, chacun avec son glissement. L'AY n'a qu'un
  générateur de bruit : si deux voix en font, le glissement de l'une s'entend sur l'autre. Le fichier ne garde que des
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
- Charge : 615 instructions au pire par trame (trois voix qui changent de pas ensemble,
  environ 2 ms).

**Fichier `.SFX`** (aligné sur 8 octets, comme un `.SPR`) : en-tête `SFX`, version 1,
nombre de sons (1 à 255), trois octets à 0 ; puis chaque son : 8 octets (nombre de pas,
trois octets à 0, nom de 4 caractères complété par des espaces), ses pas, et un pas de fin
(durée 0) ou de boucle (durée 255).

**Sur le PC** : `tools/mksfx.py SOURCE.txt SORTIE.SFX` fabrique un `.SFX` d'après un texte
(un bloc-notes d'atelier, pas du GRAPHER : `SON NOM`, une ligne par pas « note bruit volume
durée gl-h gl-v gl-b », `FIN` ou `BOUCLE` ; note par son nom, `DO4`, `C#5`, ou par sa période) ;
`--wav SORTIE.wav [--fond NOM]` rend les sons pour les écouter (modèle de l'AY sans
l'enveloppe). `tools/sons/donjon.txt` : dix sons pour le rogue-like (pas, épée, monstre
touché, blessure, or, potion, porte, escalier, mort, gouttes en boucle), à régler à
l'oreille.

## 2. EDSOUND, commandes de GRAPHER

### 2.1 Fait : EDSOUND.COM

Éditeur plein écran des `.SFX`, essayé avec le même joueur que les jeux : `docs/edsound.md`.
`DUN.SFX` sur `cpa.dsk` vient de `tools/sons/donjon.txt`
(`python3 tools/mksfx.py tools/sons/donjon.txt files/dun.sfx`).

### 2.2 Fait : commandes de GRAPHER

`SOUND`, `NOISE`, `ENV`, `SFX`, `QUIET`, `PLAYING(v)`, `NOTE(o,n)`, en interprété et en
traduit : `docs/grapher.md` § 8.1. Tout passe par `snd_inc.s`, pas par la fonction 116 du
BDOS. La voix de chaque son est au choix du programme.

Pas encore fait : le son d'un programme pour un Oric seul (`GRXASM /O`), où le joueur se
branchera sur l'interruption du socle `ORIC.INC` (`o_irq`).

### 2.3 Plus tard : un éditeur de partition

Un autre programme, où les trois voix se lisent ensemble comme sur une partition. Les sons
d'EDSOUND y servent d'instruments : un pas pourra dire « tant de demi-tons
au-dessus de la note jouée » (un arpège se transpose), par un des bits libres de l'octet 2
(4 à 6), le nombre de demi-tons à la place de la période ; les percussions (bruit) se jouent
telles quelles. Le joueur de partition est `snd_inc.s` et, par-dessus, un séquenceur avec
une table des notes. Dans EDSOUND : une colonne « relatif », et le piano joue le son entier
à la hauteur de la touche. Les `.SFX` de la première version restent lisibles (bits
libres à 0).

## 3. Questions ouvertes

- Partition : une note plus courte ou plus longue que le son de l'instrument le coupe-t-elle,
  ou le dernier pas tient-il jusqu'à la note suivante ?
- Les dix sons de `tools/sons/donjon.txt` sont à régler à l'oreille, sur l'Oric
  (`EDSOUND DUN`).
