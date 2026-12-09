; txtascii.msg : messages de TXTASCII.COM (français) ; la traduction anglaise
; est dans progs/msg/en/txtascii.msg, mêmes étiquettes. Inclus par
; progs/txtascii.s.
m_use   .asc "TXTASCII fic [dest] : texte en ASCII",13,10
        .asc "(accents retires, LF seul -> CR LF,",13,10
        .asc "TAB -> espace) ; jokers admis ;",13,10
        .asc "sans dest : le fichier est remplace",13,10,0
m_none  .asc "Aucun fichier",13,10,0
m_ro    .asc " : fichier protege",13,10,0
m_rerr  .asc " : illisible",13,10,0
m_nil   .asc " : rien a changer",13,10,0
m_dir   .asc 13,10,"Repertoire plein",13,10,0
m_full  .asc 13,10,"Disque plein",13,10,0
m_sep   .asc " : ",0
m_chg   .asc " changement(s)",13,10,0
m_done  .asc " fichier(s) converti(s)",13,10,0
