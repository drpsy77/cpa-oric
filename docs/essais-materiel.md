# Essais sur le vrai matériel

Pierre essaie sur un Oric Atmos avec un LOCI. Ce document n'est pas à lire à chaque
conversation : seulement pour savoir quoi faire vérifier, ou pour noter un résultat. Une
livraison ajoute ses points à « À vérifier » ; un point vérifié passe dans « Vérifié ».

## À vérifier sur Oric Atmos + LOCI

Le vrai Oric est arrêté tant que son alimentation n'est pas réglée (`docs/loci-modem-wifi.md`,
« Alimentation ») ; l'émulateur du Raspberry Pi 3B+ (« Sans Oric ») ne remplace pas les
essais de la partie A.

Deux parties. **A** : ce que seul le matériel peut dire (le LOCI et son firmware, la clé
USB, la cassette montée par le LOCI, le modem et le WiFi, le bouton RESET, les durées, le
son, le rendu de l'écran) ; c'est elle qui compte pour « vérifiée sur le vrai matériel »
de la version 1.0 (`docs/etat.md` § 2). **B** : ce dont la logique est la même dans
Oricutron, où chaque livraison a été essayée ; à refaire sur l'Oric à l'occasion, sans que
cela retienne la version 1.0.

### A. Exige le matériel

**EDSOUND** (`docs/edsound.md`), sur `cpa.dsk` : le son n'a jamais été entendu sur un AY réel.

- `EDSOUND DUN` : chacun des dix sons (CTRL → puis ESPACE) ; les régler à l'oreille et garder
  le fichier (`EXPORT DUN.SFX`), qui remplacera `files/dun.sfx` ;
- piano `Z` à `M` en colonne Note : la note part sans retard sensible, sans clic gênant entre
  deux notes ; la répétition d'une touche tenue (`+`) reste fluide ;
- GOUT en fond (menu Vue), les autres sons par-dessus : aucun ne coupe l'autre ;
- volume 16 : la note tombe en un peu moins d'une seconde ;
- ouvrir, enregistrer pendant qu'une boucle joue : silence, pas de note tenue ; après `^Q`,
  silence et clavier normal.

**Son de GRAPHER** (`docs/grapher.md` § 8.1), sur `cpa.dsk` :

- `SOUND`, `NOISE`, `ENV` et `SFX` (avec `DUN.SFX`) en interprété, puis le même programme
  traduit (`GRXASM NOM /C`) : même son ; une boucle de fond (GOUT) tient pendant que les
  autres voix jouent et que des sprites bougent ;
- un son tenu (durée 0) sans à-coup au bout de 5 secondes ;
- `RUN` pendant un son tenu : silence, la phase suivante démarre ; durée du passage ;
- ESC, une erreur, la fin du programme pendant un son : silence, clavier normal au prompt.

**EDSPRITE : nom nouveau, En tuiles** : `EDSPRITE NEUF` demande `Sprites ou Tuiles (S/T) ?` ;
Fichier, En tuiles... sur `PILIER.SPR`, puis `^S` : la liste et « Reel » le montrent en tuiles.

**Souris USB du LOCI dans EDSPRITE** (`docs/edsprite.md` § 3.1 ; souris branchée sur le
LOCI, ou sur la Pi du banc oric-rpi) :

- au lancement, pas de blocage ni de plantage (XREG accepté) ; le pointeur en vidéo
  inverse suit la souris, sans saut quand on la déplace vite (même pendant le réaffichage
  qui suit un point posé) ; le curseur le suit dans la grille ;
- boutons : gauche plein (ou masque après `M`), droit gomme, milieu masque ; trait continu
  à main levée (cases redessinées une à une, « Réel » au relâchement), `^Z` qui annule
  tout le trait ; clic dans la liste, dans « Réel » ; molette sans effet ; défilement d'un
  sprite 4 × 4 ;
- vitesse (menu Vue, Souris...) : 2 par défaut (choisie sur le banc oric-rpi, souris
  Genius) ; gardée après un redémarrage de l'Oric et du LOCI (`0:CPA.MOU`) ;
- le LOCI ne se sert pas lui-même de la XRAM en `$FF00` (rapport de la souris) : rien
  d'abîmé dans son menu, ses montages, la clé, après une séance d'EDSPRITE ;
- sans souris branchée : EDSPRITE comme avant, au clavier ; après `^Q`, au prompt, rien ne
  bouge quand on remue la souris.

**Disquette changée sans CTRL-C** (système construit avec l'option `CHGDSK`,
`docs/systeme.md` § 3 ; sur des **copies**) :

- au prompt, monter une autre image en A: par le LOCI sans redémarrer, attendre 2 s,
  `PUT X.TXT DIR` : `X.TXT` créé, les autres fichiers intacts (`tools/mkdisk.py check`) ;
- EDIT : ouvrir un texte, changer d'image, enregistrer : enregistré sur la nouvelle, rien
  d'abîmé ; le temps de la première écriture après une pause reste insensible.

**Sprites dans l'image** (`HSHOW`, `HHIDE`, `docs/grapher.md` § 7.1) :

- après `CHATEAU` de LOGO (`files/dchateau.log`, `AUREVOIR`), un programme qui fait
  passer `DUN.SPR` devant les tours par `HSHOW` (`docs/grapher.md` § 7.1) : pas de trace
  laissée, silhouette noire sur les murs, vitesse (~25 à 30 ms par pas estimés) et
  scintillement, en interprété puis traduit (`GRXASM NOM /C`) ;
- en HIRES plein écran, le même sprite près du bas (ligne 176).

**Bibliothèques précompilées** (`GRX.LIB`, `docs/grapher.md` § 12) :

- sur `cpa-exemples.dsk` : `GRXASM CARTE` puis `ASM CARTE`, chronométrés ; `CARTE.ASM`
  finit par une ligne `#lib "GRX.LIB",...` (`TYPE CARTE.ASM`) ; `CARTE` se lance et se
  joue comme avant. Puis sur une copie de la disquette sans `GRX.LIB` (`SET GRX.LIB RW`,
  `ERA GRX.LIB`) : même chaîne, plus longue, même `CARTE.COM` (`STAT`, taille) — c'est
  le gain réel sur le LOCI (dans le 6502 simulé : GRXASM 2,6 fois, ASM 2,4 fois moins
  d'instructions pour `CARTE`) ;
- usage à deux disquettes : `cpa.dsk` en A:, un `.GRX` sur `cpa-projet.dsk` en B:,
  `GRXASM B:NOM /C` : `GRX.LIB` est trouvée sur A: (par GRXASM puis par ASM) ;
- `GRXASM SERPENT /O` (`ASM` lancé seul) : le `.TAP` se charge par `CLOAD""` sous BASIC
  1.1 et le jeu marche comme avant.

**Disquettes de 80 pistes** (2 faces, images de 1 Mo ; `docs/systeme.md` § 3) :

- démarrage sur `cpa.dsk` et sur chaque disquette du coffret : le LOCI monte-t-il une image
  de 80 pistes, et le système se charge-t-il comme avant ? `DIR` : `358K free` sur `cpa.dsk` ;
- fin de la disquette : copier sur `cpa-projet.dsk` en B: un fichier de plus de 600 Ko (fait
  sur le PC : `mkdisk.py put`, ou par `COPY` de B: vers C:), puis `STAT B:*.*` (blocs,
  octets), relire le fichier (`COPY` vers C:, `mkdisk.py get` et comparer sur le Mac) : les
  pistes 42 à 79 et les blocs au-delà de 255 se lisent et s'écrivent ;
- ancienne disquette (42 pistes, une copie !) en B: : `B:` et `DIR B:` donnent `BDOS: not a
  CP/A 80-track disk`, sans rien écrire ; `CMDER B:` : `lecteur absent ou illisible` ;
- `FORMAT B:` sur une copie de `cpa-projet.dsk` : 80 pistes, `Formatage termine`, `DIR B:`
  vide avec `658K free` ; `FORMAT B: /Q` de même ;
- `FORMAT B:` sur une image de 42 pistes (copie d'une disquette SEDORIC) : arrêt à la piste
  42 avec `Image de 42 pistes ? Il en faut 80` (le LOCI n'agrandit pas l'image) ; rien
  d'autre n'est touché ;
- `DISKCOPY A: B:` et `DISKCOPY A: B: /T /V` vers une disquette formatée ; `DISKCOPY A: A:`
  avec un seul lecteur (7 échanges, 17 avec `/T`) ;
- CMDER à deux colonnes : place libre des en-têtes, `?` (blocs d'un gros fichier), copie qui
  ne tient pas (`Libre ...K, requis ...K`) ;
- vitesse : un accès vers la fin de la disquette (pistes 70-79) n'est pas plus lent qu'au
  début de façon visible.

**Fenêtre : PUT et démarrage à froid** (`docs/systeme.md` § 6 ; sur une **copie** de
`cpa.dsk`, puis de `cpa-en.dsk`) :

- mise sous tension : `RAM test OK.` comme avant, durée du démarrage inchangée ;
- `AUTO.BAT` sur A: (fait dans EDIT), par exemple `USBMOUNT B: PROJET.DSK` puis `B:` : au
  démarrage, `A>AUTO`, le montage, puis `B>` ; `DIR B:` lit bien l'image montée ;
- le même, ESC tapé pendant le démarrage : `Script arrete.` ; bouton RESET ensuite : AUTO.BAT
  ne repart pas ; `GO C000` : démarrage sans test de RAM ni AUTO.BAT, puis `PUT L.TXT DIR`
  marche ;
- `PUT L.TXT DIR`, `PUT H.TXT HELP`, puis `TYPE` ; `PUT S.TXT TERM` avec le modem, quelques
  écrans (`ATI`, une page d'un serveur), CTRL-Q : `S.TXT` a toute la session ;
- disque presque plein (une copie remplie par `COPY`), `PUT T.TXT TYPE GRX.INC` : `Disk full`
  à la fin, `T.TXT` garde ce qui tenait.

**Fenêtre, lot 2 : banques de CPA.BNK** (`docs/systeme.md` § 6 ; sur une **copie** de
`cpa.dsk`, puis de `cpa-en.dsk`) :

- `SPLIT`, `GSAVE T` : dire combien de temps prend le premier (lecture de `CPA.BNK` sur le
  LOCI) et le suivant ; `TEXT`, `GLOAD T` : l'image revient ; `SAVE 4 S.BIN`, `DIR` ;
- puis `PUT L.TXT DIR` : PUT relu de `CPA.BNK` (un instant), `TYPE L.TXT` ;
- sous PUT, un programme qui fait GSAVE : `PUT L.TXT GRAPHER` d'un `.GRX` avec `SPLIT`, un
  `PRINT`, `GSAVE`, un `PRINT` : `L.TXT` a les deux textes, l'image est écrite ;
- `GSAVE T` deux fois de suite (remplacement), sur un `T.IMG` protégé (`SET T.IMG RO` :
  `File R/O`, l'ancienne image reste), et sur une disquette presque pleine (`Disk full`,
  l'ancienne reste) ;
- disquette sans `CPA.BNK` (`SET CPA.BNK RW`, `ERA CPA.BNK` sur la copie) : `GSAVE T` répond
  `CPA.BNK?`, `PUT L.TXT DIR` marche encore ;
- RESET pendant le premier `GSAVE` (pendant la lecture de `CPA.BNK`) : retour au prompt, puis
  `GSAVE T` et `PUT L.TXT DIR` marchent.

**Après la correction du pilote** (un contrôleur qui ne répond plus donne une erreur disque,
plus un accès déclaré bon : `docs/systeme.md` § 3), en français et en anglais, sur une
**copie** de disquette :

- RESET pendant `DISKCOPY A: D:` (D: une disquette vierge), plusieurs fois : noter l'adresse
  de `*RESET* at`, puis `DIR`, `DIR D:` : on doit voir `BDOS: disk I/O error` (au bout de
  ~6 s par accès) au lieu de `No file`. Dire ensuite si `DIR` sur A: remarche (au besoin
  après CTRL-C) ou seulement après le redémarrage du LOCI, et si le voyant du LOCI reste
  allumé. Un seul appui bref, puis un appui long : la différence dit si le bouton rebondit
  (cause supposée : une seconde NMI pendant le démarrage à chaud, `docs/suite.md`
  point 5) ;
- RESET pendant un enregistrement : `EDIT` d'un texte de quelques Ko, une modification,
  CTRL-S puis RESET aussitôt, une dizaine de fois en variant l'instant ; de même `GRAPHER`
  avec un `SAVE` d'un gros tableau. Chaque fois : `DIR` marche, le fichier est l'ancien ou le
  nouveau, entier (`TYPE`), ou le nouveau dans `NOM.$$$` ; `ERA *.$$$` ensuite. Rapporter la
  disquette sur le PC : `python3 tools/mkdisk.py check` sans défaut.

**Clé USB, lot 1 : répertoire courant et supports** (`docs/usb.md` § 1 ; sur `cpa.dsk`,
puis quelques commandes sur `cpa-en.dsk`) :

- `USBDIR /S` : `0: memoire du LOCI`, puis chaque clé avec son fabricant, son modèle et sa
  taille (comparer avec le menu du LOCI) ; ni le clavier ni la Pico W dans la liste ;
- `CMDER USB:` : `..` à la racine de la clé mène à `USB:supports`, curseur sur la clé ;
  entrer dans `0:` puis dans la clé, descendre dans un répertoire, ESC ; `USBDIR` écrit ce
  chemin et liste ce répertoire ; `EXPORT`, `IMPORT` d'un nom sans chemin y vont ;
- éteindre et rallumer l'Oric : `USBDIR` repart du même répertoire ; le menu du LOCI garde
  le sien (CP/A ne l'a pas changé) ;
- clé changée de prise (ou un hub, la Pico W branchée avant) pour que son numéro change :
  `USBDIR` dit `Cle trouvee en n:` une fois, puis plus rien ; clé retirée : `Cle absente :
  ...`, liste de la racine de l'autre clé (ou une erreur s'il n'y en a pas) ; clé remise :
  retour au répertoire noté ;
- chemins : `USBDIR ..`, `USBDIR /`, `USBDIR 2:/JEUX` (le numéro de sa clé), `USBDIR 0:`,
  `USBDIR *.DSK` ; `IMPORT DOCS/LET*.TXT /T` (un seul fichier), `IMPORT *.TXT` (plusieurs :
  la liste, `Plusieurs fichiers : preciser`) ;
- `USBCD JEUX` : CMDER dans `JEUX`, répertoires seuls (`3/12 fic`), ESC ; menu Vue,
  `Repertoires seuls` sur une colonne de disquette : `Cle USB seulement` ;
- CMDER deux colonnes `CMDER A: USB:` : `^C` vers `USB:DOCS` (relatif au répertoire de la
  colonne USB) ;
- durée : chaque commande USB lit `0:CPA.CWD` et la liste des appareils ; dire si cela se
  sent avant la liste de `USBDIR`.

**USBCD et USBDIR** (`docs/usb.md` § 1.2 ; sur `cpa.dsk`, puis `cpa-en.dsk`) :

- `USBCD files` : écrit `2:/FILES` (le numéro de la clé), sans ouvrir CMDER ; `USBDIR` :
  le contenu, puis `2:/FILES : n element(s)` ; éteindre et rallumer : `USBDIR` repart de
  `FILES` ;
- `USBCD ..`, `USBCD /`, `USBCD 0:` ; refus : `USBCD nexiste` et `USBCD fichier.txt`
  (`Erreur USB 37 : introuvable` dans Oricutron : noter le code du vrai LOCI) ;
- `USBCD` seul : CMDER sur la clé, répertoires seuls ; descendre, ESC : `USBDIR` liste ce
  répertoire ;
- avec le firmware 0.3.98 (clé décrite `MSC  GB`, sans taille) : `USBDIR /S` montre la clé
  (`1: General UDisk  Go *`), `USBCD files` écrit `1:/FILES` (avec le numéro) ;
- `0:CPA.CWD` absent au départ : `USBCD files` le crée (`USBDIR 0:` le montre), `USBDIR`
  liste `FILES` ; `USBCD ..` le réécrit ; `EXPORT README.TXT 0:NEW.TXT` (fichier absent de
  `0:`) : copié ; de même une copie vers `0:` dans CMDER ;
- `USBMOUNT B: 0:CPA-ANIM.DSK` : `Pas d'image sur 0:`, rien ne se fige ; de même `^O` dans
  CMDER sur une image de `0:` ;
- passer par le menu du LOCI (parcourir la clé), revenir à CP/A, `USBDIR` : pas de gel
  (constaté une fois avant la correction, avec un répertoire courant sans support) ;
- un chemin de plus de 20 caractères : le nombre d'éléments passe à la ligne.

**Clé USB, lot 2 : USBMOUNT** (`docs/usb.md` § 1.4 ; sur `cpa.dsk`, puis quelques
commandes sur `cpa-en.dsk`) :

- `USBMOUNT` : les mêmes noms que le menu du LOCI (A: à D:, K7:) ; `USBMOUNT B:` : le
  chemin complet de l'image ;
- `USBMOUNT C: un.dsk` (une image de travail, copie d'abord) : `DIR C:`, `COPY` d'un fichier
  dessus, `USBMOUNT C: /E`, puis `USBMOUNT C: un.dsk` : le fichier est là ; ouvrir ensuite
  le menu du LOCI : C: montre l'image (et rien après l'éjection), puis retour à CP/A ;
- monter une image dans le lecteur courant (`C:`, puis `USBMOUNT C: autre.dsk`), puis
  l'éjecter : pas de blocage du LOCI, le prompt revient en `A>` ;
- refus : `USBMOUNT A: x.dsk`, la même image dans deux lecteurs, un `.TXT` comme disquette,
  un `.TAP` resté sur la disquette (`Exporter d'abord`) ;
- **`/B`** : `GRXASM JEU /O`, `EXPORT JEU.TAP`, `USBMOUNT JEU.TAP /B` : l'Oric doit
  redémarrer en BASIC 1.1 et charger la cassette tout seul ; dire si rien ne se passe, si
  le BASIC démarre sans charger, ou si `Erreur USB` s'affiche (code). Puis le retour à CP/A
  par le menu du LOCI (FDC à remettre en service) : les disquettes sont toujours montées.

**Clé USB, lot 3 : CMDER sur la clé** (`docs/cmder.md` § 6 ; sur des **copies** d'images) :

- `^U` sur une image de quelques centaines de Ko : nom proposé (`PROJETS1.DSK`), progression
  `Copie : n/525 Ko`, durée à noter ; puis ESC au milieu d'une autre copie : `Interrompu`, et
  pas de `~CPADUP.TMP` resté sur la clé (le vérifier aussi sur le Mac) ;
- `^N` d'un fichier de la clé, avec un nom long (plus de 20 caractères : la ligne défile) ;
  `^N` et DEL sur une image montée : `Image montee en B:` ;
- DEL de plusieurs fichiers marqués (`Effacer 3 fichiers de la cle (O/N) ?`) : bilan, et
  les fichiers ont bien disparu sur le Mac ;
- `^O` sur un `.DSK` (`Monter en : C:`), puis sur un `.TAP` : le menu du LOCI montre les
  mêmes images ;
- en-têtes : `CMDER`, `CMDER A: B:` : nom de chaque image (coupé avec `~` s'il est long) ;
  sur un Oric sans LOCI (s'il y en a un sous la main) : en-têtes comme avant.

**En attente**

- TERM : la liaison avec `nc` sur le Mac marche dans les deux sens (LOCI 0.3.98) ; reste le
  contre-essai avec la 0.3.1 officielle (`docs/loci-modem-wifi.md`, « Firmware du LOCI ») ;
- TERM, fins de ligne, avec `nc -l 2323` sur le Mac et `TERM /E /L` : les lignes tapées
  sur le Mac (LF seul) doivent revenir en colonne 2 sur l'Oric ; celles tapées sur l'Oric
  doivent passer à la ligne dans `nc` ; essayé dans Oricutron (boucle : CR, LF seul, CR LF) ;
- TERM, réception sans perte (`docs/loci-modem-wifi.md`, « Contrôle de flux ») : sur le
  Mac, `nc -l 2323 < un_long_texte.txt` (quelques Ko, lignes courtes), puis `TERM /E /L` et
  `ATDT-IP_DU_MAC:2323` : le texte doit arriver entier, alors que l'écran défile ;
- imprimante : pas d'imprimante ; à essayer par `PUT /P` quand il existera
  (`docs/suite.md` point 6).

**HOSTS et appel du modem** (TERM, XFER) : le premier `XFER ... @MAC` répondait `ERROR` (la liaison s'ouvrait quand même) et
un serveur qui n'était pas relancé ne répondait plus : corrigés (`docs/console-distance.md`
§ 8 : CR et réponses en retard jetés avant `AT` ; serveur qui accepte un nouvel appel), à
revérifier. Corriger l'adresse de `mac` dans `HOSTS` (`EDIT HOSTS`), lancer
`xfer_server.py` sur le Mac, **sans le relancer entre les essais**, puis :

- `XFER E LETTRE.TXT @MAC` juste après le démarrage : `Appel de 192.168.1.x:2323...`,
  `CONNECT`, transfert ; puis `XFER R COPIE.TXT lettre.txt` sans `@` (liaison gardée) ;
- le même après un bouton RESET (liaison restée ouverte côté Mac), et après avoir éteint
  et rallumé l'Oric : `CONNECT` et transfert, sans relancer le serveur (il écrit
  `nouvel appel : la connexion précédente est fermée`) ;
- `TERM`, taper `xyz` sans RETURN, CTRL-Q, puis `XFER E LETTRE.TXT @MAC` : `CONNECT`, pas
  `ERROR` ;
- `XFER R C2.TXT lettre.txt @MAC` sur une liaison restée ouverte : quelques secondes de
  plus (`+++`, `ATH0`), puis un nouvel appel qui marche ;
- `TERM PASLA` (nom inconnu du DNS) : réponse du modem (`NO CARRIER` ?) puis retour au
  prompt ; `TERM IPINFO.IO:80` : `CONNECT` ;
- ESC pendant `Appel de...` : `Appel abandonne (ESC)`, le modem reste utilisable
  (`TERM`, `AT` : `OK`) ;
- `ATH0` accepté par le Pico (sinon `ATH` à mettre dans `acia_inc.s`).

**Firmware du Pico pour CP/A** (`tools/pico-modem/LISEZMOI.md`, Nagle gardé ; console à
distance mesurée, voir « Vérifié ») : `XFER E` de 7,8 Ko (avant : moins de 10 s) ; `TERM`
vers un BBS reste réactif.

**Console à distance, plafonds du LOCI** : un texte de quelques Ko collé dans EDIT ; ASM d'un
gros source pendant que le Mac regarde (temps comparé à sans console) ; `XFER E` de 7,8 Ko
avec le nouveau firmware du Pico.

**Console à distance, page web** (`docs/console-distance.md` § 9 ; simon à mettre à
jour d'abord : `tools/remote.html`, `remote.py`, `oric_ecran.py` ; `/version` doit dire
`2026-11-02.3`) : `http://10.0.0.39:8040` sur le Mac puis sur le téléphone. Écran
identique à celui de l'Oric (couleurs de la barre de menus, curseur) ; frappe, flèches,
CTRL et SHIFT (boutons et clavier), F1 et bouton FUNCT (menu ouvert, choisi aux
flèches et validé par le bouton RETURN) ; Clavier du téléphone (lettres, Retour, effacement ; la page reste lisible
au-dessus du clavier) ; Coller dans `EDIT NOTE.TXT` (Cmd-V sur le Mac ; zone de collage
sur le téléphone), puis `^S` et `TYPE NOTE.TXT` ; RESET (deux appuis) pendant CMDER.

**Console à distance, vitrine** (`docs/console-distance.md` § 9.5 ; démon `2026-11-02.3`) :
`python3 tools/vitrine.py` sur la machine du démon, une disquette de démonstration en A:.
Chaque scène une fois (`--une`) : HORLOGE à l'heure (et au bout d'une minute), MOSAIQUE
(couleurs, défilements), USBDIR (le LOCI, pas vu dans Oricutron), le reste comme dans
Oricutron ; puis en boucle une heure : jamais bloquée, retour au prompt après chaque
scène. Une touche depuis la page : pause de 2 min. Les spectateurs, après installation
de la passerelle (§ 9.6) : page en lecture seule depuis l'extérieur.

**Console à distance, police et vitrine vive** (`docs/console-distance.md` § 4 « Police »,
§ 9.5 ; démon `2026-11-04.1`, nouveau `cpa.dsk`, `DUN.SPR` sur la disquette) :
`GRAPHER SPRITES` (exemples) sur la page : bonhomme et balle dessinés, la balle suit ;
EDSPRITE DUN : grille, zone « Réel » et Vue/Animer comme sur l'Oric ; dans le journal,
`police lue : 48 lignes` à l'appel ; vitesse de la balle comparée avec et sans la page
ouverte (coût des trames `C`). Vitrine : une scène de spectacle toutes les trois au plus,
pas d'attente de plus d'une seconde ; CMDER efface MOSAIQUE.GRX ou HORLOGE.GRX (la
question nomme bien le fichier), retapé et lancé à la scène de spectacle suivante.

**Console à distance, passerelle** (`docs/console-distance.md` § 9.6 ; démon
`2026-11-03.1` sur simon) : `tools/passerelle.py --vps NOM`, puis les étapes de
`logs/passerelle/LISEZMOI.txt`. Depuis le VPS : `ping 10.78.0.2`, `curl` de `/ecran`
(`lecture_seule`), `POST /touches` en 403. Depuis le téléphone en 4G (hors du WiFi) :
`https://NOM/cpa/` montre l'Oric, sans boutons, « en direct, lecture seule - 1 en
ligne » ; `Prendre la main` avec le code (§ 9.7) donne les boutons, au téléphone comme à la
maison, et la vitrine se met en pause ; simon redémarré : tunnel, démon et vitrine repartent seuls.

**Console à distance** (`docs/manuel.md`, « Console à distance : REMOTE » ;
`docs/console-distance.md`). Sur le Mac : `python3 tools/remote.py serve`, puis
`python3 tools/remote_tk.py` ; dans `HOSTS`, `mac` sans port (2324 par défaut pour REMOTE) :

- `REMOTE MAC` : `CONNECT`, `Console a distance active (voyant R)`, voyant `R` en colonne
  36 ; la fenêtre montre l'écran de l'Oric (barre de menus comprise) ; `REMOTE` : état ;
- vitesse, mesurée le 1er novembre avant l'accélération : écho 0,26 à 0,68 s, écran entier
  (`VER`) en 5,4 s, une ligne toutes les ~0,19 s. Avec la suite de lignes et l'émission
  par budget : refaire la mesure (Claude peut la faire lui-même par le démon de simon) ;
- délai de l'écho : une touche tapée dans la fenêtre paraît-elle en ~0,15 s ? Un `DIR`
  tapé dans la fenêtre : temps pour que tout l'écran soit à jour (mesuré dans Oricutron :
  la trame `S` part en 0,16 s, une ligne en 0,12 s) ; l'émetteur du LOCI est-il libre tout
  de suite ou au rythme de 9600 bauds ?
- le clavier de l'Oric et celui du Mac en même temps ; les flèches, CTRL, F1 (FUNCT) depuis
  la fenêtre ; un menu ouvert par FUNCT sur l'Oric vu sur le Mac ;
- un texte de plusieurs Ko collé (F9, ou `remote.py coller texte.txt`) dans `EDIT
  NOTE.TXT`, puis `^S` : `TYPE NOTE.TXT` le montre en entier, sans perte (dans Oricutron :
  2 Ko en ~40 s) ;
- EDIT, CMDER, HEX, GRAPHER en SPLIT (lignes 16 à 27), un programme en HIRES plein écran
  (« Ecran graphique ») ; ASM d'un gros source pendant que le Mac regarde : temps de
  l'assemblage comparé à sans console ;
- bouton RESET avec la console active : retour au prompt, console toujours active (voyant
  `R`) ; F5 dans la fenêtre (démarrage à chaud) pendant CMDER : de même ;
- Pico débranché pendant que le Mac rafraîchit l'écran : au bout de 5 s, voyant `r`,
  l'Oric continue ; Pico rebranché, `REMOTE MAC` : de nouveau `R` ;
- démon arrêté puis relancé sur le Mac : `REMOTE MAC` de nouveau, sans RESET ;
- `TERM` et `XFER` pendant la console : `Console a distance : REMOTE OFF` ; `REMOTE OFF` :
  `Console a distance coupee`, voyant éteint, puis `XFER ... @MAC` marche ;
- `REMOTE MAC` dans `AUTO.BAT` : au démarrage à froid, l'Oric appelle le Mac de lui-même.
- `VSYNC` calé (texte entier et immobile), puis `REMOTE MAC` et `VSYNC` de nouveau : le
  texte ne clignote plus pendant que le Mac rafraîchit l'écran (6 totaux de lignes par
  IRQ au plus) ; écran entier vu par le Mac toujours en ~0,5 s ; animation dans `VOIR`
  pendant la console : même vitesse que sans.

**UNTAP** (essayé dans le 6502 simulé et Oricutron) :

- Un vrai `.TAP` d'autrefois (un jeu en BASIC, de préférence avec des couleurs dans ses
  chaînes) : `IMPORT JEU.TAP`, `UNTAP JEU` (la liste tient sur 37 colonnes), `UNTAP JEU *`,
  puis `TYPE JEU.BAS` ou EDIT : le programme se lit comme sous `LIST`, les couleurs en
  `{hh}`. Noter les lignes `recodage different` et pourquoi.
- Aller-retour : `MKTAP JEU2 JEU.BAS /R`, `EXPORT JEU2.TAP`, `USBMOUNT JEU2.TAP /B` : le jeu
  doit tourner comme l'original.
- Durée sur un gros programme (un `.TAP` de 30 Ko) : dire si elle gêne.

**DIS** (essayé dans le 6502 simulé : tous les `.COM` de CP/A et la ROM 1.1 se réassemblent à
l'identique) :

- Le code d'un vrai `.TAP` : `UNTAP JEU *`, puis `DIS JEU2.BIN 9800` (l'adresse donnée par
  UNTAP ; `/E` et l'adresse du `CALL` du chargeur BASIC quand le code ne commence pas au
  début du bloc, `docs/oric-basic.md` § 5.5), `ASM JEU2` et comparer (`HEX`, ou sur le PC) : `JEU2.COM` doit égaler `JEU2.BIN`.
  Lire `JEU2.ASM` dans EDIT : noms de la ROM (`jsr PrintChar`), données en `.asc`, et ce qui
  est resté en `.byt` faute d'être atteint (à retrouver par `/E`).
- Durée : un bloc de 8 Ko, puis la ROM entière (`DIS BASIC.ROM C000`, 16 Ko) : dire si elle
  gêne (estimée à 20 s et une minute d'après le 6502 simulé).
- Place : le source d'un bloc de 8 Ko (environ 50 Ko) sur la disquette de travail.

**MKTAP** (essayé seulement dans Oricutron, ROM BASIC 1.1) :

- Sur `cpa-exemples.dsk` : `ASM HELLO` n'est pas fait pour le BASIC (il appelle le BDOS) ; écrire
  un petit `TAPTEST.ASM` (`*= $9000`, quelques `STA $BB80+...` pour afficher un texte, puis
  `RTS`), `ASM TAPTEST`, puis `MKTAP TAPTEST TAPTEST.COM 9000 /R` et `EXPORT TAPTEST.TAP`.
  Redémarrer l'Oric en BASIC, monter `taptest.tap` comme cassette dans le menu du LOCI,
  `CLOAD""` : le texte doit s'afficher tout seul, puis `Ready`.
- Chargeur BASIC : `MKTAP TAP2 TAPTEST.COM 9000 /R TAPTEST.ASM 8000` (deux blocs), même
  chemin, un seul `CLOAD""` : les deux blocs se chargent, le texte s'affiche ; puis `LIST`
  montre `10 CLOAD"":CLOAD"":CALL#9000`, et une ligne tapée (`20 A=1`) s'ajoute normalement.
- **Programme BASIC écrit dans EDIT** (`.BAS`) : dans EDIT, `ESSAI.BAS` avec quelques lignes
  en minuscules (`10 cls`, `20 for i=1 to 5:print "Ligne";i:next`, `30 data abc,Def`,
  `40 read a$,b$:print a$;b$`, `50 rem Fin`), puis `MKTAP ESSAI ESSAI.BAS /R`, `EXPORT
  ESSAI.TAP`, BASIC, cassette montée par le menu du LOCI, `CLOAD""` : le programme démarre
  tout seul ; `abcDef` s'affiche tel quel ; `LIST` montre les mots-clés en majuscules,
  `"Ligne"`, `abc,Def` et le `REM` restés tels quels ; une ligne tapée (`60 PRINT "OK"`)
  s'ajoute, `RUN` marche. Sans `/R` : `CLOAD""` charge sans lancer. Une ligne de plus de 78
  caractères : MKTAP l'annonce, le `.TAP` marche quand même.
- Si quelqu'un a un **Oric-1** (ROM 1.0) : le même `.TAP` (format et mots-clés supposés
  identiques, jamais vérifié ; un `.BAS` sans `STORE`, `RECALL`, `INVERSE`, `NORMAL`, ni `GO`
  hors de `GOTO` et `GOSUB` : mêmes codes dans les deux ROM, `docs/oric-basic.md` § 2).

**GRXASM `/O`** (programme GRAPHER pour un Oric seul ; la chaîne entière vérifiée avec un jeu,
ci-dessous « Vérifié » ; le reste essayé seulement dans Oricutron, ROM BASIC 1.1) :

- Les `.TAP` tout faits de `build/tap/` (copiés sur la clé depuis le Mac) : monter
  `serpent.tap` comme cassette dans le menu du LOCI, `CLOAD""` : le jeu démarre tout seul ;
  les flèches mènent le serpent (répétition quand on garde la touche), Q finit, et l'Oric
  redémarre en BASIC (`ORIC EXTENDED BASIC`, `37631 BYTES FREE`). De même `carte.tap`
  (tuiles dessinées dans le jeu secondaire : arbres, eau, montagnes ; X et Y changent aux
  flèches) et `defile.tap` (la route défile ; perdu : `Perdu ! Score`, une touche, puis le
  redémarrage). Le bouton RESET en plein jeu doit aussi redémarrer l'Oric proprement.
- Les durées sur l'Oric, au chronomètre : `GRXASM NOM /O`, d'abord la traduction (jusqu'à
  `NOM.ASM ecrit`), puis l'assemblage ; pour `SERPENT`, et pour `CARTE` (avec `TUILES.SPR`,
  recopié dans le `.TAP`). Dans le 6502 simulé, pour `SERPENT` : 12,9 s de calcul et 968
  enregistrements lus ou écrits pour la traduction, 17,9 s et 519 pour l'assemblage.
- Les autres réglages du LOCI que AUTO pour la cassette (seul AUTO essayé).
- Une saisie dans la console : un `.GRX` de trois lignes (`INPUT N$`, `INPUT V`,
  `PRINT N$ " " V`), traduit avec `/O` : le curseur (case inversée) suit la frappe, DEL
  efface, un nombre refusé (`x`) donne un bip court ; à la fin, la ligne affichée reste
  jusqu'à une touche, puis le redémarrage.
- Sur `cpa-en.dsk` : `GRXASM B:SNAKE /O` (messages anglais, `MAP.TAP` et `ROAD.TAP` de
  `build/tap/` aussi).
- Si quelqu'un a un **Oric-1** : `serpent.tap` doit marcher aussi (vecteurs pris en `$0228`
  et `$022B`, d'après la ROM 1.0, jamais essayé).

### B. Même logique que dans l'émulateur

**Texte en ASCII** (TXTASCII, `IMPORT /T`, « Copier texte... » de CMDER ; essayé dans le 6502
simulé, `tools/test_txtascii.py`, et dans Oricutron) : mettre sur la clé un texte écrit sur le
Mac (accents, `œ`, guillemets `«»`, apostrophe `’`, `€`, fins de ligne LF) ; `IMPORT texte.txt
/T`, puis `TYPE` : lettres sans accents, `oe`, `"`, `'`, `EUR`, lignes à leur place, aucun
caractère en vidéo inverse. Le même sans `/T`, puis `TXTASCII TEXTE.TXT` : `n changement(s)`,
même affichage ; une seconde fois : `rien a changer`. Dans CMDER, « Copier texte... » depuis
la colonne USB : même résultat.

**Accueil des disquettes d'usage** (`AUTO.BAT`, `ACCUEIL.TXT`) : démarrer à froid sur
`cpa-exemples.dsk` (puis anim, logo, notes, et une anglaise) : l'accueil s'affiche en entier,
sans pause, et l'invite `A>` revient dessous.

**HELP par mot** (essayé dans le 6502 simulé, `tools/test_help.py`, et dans Oricutron) :

- `HELP` : la liste des pages, en deux écrans, l'invite revient sans seconde pause ;
- `HELP DIS`, `HELP COPY`, `HELP SAVE`, `HELP UNTAP` : la page du groupe de la commande ;
  `HELP ED` : EDIT ; menu Système, carte mémoire (`HELP MEM`) ;
- `HELP GRAPHER` : principes, puis la liste des mots ; `HELP GRAPHER SCROLH`, `HELP LOGO
  REPETE`, `HELP LOGO TOUCHE?` : la page du mot ;
- `HELP SCROLH`, `HELP LOGO XYZ` : `Mot inconnu dans ce contexte`, puis la liste des pages
  ou la page de LOGO ;
- `HELP CMDER` : trois écrans ; dire si la lecture en est gênante ;
- durée avant l'affichage d'une page du second lot (`HELP LOGO SON`) : dire si elle gêne.

**GRXPACK** (`docs/grapher.md` § 13.1 ; sur une **copie** de `cpa-exemples.dsk`) :

- `GRXPACK CARTE PETIT` : `Lu : 104 lignes, 2250 octets`, `Ecrit : 96 lignes, 1112 octets` ;
  `GRAPHER PETIT` se comporte comme `GRAPHER CARTE` ; `GRXPACK CARTE /L 20` :
  `Ligne 20 : ligne 26 de la source`, puis `NEXT` ;
- `GRXPACK CARTE CARTE` et `GRXPACK CARTE A:CARTE` : refusés
  (`DEST doit etre un autre fichier`), `CARTE.GRX` intact ;
- avec deux lecteurs : `GRXPACK CARTE B:PETIT`, puis `GRAPHER B:PETIT`.

**Fin de fichier et ajout** (`src/fs.s`, `docs/revue.md` § 1 ; sur une **copie** de disquette) :

- un fichier de 16 384 octets exactement (`PUT` ou EDIT), lu en entier par `TYPE`, `COPY`
  vers un autre nom, puis `STAT` : même taille, même contenu ;
- EDIT : l'ouvrir, ajouter une ligne, enregistrer, rouvrir.

**Hasard de LOGO et de GRAPHER** (xorshift 32 bits, tirage par multiplication ; `docs/logo.md` § « Mise en œuvre », `docs/grapher.md` « Hasard ») :

- 200 arbres de taille au hasard, X par `(HASARD 200) - 99`, comptés par le tronc : autant
  à gauche qu'à droite, aux écarts du hasard près (sur 200, entre ~86 et ~114 d'un côté) ;
- deux lancements de LOGO à quelques secondes d'écart donnent des forêts différentes ;
- GRAPHER, interprété puis traduit (`GRXASM NOM /C`) : `RND(20000)` tiré quelques milliers
  de fois, autant de valeurs sous 10 000 qu'au-dessus (comme `tools/grapher_tests/rnd3.grx`).

**Coffret de disquettes** (une par usage ; `docs/manuel.md`, disquettes par usage ; chaque
disquette démarre seule, avec un seul lecteur) :

- `cpa.dsk` : `DIR` montre les applications et README.TXT, sans exemple ni LOGO ; `DIRS`
  montre aussi les commandes de base et les `.INC` ; `HELP LOGO` répond quand même ;
- `cpa-anim.dsk` : `DEMO` enchaîne l'image, les trois animations et `GRAPHER ANIMS` ;
- `cpa-logo.dsk` : `DIR` ne montre que LOGO, LOGOTR, EDIT et les `.LOG` ; `LOGO DEMO`, puis
  `DEMO` ;
- `cpa-exemples.dsk` seule : `GRAPHER CARTE`, puis `GRXASM SERPENT`, `ASM SERPENT`,
  `SERPENT` (la place suffit-elle ?) ; `ASM HELLO`, `HELLO` ;
- `cpa-notes.dsk` : écrire un texte dans EDIT, puis `EXPORT` vers la clé et `XFER` (cachés,
  présents) ;
- deux lecteurs : `cpa.dsk` en A:, `cpa-projet.dsk` en B:, `B:`, `GRAPHER` et `ASM` trouvés
  sur A: ;
- les mêmes sur les jumelles anglaises (`cpa-examples-en.dsk`...).

**Police rangée sur 5 octets** (dépliée au démarrage ; identique octet par octet dans
Oricutron) : au démarrage, puis après un bouton RESET et après `GRAPHER` d'un `.GRX` en
HIRES plein écran (retour au texte) : texte de l'écran et des menus comme avant ; `SPLIT`,
`GTEXT 2 10 Bonjour` dans l'image.

**Fenêtre, lot 4 : banque GFX, tracés du SPLIT** (`docs/systeme.md` § 6 ; sur
`cpa-exemples.dsk`, puis `cpa-logo.dsk` et une jumelle anglaise) :

- `GSAVE T`, puis `GTEST` : le tracé recharge la banque (un instant), image juste ;
- `PUT G.TXT GTEST` : rien n'est dessiné, `TYPE G.TXT` montre `Image dessinee.` ; puis `GTEST`
  dessine de nouveau ;
- LOGO : `LOGO DEMO` puis `DEMO`, quelques `AV`, `CERCLE`, `ALLUME?` ; `SAUVEIMAGE`, puis
  continuer à dessiner ;
- disquette sans `CPA.BNK` (sur une copie) : `GTEST` répond `CPA.BNK?` une seule fois ;
- RESET pendant le premier tracé (lecture de `CPA.BNK`) : retour au prompt, puis `GTEST` et
  `PUT L.TXT DIR` marchent.

**Après la correction d'EDIT** (le fichier est converti en le lisant : une fin de ligne
compte un octet en mémoire, deux sur le disque) : le même `ESSAI.INC` (CPA.INC et ARR.INC
insérés, enregistré à 32 761 octets) se rouvre sans `Fichier tronque`, en entier (fin du
texte à sa place) ; un fichier encore plus gros donne toujours le message ; un texte court
s'ouvre comme avant (sur `cpa.dsk` et `cpa-en.dsk`).

**Lot de petites corrections** (rapide, sur `cpa.dsk` puis `cpa-en.dsk`) :

- HIRES plein écran (`GRAPHER ECRAN`, `VOIR` d'une image, après un `DIR` qui a rempli
  l'écran) : les 3 lignes du bas restent noires, sans caractères ;
- un `.GRX` avec `HIRES` puis `GLOAD ABSENT`, traduit (`GRXASM E2 /C`, puis `E2`) :
  `Erreur : image introuvable` reste affiché au-dessus du prompt ;
- `REN A.TXT B.TXT` (ordre de COPY) et `REN A.TXT=B.TXT` (ordre de CP/M) ; `REN` seul
  montre les deux formes ;
- menus : CMDER, Vue, « Autre col. ^I » ; HEX, Mode, « Hex/ASCII ^I » ; `HELP TOUCHES`.

**Tableaux de GRAPHER en (colonne, ligne)** (`DIM T$(c,l)`, `T$(x,y)`, `PASTE T$(x,y)`) :
interprété puis traduit (`GRXASM NOM /C`), sur `cpa-exemples.dsk` et `cpa-examples-en.dsk` : `CARTE` (lacs plus
larges que hauts, chaînes de montagnes horizontales, joueur au centre), `ROTSCROL`,
`SCORES` (noms et scores relus), `JEU` (les pièces de 5 × 3 cases). Un `.GRX` à soi
qui a des tableaux à deux dimensions est à passer par `tools/grx_colig.py` (EXPORT, puis
sur le Mac, puis IMPORT).

**`PRINT` à plusieurs éléments** (interprété puis traduit, console et LORES) :
`PRINT "V= " V`, `PRINT A$ " / " V+1`, `PRINT "Total : " ;` puis `PRINT T` sur la même
ligne, `PRINT X ;; commentaire`, `PRINT A$ = B$` (1 ou 0) ; `ECHO "  texte  "` dans la
console : sans les guillemets, espaces gardés.

**EDSPRITE, deuxième version** (curseur, grisé, aide, Détourer, tuiles), sur `cpa-exemples.dsk` :

- le curseur clignote toujours, même après une longue séance, un nouveau sprite, une
  relance (le défaut venait de l'horloge passée `$8000`, ~11 minutes après le démarrage) ;
- le transparent plus sombre (un point sur quatre) : le curseur se voit dessus, la grille et
  le damier de « Reel » restent lisibles ;
- la ligne d'aide (ligne 26) change avec la zone ;
- Dessin, Detourer sur un héros : un contour de masque, coins compris ; `^Z` l'annule ;
- `EDSPRITE TUILES`, ARBR ou MUR : « Reel » rempli par le motif de la tuile ;
- l'historique des lignes (flèche haut) est intact après EDSPRITE.

**Cas limites de GRAPHER** (pas d'urgence) : `SAVE`, `BSAVE` d'un fichier R/O (`fichier
protege`), disque plein (ancien intact, pas de `NOM.$$$`) ; un `.GRX` d'environ 20 Ko
(attend un gros programme) : `Fichier trop gros` au bon moment ; un tableau trop grand dans
un programme traduit : `memoire pleine` dès le lancement ; `GRXASM` sur un lecteur sans
`GRX.INC` : `GRX.INC absente (bibliotheque)`, pas de `.ASM` ; sur la disquette Logo,
`GRAPHER X /A` : GRXASM introuvable.

**Outils**

- DEBUG, `T` dans une routine du programme : HELLO n'appelle que le BDOS, et un `JSR` vers
  le système est toujours exécuté d'un coup, même par `T` (voulu). Essai : `GRXASM SERPENT`,
  `ASM SERPENT /S`, `DEBUG SERPENT`, puis `T` sur un `JSR` vers une routine de bibliothèque
  (`JSR g_xxx`) : on doit y entrer ; `P` au même endroit l'exécute d'un coup.

**XFER, texte avec accents** (`/T`, conversion faite par `tools/xfer_server.py`) : un texte
du Mac avec `é è à ç œ æ « » —` reçu par `XFER R NOTE.TXT /T` : dans EDIT, `e e a c oe ae
" " -`, sans caractère parasite.

**LOGO, `RETOURPROMPT`** (`docs/logo.md`) :

- `LOGO ELIZA2`, quelques phrases, puis `AUREVOIR` : le message, puis le prompt `?` de LOGO
  (pas CP/A) ; `TITRES` montre encore les procédures, `DOCTEUR` relance la conversation ;
- une procédure qui joue un son sans fin (`SON 0 37 10 0`) puis fait `RETOURPROMPT` : le son
  s'arrête, comme avec ESC ;
- la même chose sur `cpa-logo-en.dsk` (`LOGO ELIZA2`, `GOODBYE`, `TOPLEVEL`).

**LOGO, procédure redéfinie et EDITE retiré** (`docs/logo.md`) :

- `POUR CARRE`, `FIN`, puis de nouveau `POUR CARRE`, `FIN` : le message est `CARRE defini.`
  les deux fois (et pas `NARRE defini.`) ;
- `EDITE "X` répond `Je ne connais pas EDITE` ; le menu Fichier de LOGO n'a plus Editer... ;
  dans EDIT, Quitter reste Quitter, `EDIT X.LOG /L` ne change rien ;
- `cpa-logo-en.dsk` : `EDIT "X` refusé de même, le menu File n'a plus Edit....

**LOGO, `SAUVEDONNEES`** (`docs/logo.md`, « Sauvegarder la partie ») :

- `DONNE "PV 14`, `DONNE "SAC [EPEE CLE]`, `DONNE "X 1.5`, puis `SAUVEDONNEES "D1` :
  `Sauve.` ; `TYPE D1.LOG` sous CP/A montre trois lignes `DONNE` ; `OUBLIETOUT`,
  `CHARGE "D1`, `ECRIS :SAC` donne `EPEE CLE` ;
- `SAUVEDONNEES "D2 [PV ZZ]` : `Pas de valeur pour ZZ`, et `DIR` ne montre pas `D2.LOG` ;
- menu Fichier, « Sauver donn. » : tape `SAUVEDONNEES "` et attend le nom ;
- `cpa-logo-en.dsk` : `SAVEDATA "D1`, « Save data... », lignes `MAKE`.

**Pause en fin d'écran, `^C` dans un programme** (`docs/manuel.md`) :

- `LOGO`, `AIDE`, `^C` à ` -- Suite -- ` : le prompt `?` revient aussitôt, LOGO toujours là
  (`TITRES` répond) ; `TYPE README.TXT` puis `^C` : retour à `A>` comme avant ; `DEBUG`,
  `D 0500` plusieurs fois puis `^C` à la pause : le prompt de DEBUG revient.

**Remplissage : `REMPLIS` de LOGO, `PAINT` de GRAPHER** (`docs/logo.md`, « Dessiner sans la
tortue » ; `docs/grapher.md` § 6) :

- LOGO : `REPETE 5 [AV 40 DR 72]`, `LC DR 36 AV 20 REMPLIS` : le pentagone se remplit (une
  fraction de seconde) ; `GOMME REMPLIS` : le pentagone et son contour disparaissent ;
  `FIXECOULEUR 3` puis un `REMPLIS` dans une forme ouverte à gauche : le remplissage s'arrête
  à la colonne de couleur sans la détruire (les couleurs restent) ; `REMPLIS` sur un trait :
  rien ; `REMPLIS` dans l'image vide : tout l'écran s'allume en une seconde environ ;
- GRAPHER : `SPLIT`, `GCLS`, `CIRCLE 120 64 30`, `PAINT 120 64`, puis `PEN 0`, `PAINT 120 64` ;
  un programme traduit (`GRXASM NOM /C`) qui fait `PAINT` donne le même dessin ;
- ASM : un programme qui inclut `HIRES.INC` et appelle `h_paint` s'assemble sur l'Oric (la
  bibliothèque a grandi : `HIRES.INC` ~ +1,2 Ko sur la disquette).



## À vérifier ailleurs

- **Rappel automatique de la console à distance** (`docs/console-distance.md` § 4 ;
  démon `2026-11-05.2`), sur l'émulateur du Raspberry Pi 3B+ avec le démon du Pi 400 :
  nouveau `cpa.dsk`, `REMOTE hote` ; puis `sudo systemctl restart
  cpa-remote` : voyant `r` une dizaine de secondes plus tard, puis l'Oric rappelle seul
  (voyant `R`, `appel de` dans le journal), sans rien taper ; démon arrêté
  (`systemctl stop`) : nouvel essai toutes les 30 s environ, clavier de l'Oric toujours
  utilisable, `REMOTE OFF` arrête tout. Un long texte collé dans EDIT par la page ne
  déclenche pas de rappel. Même chose ensuite sur le vrai Oric + LOCI + Pico W.
- **Vitrine arrêtée par le clavier de l'Oric** : vitrine en marche, une touche tapée sur
  le clavier de la machine (émulateur ou vrai Oric) : la vitrine s'arrête dans la
  seconde (« quelqu'un tape : pause » dans son journal, commentaire « Un visiteur a pris
  le clavier »), `REMOTE OFF` se tape sans mélange, et la vitrine reprend 30 s après la
  dernière touche.

- **Vitrine commentée** (`docs/console-distance.md` § 9.5 ; démon `2026-11-05.1`) : sur le
  Pi 400, redémarrer les services du démon et de la vitrine, puis sur
  `https://cycleamen.fr/cpa/` : le commentaire suit les étapes (programme retapé dans
  EDIT, enregistré, lancé ; commandes au prompt ; DEBUG, EDSPRITE, CMDER), en anglais
  avec `cpa-en.dsk` ; sur un téléphone, il passe sous la ligne d'état ; une frappe sur
  la page locale affiche « Un visiteur a pris le clavier ».

- **Horloge de la vitrine à l'heure** (`TIMER` de GRAPHER, `docs/console-distance.md`
  § 9.5) : sur la machine de la vitrine, avec la nouvelle disquette, effacer
  `HORLOGE.GRX` (et `CLOCK.GRX` sur l'anglaise) pour que la vitrine les retape ; pendant
  une scène `heure`, les secondes avancent d'une à la fois au rythme d'une montre, et
  l'heure affichée à la fin de la scène est encore celle de la montre (à 1 s près).

- **Raspberry Pi Zero, console à distance** (`docs/console-distance.md` § 9.2) : avant le
  démon, avec `tools/faux_demon.py` (mire) sur le Pi Zero ou le Mac, puis
  `tools/remote_tk.py --plein-ecran --sans-boutons --demon http://...` sur le Pi Zero :
  taille de l'écran de l'Oric, lettres nettes, clignotement, frappe (dont flèches,
  CTRL, F1), temps pour redessiner tout l'écran (passer d'un vidage à l'autre avec
  `--periode 3`) ; avec `--etirer` aussi. Puis `FAUX=1 tools/pizero_ecran.sh` depuis la
  console tty1 (§ 9.4) : X démarre, la mire occupe l'écran, F10 rend la console ; et
  le lancement au démarrage par `~/.bash_profile`.

- **Clock Signal** (simule la rotation et le chargement de tête) : premier accès après plus
  de 3 s. Ses images ne sont pas fiables après écriture : en réécrivant une piste dans le
  fichier, il ne garde que deux des trois `$A1` de chaque synchronisation (Oricutron et le
  LOCI n'y trouvent plus rien) et peut fausser le CRC d'un secteur (« disk I/O error » à la
  relecture) ; `mkdisk.py check` le montre, `mkdisk.py repare` remet l'image d'aplomb. Son
  Write Track ne marche pas sur un 1793 : FORMAT y reste bloqué sur la piste 0 ; n'y utiliser que A: et des commandes qui existent tant que la version à quatre
  lecteurs n'est pas construite.

## Vérifié

Sur Oric Atmos + LOCI :

- Console à distance, plafonds du LOCI et firmware du Pico qui lit tout l'USB (2 novembre
  2026, démon sur le Mac) : écho 0,21 s, 27 lignes en 0,4 s (1,0 s avec les plafonds du
  6551), `VER` sur un écran plein en 0,8 à 0,9 s ; plafonds changés par `DEBUG` à distance ;

- Banque GFX (2 novembre 2026) : `GTEST` en 2,3 à 2,5 s, chargement de `GTEST.COM` et de la
  banque compris, après un `PUT` comme la première fois : le changement de banque ne se sent
  pas ; `PUT COPIE.TXT TYPE JEU.GRX` en ~9 s. Un vrai Microdisc ajouterait ses temps de
  déplacement de la tête ;

- XFER (30 octobre 2026, avec `tools/xfer_server.py` sur le Mac) : envoi et réception d'un
  texte (identiques), d'un gros `.COM` vers B: (il se lance), `/T` (fins de ligne,
  tabulations), ESC pendant une réception (rien d'écrit, ancien fichier intact), XFER sans
  liaison (`Pas de reponse du serveur`), plusieurs XFER de suite sans repasser par TERM ;
- Console à distance (1er novembre 2026, démon sur simon, Pi Zero ; nouveau pilote et
  firmware du Pico à Nagle gardé) : `REMOTE SIMON`, écran tenu à jour, écho 0,25 à
  0,33 s, 22 à 27 lignes en 1,5 à 1,8 s, `VER` sur un écran plein en 3,1 à 3,6 s ; plus
  de trame refusée, une seule réponse en retard en ~3 min (avant le firmware : arrêts de
  1,5 à 3 s en pleine trame) ; remesuré après un redémarrage (25 `VER`) : écho et trame
  `S` à 0,2 s de médiane, environ un échange sur dix retardé de 1 à 2 s (WiFi) ;
- XFER (1er novembre 2026) : `XFER E` de 7 774 octets en moins de 10 s depuis que `ac_txw`
  attend l'émetteur 5 s (27 s avant) ; `XFER ... @MAC` compose et transfère (premier appel
  avec `ERROR`, corrigé depuis, ci-dessus) ;
- démarrage, menus, EDIT, PUT, DIR, GTEST, LOGO, STAT, MEM, POKE, GO, DO ;
- historique des lignes (flèche haut) au prompt et dans LOGO, ← → dans LOGO ; complétion des
  noms par ESC ;
- mode SPLIT avec la bascule en `$BFDF` ;
- LOGO : décimaux, tortue avec des décimaux (plus rapide que le BASIC), dessin (POINT, TRAIT,
  RECTANGLE, PAVE, CERCLE, ETIQUETTE, FIXECOULEUR, ALLUME? : un traceur de fonctions) ;
- DEBUG démarre ;
- EXPORT, IMPORT, USBDIR, aussi depuis CMDER (13 octobre 2026) ;
- FORMAT, DISKCOPY, attributs et COPY avec jokers sur le LOCI (13 octobre 2026) ;
- CMDER, version 1 et lot 2, deux colonnes comprises (13 octobre 2026) ;
- lecteur sans image sur le LOCI : plus de « BDOS: disk I/O error » ;
- `PAPER`, `INK`, `PAGE`, article Pagination.

Version anglaise (`cpa-en.dsk` et ses jumelles), 24 octobre 2026 : des séances entières sans
plantage ni redémarrage.

- toutes les commandes et tous les programmes de `cpa-en.dsk` (TYPE à USBDIR, EDIT, HEX, ASM,
  DEBUG, CMDER, GRAPHER, GRXASM, VOIR, HELP, README.TXT, LOGO) : messages anglais, 37
  colonnes ; tous les menus (barre du système, EDIT, HEX, CMDER, LOGO) ;
- les exemples des disquettes anglaises : jeux et dessins `.GRX` en interprété et traduits
  (tuiles, sprites, rectangles, fichiers de données), animations (`DEMO` de
  `cpa-anim-en.dsk`), exemples LOGO ;
- **ASM en vrai** : sources de LOGOTR (`.s` renommés `.asm`) importées de la clé par CMDER,
  `#include` manquants cherchés dans EDIT, `ASM` de LOGOTR jusqu'au `.COM` (lectures et
  écritures alternées sur la disquette) ;
- un score ajouté à `PUZZLE.GRX` (`JEU.GRX` en français) dans EDIT, sur l'Oric ;
- **clé USB débranchée à chaud** : `DIR` donne une erreur BDOS, sans plantage ; clé remise
  (avec une nouvelle version du `.dsk`), `DIR` montre les fichiers de la nouvelle version ;
- HIRES plein écran : bascule du circuit vidéo ; les 3 lignes du bas montraient ce qu'il y a
  en mémoire (corrigé : une boucle de `h_bottom` s'arrêtait au premier octet, à revérifier
  ci-dessus).

Cas limites et disquette française, 24 octobre 2026 :

- EDIT : Enreg. sous un fichier existant, sous un fichier R/O, disque plein ; au-delà de
  32 000 octets, `Fichier tronque : trop gros` à l'ouverture, mais un texte enregistré à
  32 761 octets ne se rouvrait pas (corrigé, à revérifier ci-dessus) ; tous les cas de
  défilement (modes coupure et ligne) ;
- LOGOTR sur un fichier protégé : texte dans `NOM.$$$`, original intact ;
- deux lecteurs : GRXASM vers un autre lecteur, complétion par ESC d'un programme présent
  seulement sur B: ;
- clavier : SHIFT et CTRL avec les flèches et les lettres, CTRL-I, frappe rapide (boucle
  `GET K` / `PRINT K` dans un `.GRX`) ; CTRL-C au prompt : ligne vide -> démarrage à chaud
  (nouvelle ligne), ligne commencée -> rien, comme prévu ;
- couleurs des menus sur les huit papiers : nettes sur le vrai écran ; VSYNC marche (sans
  animation assez rapide pour voir la différence) ;
- DEBUG : pas à pas, désassemblage, points d'arrêt ;
- disquette française : tous les menus, `EDIT.CFG`, `CMDER USB:` puis `4` (`+TAILLE`),
  `HELP TOUC`, `LOGO DEMO`, `GRAPHER JEU` (score) ;
- **RESET pendant `DISKCOPY A: D:`** : `*RESET* at C6C6`, puis `No file` partout jusqu'au
  redémarrage, disquettes intactes (pilote corrigé, à revérifier ci-dessus).
- DEBUG : `G` après un arrêt sur un point d'arrêt ; `H` en français et en anglais selon la
  disquette ; `T` sur `JSR BDOS` l'exécute d'un coup, comme prévu ;
- HEX : écriture d'octets ; EDIT : CTRL-W (trois modes), d'usage courant ;
- GRAPHER traduit, boucle sans lecture du clavier : arrêtée par RESET, système rendu ;
- LOGO : son (essayé plus tôt ; maniement jugé lourd, `docs/suite.md` point 6) ;
- TERM : RETURN ne passait pas à la ligne (corrigé, en attente du Pico ci-dessus).

GRXASM `/O`, 25 octobre 2026 : un jeu de puzzle (`JEUCOUL.TAP`) écrit dans EDIT sur l'Oric,
mis au point en interprété (`GRAPHER`), puis `GRXASM NOM /O` : traduction, `ASM /E /T`
enchaîné, `.TAP` écrit sans blocage ; `EXPORT` vers la clé ; `CLOAD""` sur l'Atmos depuis le
LOCI en mode cassette (réglage AUTO), sans disquette : le jeu démarre seul ; à la fin, l'Oric
redémarre comme à la mise sous tension (voulu). Le `.TAP` d'ASM `/T`, complété par des 0, se
charge sans souci. Traduction jugée assez longue (non minutée), assemblage plus rapide.

EDSPRITE, première version, 24 octobre 2026 (`cpa.dsk`) : grille lisible (grisé jugé trop
clair pour le curseur : assombri), tous les menus sans traces, héros modifié vu dans
`GRAPHER SPRITES`, police normale en sortant. Défaut trouvé : le curseur ne clignotait plus
(corrigé ci-dessus). RESET pendant `^S` pas essayé (peu utile sous CP/A ; essayé dans
Oricutron par `tools/test_fichiers.py`).
