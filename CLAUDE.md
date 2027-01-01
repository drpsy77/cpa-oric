# CP/A — notes pour Claude

Mini système « à la CP/M » pour Oric Atmos (6502, assembleur `xa`). Le système est chargé
d'une disquette Microdisc dans la RAM overlay (`build/cpa.dsk`) ; la version ROM est abandonnée.
Au début de chaque conversation, lire **seulement** `docs/architecture.md` et `docs/etat.md`,
puis les documents et les sources utiles à la demande (index : `README.md`). Règles de
documentation : `docs/architecture.md` § 7.

## Contexte de travail

- Machine : Raspberry Pi 400 (machine de test) ou Mac. Pierre parle souvent depuis son téléphone
  (Remote Control) : réponses concises, en français, pas de longues sorties de terminal.
- Tout ce qui se construit reste dans le dépôt (`~/Projets/cpa-oric` sur le Pi,
  `~/Documents/GitHub/cpa-oric` sur le Mac).
- **Ne jamais proposer de retirer ou d'alléger les menus déroulants ni la complétion**
  (option `CPLCMD` comprise) : ce sont les fonctions phares (`docs/vision.md`) ; la place
  se cherche ailleurs.
- **Aucune action système** (sudo, apt, /etc, services, installation hors du projet) sans
  confirmation de Pierre que sa sauvegarde est faite. S'il manque un outil système : donner
  la commande, Pierre la lance.
- Ne pas toucher à l'Oricutron de Pierre (`~/Documents/Oric/oricutron-master`,
  `~/Documents/Oric/Oricutron`). Celui des tests est `tools/oricutron/` (sources officielles
  au commit de `tools/setup_linux.sh` + `tools/oricutron-testhook.patch`, ignoré par git).
- Référence : GitHub (`drpsy77/cpa-oric`, `gh` authentifié). Commits en français, proposés en
  fin de tâche ; **pas de push sans accord**.

## Construire

    ./tools/build_xa.sh        # une fois : compile xa dans tools/xa
    ./build.sh                 # système, .COM, disquettes ; erreurs dans build/*.err

Les images `build/*.dsk`, sauf celles du jeu (`cpa-donjon.dsk`, `cpa-donjon-en.dsk`), ne sont pas versionnées (publiées par une version GitHub :
`git tag vX.Y`, `git push origin vX.Y`). Leurs sommes le sont (`build/disquettes.md5`) :
après `./build.sh`, `git status` montre si une image a changé.

## Tester

    tools/smoke_test.sh                                  # chaîne complète (avec Oricutron)
    tools/test_asm.sh [NOM...]                           # ASM.COM == xa, octet par octet (en parallèle)
    tools/test_inc.sh                                    # .INC allégés == originaux
    tools/test_lib.sh [NOM...]                           # GRX.LIB (#lib) == .INC, programmes traduits
    python3 tools/test_fs.py                             # fichiers : fin de fichier, ajout (6502 simulé)
    python3 tools/test_mou.py                            # souris du LOCI (mou_inc.s, 6502 simulé)
    python3 tools/test_snd.py                            # joueur de sons (snd_inc.s, 6502 simulé) == modèle de mksfx.py
    python3 tools/test_edsound.py                        # EDSOUND : frappes au hasard contre un modèle, écoute, fichiers
    python3 tools/test_donjon.py [-n N] [-v]             # donjon : étages tirés dans le 6502 simulé, tous accessibles (docs/donjon.md)
    python3 tools/test_djeu.py [-n N]                    # donjon : DJEU joué au hasard dans le 6502 simulé, mémoire contrôlée
    python3 tools/test_remote_code.py                    # console à distance : code pour taper, passerelle, page
    python3 tools/test_untap.py                          # UNTAP (.TAP lus), aller-retour BASIC par MKTAP
    python3 tools/test_txtascii.py                       # TXTASCII, asc_inc.s (texte en ASCII) == xfer_server.py
    python3 tools/test_dis.py                            # DIS : source réassemblé == fichier (.COM, ROM 1.1)
    python3 tools/test_dis65.py                          # dis65.py (PC) : source réassemblé == fichier, tables d'adresses
    python3 tools/test_grxopt.py [NOM...]                # grxopt.py (PC) : programme traduit allégé == original (long)
    python3 tools/test_grxpack.py [cas|NOM...]           # GRXPACK == grxpack.py, programme compact == original (long)
    python3 tools/test_help.py [--tout]                  # HELP : chaque mot mène à sa page (fr, en)
    python3 tools/test_fp.py                             # décimaux de LOGO
    tools/test_logo.sh                                   # LOGO (long : ~20 min sur le Pi)
    DSK=build/cpa.dsk ORIC_KEYS_AT=400 tools/run_test.sh $'DIR\n' 900 /tmp/t
    python3 tools/screen.py /tmp/t.mem                   # écran texte du vidage

`run_test.sh` demande l'Oricutron avec `tools/oricutron-testhook.patch` (voir
`docs/atelier.md` § 2 et 4).
