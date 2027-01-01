; edsound.msg : menus et messages d'EDSOUND.COM en anglais (le français est
;   dans progs/msg/fr/edsound.msg, mêmes étiquettes). Inclus par
;   progs/edsound.s.
mn_fic  .byt 5,15
        .asc "File",0
        .asc "New          ^N",0
        .byt MA_TYPE
        .word c_81
        .asc "Open...      ^O",0
        .byt MA_TYPE
        .word c_82
        .asc "Save         ^S",0
        .byt MA_TYPE
        .word c_83
        .asc "Save as...",0
        .byt MA_TYPE
        .word c_84
        .asc "Quit         ^Q",0
        .byt MA_TYPE
        .word c_85

mn_edi  .byt 5,11
        .asc "Edit",0
        .asc "Undo     ^Z",0
        .byt MA_TYPE
        .word c_86
        .asc "Cut      ^X",0
        .byt MA_TYPE
        .word c_87
        .asc "Copy     ^C",0
        .byt MA_TYPE
        .word c_88
        .asc "Paste    ^V",0
        .byt MA_TYPE
        .word c_89
        .asc "Clear",0
        .byt MA_TYPE
        .word c_8a

mn_son  .byt 8,13
        .asc "Sound",0
        .asc "New...",0
        .byt MA_TYPE
        .word c_8b
        .asc "Duplicate",0
        .byt MA_TYPE
        .word c_8c
        .asc "Delete",0
        .byt MA_TYPE
        .word c_8d
        .asc "Rename...",0
        .byt MA_TYPE
        .word c_8e
        .asc "Move down",0
        .byt MA_TYPE
        .word c_8f
        .asc "Move up",0
        .byt MA_TYPE
        .word c_90
        .asc "End / loop",0
        .byt MA_TYPE
        .word c_91
        .asc "List/steps ^I",0
        .byt MA_TYPE
        .word c_92

mn_pas  .byt 6,10
        .asc "Step",0
        .asc "Insert",0
        .byt MA_TYPE
        .word c_93
        .asc "Delete",0
        .byt MA_TYPE
        .word c_94
        .asc "Semitone +",0
        .byt MA_TYPE
        .word c_95
        .asc "Semitone -",0
        .byt MA_TYPE
        .word c_96
        .asc "Octave +",0
        .byt MA_TYPE
        .word c_97
        .asc "Octave -",0
        .byt MA_TYPE
        .word c_98

mn_vue  .byt 4,13
        .asc "View",0
        .asc "Play      SPC",0
        .byt MA_TYPE
        .word c_99
        .asc "Test voice",0
        .byt MA_TYPE
        .word c_9a
        .asc "Backgr.: this",0
        .byt MA_TYPE
        .word c_9b
        .asc "No background",0
        .byt MA_TYPE
        .word c_9c

K_YES   = "Y"           ; touche Oui
K_DEC   = "."           ; point des durées

m_bad     .asc "Not a .SFX file",13,10,"$"
m_head    .asc "Note Nse Vol Len Sl-p Sl-v Sl-n"
; noms des douze notes (sans EDSOUND.CFG), 4 caractères chacun
n_def     .asc "C   C#  D   D#  E   F   F#  G   G#  A   A#  B   "
m_bad2    .asc "Not a .SFX file: new one",0
m_new     .asc "New file",0
m_noname  .asc "(no name)",0
m_nosnd   .asc "No sound: remote console",0
m_noundo  .asc "Nothing to undo",0
m_mem     .asc "Memory full",0
m_full    .asc "255 sounds at most",0
m_fullp   .asc "255 steps at most",0
m_copied  .asc "Copied",0
m_noclip  .asc "Clipboard empty",0
m_last    .asc "Last sound: kept",0
m_lastp   .asc "Last step: kept",0
m_range   .asc "Note outside octaves 1 to 8",0
m_badname .asc "Name: 1 to 4 letters or digits",0
m_badfn   .asc "Bad file name",0
m_dirfull .asc "Directory full: not saved",0
m_dfull   .asc "Disk full: not saved",0
m_ro      .asc "File is read-only (R/O)",0
m_renf    .asc "Error: file left in NAME.$$$",0
m_saved   .asc "Saved",0
q_del     .asc "Delete this sound (Y/N)?",0
q_name    .asc "Name (4 chars): ",0
q_lose    .asc "Discard the changes (Y/N)?",0
q_open    .asc "Open: ",0
q_saveas  .asc "Save as: ",0
q_repl    .asc "Replace this file (Y/N)?",0
q_quit    .asc "File modified. Quit (Y/N)?",0
s_fin     .asc "end",0
s_boucle  .asc "loop",0
m_pas     .asc " st.",0
m_voix    .asc "voice ",0
m_fond    .asc "bg ",0
m_stp     .asc "step ",0
m_end     .asc "+: end/loop   octave ",0
d_note    .asc "Note  octave ",0
d_brt     .asc "Noise 0 to 31, DEL none",0
d_vol     .asc "Volume 0-15, 16 envelope",0
d_dur     .asc "Length 1-254 (1/50 s)",0
d_glh     .asc "Pitch: + each 1/50 s",0
d_glv     .asc "Volume: 1/16 per 1/50 s",0
d_glb     .asc "Noise: 1/16 per 1/50 s",0
h_note    .asc "SPC:play RET:from Z-M:notes ^I:list",0
h_val     .asc "SPC:play RET:from 0-9 + - ^I:list",0
h_lst     .asc "SPC:play  RETURN:steps  ^X ^C ^V:sound",0
hints     .word h_note, h_val, h_lst
cdesc     .word d_note, d_brt, d_vol, d_dur, d_glh, d_glv, d_glb
