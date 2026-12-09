; txtascii.msg : messages de TXTASCII.COM en anglais (le français est dans
;   progs/msg/fr/txtascii.msg, mêmes étiquettes). Inclus par
;   progs/txtascii.s.
m_use   .asc "TXTASCII file [dest] : text to ASCII",13,10
        .asc "(accents removed, lone LF -> CR LF,",13,10
        .asc "TAB -> space); wildcards allowed;",13,10
        .asc "no dest: the file is replaced",13,10,0
m_none  .asc "No file",13,10,0
m_ro    .asc " : file protected",13,10,0
m_rerr  .asc " : unreadable",13,10,0
m_nil   .asc " : nothing to change",13,10,0
m_dir   .asc 13,10,"Directory full",13,10,0
m_full  .asc 13,10,"Disk full",13,10,0
m_sep   .asc " : ",0
m_chg   .asc " change(s)",13,10,0
m_done  .asc " file(s) converted",13,10,0
