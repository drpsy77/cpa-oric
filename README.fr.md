# CP/A — Control Program for Atmos

[English version](README.md)

*My Oric back to life: create, develop and publish — all on the lovely little machine itself.*

<p><img src="cpa-logo-oricutron.png" width="320" alt="LOGO dessine un arbre"> <img src="cpa-menus-oricutron.png" width="320" alt="Menus déroulants au prompt A>"></p>
<img src="sprites.png" width="320" alt="EDSPRITE, l'éditeur de sprites avec gestion de masque en mode LORES"></p>

- **Faites de votre Oric une station de travail modernisée** : menus déroulants, historique, complétion,
  éditeur et gestionnaire de fichiers plein écran.
- **Écrivez un jeu, dessinez-le, compilez-le** en 6502 rapide, sans jamais quitter la machine.
- **Puis partagez-le** : par la clé USB du LOCI aujourd'hui, sur une simple cassette pour tout
  Oric bientôt.
- **Un système fiable et solide** : sur un vrai Atmos avec un LOCI, des séances de travail entières
  sans un plantage ni un redémarrage.

**L'essayer en cinq minutes.** Téléchargez [`cpa-exemples.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-exemples.dsk), copiez-le sur la clé USB du LOCI
et démarrez, ou lancez-le dans Oricutron (voir plus bas). La disquette s'ouvre sur un
accueil qui montre quoi taper. Au prompt `A>` :

    DIR               ce qu'il y a sur la disquette
    HELP              les pages d'aide (HELP COPY : celle d'une commande)
    GRAPHER CARTE     une île de tuiles tirée au hasard (flèches, Q pour finir)
    GRXASM SERPENT    traduit le jeu du serpent en assembleur...
    ASM SERPENT       ...l'assemble sur l'Oric...
    SERPENT           ...et lance la version compilée
    CMDER             gestionnaire de fichiers plein écran (ESC pour finir)

La touche FUNCT ouvre les menus partout. Ensuite, [`cpa-anim.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-anim.dsk) :
`DEMO` (images et animations) ; [`cpa-logo.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-logo.dsk) : `LOGO DEMO`, puis
`DEMO` (la tortue dessine un arbre).

**Jouez à DONJON**, un rogue-like écrit en GRAPHER : [`cpa-donjon.dsk`](https://github.com/drpsy77/cpa-oric/raw/main/build/cpa-donjon.dsk)
démarre sur le jeu. Monstres, dessins et sons se changent sur l'Oric même, sans recompiler :
voir [`docs/donjon.md`](docs/donjon.md).

**En vidéo** : GRAPHER et la route qui défile de `DEFILE.GRX`.

[![CP/A : démonstration de GRAPHER avec DEFILE](https://img.youtube.com/vi/ax6hLICHst0/hqdefault.jpg)](https://www.youtube.com/watch?v=ax6hLICHst0)

Mini système « à la CP/M » pour Oric Atmos, écrit en assembleur 6502. Version 0.9.

Les disquettes (sauf celle du jeu) ne sont pas dans le dépôt : elles se téléchargent sur la page
[Releases](https://github.com/drpsy77/cpa-oric/releases/latest) (une par une, ou toutes dans
une archive), ou se construisent par `./build.sh`.

- **`cpa.dsk`**, la disquette principale : une disquette amorçable au format du
  contrôleur Microdisc, pour le LOCI (Microdisc : voir plus bas). Le système se charge dans les 16 Ko de RAM
  overlay (`$C000-$FFFF`) cachés sous la ROM BASIC : aucune EPROM à graver, et l'espace des
  programmes reste intact. C'est la disquette système : tous les programmes (sauf LOGO) et
  toute l'aide, sans exemples. Quatre autres disquettes, par usage, démarrent seules avec
  leurs outils : `cpa-anim.dsk` (la démonstration), `cpa-logo.dsk` (LOGO),
  `cpa-exemples.dsk` (les exemples de GRAPHER et d'ASM), `cpa-notes.dsk` (écrire) ; et une
  vierge, `cpa-projet.dsk`, pour son travail en `B:` à côté de la disquette système en `A:`. Chaque disquette existe en français
  et en anglais (`cpa-en.dsk`, `cpa-logo-en.dsk`... `cpa-project-en.dsk`) : mêmes programmes,
  mêmes exemples, avec les messages, les menus, l'aide et les exemples dans la langue de la
  disquette ; sur les anglaises, les exemples ont des noms anglais (`CARTE.GRX` y est
  `MAP.GRX` ; correspondance dans `files/en/noms.txt`). LOGO parle lui aussi la langue de la
  disquette (`AVANCE`, `POUR ... FIN` en français), et `LOGOTR` traduit un programme de
  l'une à l'autre.

## Ce qu'il y a dedans

- Un système compatible dans l'esprit avec CP/M 2.2 : prompt `A>`, fichiers CP/M sur quatre
  lecteurs, programmes `.COM` chargés en `$0500`, scripts `.BAT`, menus déroulants (FUNCT),
  édition de ligne avec historique et complétion par TAB ou ESC, mêmes touches dans tous les programmes (SHIFT et CTRL avec les flèches, CTRL-X/C/V), imprimante, graphisme et son.
- Des commandes de fichiers et de disquettes qui marchent avec un ou plusieurs lecteur(s) (COPY, FORMAT,
  DISKCOPY...), et **CMDER**, un gestionnaire de fichiers plein écran à deux colonnes.
- L'échange de fichiers avec la clé USB du LOCI (EXPORT, IMPORT, USBDIR, CMDER ; texte accentué du Mac ou de Windows mis en ASCII au passage, ou après coup par TXTASCII), avec un répertoire courant propre à CP/A sur la clé et tous ses supports (plusieurs clés, la mémoire interne du LOCI), USBMOUNT pour monter les images de disquette et de cassette (et lancer le BASIC sur une cassette), **TERM**, un terminal série pour un modem WiFi branché sur le LOCI, et **XFER**, l'envoi et la réception de fichiers par ce modem (XMODEM) avec un petit serveur pour le Mac ou un Raspberry Pi, `tools/xfer_server.py` (`docs/loci-modem-wifi.md`) ; tous deux appellent par un nom grâce au fichier `HOSTS` (`TERM MAC`, `XFER R FIC.TXT @MAC`) ; et **REMOTE**, la console à distance : le Mac tape et lit l'écran de l'Oric, quel que soit le programme, par un pilote du système et le démon `tools/remote.py`, dans un navigateur (ordinateur ou téléphone) ou une fenêtre (`REMOTE MAC`), et l'Oric rappelle de lui-même si la liaison tombe ; une vitrine (`tools/vitrine.py`) montre CP/A en boucle à des spectateurs en lecture seule.
- Des outils pour développer sur l'Oric : **EDIT** (éditeur), **HEX** (éditeur hexadécimal),
  **ASM** (assembleur 6502), **DEBUG** (moniteur, désassembleur, pas à pas), et **MKTAP**,
  qui fait une cassette `.TAP` que tout Oric charge sous BASIC par `CLOAD""` (code machine,
  données, ou programme BASIC tapé dans EDIT et codé exactement comme le ferait la ROM), et
  **UNTAP**, qui fait l'inverse : les blocs d'une cassette `.TAP`, un vieux programme BASIC
  rendu en texte pour EDIT (que MKTAP recode à l'identique), le code en `.BIN` ; et **DIS**,
  le désassembleur : du code machine (un bloc de cassette, un `.COM`, la ROM) devient un
  source qu'ASM réassemble à l'identique, les adresses de la ROM nommées.
- **LOGO** en français et en anglais (tortue, décimaux, mots et listes, son ; `LOGOTR`
  traduit un programme de l'une à l'autre) et **GRAPHER**, un petit
  langage de dessin et de jeux (sprites en mode texte, cartes de tuiles plus grandes que
  l'écran, défilement compris), interprété ou traduit en
  assembleur, avec **EDSPRITE**, un éditeur plein écran de ses sprites et caractères,
  et **EDSOUND**, un éditeur de bruitages ;
  `GRXPACK` retire commentaires et espaces inutiles d'un programme qui reste interprété.
  `GRXASM JEU /O` fait d'un jeu traduit un `.TAP` qui tourne sur tout Oric, sans CP/A
  (`CLOAD""`) : des exemples prêts dans `build/tap/`.
- Images HIRES compressées et animations plein écran (VOIR).

## Stabilité

Sur un vrai Oric Atmos avec un LOCI, des séances entières passent sans un plantage ni un
redémarrage : importer des sources de la clé USB avec CMDER, les éditer, assembler un
programme sur l'Oric lui-même (`LOGOTR.COM`), ajouter un score à un jeu GRAPHER, jouer les
animations, ouvrir tous les menus de tous les programmes, et même débrancher la clé USB en
plein travail. Sur l'Oric, où redémarrer après un programme qui a piétiné la mémoire est un
rituel familier, c'est la première chose qu'on remarque. Cela tient à la conception :

- **un contrat mémoire** : le système vit dans la RAM overlay, hors de l'espace des
  programmes ; tout programme est chargé en `$0500` et parle au système par le BDOS et les
  variables documentées de la page 2 (`docs/architecture.md`) ;
- **un démarrage à chaud après chaque programme** : écran texte et console sont remis en
  place, même après une image HIRES plein écran ou un jeu en mode texte ;
- **la reprise** : la mémoire libre est laissée remplie de `$00` (`BRK`), un programme qui
  s'égare s'arrête donc sur `*BRK* at xxxx` ; le bouton RESET rend le prompt
  (`*RESET* at xxxx`) et, pendant un accès disque, attend la fin du secteur : le répertoire
  n'est jamais laissé à moitié écrit ;
- **des erreurs signalées, pas fatales** : un lecteur vide du LOCI, ou la clé USB
  débranchée, donne une erreur BDOS et le prompt ; la clé remise, `DIR` relit la disquette ;
- **des enregistrements sûrs** : EDIT et GRAPHER écrivent par `NOM.$$$`, un disque plein ou
  un RESET laisse l'ancien fichier ou le nouveau, entier (au pire sous `NOM.$$$`).

## Documentation

| Document | Contenu |
|---|---|
| `docs/manuel.md` | mode d'emploi : commandes, lecteurs, scripts, EDIT, HEX, ASM, DEBUG, images, son, programmation |
| `docs/logo.md` | LOGO |
| `docs/grapher.md` | GRAPHER |
| `docs/cmder.md` | CMDER |
| `docs/edsprite.md` | EDSPRITE, l'éditeur de sprites et de caractères |
| `docs/edsound.md` | EDSOUND, l'éditeur de sons |
| `docs/son.md` | son : joueur de séquences, fichiers `.SFX`, EDSOUND et commandes de GRAPHER (spécification de travail) |
| `docs/donjon.md` | DONJON, le jeu de donjon écrit en GRAPHER : le modifier sans recompiler, règles, fichiers |
| `docs/donjon2.md` | DONJON 2, base des épisodes suivants : eau, piliers, salles en L, en T ou en croix |
| `docs/en/` | les documents d'utilisation ci-dessus et le donjon en anglais, ainsi que la vision, l'architecture, la clé USB, le modem WiFi et la console à distance |
| `docs/vision.md` | but de CP/A, public, principes, ce qu'il n'est pas, la 1.0 |
| `docs/architecture.md` | couches, contrat d'interface (BIOS, BDOS, page 2), carte mémoire, conventions |
| `docs/systeme.md` | fonctionnement interne du système |
| `docs/memoire-pages-2-3.md` | variables des pages 2 et 3 |
| `docs/carte-memoire.html` | carte visuelle du système résident, `$C000-$FFFF` (faite par `tools/carte_memoire.py`) |
| `docs/etat.md` | état du projet, liste de la version 1.0 |
| `docs/suite.md` | suite prévue, par priorité |
| `docs/place.md` | réserves de place (système, disquettes) |
| `docs/oric-basic.md` | CP/A pour l'Oric sous BASIC : sortie `.TAP` (MKTAP), jeux GRAPHER autonomes (`GRXASM /O`, `ORIC.INC`), routines pour le BASIC plus tard (spécification) |
| `docs/atelier.md` | construire et tester (outils, émulateurs, bancs d'essai) |
| `docs/essais-materiel.md` | essais sur le vrai Oric |
| `docs/points-de-fonction.md` | mesure : points de fonction IFPUG, algorithmes, lignes, octets, documentation |
| `docs/revue.md` | revue du projet : constats, corrections, lots décidés |
| `docs/fausses-bonnes-idees.md` | idées examinées et écartées, avec leurs raisons |
| `docs/etude-stockage.md` | place sur les disquettes : le format de 80 pistes (fait), les pistes restantes |
| `docs/usb.md` | les clés USB du LOCI depuis CP/A : répertoire courant, montage des disquettes et cassettes, duplication, renommage, effacement (référence du niveau 1) |
| `docs/loci-modem-wifi.md` | relier un modem WiFi (Pico W) au LOCI : firmware, réglage, TERM, XFER |
| `docs/console-distance.md` | pilote série et console à distance : le Mac tape et lit à la place du clavier et de l'écran de l'Oric (REMOTE, `tools/remote.py`, protocole ; en anglais : `docs/en/console-distance.md`) |

## Construire

Il faut Python 3 et l'assembleur `xa` de l'OSDK. Le script `tools/build_xa.sh` le télécharge et
le compile dans `tools/xa` (macOS ou Linux, il faut git et un compilateur C++) :

    ./tools/build_xa.sh
    ./build.sh

`build.sh` prend `tools/xa` s'il existe ; sinon il utilise la variable `XA` ou le `xa` du PATH.

Sur Linux (Raspberry Pi compris), `tools/setup_linux.sh` installe en une fois tout l'atelier de
test : xa, py65 et un Oricutron piloté par script. Voir `docs/atelier.md`.

## Lancer dans Oricutron

Version disque : l'EPROM du Microdisc fait appel à la ROM BASIC 1.1, il faut donc garder
`atmosrom = 'roms/basic11b'` et avoir `roms/microdis.rom`.

    oricutron -m atmos -k microdisc -d build/cpa.dsk


Sur le matériel, copier `cpa.dsk` sur la clé USB du LOCI et démarrer dessus. Les disquettes
ont 2 faces de 80 pistes (658 Ko pour les fichiers) ; celles de 42 pistes des versions
précédentes ne sont plus lues, `tools/mkdisk.py conv` recopie leurs fichiers sur une nouvelle
(`docs/manuel.md`). CP/A fonctionne
dans les émulateurs et sur un vrai Oric Atmos muni d'un LOCI ; les couleurs des menus, peu
lisibles dans certains émulateurs, sont nettes sur un vrai écran.

**Microdisc.** Le lecteur 3″ d'origine du Microdisc est simple face (42 pistes sous
SEDORIC) : il ne lit pas les disquettes de CP/A (2 faces de 80 pistes, images de 1 Mo). Cumulus, Gotek, HxC ou
lecteur 3,5″ double face : jamais essayés, et sans LOCI la clé USB et le réseau manquent.
Aucun portage pour le Microdisc n'est prévu ; si vous y tenez, ouvrez une issue sur ce dépôt
pour en parler. Une démonstration existe pourtant : l'**édition Microdisc**, une disquette
LOGO autonome sur une seule face de 42 pistes (la géométrie de SEDORIC), en français et en
anglais, sans LOCI ni clé USB ; essayée dans Oricutron seulement, figée (branche
`microdisc`) :
[CP/A, édition Microdisc](https://github.com/drpsy77/cpa-oric/releases/tag/microdisc-logo).

**Plusieurs lecteurs.** CP/A gère quatre lecteurs, `A:` à `D:`, comme le
contrôleur Microdisc, le LOCI et Oricutron (un `-d` par lecteur :
`oricutron -m atmos -k microdisc -d build/cpa.dsk -d donnees.dsk`) ; voir `docs/manuel.md`.

**Clock Signal** (macOS, Linux) démarre aussi `cpa.dsk`, et son minutage du lecteur est plus
proche du matériel qu'Oricutron. L'application ne met une disquette que dans `A:` ;
`tools/build_clk_mac.sh` construit sur un Mac (avec Xcode) une version à quatre lecteurs.

Sur l'Oric, `HELP` suivi d'une commande donne son aide (`HELP COPY`, `HELP GRAPHER PLOT` ;
`HELP` seul : la liste des pages).

## Licence

CP/A est distribué sous licence MIT (voir `LICENSE`). Les images `build/*.dsk`
sont fournies prêtes à l'emploi ; `./build.sh` les reconstruit.
