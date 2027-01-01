# CP/A — architecture et contrat d'interface

Ce document est la référence de CP/A : un système chargé depuis une disquette
(`build/cpa.dsk`) dans la RAM overlay, enrichi par des programmes `.COM` — état dans
`docs/etat.md`. La version ROM de 16 Ko des débuts est abandonnée : les commandes majeures
sont des `.COM` qui n'y tiendraient pas, et un programme pour un Oric seul se fait par
`GRXASM /O` et `.TAP` (`docs/oric-basic.md`). Le contrat ci-dessous est ce que les
programmes déjà écrits attendent : il ne change pas sans accord.

## 1. Les couches

| Couche | Rôle | Où |
|---|---|---|
| BIOS | matériel : clavier, écran, console, IRQ 50 Hz, reprise après plantage, disque, port série et console à distance | `src/bios.s`, `src/disk.s`, `src/serial.s` |
| BDOS | services numérotés comme CP/M 2.2 (`JSR $0203`, X = fonction) | `src/bdos.s`, `src/fs.s`, `src/gfx.s`, `src/snd.s` |
| CCP | prompt `A>` et commandes internes (la ligne est lue par `src/rline.s`, BDOS 10) | `src/ccp.s`, `src/ccp_gfx.s`, `src/ccp_disk.s`, `src/put.s`, `src/script.s` |
| Menus | barre de menus déroulants (FUNCT) | `src/menu.s` |
| Programmes | fichiers `.COM` chargés en `$0500` (un nom sans `.COM` se rabat sur le script `.BAT`) | `progs/*.s` |

**Règle de placement** (pour toute nouvelle fonction) :

1. Ce qui touche au matériel ou doit tourner sous interruption → **BIOS**.
2. Un service que plusieurs programmes utiliseront (graphisme, son, fichiers) → **BDOS**, avec un
   numéro de fonction et un bloc de paramètres `[op, p1..p5]` comme les fonctions 115 et 116.
3. Une commande instantanée ou utile dans les scripts → **CCP** (commande interne), seulement si
   la place le permet.
4. Tout le reste → **programme `.COM`** : il ne coûte rien tant qu'on ne le
   lance pas.

## 2. Contrat d'interface

### Table BIOS (`$C000`, 3 octets par entrée)

`$C000` BOOT, `$C003` WBOOT, `$C006` CONST, `$C009` CONIN, `$C00C` CONOUT, `$C00F` LIST,
`$C012` PUNCH, `$C015` READER, `$C018` HOME, `$C01B` SELDSK, `$C01E` SETTRK, `$C021` SETSEC,
`$C024` SETDMA, `$C027` READ, `$C02A` WRITE, `$C02D` MENUBAR. Version disquette : SELDSK
prend A = lecteur (0-3) et rend A = 0, ou `$FF` si le lecteur est absent ou illisible ; READ et
WRITE agissent sur ce lecteur, même illisible (FORMAT écrit ainsi le répertoire d'une
disquette qu'il vient de formater) ; SETSEC prend un secteur logique de 0 à 2 719.

Les entrées existantes ne bougent jamais ; une nouvelle entrée s'ajoute à la fin (`$C030`…).
LIST imprime A sur le port Centronics (port A du VIA, strobe PB4, accusé CA1 attendu 2 ms au
plus ; Oricutron écrit dans `printer_out.txt`). PUNCH et READER : port série
(option `SERIE` ; port posé par la fonction 117). PUNCH envoie A,
attend l'émetteur libre 5 s au plus et rend A = 0, C = 0 (parti) ou A = `$FF`, C = 1 (pas
parti, ou aucun port). READER attend un octet et le rend dans A ; `$1A` (^Z) tout de suite
si aucun port n'est posé ou si la console à distance est active, et dès qu'une touche est
tapée (elle reste dans le tampon). Sans pilote série : PUNCH ne fait rien, READER rend
`$1A`.

### Codes du clavier (CONIN, fonctions 1, 6, 10)

ASCII ; DEL `$7F` ; flèches `$08` gauche, `$09` droite, `$0A` bas, `$0B` haut ; avec SHIFT
`$F0-$F3`, avec CTRL `$F4-$F7` (même ordre). CTRL + lettre : 1-26, sauf CTRL-H à CTRL-K :
28-31 (TAB = CTRL-I = 29) ; CTRL-ESPACE et CTRL-@ : 0 ; CTRL-[ : 27 ; CTRL avec une autre
touche : rien. FUNCT : menus (codes `$81` et suivants choisis par le programme).

### Vecteurs et page 2

| Adresse | Contenu |
|---|---|
| `$0200` / `$0203` | `JMP WBOOT` / `JMP BDOS` |
| `$0206` / `$0209` | `JMP` IRQ / NMI, détournables (DEBUG s'en sert) |
| `$020C` | haut de la TPA (mot) : `$B400` en texte, `$A000` en SPLIT, moins si un plafond est posé |
| `$020E` | `SCR_PROG` : 1 = un programme a l'écran texte entier (LORES) ; la console est muette (ni menus, ni voyants, FUNCT et CTRL-T sans effet) ; remis à 0 au démarrage à chaud |
| `$0210-$0214` | console : curseur X, Y, visible, actif, clignotement |
| `$021B` | compteur 50 Hz (mot) |
| `$02A3` | 1 = pause en fin d'écran |
| `$02A9` | plafond de la TPA (page ; 0 = aucun), remis à 0 au démarrage à chaud |
| `$0244` | 1 = une ligne laissée par CHAIN attend dans `$0400` (interne au système) |
| `$0245` | imprimante : bit 0 = CTRL-P actif, bit 7 = suspendu pendant l'édition d'une ligne (interne) |

Les autres variables de la page 2 sont internes (liste complète, page 3 comprise : `docs/memoire-pages-2-3.md`). La partie
publique est dans `progs/cpa.inc`, que tout programme inclut.

### Fonctions du BDOS

| N° | Fonction |
|---|---|
| 0-12 | console et système, comme CP/M 2.2 (la 3 et la 4 : READER et PUNCH du BIOS ; la 5 imprime sur le port Centronics) ; la 10 édite la ligne (flèches, insertion, historique ; complétion des noms de fichiers par TAB ou ESC ; CTRL-C n'y fait un démarrage à chaud que sur une ligne vide du prompt du CCP), 126 caractères au plus |
| 13-25, 30, 33-36 | fichiers (CP/M 2.2, accès direct, attributs) ; lecteurs A: à D: (octet 0 du FCB : 0 = courant, 1 = A:... ; 14 choisit le lecteur courant, 24 rend les lecteurs lus, 25 le lecteur courant) ; les entrées du répertoire rendues par 17 et 18 sont celles du format de la disquette (§ 2, « Disquette ») |
| 26 | adresse DMA |
| 47 | CHAIN (comme CP/M 3) : A/Y = ligne de commande terminée par 0 (78 caractères au plus), exécutée par le CCP après un démarrage à chaud ; ne revient pas |
| 115 | graphisme du mode SPLIT : bloc `[op, p1..p5]`, op 0-13 |
| 116 | son AY-3-8912 : bloc `[op, p1..p5]`, op 0-8 (7 SYNC : départ simultané des voix, 8 MIXER : son et bruit d'une voix) |
| 117 | port série et console à distance : bloc `[op, p1..p5]` ; op 0 état -> A (bit 0 port posé, bit 1 console active, bit 2 liaison perdue), X = octet bas du port ; op 1 pose le port (p1 = octet bas : `$80` LOCI, `$1C` Oricutron, 0 aucun) ; op 2 console active (`$FF` sans port) ; op 3 coupée ; op 4 numéro à rappeler si le démon se tait 10 s (p1, p2 : chaîne `ATDT-hôte:port`, CR, 0 ; 40 caractères au plus, sinon `$FF`) (`docs/console-distance.md`) |

Numéros libres pour l'avenir : 37-46, 48-114 et 118 et suivants. Une fonction liée à une
option de construction (`SERIE`) garde son numéro et renvoie `$FF` quand l'option est absente.

### Disquette

2 faces × 80 pistes × 17 secteurs de 256 octets (2 720 secteurs logiques, image MFM_DISK de
1 Mo), blocs de 2 Ko : 331 blocs, dont 2 pour le répertoire de 128 entrées. Format des
entrées : celui de CP/M 2.2 au-delà de 255 blocs (8 numéros de bloc sur 16 bits, poids faible
d'abord ; une entrée = un extent de 16 Ko, EX = son numéro, RC = ses enregistrements).
Entrée 0 : étiquette du format (octet 0 = `$20`, puis `CPA-2X80-2K`), invisible pour le BDOS ;
une disquette qui ne l'a pas est refusée. Constantes `D_NCYL`, `D_NSECT`, `D_DIRLSN`, `D_NBLK`
dans `progs/cpa.inc` ; détail dans `docs/systeme.md` § 3. Les disquettes de 42 pistes (blocs
numérotés sur 8 bits) ne sont plus lues : `tools/mkdisk.py conv` les recopie au nouveau
format.

### Programmes `.COM`

- Chargés et lancés en `$0500` par `JSR` ; retour par `RTS` ou `JMP $0200`.
- Page de base en `$0400` : FCB1 `$045C`, FCB2 `$046C`, paramètres et DMA `$0480`.
- Page zéro libre : `$0000-$00DF` (`$E0-$FF` au système ; DEBUG échange `$D0-$DF`).
- Un programme respecte le haut de la TPA (`$020C`) au lieu d'une adresse fixe.

## 3. Carte mémoire

| Zone | Contenu |
|---|---|
| `$0000-$04FF` | page zéro, pile, page 2 (système), page de base |
| `$0500-$B3FF` | TPA (programmes) ; `$A000-$B3FF` = image en SPLIT ; en HIRES plein écran (programme avec `progs/hires.inc`), image `$A000-$BF3F` qui recouvre aussi la police, les zones de `$B800-$BB7F` et l'écran texte |
| `$B400-$BFDF` | `$B400-$B4FF` : adresses des lignes de points du mode SPLIT (`g_ylo`, `g_yhi`), calculées par `font_init` à la place des glyphes des codes 0-31 (des attributs, jamais affichés) ; police, police secondaire (`$B800-$B9FF` : sauvegarde des menus, et noms déjà vus pendant une complétion par ESC ; `$BA00-$BA7F` : ligne en cours d'édition ; `$BA80-$BB7F` : historique des lignes), écran texte |
| `$C000-$FFFF` | RAM overlay chargée depuis la disquette : code jusqu'à `$F5C8` au plus (`SYS_END` ; fin réelle : `rom_end`, affichée par `./build.sh`), puis cartes d'allocation des 4 lecteurs (`ALV`, `$F5C8-$F66F`), tampons (ligne de commande `$F670`, DO `$F6C0`), fenêtre `$F7C0-$FCFF` (une banque à la fois en `$F7C0-$F9FF` : PUT, chargé avec le système, ou IMG, lue dans `CPA.BNK` quand elle sert ; ou GFX, les tracés du SPLIT, jusqu'à `$FBFF` sur le tampon de PUT ; tampon de PUT `$FA00` ; démarrage à froid ; `docs/systeme.md` § 6), variables du BDOS `$FD00` (`$FD00-$FD03` : bloc et compte du BDOS, `$FD04-$FD12` : banques, `$FD13-$FD21` : pilote série, `$FD22` : `gfx_ko`, `$FD23-$FD26` : plafonds du pilote série, `$FD27-$FD57` : rappel et plafond des totaux du pilote série, puis variables ; `win_id` `$FDF8` : contenu de la fenêtre ; libres : `$FDFC-$FDFF`), tampon de secteur `$FE00`, page `$FF00-$FFF9` chargée avec le système (tables `src/tables_ff.s`, `rl_keys.s`, `menu_col.s` jusqu'à `$FFEF`, puis libre ; elle ne reçoit que des données ou des routines autonomes, car elle n'est pas contiguë au code), vecteurs `$FFFA` |

## 4. Construire et tester

Détail complet (outils, scénarios, installation sur Raspberry Pi) : `docs/atelier.md`.

    ./tools/setup_linux.sh [roms]    # une fois, sur Linux : xa, py65, Oricutron de test
    ./build.sh                       # build/cpa.dsk et les autres disquettes (+ contrôles de taille)
    tools/smoke_test.sh              # construction + démarrage de la disquette dans l'émulateur
    tools/test_asm.sh                # ASM.COM doit redonner les octets de xa
    tools/test_logo.sh               # LOGO.COM : scénarios comparés aux références
    tools/test_grapher.sh            # GRAPHER.COM, GRXASM.COM : calculs, boucles, erreurs (sans émulateur)
    LANGUE=en tools/test_grapher.sh  # les mêmes en anglais, contre les références traduites
    tools/test_inc.sh                # bibliothèques allégées de la disquette == originaux
    tools/test_lib.sh                # GRX.LIB (précompilée) : mêmes programmes traduits que par les .INC
    tools/test_exemples_en.sh        # exemples .GRX traduits : même code que les originaux
    python3 tools/test_fp.py         # décimaux (progs/fp_inc.s) contre un calcul exact
    python3 tools/test_anim.py       # images .HIZ et animations .ANI (h_unz, VOIR)
    python3 tools/pf_mesure.py --ecrire   # mesures et totaux de docs/points-de-fonction.md
    python3 tools/test_fichiers.py   # EDIT, GRAPHER : disque plein, R/O, RESET pendant l'écriture
    tools/test_mktap.sh              # MKTAP.COM == tools/mktap.py, puis CLOAD sous BASIC 1.1
    python3 tools/test_bas.py        # .BAS : codage de mktap.py == ROM 1.1 (6502 simulé)
    python3 tools/test_untap.py      # UNTAP.COM == tools/untap.py, aller-retour BASIC par mktap.py
    python3 tools/test_txtascii.py   # TXTASCII.COM (asc_inc.s) == ascii_oric de xfer_server.py, deux codages, jokers
    python3 tools/test_dis.py        # DIS.COM : source réassemblé (xa, ASM.COM) == fichier, .COM et ROM 1.1
    python3 tools/test_dis65.py      # dis65.py (PC) : source réassemblé == fichier ; tables : source décalé == original décalé
    python3 tools/test_grxopt.py     # grxopt.py (PC) : programme traduit allégé == original (affichage, mémoire, variables)
    python3 tools/test_grxpack.py    # GRXPACK.COM == tools/grxpack.py ; programme compact == original (GRXASM, GRAPHER)
    python3 tools/test_help.py       # HELP.COM : chaque mot mène à sa page (fr, en ; 6502 simulé)
    tools/test_oric.sh               # GRXASM /O, ASM /T : refus, .TAP sous BASIC 1.1 (build/tap/)
    tools/test_xfer.sh               # XFER.COM et xfer_server.py dans Oricutron (modem simulé)
    tools/test_remote.sh             # console à distance : pilote, REMOTE, remote.py (~6 min)
    python3 tools/test_fdc.py        # pilote disque : contrôleur qui ne répond plus (6502 simulé)
    python3 tools/test_fs.py         # fichiers : fin de fichier, ajout après la fin (6502 simulé)
    python3 tools/test_snd.py        # joueur de sons (progs/snd_inc.s) == modèle de mksfx.py (6502 simulé)
    python3 tools/test_edsound.py    # EDSOUND : frappes au hasard contre un modèle, écoute, fichiers (6502 simulé)
    python3 tools/test_mou.py        # souris du LOCI (progs/mou_inc.s) : LOCI simulé, 6502 simulé

- `build.sh` refuse un système disque qui dépasse `SYS_END` (`$F5C8`), une fenêtre qui déborde (PUT après
  `$FA00`, démarrage à froid après `$FD00` ; par `tools/mkbnk.py` : IMG après `$FA00`, GFX après
  `GFX_END`), une page `$FF00` qui atteint les vecteurs (`$FFFA`) ;
  il affiche les marges.
- Tests dans Oricutron : `tools/run_test.sh` (frappe simulée et vidage mémoire, avec le patch
  `tools/oricutron-testhook.patch` ; `DSK=` pour la disquette) et
  `tools/screen.py` (texte de l'écran).
- `tools/run_com.py` exécute un `.COM` dans un 6502 simulé avec un BDOS minimal (sans écran).
- Matériel : essayé sur Oric Atmos + LOCI. Les couleurs des menus sont
  meilleures sur un vrai écran que dans certains émulateurs.

**Quels tests pour quel changement** (proportionnés au risque ; `test_logo.sh` dure ~25 min) :

| Changement | Tests |
|---|---|
| Toujours | `./build.sh` (taille, marge) et `tools/test_asm.sh` |
| Système (BIOS, BDOS, CCP, menus) | en plus : essai Oricutron ciblé sur ce qui change, `tools/smoke_test.sh` |
| LOGO.COM, `fp_inc.s`, `ltxt_inc.s`, ou les fonctions BDOS 10, 47, 115, 116 | en plus : `tools/test_logo.sh` |
| `fp_inc.s` | en plus : `python3 tools/test_fp.py` |
| MKTAP.COM, `tools/mktap.py`, `progs/bas_tab.s`, `progs/bcr_inc.s` | en plus : `tools/test_mktap.sh` (lance aussi `tools/test_bas.py`) et `python3 tools/test_untap.py` |
| UNTAP.COM, `tools/untap.py` | en plus : `python3 tools/test_untap.py` (~3 min) |
| TXTASCII.COM, `progs/asc_inc.s` (aussi dans IMPORT et CMDER), `ascii_oric` de `tools/xfer_server.py` | en plus : `python3 tools/test_txtascii.py` (~1 min) ; pour IMPORT et CMDER, essai Oricutron d'une copie `/T` (`ORIC_LOCI`) |
| GRXPACK.COM, `tools/grxpack.py`, ou la lecture d'une ligne par GRAPHER et GRXASM (espaces, `;`, commande au texte libre) | en plus : `python3 tools/test_grxpack.py` (long : chaque programme est traduit deux fois ; `cas` ou des noms en argument pour un essai ciblé) |
| HELP.COM, `tools/gen_readme_txt.py` (aide), une commande ajoutée | en plus : `python3 tools/gen_readme_txt.py`, puis `python3 tools/test_help.py` (~2 min ; `--tout` : tous les mots) |
| DIS.COM, `progs/dis_inc.s`, `progs/asm_tab.s`, `tools/atmos_sym.txt` | en plus : `python3 tools/test_dis.py` (~10 min ; noms de `.COM` en argument pour un essai ciblé) |
| `tools/dis65.py` | `python3 tools/test_dis65.py` (~10 s) |
| `tools/grxopt.py`, ou le code que GRXASM produit (`grxasm.s`, `grxc_inc.s`, `grxd_inc.s`) | `python3 tools/test_grxopt.py` (~15 min ; noms en argument pour un essai ciblé) |
| ASM.COM (option `/T`) | en plus : `tools/test_oric.sh` |
| ASM.COM (`#lib`), GRXASM.COM (`kb_lib`), `tools/mk_lib.py`, une bibliothèque des programmes traduits | en plus : `tools/test_lib.sh` (~30 min ; noms en argument pour un essai ciblé) |
| XFER.COM, TERM.COM, `acia_inc.s`, `tools/xfer_server.py` | en plus : `tools/test_xfer.sh` (~4 min) ; pour TERM, essai Oricutron en boucle (`serial = 'loopback'`) |
| `src/serial.s`, REMOTE.COM, `tools/remote.py`, la fonction 117, PUNCH, READER | en plus : `tools/test_remote.sh` (~6 min) et `tools/test_xfer.sh` |
| GRAPHER.COM, GRXASM.COM (`grx*_inc.s`, `arr.inc`, `fil.inc`, `spr.inc`, `snd.inc`), `hires.inc`, `oric.inc` | en plus : `tools/test_grapher.sh` (et `LANGUE=en` si un message change), `tools/test_inc.sh`, `tools/test_oric.sh`, essai Oricutron des exemples `.GRX` (dessin) |
| EDIT (ouverture, enregistrement), `fil.inc`, `src/fs.s`, `src/disk.s` | en plus : `python3 tools/test_fichiers.py` (~10 min ; `--vite` pour un balayage plus lâche) ; pour `src/fs.s`, aussi `python3 tools/test_fs.py` ; pour `src/disk.s`, aussi `python3 tools/test_fdc.py` |
| `progs/mou_inc.s` (souris du LOCI) | en plus : `python3 tools/test_mou.py` (quelques secondes) |
| `progs/snd_inc.s`, `tools/mksfx.py` | en plus : `python3 tools/test_snd.py` et `python3 tools/test_edsound.py` |
| EDSOUND.COM | en plus : `python3 tools/test_edsound.py` (~30 s) et `python3 tools/test_fichiers.py EDSOUND` |
| VOIR.COM, `hires.inc` (`h_unz`), `anim.inc`, `lzhir.py` | en plus : `python3 tools/test_anim.py` (images et animations dans le 6502 simulé) |
| Avant un commit de version, ou sur demande | tout |

## 5. Conventions

- Fichiers `progs/*_tab.s` (tables) et `progs/*_inc.s` (bibliothèques) : inclus par un
  programme, jamais assemblés seuls. `progs/hires.inc` est une bibliothèque livrée sur les
  disquettes (`HIRES.INC`, nom 8.3 pour ASM) ; ses étiquettes internes commencent par `hz_`
  pour ne gêner aucun programme. `progs/grx.inc` (`GRX.INC`) est la bibliothèque d'exécution
  des programmes traduits par `GRXASM NOM` (ou `GRAPHER NOM /A`) ; `progs/oric.inc`
  (`ORIC.INC`) remplace `CPA.INC` pour ceux qui sont traduits pour un Oric seul
  (`GRXASM NOM /O` : `.TAP` sans CP/A, `docs/grapher.md` § 12.1). `progs/arr.inc` (`ARR.INC`,
  tableaux), `progs/fil.inc` (`FIL.INC`, fichiers de données) et `progs/spr.inc` (`SPR.INC`,
  sprites en mode texte) servent à l'interpréteur et aux programmes traduits. `progs/anim.inc` (`ANIM.INC`) joue les
  animations `.ANI` ; il s'inclut avant `HIRES.INC`, qui reste à la fin du programme (ses
  tables suivent `h_end`), et utilise aussi les étiquettes internes `hz_`.
- Écran au programme. HIRES plein écran : une convention, pas une fonction du contrat. Un programme qui met `$1E`
  en `$BFDF` hors du mode SPLIT a l'écran pour lui ; le système le reconnaît (`hires_on`) et
  n'y dessine rien (FUNCT ignoré, voyants, curseur éteint par le programme) ; le démarrage à
  chaud remet le texte, la police et un historique vide.
  Écran texte (LORES, `h_lores` de `hires.inc`) : `SCR_PROG` (`$020E`) à 1, mêmes effets
  (FUNCT et CTRL-T arrivent au programme comme des touches) ; `h_text` et le démarrage à chaud
  rendent la console.
- Affichage et PUT : un programme dont la sortie doit pouvoir être capturée par
  `PUT fichier programme` affiche par le BDOS (fonctions 2 et 9), pas par CONOUT du BIOS
  (`B_CONOUT`) : l'entrée du BDOS vide le tampon de PUT (768 octets). Par CONOUT seul, ce qui
  dépasse le tampon entre deux appels du BDOS est perdu (`PUT: end lost`).
- Assembleur : syntaxe `xa` de l'OSDK. Les programmes de `progs/` restent dans le sous-ensemble
  compris par ASM.COM (pas de `&étiquette`, pas de `#define`) : `tools/test_asm.sh` le vérifie.
  Le système (`src/`) peut utiliser tout `xa`.
- Pièges de `xa` : une étiquette locale de bloc `.( .)` ne peut pas porter le nom d'une
  étiquette globale déjà définie ; pas d'étiquette nommée comme une instruction ; branchements
  limités à ±127 octets (passer par un `JMP`).
- Textes à l'écran : ASCII sans accents, 37 colonnes au plus pour une ligne complète (la 38e
  provoque un retour à la ligne automatique en plus). Messages du CCP en anglais court ; menus,
  aide et programmes en français sur `cpa.dsk`, en anglais sur `cpa-en.dsk` (ci-dessous).
- Commentaires et documentation en français.
- **Deux langues** : tout ce qui est produit, système compris, existe
  en français et en anglais (`cpa.dsk`, `cpa-en.dsk`). Système : barre de menus et messages
  de la console dans `src/msg/fr/sys.msg` ou `src/msg/en/sys.msg` (mêmes étiquettes),
  `build.sh` assemble `cpa_sys.bin` et `cpa_sys_en.bin` et contrôle la marge des deux (la
  française, plus longue, est la contrainte) ; les messages courts du CCP sont en anglais
  dans les deux.
- Messages des programmes en deux langues : chaque programme traduit inclut ses messages
  (`#include "nom.msg"`, nom de 8 caractères au plus pour ASM), pris dans `progs/msg/fr/`
  ou `progs/msg/en/` (mêmes étiquettes ; la touche « oui » est la constante `K_YES`, `O` ou
  `Y`). `build.sh` assemble deux fois : `build/progs` (français, `-I msg/fr`) et
  `build/progs-en` (`-I msg/en -I msg/fr` : un programme pas encore traduit garde ses
  messages français), puis `cpa-en.dsk`. ASM n'ayant qu'un niveau d'inclusion, une
  bibliothèque ne contient pas de `#include` : le programme inclut les messages de
  `loci_inc.s` (`loci.msg`) juste avant elle. Les menus d'un programme (FUNCT) sont dans
  son fichier de messages, largeur comprise ; les autres touches de réponse ont aussi leur
  constante (`K_ALL`, « tous » : `T` ou `A`). Les fichiers livrés qui ont une version
  anglaise sont dans `files/en/`, sous leur nom anglais en minuscules (sauf quand un même
  nom a un contenu différent selon la disquette : l'accueil, `ACCUEIL.TXT`, dans
  `files/accueil/NOM/` et `files/en/accueil/`, troisième colonne de `files/en/noms.txt`).
- **Disquettes jumelles** : chaque disquette française a sa jumelle anglaise (`cpa-en.dsk`,
  `cpa-logo-en.dsk`... `cpa-project-en.dsk`), faite par la même ligne de `build.sh`
  (`disque`). `files/en/noms.txt` donne pour chaque fichier livré son nom anglais ;
  `tools/en_files.py` en tire les fichiers de l'anglaise (programmes de `build/progs-en`,
  bibliothèques de `build/src-en`, exemples traduits) et refuse un exemple sans traduction ;
  `--jumelles` vérifie, à chaque construction, que l'anglaise a les fichiers de la française
  (noms traduits, mêmes attributs). Un exemple traduit garde le code de l'original : seuls les
  commentaires, les textes affichés et les noms (sous-programmes, procédures, fichiers cités)
  changent, aux mêmes colonnes de l'écran ; `tools/test_exemples_en.sh` le vérifie pour les
  `.GRX` (même `.ASM` par GRXASM). Un changement de l'un est reporté dans l'autre. Les `.LOG`
  anglais sont passés aux primitives anglaises par LOGOTR (`logo.md`). `HELLO.ASM` et
  `GTEST.ASM` anglais (`files/en/*.asm`) donnent les `.COM` de `build/progs-en`
  (`tools/test_asm.sh` les assemble aussi par ASM.COM).
- Aide : `tools/gen_readme_txt.py` produit à la fois README.TXT (notation et renvoi à HELP :
  `files/readme.txt`, `files/en/readme.txt`) et les textes de HELP.COM (`helptab.msg` dans
  `progs/msg/fr` et `progs/msg/en`, compressés en LZSS, décodés par `help.s`), à partir d'une
  liste de pages par langue (mêmes pages, même nombre de lignes : vérifié). **Toute commande
  nouvelle (interne, `.COM`, script livré) reçoit son mot dans HELP**, dans la page de son
  groupe : le générateur s'arrête sinon, et `build.sh` refuse une aide qui n'est pas à jour
  (`gen_readme_txt.py --verifie`). Une page vise deux écrans (50 lignes) ; au-delà, elle est
  signalée. Un mot de GRAPHER ou de LOGO appartient au vocabulaire de son programme
  (`HELP GRAPHER PLOT`), jamais aux mots généraux.
- Bibliothèques sur la disquette (CPA.INC, HIRES.INC, GRX.INC, ANIM.INC, ARR.INC, FIL.INC, SPR.INC, SND.INC, ORIC.INC) : copies sans
  commentaires faites par `tools/strip_inc.py` ; la documentation reste dans `progs/*.inc`.
  Leurs messages sont dans `progs/msg/fr` et `progs/msg/en` (`arr.msg`...) : dans la
  bibliothèque, une ligne `;#msg nom.msg` marque leur place, `strip_inc.py` les y recopie
  dans la langue de la disquette (`build/src`, `build/src-en` pour `cpa-en.dsk`), et un
  programme de `progs/` qui inclut la bibliothèque inclut aussi ses messages, juste après.
  Les huit bibliothèques des programmes traduits (GRX, ARR, FIL, SPR, ANIM, SND, ORIC, HIRES)
  sont en plus marquées par `tools/mark_inc.py` (lignes de commentaire `;@`) : GRXASM n'en
  recopie que les routines utiles (`docs/grapher.md` § 12, § 15). Annotations des sources,
  gardées par `strip_inc.py` pour `mark_inc.py` : `;[` ... `;]` (vérifications de
  l'interpréteur, retirées des copies), `;>a b` et `;&nom` (besoins et lignes d'`ORIC.INC`).
  `tools/mk_lib.py` les précompile ensuite dans `GRX.LIB` (mêmes disquettes) : GRXASM la
  prend quand il la trouve et termine `NOM.ASM` par `#lib "GRX.LIB",...`, qu'ASM relie
  (mêmes octets que par les `.INC`, `tools/test_lib.sh`).
- Git : un commit par livraison, message en français, testé avant. Le dépôt est publié sur
  GitHub (https://github.com/drpsy77/cpa-oric).

## 6. Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `src/` | système (BIOS, BDOS, CCP, menus, graphisme, son, disque) |
| `boot/` | chargeur d'amorçage Microdisc |
| `progs/` | programmes `.COM` et `cpa.inc` |
| `files/` | fichiers copiés tels quels sur la disquette (README.TXT, DEMO.LOG, DESSIN.BAT) |
| `tools/` | outils PC : images disque, tables, tests |
| `docs/` | documentation (index dans `README.md`) |
| `build/` | résultats, non versionnés, sauf la disquette du jeu (`cpa-donjon.dsk`), les sommes des disquettes (`disquettes.md5` : `git status` montre si une image a changé) et les `.TAP` d'exemple (`build/tap/`) ; les disquettes sont publiées par une version GitHub (`.github/workflows/release.yml`, à l'envoi d'une étiquette `vX.Y`) |

## 7. Documentation

Une seule source par sujet, au présent : un document décrit ce qui **est** (ou ce qui est
décidé), sans récit, sans dates de discussion, sans « Pierre a dit ». L'histoire est dans git.

| Sujet | Où |
|---|---|
| but, public, principes, ce que CP/A n'est pas | `docs/vision.md` (critère pour ordonner la suite) |
| contrat, conventions, construction | ce document |
| état, liste de la version 1.0 | `docs/etat.md` (court : relu à chaque conversation) |
| suite prévue | `docs/suite.md` |
| réserves de place | `docs/place.md` |
| fonctionnement interne du système | `docs/systeme.md` |
| mode d'emploi d'un programme | `docs/manuel.md`, ou sa référence (`logo.md`, `grapher.md`, `cmder.md`, `edsprite.md`, `edsound.md`) |
| choix de mise en œuvre d'un programme | section « Mise en œuvre » de sa référence |
| essais sur le vrai matériel | `docs/essais-materiel.md` (lu seulement au besoin) |
| aide sur l'Oric | `tools/gen_readme_txt.py` (HELP.COM, README.TXT) |
| mesure (points de fonction, lignes, octets) | `docs/points-de-fonction.md` |
| revue du projet : constats, lots décidés | `docs/revue.md` |
| idées examinées et écartées, avec leurs raisons | `docs/fausses-bonnes-idees.md` |

- Une spécification de travail suit le même plan : ce qui est fait, « Décidé, pas encore
  fait », « Questions ouvertes ». Une question disparaît dès qu'elle a sa réponse : la
  réponse est intégrée au texte. Une fois le travail livré, la spécification devient (ou
  rejoint) la référence du programme.
- À chaque livraison : la référence du programme, `docs/etat.md` (tailles, marge), `docs/suite.md`,
  `docs/essais-materiel.md` (« À vérifier ») et, si une fonction change,
  `docs/points-de-fonction.md` (§ 2.4) sont mis à jour ; rien n'est raconté.
- `README.md` (anglais) et `README.fr.md` (français) vont ensemble : un changement de l'un
  est reporté dans l'autre. De même pour les documents traduits dans `docs/en/` : ceux
  d'utilisation (`manuel.md`, `logo.md`, `grapher.md`, `cmder.md`, `edsprite.md`, `edsound.md`,
  `donjon.md`) et cinq
  documents internes (`architecture.md`, `vision.md`, `usb.md`, `console-distance.md`,
  `loci-modem-wifi.md`) ; les autres sont en français seulement. `python3 tools/check_en.py`
  signale une traduction en retard (titres, tableaux, exemples).
- Les documents de `docs/en/` décrivent les disquettes anglaises : écrans, menus, questions,
  messages et noms d'exemples y sont ceux de `cpa-en.dsk` et de ses jumelles ; les documents
  français, ceux de `cpa.dsk`.

