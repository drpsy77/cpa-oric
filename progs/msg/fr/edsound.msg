; edsound.msg : menus et messages d'EDSOUND.COM (français) ; la traduction
; anglaise est dans progs/msg/en/edsound.msg, mêmes étiquettes. Inclus par
; progs/edsound.s. Menus : .byt nombre d'articles, largeur (plus long
; libellé). Messages de la ligne d'état : 37 caractères au plus.
mn_fic  .byt 5,15
        .asc "Fichier",0
        .asc "Nouveau      ^N",0
        .byt MA_TYPE
        .word c_81
        .asc "Ouvrir...    ^O",0
        .byt MA_TYPE
        .word c_82
        .asc "Enregistrer  ^S",0
        .byt MA_TYPE
        .word c_83
        .asc "Enreg. sous...",0
        .byt MA_TYPE
        .word c_84
        .asc "Quitter      ^Q",0
        .byt MA_TYPE
        .word c_85

mn_edi  .byt 5,11
        .asc "Edit",0
        .asc "Annuler  ^Z",0
        .byt MA_TYPE
        .word c_86
        .asc "Couper   ^X",0
        .byt MA_TYPE
        .word c_87
        .asc "Copier   ^C",0
        .byt MA_TYPE
        .word c_88
        .asc "Coller   ^V",0
        .byt MA_TYPE
        .word c_89
        .asc "Effacer",0
        .byt MA_TYPE
        .word c_8a

mn_son  .byt 8,12
        .asc "Son",0
        .asc "Nouveau...",0
        .byt MA_TYPE
        .word c_8b
        .asc "Dupliquer",0
        .byt MA_TYPE
        .word c_8c
        .asc "Supprimer",0
        .byt MA_TYPE
        .word c_8d
        .asc "Renommer...",0
        .byt MA_TYPE
        .word c_8e
        .asc "Avancer",0
        .byt MA_TYPE
        .word c_8f
        .asc "Reculer",0
        .byt MA_TYPE
        .word c_90
        .asc "Fin / boucle",0
        .byt MA_TYPE
        .word c_91
        .asc "Liste/pas ^I",0
        .byt MA_TYPE
        .word c_92

mn_pas  .byt 6,10
        .asc "Pas",0
        .asc "Inserer",0
        .byt MA_TYPE
        .word c_93
        .asc "Supprimer",0
        .byt MA_TYPE
        .word c_94
        .asc "Demi-ton +",0
        .byt MA_TYPE
        .word c_95
        .asc "Demi-ton -",0
        .byt MA_TYPE
        .word c_96
        .asc "Octave +",0
        .byt MA_TYPE
        .word c_97
        .asc "Octave -",0
        .byt MA_TYPE
        .word c_98

mn_vue  .byt 4,13
        .asc "Vue",0
        .asc "Jouer     ESP",0
        .byt MA_TYPE
        .word c_99
        .asc "Voix d'essai",0
        .byt MA_TYPE
        .word c_9a
        .asc "Fond: ce son",0
        .byt MA_TYPE
        .word c_9b
        .asc "Sans fond",0
        .byt MA_TYPE
        .word c_9c

K_YES   = "O"           ; touche Oui
K_DEC   = ","           ; virgule des durées

m_bad     .asc "Pas un fichier .SFX",13,10,"$"
m_head    .asc "Note Brt Vol Dur Gl-h Gl-v Gl-b"
; noms des douze notes (sans EDSOUND.CFG), 4 caractères chacun
n_def     .asc "DO  DO# RE  RE# MI  FA  FA# SOL SOL#LA  LA# SI  "
m_bad2    .asc "Pas un fichier .SFX : nouveau",0
m_new     .asc "Nouveau fichier",0
m_noname  .asc "(sans nom)",0
m_nosnd   .asc "Pas de son : console a distance",0
m_noundo  .asc "Rien a annuler",0
m_mem     .asc "Memoire pleine",0
m_full    .asc "255 sons au plus",0
m_fullp   .asc "255 pas au plus",0
m_copied  .asc "Copie",0
m_noclip  .asc "Presse-papiers vide",0
m_last    .asc "Dernier son : garde",0
m_lastp   .asc "Dernier pas : garde",0
m_range   .asc "Note hors des octaves 1 a 8",0
m_badname .asc "Nom : 1 a 4 lettres ou chiffres",0
m_badfn   .asc "Nom de fichier incorrect",0
m_dirfull .asc "Repertoire plein : non enregistre",0
m_dfull   .asc "Disque plein : non enregistre",0
m_ro      .asc "Fichier protege (R/O)",0
m_renf    .asc "Erreur : fichier dans NOM.$$$",0
m_saved   .asc "Enregistre",0
q_del     .asc "Supprimer ce son (O/N) ?",0
q_name    .asc "Nom (4 car.) : ",0
q_lose    .asc "Abandonner les modifs (O/N) ?",0
q_open    .asc "Ouvrir : ",0
q_saveas  .asc "Enregistrer sous : ",0
q_repl    .asc "Remplacer ce fichier (O/N) ?",0
q_quit    .asc "Fichier modifie. Quitter (O/N) ?",0
s_fin     .asc "fin",0
s_boucle  .asc "boucle",0
m_pas     .asc " pas",0
m_voix    .asc "voix ",0
m_fond    .asc "fd ",0
m_stp     .asc "pas ",0
m_end     .asc "+ : fin/boucle   octave ",0
d_note    .asc "Note  octave ",0
d_brt     .asc "Bruit 0 a 31, DEL aucun",0
d_vol     .asc "Volume 0 a 15, 16 envel.",0
d_dur     .asc "Duree 1 a 254 (1/50 s)",0
d_glh     .asc "Hauteur : + par 1/50 s",0
d_glv     .asc "Volume : 1/16 par 1/50 s",0
d_glb     .asc "Bruit : 1/16 par 1/50 s",0
h_note    .asc "ESP:jouer RET:d'ici Z-M:notes ^I:liste",0
h_val     .asc "ESP:jouer RET:d'ici 0-9 + - ^I:liste",0
h_lst     .asc "ESP:jouer  RETURN:pas  ^X ^C ^V:son",0
hints     .word h_note, h_val, h_lst
cdesc     .word d_note, d_brt, d_vol, d_dur, d_glh, d_glv, d_glb
