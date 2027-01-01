# L'atelier : construire et tester CP/A comme Claude

Ce document décrit comment Claude travaille sur CP/A et comment refaire la même chose sur le
Raspberry Pi 400. Il dit aussi à quoi sert chaque machine.

## 1. Quelle machine pour quoi

| Machine | Rôle | Pourquoi |
|---|---|---|
| **Raspberry Pi 400** | atelier complet : construction, tests automatiques, émulateur piloté par script | c'est un Linux, comme l'environnement de Claude : les mêmes scripts y tournent sans adaptation |
| **Windows 11 (UTM)** | jouer avec CP/A dans Oricutron, à la main | ton usage habituel ; aucun outil à ajouter |
| **Mac** | éditer, `git`, lien avec Claude ; jouer avec CP/A dans Oricutron pour Mac (§ 5 bis) | Oricutron est compilé par GitHub, rien à compiler sur le Mac |
| **iPhone, iPad** | jouer avec CP/A dans Oricutron pour le web (§ 5 ter) | page publiée par GitHub Pages, ROMs gardées dans le navigateur |
| **Oric Atmos + LOCI** | essai final sur le vrai matériel | timing, son et écran réels |

Les fichiers circulent par GitHub : `git push` depuis une machine, `git pull` sur une autre.
Les disquettes ne sont pas dans le dépôt : chaque machine de l'atelier les construit
(`./build.sh`), et la dernière version publiée se télécharge sur la page Releases de GitHub :
Windows et le LOCI n'ont donc jamais besoin de construire quoi que ce soit.

## 2. Comment Claude travaille

Claude n'a ni écran ni clavier d'Oric. Il travaille dans un Linux sans affichage, avec quatre
outils, et suit toujours la même boucle.

### Les outils

1. **`xa`** (l'assembleur de l'OSDK), compilé depuis ses sources. `./build.sh` assemble
   le système disque, l'amorce et les programmes `.COM`, puis fabrique la disquette avec
   `tools/mkdisk.py`. Le script contrôle aussi les tailles (système disque qui
   s'arrête avant ses cartes d'allocation (`SYS_END`, `$F5C8`), page `$FF00` qui n'atteint pas
   les vecteurs).
2. **Oricutron modifié** (`tools/oricutron-testhook.patch`, surtout dans `main.c`). Le
   correctif lit des variables d'environnement à chaque trame (1/50 s) :
   - `ORIC_KEYS` : texte tapé touche par touche, comme sur le clavier de l'Oric (les caractères
     obtenus avec SHIFT, comme `" + ( ) < > ? $ *`, sont tapés avec SHIFT) ;
   - `ORIC_KEYS_AT` : trame où la frappe commence ;
   - `ORIC_DUMP` / `ORIC_DUMP_AT` : fichier et trame du vidage des 64 Ko de mémoire.
   - `ORIC_PASTE` / `ORIC_PASTE_AT` : texte collé comme par F12, et trame du collage.
   - `ORIC_WARP` : l'émulateur va aussi vite qu'il peut au lieu de suivre le temps réel (les
     trames restent les mêmes : un scénario donne le même résultat, 5 à 10 fois plus vite).
     Un Oricutron compilé avant ce réglage l'ignore ; pour le recompiler :
     `rm -rf tools/oricutron && ./tools/setup_linux.sh`.
   - `ORIC_LOCI` : un dossier du PC. L'interface que le LOCI offre au 6502 (registres
     `$03A0-$03BF`, celle du Picocomputer 6502) est alors simulée dans `machine.c`, avec ce
     dossier pour clé USB (`0:`, la mémoire interne, est son sous-dossier `int`). Seules les
     opérations de fichiers et de répertoires sont simulées, et d'un coup (le vrai LOCI fait
     attendre le 6502 dans `$03B0`) ; la casse des noms est ignorée, comme sur une clé FAT ;
     comme le firmware, `O_CREAT+O_TRUNC` ne crée pas un fichier absent de `0:`.
     De quoi essayer EXPORT, IMPORT, USBDIR et CMDER sans le matériel. **Plusieurs clés** :
     les sous-dossiers `usb1` à `usb8` du dossier (le numéro est l'adresse USB, comme sur le
     LOCI ; sans eux, le dossier lui-même est la clé 1), la description de chacune dans
     `usbN.txt` (première ligne, au format du LOCI : `MSC 14.9 GB SanDisk  Cruzer Blade    rev
     1.00`) ; `autres.txt` ajoute d'autres appareils à la liste (`3: HID keyboard`). La liste
     des appareils (opendir d'un chemin vide) est imitée ; renuméroter une clé, c'est renommer
     son dossier. Un répertoire intermédiaire absent est refusé comme sur le LOCI. Montage
     (USBMOUNT) : `mount` met l'image de la clé dans le lecteur (réécrite à l'éjection si elle
     a changé), `umount`, `getcwd` ; la XRAM `$8000-$81FF` est inscriptible (au départ, la
     configuration d'un menu qui aurait monté les disquettes insérées, sous le nom de leur
     fichier) ; `boot` ne démarre rien : il écrit ses drapeaux dans `boot.txt` du dossier et
     répond par une erreur ; `rename` (CMDER).
     `MIA_TRACE=1` écrit chaque opération du LOCI (et sa pile d'échange) sur la sortie
     d'erreur. Le contrôleur de
     disquettes imite aussi celui du LOCI (loci-firmware, `src/mia/oric/dsk.c`) : `$0319`
     se lit `L`, la fenêtre 1 de la XRAM (`$03A8-$03AB`) montre la configuration gardée par
     le menu du LOCI (`LOCI` en `$8000`, lecteurs montés en `$800B`, d'après les disquettes
     insérées), et une commande pour un lecteur sans disquette le bloque pour de bon (état
     occupé, plus aucune commande prise) jusqu'à la fin d'Oricutron, comme le vrai LOCI. Pour un usage à la main, le
     même dossier se donne dans `oricutron.cfg` : `loci = '~/Oric/loci'` (`~/` = dossier
     personnel, chemin relatif = à côté d'Oricutron) ; la variable, si elle existe, l'emporte.

   Il change aussi le collage du presse-papiers (F12) : d'origine, Oricutron ne livre le texte
   qu'à la routine clavier de la ROM BASIC (adresse `$EB78`), que CP/A n'utilise pas. Le texte
   est maintenant tapé sur la matrice du clavier simulé (tables de `src/tables.s`), environ 15
   caractères par seconde (touche 2 trames enfoncée, 1 relâchée ; SHIFT une trame avant), ce qui
   marche avec tout logiciel. Sous CP/A (ROM de l'Oric masquée),
   le collage tient compte du verrouillage des majuscules (`$021A`) pour garder la casse.
   Enfin, les 8 couleurs de l'Oric se règlent dans `oricutron.cfg` : `colour0 = '#000000'` à
   `colour7 = '#FFFFFF'` (RRGGBB en hexadécimal ; une ligne absente garde la couleur d'origine).
   Par exemple `colour3 = '#FFF426'`, un jaune adouci plus lisible sur fond blanc.
   `run_test.sh` ajoute à sa configuration les lignes de la variable `ORIC_CFG`.
   Sur le clavier dessiné (« Show keyboard »), une touche reste enfoncée 3 trames au moins, et
   SHIFT, CTRL, FUNCT collantes sont relâchées avec elle : un toucher bref sur un écran tactile
   est vu par CP/A, qui lit le clavier à 50 Hz.

   L'émulateur tourne dans un écran virtuel (Xvfb), sans son.
3. **`tools/screen.py`** lit l'écran texte (`$BB80`) dans le vidage et l'affiche en texte. Claude
   « voit » ainsi l'écran : les menus, le prompt, les messages d'erreur. Une capture PNG sert
   quand il faut regarder les couleurs ou les graphismes.
4. **`tools/run_com.py`** exécute un `.COM` dans un 6502 simulé en Python (module `py65`), avec un
   petit BDOS qui lit et écrit les fichiers d'un dossier du PC. Il sert pour les programmes sans
   écran, surtout ASM.COM : `tools/test_asm.sh` assemble chaque programme de `progs/` avec ASM.COM
   puis avec `xa`, et compare les octets.

### La boucle

1. Lire les sources et la table des symboles (`build/cpa_sys.sym`, par exemple la ligne `rom_end`).
2. Modifier les sources, puis lancer `./build.sh`. Une erreur d'assemblage s'affiche dans
   `build/*.err`.
3. Écrire un scénario de frappe, lancer l'émulateur, lire l'écran à la trame voulue.
4. Si le résultat est faux, lire des variables dans le vidage (adresses dans `.sym`), corriger,
   puis recommencer à l'étape 2.
5. Relancer les tests des livraisons précédentes (non-régression), puis faire un commit.

Exemple réel : vérifier que `TYPE HIRES.INC` met bien en pause en fin d'écran, que `^C`
interrompt, et que le prompt revient :

    DSK=build/cpa.dsk ORIC_KEYS_AT=400 tools/run_test.sh \
      $'TYPE HIRES.INC\n|\x1cC' 900 /tmp/t
    python3 tools/screen.py /tmp/t.mem

Dans cet exemple, `|` attend 3 s (le temps que la pause s'affiche) et `\x1cC` tape CTRL-C.

### Ce que cette méthode ne voit pas

- **Le son** : l'émulateur tourne sans audio. Claude vérifie seulement la logique (registres,
  durées) ; l'oreille, c'est toi sur le vrai Oric.
- **Le timing réel** du LOCI. Celui d'un vrai lecteur Microdisc (rotation, chargement de la
  tête) se mesure avec le banc Clock Signal (`tools/setup_clk.sh`), pas avec Oricutron.
- **Le rendu des couleurs** sur un vrai écran : les captures donnent une idée, sans plus.

D'où les essais sur matériel, notés dans `docs/essais-materiel.md`.

## 3. Installer l'atelier sur le Raspberry Pi 400

Une seule commande installe tout **dans le dépôt** (`tools/xa`, `tools/pylib/`,
`tools/oricutron/`, tous ignorés par git). Ton Oricutron déjà compilé n'est pas modifié.

    git clone https://github.com/drpsy77/cpa-oric.git cpa-oric
    cd cpa-oric
    ./tools/setup_linux.sh ~/chemin/vers/ton/oricutron/roms

Le script fait quatre choses, et peut être relancé (il ne refait que ce qui manque) :

1. Il installe les paquets manquants avec `apt` (le mot de passe `sudo` est demandé) : `git`,
   `build-essential`, `cmake`, `libsdl2-dev`, `python3`, `python3-pip`, `xvfb`, `imagemagick`.
2. Il compile `xa` depuis les sources de l'OSDK (`tools/build_xa.sh`).
3. Il installe `py65` dans `tools/pylib` (pas dans le Python du système).
4. Il compile Oricutron, à la même version que Claude et avec le correctif de test, puis copie
   `basic11b.rom` et `microdis.rom` depuis le dossier indiqué. Ces deux ROM ne sont pas fournies
   avec les sources d'Oricutron. Sans argument, le script les cherche dans ton dossier personnel.

Ensuite, la vérification complète :

    tools/smoke_test.sh

Le script construit tout, démarre la disquette et tape `DIR`, essaie
l'imprimante, deux disquettes et la fin d'une disquette, et finit par « OK : l'atelier fonctionne ».

Cette procédure a été essayée de bout en bout sur un Linux vierge (Ubuntu 24.04 sur PC). Sur le
Pi, seules les durées changent : comptez quelques minutes pour compiler Oricutron, et plusieurs
minutes pour `test_asm.sh` (environ 1 min 20 s sur le PC de Claude) et `test_logo.sh` (environ
20 min ; `run_test.sh` attend l'émulateur 5 min au plus, `ORIC_ATTENTE` en dixièmes de seconde pour changer : 10 min pour `test_xfer.sh`).

Quand le correctif de test change (`tools/oricutron-testhook.patch`), il faut recompiler
Oricutron : supprimer `tools/oricutron/` puis relancer `./tools/setup_linux.sh`.

## 4. Les commandes de l'atelier

| Commande | Rôle |
|---|---|
| `./build.sh` | construit le système disque `build/cpa_sys.bin` et `build/progs/*.COM` (en français), `build/cpa_sys_en.bin` et `build/progs-en/*.COM` (en anglais), `CPA.BNK` dans les deux (banques de la fenêtre, découpées par `tools/mkbnk.py`), `build/cpa.dsk`, `build/cpa-en.dsk`, et les `.sym` ; affiche les marges des deux systèmes et des banques |
| `tools/smoke_test.sh` | vérifie toute la chaîne (construction + émulateur), dont l'usage à deux disquettes : `GRXASM CARTE /C` sur `cpa-projet.dsk` en B:, bibliothèques lues sur A: ; la fin de la disquette (copie d'un fichier de 640 Ko, blocs au-delà de 255) et le refus d'une disquette sans étiquette du format |
| `tools/test_asm.sh [NOM...]` | ASM.COM doit redonner exactement les octets de `xa` (tous les programmes, en parallèle, ou ceux nommés) |
| `python3 tools/test_fp.py [n]` | `progs/fp_inc.s` (décimaux) dans un 6502 simulé, comparé à un calcul exact |
| `tools/test_logo.sh` | LOGO.COM : scénarios `tools/logo_tests/*.log` comparés aux `.ref` (texte, images) ; `REF=1` réécrit les références |
| `tools/run_test.sh TOUCHES TRAME SORTIE` | émulateur piloté : frappe, vidage, capture |
| `python3 tools/screen.py SORTIE.mem` | écran texte du vidage |
| `python3 tools/oric_ecran.py SORTIE.mem IMAGE.png` | écran du vidage dessiné comme l'ULA (police de CP/A, attributs), pour la console à distance (`docs/console-distance.md` § 9) |
| `tools/test_remote.sh [scenario...]` | console à distance dans Oricutron, en temps réel (~6 min) : le démon `tools/remote.py` tape par son interface HTTP, puis son écran est comparé au vidage (`dir_menu`, `edit`, `cmder`, `split`, `reset`, `tue`, `off`) |
| `python3 tools/test_remote_code.py` | droits de la console à distance (~30 s) : démon réel, passerelle simulée, code absent, faux, changé ; page dans chromium s'il est installé |
| `python3 tools/remote.py serve`, puis `touches`, `ecran`, `attendre` | la console à distance (`docs/console-distance.md` § 9) : piloter le vrai Oric comme `run_test.sh` pilote Oricutron |
| `python3 tools/run_com.py DOSSIER PROG.COM args` | `.COM` dans un 6502 simulé (BDOS minimal) |
| `python3 tools/mkdisk.py ls IMAGE` | contenu d'une disquette |
| `python3 tools/mkdisk.py get IMAGE NOM.EXT [local]` | extraire un fichier (ex. un `.ASM` écrit sur l'Oric) |
| `python3 tools/mkdisk.py put IMAGE local [NOM.EXT]` | ajouter un fichier (texte : fins de ligne mises en CR LF, comme par `new`) |
| `python3 tools/mkdisk.py era IMAGE NOM.EXT` | effacer un fichier |
| `python3 tools/mkdisk.py check IMAGE` | contrôle : secteurs absents ou à CRC faux, entrées invraisemblables, blocs hors disquette ou partagés, puis chaque fichier (entrées des extents qui se suivent sans trou ni doublon, entrées pleines avant la dernière, blocs d'accord avec le nombre d'enregistrements, R/O le même partout). Code 1 s'il y a un **défaut** ; les **avertissements** (code 0) sont les traces d'un travail interrompu, sans danger : `NOM.$$$` resté, fichier vide, bloc libre qui contient des données ou un secteur illisible |
| `python3 tools/mkdisk.py diff AVANT APRES` | fichiers ajoutés (`+`), effacés (`-`), modifiés (`~` : contenu, attributs), secteurs d'amorce ou du système changés (`!`), blocs écrits restés libres ; code 0 si rien n'a changé |
| `python3 tools/test_fichiers.py [--vite] [--garde DOSSIER] [mots]` | sûreté des fichiers : enregistrements qui tournent mal pour EDIT et GRAPHER (§ 4.1) |
| `python3 tools/grx_colig.py FICHIER.GRX` | passe un `.GRX` de l'ancien ordre des tableaux à deux dimensions (ligne, colonne) au nouveau (colonne, ligne) ; `--voir` montre sans écrire ; une seule fois par fichier |
| `python3 tools/test_fs.py` | système de fichiers (6502 simulé, quelques secondes) : fin de fichier rendue à chaque lecture, ajout après la fin, position et taille, pour 100, 128 et 256 enregistrements |
| `python3 tools/test_mou.py` | souris du LOCI (`progs/mou_inc.s`, 6502 et LOCI simulés, quelques secondes) : sans LOCI, départ, mouvements tirés au hasard pour chaque sensibilité contre un calcul en Python, boutons, molette, réglage gardé dans `0:CPA.MOU`, fin |
| `python3 tools/test_snd.py` | joueur de sons (`progs/snd_inc.s`, 6502 simulé) : registres de l'AY trame par trame contre le modèle de `tools/mksfx.py` |
| `python3 tools/test_edsound.py [graine]` | EDSOUND dans un 6502 simulé (~30 s) : frappes au hasard contre un modèle, écran refait en partie == en entier, écoute, fichiers abîmés, `EDSOUND.CFG` |
| `python3 tools/test_donjon.py [-n N] [-v] [DETAGE.COM]` | donjon (`docs/donjon.md`) : tire N étages de chaque profondeur dans un 6502 simulé et contrôle chacun (accessible à pied, salles, monstres, but), version française ou anglaise ; sans `.COM`, traduit d'abord (~5 min) |
| `python3 tools/test_djeu.py [-n N] [-t TOUCHES] [DOSSIER]` | donjon : `DJEU` joué au hasard dans le 6502 simulé, puis contrôle des monstres, de la trace et des salles en mémoire (~1 min 30) |
| `python3 tools/test_txtascii.py [n]` | TXTASCII.COM dans le 6502 simulé (~1 min) : caractères couverts en UTF-8 et en Windows-1252 contre `ascii_oric` de `xfer_server.py`, caractères hors couverture, fins de ligne, suites UTF-8 coupées, n textes au hasard contre un modèle, fichier remplacé ou laissé, destination, jokers ; vaut pour `asc_inc.s`, que IMPORT et CMDER incluent |
| `python3 tools/test_fdc.py` | pilote disque face à un contrôleur qui ne répond plus (6502 simulé, ~15 s) : `disk_read` et `disk_write` doivent échouer, jamais déclarer l'accès bon |
| `python3 tools/mkdisk.py repare IMAGE SORTIE` | réécrit une image saine dans une autre (SORTIE obligatoire), au format de l'image (80 pistes, ou 42 pour une ancienne, avant `conv`), par exemple après Clock Signal, qui en réécrivant une piste ne garde que deux des trois `$A1` de chaque synchronisation (la disquette paraît alors vide à Oricutron et au LOCI) |
| `python3 tools/gen_readme_txt.py` | régénère README.TXT (court) et les pages compressées de HELP.COM, avec leurs mots (`--verifie` : n'écrit rien, erreur si elles ne sont pas à jour ; `build.sh` le lance) |
| `python3 tools/test_help.py` | HELP.COM dans le 6502 simulé : chaque mot mène à sa page, refus compris (français et anglais, ~2 min) |
| `python3 tools/mkspr.py SOURCE.txt SORTIE.SPR` | fichier `.SPR` (sprites ou tuiles de GRAPHER) d'après un dessin en texte (`#` allumé, `o` caché, `.` transparent ; exemple : `tools/spr/tuiles.txt`) |
| `tools/test_inc.sh` | les bibliothèques allégées de la disquette s'assemblent comme les originaux ; marquées (`mark_inc.py`) et avec leurs messages, les programmes traduits, qui en recopient les routines utiles, s'assemblent (xa et ASM.COM) |
| `tools/test_lib.sh [NOM...]` | `GRX.LIB` (bibliothèques précompilées par `tools/mk_lib.py`) : chaque programme de `tools/grapher_tests` et chaque exemple, traduit avec et sans `/O`, donne par `#lib` (ASM.COM) les octets que donnent les `.INC` (xa) ; affiche les instructions de GRXASM et d'ASM (~30 min ; `LANGUE=en`) |
| `python3 tools/mk_lib.py DOSSIER [--verifie]` | précompile les bibliothèques marquées de DOSSIER en `GRX.LIB` (lancé par `build.sh`) ; `--verifie` : lien complet == xa, CP/A et `/O` |
| `LANGUE=en tools/test_grapher.sh` | GRAPHER et GRXASM anglais (`build/progs-en`, `build/src-en`) contre les références françaises traduites par les fichiers de messages (`tools/msg_fr_en.py`) |
| `tools/setup_clk.sh` | installe le banc Clock Signal dans `tools/clk/` (une fois, long) |
| `tools/build_clk_mac.sh` | sur le Mac, avec Xcode : Clock Signal à quatre lecteurs dans `tools/clk-mac/` |
| `tools/clk/clkheadless IMAGE tools/clk/roms SCRIPT` | Clock Signal sans écran : frappe, durées en temps émulé d'un vrai Microdisc (`cmd`), écran texte (`screen`) ; syntaxe en tête de `tools/clk-banc.patch` |

### Sur GitHub, à chaque envoi

- `.github/workflows/tests.yml` (« Construction et tests », une demi-heure), quand les
  sources, les programmes, les fichiers des disquettes ou les outils changent : `xa` et
  py65 installés, `./build.sh`, puis les images du dépôt comparées à celles qui viennent
  d'être construites par leurs sommes (`build/disquettes.md5` ; une construction oubliée
  fait échouer la tâche), disquettes gardées 90 jours comme artefact, `test_asm.sh`,
  `test_fs.py`, `test_fdc.py`, `test_mou.py`, `test_snd.py`, `test_edsound.py`, `test_fp.py`, `test_inc.sh`, `test_grapher.sh` dans les deux
  langues. Restent à lancer chez soi : `smoke_test.sh` et tout ce qui demande Oricutron ou
  les ROM de l'Oric (`test_bas.py`), `test_logo.sh` et `test_lib.sh` (longs).
- `.github/workflows/docs.yml` (« Documents ») : `check_en.py` quand un document change.
- `.github/workflows/release.yml` (« Version ») : à l'envoi d'une étiquette (`git tag v1.0`,
  `git push origin v1.0`), ou quand une version est créée sur la page Releases de GitHub
  (« Draft a new release », étiquette `v1.0` sur `main`), construit les douze disquettes et les attache à la version
  GitHub du même nom, une par une et dans une archive ; les liens des README
  (`.../releases/latest/download/NOM.dsk`) donnent toujours la dernière. La page web
  d'Oricutron est refaite avec la disquette de cette version.

Résultat : onglet Actions du dépôt ; un échec est signalé par courriel au compte GitHub.

### `run_test.sh` en détail

    tools/run_test.sh TOUCHES TRAME SORTIE [options d'Oricutron]

- **TOUCHES** : à écrire avec `$'...'` dans bash pour les codes spéciaux.

  | Code | Touche |
  |---|---|
  | `\n` | Entrée |
  | `~` | DEL |
  | `\x1b` | ESC |
  | `\x01` `\x02` `\x03` `\x04` | flèches gauche, droite, haut, bas |
  | `\x05` | FUNCT (ouvre la barre de menus) |
  | `\x1c` puis une lettre | CTRL + lettre (`\x1cC` = ^C) |
  | `\x06` | bouton RESET (NMI) |
  | `\x0f` puis une touche | SHIFT + touche ; une suite de `\x0f` sans touche est une attente d'une trame chacun (RESET à une trame près : `...\n\x0f\x0f\x0f\x06`) |
  | `\x07` | change la disquette du lecteur A: (voir `DSKSWAP`) |
  | `\x0e` | la touche suivante reste enfoncée 1 s (50 trames) au lieu de 4 : répétition, `INKEY` des jeux |
  | `\|` | pause de 3 s dans la frappe |

  Majuscules et `$ : * # " > < ( )` sont tapés avec SHIFT automatiquement. L'Oric démarre en
  majuscules (voyant `A`) : une minuscule s'affiche en majuscule et une majuscule (avec SHIFT) en minuscule. Pour les
  commandes, cela ne change rien ; pour du texte, tape en minuscules.
- **TRAME** : instant du vidage (50 trames par seconde). L'émulateur s'arrête juste après.
- **SORTIE** : préfixe des résultats `SORTIE.mem` (64 Ko), `SORTIE.png`, `SORTIE.log`.

Variables utiles :

| Variable | Effet |
|---|---|
| `DSK=build/cpa.dsk` | démarre sur la disquette. Elle est copiée, car Oricutron réécrit l'image : l'original ne change pas |
| `DSKB=b.dsk` (`DSKC`, `DSKD`) | disquettes des lecteurs B: à D:, copiées en `SORTIE.b.dsk`... (on y relit ce qui a été écrit). Les lecteurs sont remplis dans l'ordre : avec `DSKB` seul, C: et D: sont vides (essai d'un lecteur absent) |
| `DSKSWAP=b.dsk` | seconde disquette du lecteur A:, copiée en `SORTIE.swap.dsk` : chaque `\x07` de TOUCHES met l'autre (d'abord celle-ci, puis `DSK`, et ainsi de suite), après avoir enregistré celle qui sort. Pour essayer les copies à un seul lecteur (CMDER) ; laisser au programme le temps d'afficher sa demande avant `\x07` (pauses `\|`), car une touche tapée pendant une copie est prise pour un essai d'ESC |
| `ORIC_KEYS_AT=400` | début de la frappe : 400 pour la disquette (environ 6 s de démarrage), défaut 100 |
| `DISK_OPTS` (pour `build.sh`) | options du système disque, par défaut `-DCPLCMD -DSERIE` : complétion des commandes (243 octets) et pilote série (622 octets). Elles font partie de CP/A ; les retirer ne sert qu'à des essais |
| `ORIC_LOCI=dossier` | simule le LOCI et sa clé USB sur ce dossier (EXPORT, IMPORT, USBDIR, CMDER ; plusieurs clés : `usb1` à `usb8`) ; sans elle, ces commandes répondent `LOCI absent` |
| `ORIC_MOUSE=fichier` | avec `ORIC_LOCI` : souris du LOCI (XREG, fenêtre 0 de la XRAM) menée par ce fichier (chemin complet), une ligne par mouvement : `trame boutons dx dy [molette]` (trames croissantes ; boutons : 1 gauche, 2 droit, 4 milieu ; dx, dy en pas de la souris, de -127 à 127 par ligne). Pour EDSPRITE (`docs/edsprite.md` § 3.1) |
| `ORIC_WARP=1` | émulateur sans attente du temps réel (même résultat, bien plus vite) |
| `SHOW=1` | **affiche la fenêtre** sur le bureau du Pi au lieu de l'écran virtuel : pratique pour regarder un scénario se dérouler |

Points à connaître :

- Les touches tapées avant la fin du démarrage sont perdues. Si l'écran ne montre pas ta
  commande, retarde `ORIC_KEYS_AT`.
- Dans le vidage, `$0300-$03FF` (entrées-sorties) vaut zéro. La zone `$C000-$FFFF` montre ce que
  le processeur voit au moment du vidage : la RAM overlay.
- Pour lire une variable :
  `python3 -c "m=open('/tmp/t.mem','rb').read(); print(hex(m[0x280]))"` (ici `vmode`, adresse
  prise dans `build/cpa_sys.sym`).

### 4.1 Sûreté des fichiers : `tools/test_fichiers.py`

Chaque scénario part d'une disquette fabriquée par le script avec `mkdisk.py` (système,
CPA.BNK, GRAPHER.COM, EDIT.COM, EDIT.CFG, les programmes d'essai `tools/fichiers_tests/t.grx` et
`e.grx`, l'ancien fichier, et des fichiers de remplissage pour laisser 0 ou 1 bloc libre, ou
aucune entrée du répertoire), tape la commande dans Oricutron (`ORIC_WARP=1`), puis regarde la
disquette (`check`, `diff`, contenu du fichier visé) et l'écran (message attendu).

| Programme | Scénarios |
|---|---|
| GRAPHER `SAVE`, `BSAVE` (tableau de 4 800 octets, 3 blocs) | normal (référence du nouveau contenu), disque plein (1 bloc libre) avec ou sans ancien fichier, répertoire plein avec ou sans ancien fichier, fichier R/O, RESET balayé |
| GRAPHER `BSAVE SCREEN` (1 bloc) | normal, disque plein (aucun bloc libre) avec ou sans ancien fichier, répertoire plein, R/O, RESET balayé |
| GSAVE du système (`SPLIT`, `GSAVE CIBLE` : image de 5 120 octets, 3 blocs) | normal, disque plein (1 bloc libre) avec ou sans ancien fichier, répertoire plein avec ou sans ancien fichier, fichier R/O, RESET balayé |
| EDIT (document de 5,4 Ko ; CTRL-S, ou « Enreg. sous » par le menu) | normal, disque plein, répertoire plein, document R/O, sous un nom nouveau, sous depuis un document R/O, sous un fichier existant (question, réponse N, réponse O), sous un fichier R/O, document tronqué (40 Ko) puis CTRL-S, document de 32 760 octets sur le disque mais 31 980 en mémoire (rouvert en entier, CTRL-S), RESET balayé |

Attendu : l'ancien fichier intact ou le nouveau complet ; rien de perdu ni d'abîmé ; pas de
`NOM.$$$` qui reste ; le message juste ; `check` sans défaut. **RESET balayé** : `\x06` N
trames après la commande, N de 10 en 10 jusqu'à ce que la disquette soit dans son état final,
puis trame par trame dans la fenêtre où elle change (de 3 en 3 avec `--vite`) ; environ
100 essais par programme, 10 minutes en tout. Deux traces sont tolérées et comptées à part :
`NOM.$$$` resté (RESET pendant l'écriture ; effacé par l'enregistrement suivant du même nom)
et « nouveau en .$$$ » (RESET entre l'effacement de l'ancien et le renommage : le nouveau
contenu est complet dans `NOM.$$$`). `--garde DOSSIER` garde les disquettes, vidages et
captures de chaque essai (`rapport.txt` : écran, check, diff). Le tableau final est en
Markdown. Code de retour 0 si tout est vert.

### Exemples

    # menu Ecran > Mode SPLIT, puis un cercle
    DSK=build/cpa.dsk ORIC_KEYS_AT=400 tools/run_test.sh \
      $'\x05\x02\x02\x04\n|CIRCLE 120 64 40\n' 900 /tmp/g
    # (regarder /tmp/g.png pour le graphisme)

    # un script DO avec un paramètre ($1 = le texte affiché par GTEXT)
    DSK=build/cpa.dsk ORIC_KEYS_AT=400 tools/run_test.sh $'DO DESSIN bonjour\n' 1500 /tmp/s

    # un programme hors émulateur : ASM.COM assemble HELLO.ASM
    mkdir /tmp/a && cp build/progs/ASM.COM /tmp/a && cp progs/hello.s /tmp/a/HELLO.ASM \
      && cp progs/cpa.inc /tmp/a/CPA.INC
    (cd /tmp/a && python3 ~/cpa-oric/tools/run_com.py /tmp/a ASM.COM hello)
    # affiche « HELLO.COM $0500-$0557 : 88 octets » ; HELLO.COM et HELLO.SYM sont dans /tmp/a

## 5. Windows 11 : jouer avec le résultat

Rien à construire : les disquettes sont sur la page Releases du dépôt.

1. Télécharger `cpa.dsk` (`https://github.com/drpsy77/cpa-oric/releases/latest`), ou en
   prendre une copie sur le Pi.
2. Dans Oricutron, machine Atmos, contrôleur Microdisc, insérer `cpa.dsk`, puis RESET.

Le correctif de test n'est pas nécessaire sous Windows pour les scénarios automatiques, qui
tournent sur le Pi ; sans lui, le collage F12 ne marche pas dans CP/A.

## 5 bis. Mac : Oricutron compilé par GitHub

Le fichier `.github/workflows/oricutron-macos.yml` fait compiler par GitHub, sur un Mac Apple
Silicon, Oricutron à la même version que les tests, avec le correctif ci-dessus (donc le
collage F12 qui marche dans CP/A) et SDL2 inclus dans l'application. Il se lance quand le
correctif ou ce fichier change, ou à la main (onglet Actions, « Oricutron macOS », Run
workflow). L'archive se télécharge dans l'onglet Actions, dernière exécution, artefact
`Oricutron-CPA-macOS`. Mode d'emploi : `tools/LISEZMOI-mac.txt`, copié dans l'archive (les
ROMs `basic11b.rom` et `microdis.rom` sont à ajouter, l'application n'étant pas signée il faut
lever la quarantaine au premier lancement). Le rendu logiciel est réglé par défaut
(`rendermode = soft`) : avec SDL2, Oricutron demandait la surface de la fenêtre avant de créer
le contexte OpenGL, ce qui plante sous macOS (`glMatrixMode` sur un contexte nul) ; le
correctif inverse l'ordre sur Mac. Essayé par Pierre : les deux rendus (soft et opengl) et le
collage F12 marchent.

## 5 ter. iPhone : Oricutron pour le web

`.github/workflows/oricutron-web.yml` compile Oricutron avec Emscripten (même version, même
correctif, compilé avec `-DWWW -DCPA_WWW`) par `tools/web/build_web.sh`, et publie le site sur
GitHub Pages : https://drpsy77.github.io/cpa-oric/ (et dans l'artefact `Oricutron-CPA-web`).
La page (`tools/web/shell.html`) :

- ne publie aucune ROM : elle les demande au premier lancement (choix dans Fichiers, reconnues
  à leur taille) et les garde, avec la disquette, dans `/readwritefs`, monté sur IndexedDB et
  relu **avant** le démarrage de l'émulateur (Module.preRun) ;
- démarre sur `cpa.dsk`, copiée depuis `build/cpa.dsk` à la première visite ; ce que CP/A
  écrit est gardé (`diskautosave`, puis `FS.syncfs`) ;
- affiche le clavier dessiné de l'Atmos (`show_keyboard`), touches collantes ;
- ajoute des boutons : Coller (fonction `cpa_www_paste`), RESET (`cpa_www_reset`, NMI),
  Ouvrir / Enregistrer la disquette (`cpa_www_flush` écrit d'abord ce qui est en attente ;
  sur iPhone, feuille de partage « Enregistrer dans Fichiers »), CP/A d'origine.

Mode d'emploi : `tools/web/LISEZMOI-web.txt`. Essayé dans Chromium en mode iPhone 13 : choix des
ROMs, démarrage, frappe au doigt (touchers brefs, SHIFT collant, lettres doublées), collage,
enregistrement, rechargement (ROMs et disquette retrouvées). Pour compiler chez soi, il faut
Emscripten ; sans accès direct à GitHub pour ses « ports », `EMCC_LOCAL_PORTS=sdl2=<SDL2>`.

## 6. Ce qui ne se trouve que chez Claude

Rien d'indispensable. Claude a en plus le lien avec ton Mac (copie des fichiers, commits dans
`~/Projets/cpa-oric`). Sur le Pi, tu as tout ce qu'il utilise pour construire et tester.
