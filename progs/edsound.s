; =====================================================================
;  EDSOUND.COM — éditeur de sons (fichiers .SFX)
;
;  EDSOUND [nom]
;
;  Écrit les bruitages joués par progs/snd_inc.s (docs/son.md) : un son
;  est une suite de pas de 8 octets (note, bruit, volume, durée, deux
;  glissements), un fichier en contient 1 à 255. Référence :
;  docs/edsound.md.
;
;  Écran : la grille des pas (colonnes 2-31, lignes 2-25, un pas par
;  ligne), la liste des sons (colonnes 33-39, lignes 2-18), rang, nombre
;  de pas, durée, voix et fond (lignes 20-24), touches de la zone (26),
;  ligne d'état (27). Aucun caractère redéfini.
;
;  Fichier entier en mémoire, de BUF à BUF + fsize ; un son : en-tête de
;  8 octets (nombre de pas, 0, 0, 0, nom de 4 caractères), ses pas, un
;  pas de fin (durée 0) ou de boucle (255). Le joueur lit les pas dans
;  cette mémoire : tout ce qui déplace des octets coupe d'abord le son
;  (mem_ins, mem_del). Enregistrement par NOM.$$$ (comme EDIT).
; =====================================================================

#include "cpa.inc"

STROW   = 27            ; ligne d'état
WIDTH   = 38
MAXIN   = 14
CR      = $0D
ESC     = $1B
GROW    = 2             ; première ligne de la grille et de la liste
GROWS   = 24            ; pas affichés
LROWS   = 17            ; sons affichés (lignes 2-18)
PCOL    = 33            ; panneau de droite
LBW     = 31            ; largeur d'une ligne de la grille
MAXSND  = 2056          ; un son de 255 pas : 8 + 256 x 8
NOFOND  = $FF
TNUM    = 75            ; colonne Note : un nombre se ferme après 1,5 s

; --- page zéro ---
t0      = $10
t1      = $12
src     = $14
dst     = $16
ptr     = $18
scr     = $1A
msgp    = $1C           ; message de la ligne d'état (octet haut 0 : aucun)
askp    = $1E
cnt     = $20
spp     = $22           ; son courant (en-tête)
pasp    = $24           ; pas du curseur
len     = $26
fsize   = $28           ; taille du fichier en mémoire
cap     = $2A           ; fin de la mémoire utilisable
rp      = $2C           ; pas lu (draw_row, transposition, durée)
cur     = $2E           ; numéro du son courant
nst     = $2F           ; son nombre de pas
px      = $30           ; colonne : 0 note, 1 bruit, 2 volume, 3 durée,
                        ;   4 glissement de hauteur, 5 de volume,
                        ;   6 du bruit
py      = $31           ; pas du curseur (nst : la ligne de fin)
gtop    = $32           ; premier pas affiché
zone    = $33           ; 0 grille, 1 liste
ltop    = $34           ; premier son de la liste
modif   = $35
hasname = $36
inlen   = $37
spos    = $38
tmpb    = $39
jj      = $3A
rr      = $3B
kk      = $3C
undok   = $3D           ; 1 : annulation possible (son undoi)
undoi   = $3E
clips   = $3F           ; presse-papiers : 1, un son (clipbuf)
clipp   = $40           ;   1, un pas (clipst)
wassplit = $41
dirty   = $42           ; 1 : tout réafficher ; 0 : les lignes orow et py
sdirty  = $43
orow    = $44
oct     = $45           ; octave du clavier (1-8)
voix    = $46           ; voix d'essai
fondi   = $47           ; son du fond (NOFOND : aucun)
num     = $48           ; nombre en cours de frappe (2 octets)
ndig    = $4A           ;   ses chiffres (0 : aucun nombre ouvert)
nneg     = $4B           ;   1 : négatif
mns     = $4C           ; 1 : la touche d'avant était « - » (glissements)
savd    = $4D           ; 1 : annulation à garder avant d'écrire
dig     = $4E
ntime   = $4F           ; heure du dernier chiffre (2 octets)
tsp     = $51           ; transposition en demi-tons (signée)
fsl     = $52           ; taille lue au chargement (2 octets)
nidx    = $54
appd    = $55           ; 1 : pas ajouté par la touche en cours
hl      = $56           ; draw_row : 1, ligne du curseur
cdrv    = $57
cidx    = $58
cx      = $59
ZPEND   = $5A

        *= $0500

; ---------------------------------------------------------------------
; Démarrage
; ---------------------------------------------------------------------
start
.(
        cld
        lda #0
        ldx #ZPEND-$10
z       sta $10,x
        dex
        bpl z
        lda #NOFOND
        sta fondi
        lda #4                  ; octave du do central
        sta oct
        lda #1
        sta voix
        lda TPA_TOP+1           ; mémoire jusqu'au haut de la TPA, moins
        sec                     ;   une page (le dernier enregistrement
        sbc #1                  ;   est complété au-delà de fsize)
        sta cap+1
        jsr mk_notes
        ldx #11
c0      lda FCB1,x
        sta fcb_main,x
        dex
        bpl c0
        jsr cfg_load
        lda FCB1+1
        cmp #" "
        beq noname
        jsr def_ext
        lda #1
        sta hasname
        jsr load_file
        bcc gfx
        cmp #1                  ; 1 : introuvable -> nouveau fichier
        beq nf
        ldx #F_PRINT
        lda #<m_bad
        ldy #>m_bad
        jsr BDOS
        jmp WBOOT
nf      jsr new_file
        lda #<m_new
        ldy #>m_new
        jsr set_msg
        jmp gfx
noname  jsr new_file
gfx     ldx #F_GFX              ; lancé depuis le mode SPLIT ?
        lda #<gq_get
        ldy #>gq_get
        jsr BDOS
        sta wassplit
        beq txt
        ldx #F_GFX
        lda #<gq_text
        ldy #>gq_text
        jsr BDOS
txt     lda #<SCREEN            ; adresses des lignes de l'écran
        sta t0
        lda #>SCREEN
        sta t0+1
        ldx #0
tl      lda t0
        sta row_lo,x
        lda t0+1
        sta row_hi,x
        clc
        lda t0
        adc #40
        sta t0
        bcc tl1
        inc t0+1
tl1     inx
        cpx #28
        bne tl
        lda #<ed_bar
        ldy #>ed_bar
        jsr B_MENUBAR
        ldx #F_CONOUT           ; efface l'écran
        lda #$0C
        jsr BDOS
        jsr cur_hide
        lda #$14                ; ligne d'état : papier bleu, encre blanche
        sta SCREEN+STROW*40
        lda #$07
        sta SCREEN+STROW*40+1
        ldx #LBW-1              ; titres des colonnes
hd      lda m_head,x
        sta SCREEN+40+2,x
        dex
        bpl hd
        jsr sx_on
        lda #0
        jsr sel
        lda #1
        sta dirty
.)

; ---------------------------------------------------------------------
; Boucle principale
; ---------------------------------------------------------------------
main
        jsr render
        lda #0
        sta dirty
        lda py
        sta orow
getk    jsr B_CONIN
        ldx #0                  ; une touche efface le message
        stx msgp+1
        ldx dirty               ; tout réafficher, sauf si la touche ne
        stx sdirty              ;   change qu'une ligne (light, lighte)
        ldx #1
        stx dirty
        jsr dispatch
        jsr B_CONST             ; d'autres touches attendent : on
        bne getk                ;   n'affiche qu'à la fin de la rafale
        jmp main

; light : la touche n'a fait que déplacer le curseur ; lighte : elle a
;   changé le pas du curseur
light   lda sdirty
        sta dirty
        rts
lighte
.(
        lda py
        cmp orow
        beq light
        rts
.)

; dispatch : A = touche ou code de menu ($81-$9C)
dispatch
.(
        cmp #"0"                ; chiffre
        bcc nd
        cmp #"9"+1
        bcs nd
        and #$0F
        jmp k_digit
nd      cmp #$7F
        beq del
        ldx #0                  ; une autre touche ferme le nombre
        stx ndig
        stx mns
        cmp #$F0
        bcs arr
        cmp #$81
        bcs menu
        cmp #$20
        bcs ch
        tax                     ; codes de contrôle 0-31
        lda cv_lo,x
        sta t0
        lda cv_hi,x
        sta t0+1
        jmp (t0)
arr     and #$07                ; SHIFT ou CTRL + flèche ($F0-$F7)
        tax
        lda av_lo,x
        sta t0
        lda av_hi,x
        sta t0+1
        jmp (t0)
menu    cmp #$9D
        bcs none
        sec
        sbc #$81
        tax
        lda mv_lo,x
        sta t0
        lda mv_hi,x
        sta t0+1
        jmp (t0)
del     ldx #0
        stx mns
        jmp k_del
ch      cmp #" "
        beq sp
        ldx zone
        bne none
        cmp #"+"
        beq plus
        cmp #"="                ; même touche sans SHIFT
        beq plus
        cmp #"-"
        beq minus
        jsr upc
        ldx px                  ; colonne Note : le piano
        bne none
        ldx #11
p       cmp piano,x
        beq pn
        dex
        bpl p
none    jmp light
pn      txa
        jmp k_note
sp      jmp k_play
plus    lda #1
        jmp k_step
minus   jsr k_minus
        ldx px                  ; « - » puis un chiffre : nombre négatif
        cpx #4
        bcc none2
        lda #1
        sta mns
none2   rts
k_minus lda #$FF
        jmp k_step
.)
piano   .asc "ZSXDCVGBHNJM"

k_none  jmp light

; codes 0-31 : ^C copier, 8-11 flèches, RETURN, ^N ^O ^Q ^S ^V ^X ^Z,
; ESC, 29 ^I zone
cv_lo   .byt <k_none,<k_none,<k_none,<k_copy,<k_none,<k_none,<k_none,<k_none
        .byt <k_left,<k_right,<k_down,<k_up,<k_none,<k_ret,<k_newf,<k_open
        .byt <k_none,<k_quit,<k_none,<k_save,<k_none,<k_none,<k_paste,<k_none
        .byt <k_cut,<k_none,<k_undo,<k_esc,<k_none,<k_zone,<k_none,<k_none
cv_hi   .byt >k_none,>k_none,>k_none,>k_copy,>k_none,>k_none,>k_none,>k_none
        .byt >k_left,>k_right,>k_down,>k_up,>k_none,>k_ret,>k_newf,>k_open
        .byt >k_none,>k_quit,>k_none,>k_save,>k_none,>k_none,>k_paste,>k_none
        .byt >k_cut,>k_none,>k_undo,>k_esc,>k_none,>k_zone,>k_none,>k_none
; SHIFT + gauche droite bas haut, CTRL + gauche droite bas haut
av_lo   .byt <k_home,<k_end,<k_pgdn,<k_pgup,<k_prev,<k_next,<k_last,<k_first
av_hi   .byt >k_home,>k_end,>k_pgdn,>k_pgup,>k_prev,>k_next,>k_last,>k_first
; menus ($81-$9C), dans l'ordre des articles
mv_lo   .byt <k_newf,<k_open,<k_save,<k_saveas,<k_quit
        .byt <k_undo,<k_cut,<k_copy,<k_paste,<k_erase
        .byt <k_snew,<k_sdup,<k_sdel,<k_sren,<k_sfwd,<k_sback,<k_loop,<k_zone
        .byt <k_pins,<k_pdel,<k_tup,<k_tdn,<k_oup,<k_odn
        .byt <k_play,<k_voice,<k_fond,<k_nofond
mv_hi   .byt >k_newf,>k_open,>k_save,>k_saveas,>k_quit
        .byt >k_undo,>k_cut,>k_copy,>k_paste,>k_erase
        .byt >k_snew,>k_sdup,>k_sdel,>k_sren,>k_sfwd,>k_sback,>k_loop,>k_zone
        .byt >k_pins,>k_pdel,>k_tup,>k_tdn,>k_oup,>k_odn
        .byt >k_play,>k_voice,>k_fond,>k_nofond

; ---------------------------------------------------------------------
; Son courant, pas courant
; ---------------------------------------------------------------------
; snd_ptr : A = numéro -> ptr = son en-tête
snd_ptr
.(
        sta kk
        lda #<(BUF+8)
        sta ptr
        lda #>(BUF+8)
        sta ptr+1
l       lda kk
        beq r
        jsr snd_len
        jsr ptr_len
        dec kk
        jmp l
r       rts
.)

; ptr_len : ptr = ptr + len
ptr_len clc
        lda ptr
        adc len
        sta ptr
        lda ptr+1
        adc len+1
        sta ptr+1
        rts

; snd_len : len = taille du son en ptr : 8 x (pas + 2)
snd_len
        ldy #0
        lda (ptr),y
        clc
        adc #2
        sta len
        tya
        adc #0
        sta len+1
        asl len
        rol len+1
        asl len
        rol len+1
        asl len
        rol len+1
        rts

; sel : A = numéro du son courant ; curseur gardé dedans
sel
.(
        sta cur
        jsr snd_ptr
        lda ptr
        sta spp
        lda ptr+1
        sta spp+1
        ldy #0
        lda (spp),y
        sta nst
        cmp py
        bcs p
        sta py
p       jsr fix_top
.)
; fix_list : le son courant est dans la liste affichée
fix_list
.(
        lda cur
        cmp ltop
        bcs ab
        sta ltop
        rts
ab      sec
        sbc #LROWS-1
        bcc r
        cmp ltop
        bcc r
        sta ltop
r       rts
.)

; sel0 : comme sel, curseur au premier pas
sel0    ldx #0
        stx py
        stx gtop
        jmp sel

; fix_top : le pas du curseur est affiché ; pasp = son adresse
fix_top
.(
        lda py
        cmp gtop
        bcs ab
        sta gtop
        bcc ch
ab      sec
        sbc #GROWS-1
        bcc st
        cmp gtop
        bcc st
        beq st
        sta gtop
ch      lda #1
        sta dirty
st      lda py
        jsr step_adr
        lda rp
        sta pasp
        lda rp+1
        sta pasp+1
        rts
.)

; step_adr : A = pas (0-255) du son courant -> rp = son adresse
step_adr
        sta rp
        lda #0
        sta rp+1
        asl rp
        rol rp+1
        asl rp
        rol rp+1
        asl rp
        rol rp+1
        clc
        lda rp
        adc #8
        sta rp
        bcc sa1
        inc rp+1
sa1     clc
        lda rp
        adc spp
        sta rp
        lda rp+1
        adc spp+1
        sta rp+1
        rts

; ---------------------------------------------------------------------
; Déplacements
; ---------------------------------------------------------------------
k_left
.(
        lda zone
        bne r
        lda px
        beq r
        dec px
r       jmp light
.)
k_right
.(
        lda zone
        bne r
        lda px
        cmp #6
        bcs r
        inc px
r       jmp light
.)
k_up
.(
        lda zone
        bne k_prev
        jsr light
        lda py
        beq r
        dec py
r       jmp fix_top
.)
k_down
.(
        lda zone
        bne k_next
        jsr light
        lda py
        cmp nst
        bcs r
        inc py
r       jmp fix_top
.)
k_prev
.(
        ldx cur
        beq r
        dex
        txa
        jmp sel0
r       jmp light
.)
k_next
.(
        ldx cur
        inx
        cpx BUF+4
        bcs r
        txa
        jmp sel0
r       jmp light
.)
k_first lda #0
        jmp sel0
k_last  ldx BUF+4
        dex
        txa
        jmp sel0
k_home  lda zone
        bne khr
        lda #0
        sta px
khr     jmp light
k_end   lda zone
        bne khr
        lda #6
        sta px
        jmp light
k_pgup
.(
        lda zone
        bne s
        jsr light
        sec
        lda py
        sbc #GROWS
        bcs p
        lda #0
p       sta py
        jmp fix_top
s       sec
        lda cur
        sbc #LROWS
        bcs q
        lda #0
q       jmp sel0
.)
k_pgdn
.(
        lda zone
        bne s
        jsr light
        clc
        lda py
        adc #GROWS
        bcs m
        cmp nst
        bcc p
m       lda nst
p       sta py
        jmp fix_top
s       clc
        lda cur
        adc #LROWS
        bcs l
        cmp BUF+4
        bcc q
l       ldx BUF+4
        dex
        txa
q       jmp sel0
.)
k_zone  lda zone
        eor #1
        sta zone
        rts

; ---------------------------------------------------------------------
; Écoute
; ---------------------------------------------------------------------
; quiet : coupe tout (avant un déplacement d'octets, un accès au disque)
quiet
.(
        lda sx_inst
        beq r
        jmp sx_quiet
r       rts
.)

; k_ret : grille, joue à partir du pas du curseur ; liste, va à la grille
k_ret
.(
        lda zone
        beq g
        jmp k_zone
g       lda py
        cmp nst
        beq k_play
        lda pasp
        sta t0
        lda pasp+1
        sta t0+1
        jmp play
.)
; k_play : joue le son entier
k_play  jsr first_st
; play : joue le son courant à partir du pas en t0 (reprise de la boucle
;   au premier), et le fond
play
.(
        jsr light
        jsr snd_ok
        bcs r
        jsr fond_go
        lda #0                  ; volume 16 : une enveloppe qui tombe
        ldx #<3000              ;   en 0,8 s (le programme aura la sienne)
        ldy #>3000
        jsr sx_env
        ldx t0
        ldy t0+1
        lda voix
        jsr sx_play
        jsr first_st
        ldx voix
        php
        sei
        lda t0
        sta sx_slo,x
        lda t0+1
        sta sx_shi,x
        plp
r       rts
.)
; first_st : t0 = premier pas du son courant
first_st
        clc
        lda spp
        adc #8
        sta t0
        lda spp+1
        adc #0
        sta t0+1
        rts
; snd_ok : C=1, message, si le joueur n'est pas en place (REMOTE ON)
snd_ok
.(
        lda sx_inst
        bne y
        lda #<m_nosnd
        ldy #>m_nosnd
        jsr set_msg
        sec
        rts
y       clc
        rts
.)

; fond_go : lance le son du fond s'il ne joue pas (voix 2, ou 1 si la
;   voix d'essai est la 2)
fond_go
.(
        lda fondi
        cmp #NOFOND
        beq r
        ldx #2
        cpx voix
        bne v
        dex
v       lda sx_act,x
        bne r
        stx tmpb
        lda fondi
        jsr snd_ptr
        clc
        lda ptr
        adc #8
        tax
        lda ptr+1
        adc #0
        tay
        lda tmpb
        jmp sx_play
r       rts
.)

; preview : le pas du curseur seul (une demi-seconde au plus ; volume 0 :
;   10, pour l'entendre)
preview
.(
        ldy #7
l       lda (pasp),y
        sta pvbuf,y
        dey
        bpl l
        lda pvbuf
        cmp #26
        bcc d
        lda #25
        sta pvbuf
d       lda pvbuf+4
        bne v
        lda #10
        sta pvbuf+4
v       lda #0
        sta pvbuf+8
        lda voix
        ldx #<pvbuf
        ldy #>pvbuf
        jmp sx_play
.)

; k_esc : coupe le son ; rien ne joue : de la liste à la grille
k_esc
.(
        lda sx_act
        ora sx_act+1
        ora sx_act+2
        beq z
        jsr quiet
        jmp light
z       sta zone
        rts
.)
k_voice
        jsr quiet
        ldx voix
        inx
        cpx #3
        bne kv1
        ldx #0
kv1     stx voix
        rts
k_fond  jsr quiet
        lda cur
        sta fondi
        rts
k_nofond
        jsr quiet
        lda #NOFOND
        sta fondi
        rts

; ---------------------------------------------------------------------
; Saisie dans la grille
; ---------------------------------------------------------------------
; touch : avant d'écrire dans le son (garde l'annulation si savd)
touch
.(
        lda savd
        beq m
        jsr save_undo
        lda #0
        sta savd
m       lda #1
        sta modif
        rts
.)

; on_end : si le curseur est sur la ligne de fin, ajoute un pas (copie du
;   dernier) où il se trouve alors ; appd = 1. C=1 si pas de place
on_end
.(
        lda #0
        sta appd
        lda py
        cmp nst
        beq ad
        clc
        rts
ad      sec                     ; le dernier pas
        lda pasp
        sbc #8
        sta src
        lda pasp+1
        sbc #0
        sta src+1
        ldy #7
l       lda (src),y
        sta sbuf,y
        dey
        bpl l
        jsr ins_step
        bcs r
        lda #1
        sta appd
r       rts
.)

; ins_step : sbuf devient le pas py (les suivants descendent). C=1 si pas
;   de place (message posé)
ins_step
.(
        lda nst
        cmp #255
        bne g
        lda #<m_fullp
        ldy #>m_fullp
        jsr set_msg
        sec
        rts
g       lda #1
        sta savd
        jsr touch
        lda pasp
        sta ptr
        lda pasp+1
        sta ptr+1
        lda #8
        sta len
        lda #0
        sta len+1
        jsr mem_ins
        bcs r
        ldy #7
l       lda sbuf,y
        sta (pasp),y
        dey
        bpl l
        ldy #0
        lda (spp),y
        adc #1                  ; (C=0)
        sta (spp),y
        sta nst
        clc
r       rts
.)

; k_digit : A = chiffre. Colonne Note : le premier (1 à 8) est l'octave,
;   d'autres à la suite font une période ; ailleurs, la valeur
k_digit
.(
        sta dig
        ldx zone
        beq g
        jmp light
g       lda #0
        sta appd
        lda py
        cmp nst
        bne s
        lda px                  ; ligne de fin, colonne Note : l'octave
        bne ap                  ;   des notes à venir
        lda dig
        jsr is_oct
        bcs ap
        sta oct
        jmp light
ap      jsr on_end
        bcs rr0
        ldx #0                  ; (annulation déjà gardée)
        beq new
rr0     rts
s       lda ndig
        beq first
        lda px
        bne cont
        sec                     ; colonne Note : nombre resté ouvert ?
        lda SYS_TICKS
        sbc ntime
        tax
        lda SYS_TICKS+1
        sbc ntime+1
        bne first
        cpx #TNUM
        bcc cont
first   ldx #1                  ; « - » vient de garder l'annulation
        lda mns
        beq new
        dex
new     stx savd
        lda mns
        sta nneg
        lda #0
        sta mns
        sta ndig
        sta num
        sta num+1
cont    lda num                 ; t0 = num x 10 + chiffre
        sta t0
        lda num+1
        sta t0+1
        asl t0
        rol t0+1
        asl t0
        rol t0+1
        clc
        lda t0
        adc num
        sta t0
        lda t0+1
        adc num+1
        sta t0+1
        asl t0
        rol t0+1
        clc
        lda t0
        adc dig
        sta t0
        bcc c1
        inc t0+1
c1      ldx px                  ; au-delà du maximum : chiffre refusé
        clc
        lda mxlo,x
        adc nneg
        cmp t0
        lda mxhi,x
        sbc t0+1
        bcs c2
        jmp lighte
c2      lda t0
        sta num
        lda t0+1
        sta num+1
        inc ndig
        lda SYS_TICKS
        sta ntime
        lda SYS_TICKS+1
        sta ntime+1
        lda px
        bne put
        lda ndig
        cmp #1
        bne put
        lda dig
        jsr is_oct
        bcs put
        sta oct
        jsr cur_note            ; la note du pas change d'octave
        bcs lt
m       cmp #12
        bcc o
        sbc #12
        bcs m
o       jsr touch_a
        jmp put_note
lt      jmp lighte
put     jsr touch
        jsr lt2
        jmp put_num
lt2     lda appd                ; pas ajouté : tout l'écran
        bne r
        jmp lighte
r       rts
.)

; touch_a : touch qui garde A
touch_a pha
        jsr touch
        jsr lighte
        pla
        rts

; is_oct : C=0 si A est de 1 à 8 (gardé)
is_oct
.(
        cmp #1
        bcc n
        cmp #9
        rts
n       sec
        rts
.)

; put_num : num (signe nneg) dans la colonne du curseur
put_num
.(
        ldx px
        bne v
        ldy #1                  ; période
        lda num
        sta (pasp),y
        iny
        lda num+1
        sta (pasp),y
        jmp preview
v       lda num
        ldy nneg
        beq p
        eor #$FF
        clc
        adc #1
p       cpx #3                  ; durée : 1 au moins
        bne w
        cmp #0
        bne w
        lda #1
w       ldy fld,x
        sta (pasp),y
        cpx #1
        bne r
        jmp preview             ; le bruit s'entend aussi
r       rts
.)

; k_note : A = demi-ton (0-11) joué au piano
k_note
.(
        sta dig
        lda #1
        sta savd
        jsr on_end
        bcs r
        lda dig
        jsr touch_n
        jsr put_note
        lda appd                ; pas ajouté : le curseur reste sur la fin
        beq r
        inc py
        jmp fix_top
r       rts
touch_n pha
        jsr touch
        lda appd
        bne n1
        jsr lighte
n1      pla
        rts
.)

; put_note : A = demi-ton (0-11), octave oct -> période du pas, jouée
put_note
.(
        ldx oct
l       dex
        beq e
        clc
        adc #12
        bne l
e       tax
        lda nt_lo,x
        ldy #1
        sta (pasp),y
        iny
        lda nt_hi,x
        sta (pasp),y
        jmp preview
.)

; cur_note : note du pas du curseur -> A = son rang (0-95), C=1 si la
;   période n'est pas celle d'une note, ou pas de note
cur_note
        ldy #1
        lda (pasp),y
        sta t0
        iny
        lda (pasp),y
        sta t0+1
; note_find : t0 = période -> A = rang, C=1 si aucune
note_find
.(
        ldx #0
        lda t0
l       cmp nt_lo,x
        beq h
n       inx
        cpx #96
        bne l
        sec
        rts
h       lda nt_hi,x
        cmp t0+1
        beq y
        lda t0
        jmp n
y       txa
        clc
        rts
.)

; k_step : A = 1 ou $FF, ajouté à la valeur du curseur ; ligne de fin :
;   fin <-> boucle
k_step
.(
        sta dig
        lda py
        cmp nst
        bne s
        jmp k_loop
s       lda #1
        sta savd
        jsr touch
        jsr lighte
        ldx px
        beq note
        ldy fld,x
        lda (pasp),y
        cpx #1
        bne ad
        cmp #$80
        bcc nz
        lda dig                 ; pas de bruit : + donne 0, - ne fait rien
        bmi r
        lda #0
        beq w
nz      tay                     ; - sur 0 : pas de bruit
        bne ad
        ldy dig
        bpl ad
        lda #$80
        ldy #3
        sta (pasp),y
        rts
ad      clc
        adc dig
        cpx #4                  ; glissements : -128 à 127
        bcs sl
        cmp mnlo,x
        bcc r
        cmp #$FF                ; (0 - 1)
        beq r
        sta tmpb
        lda mxlo,x
        cmp tmpb
        bcc r
        lda tmpb
        jmp w
sl      ldy dig
        bmi dn
        cmp #$80                ; 127 + 1
        beq r
        bne w
dn      cmp #$7F                ; -128 - 1
        beq r
w       ldy fld,x
        sta (pasp),y
        cpx #1
        bne r
        jmp preview
r       rts
note    ldy #2
        lda (pasp),y
        bpl n1
        lda #0                  ; pas de note : le do de l'octave
        jmp put_note
n1      sta t0+1
        dey
        lda (pasp),y
        ldy dig
        bmi nd
        clc
        adc #1
        sta t0
        bcc st
        inc t0+1
        bne st
nd      sec
        sbc #1
        sta t0
        bcs st
        dec t0+1
st      lda t0+1                ; de 0 à 4095
        cmp #$10
        bcs r
        ldy #2
        sta (pasp),y
        dey
        lda t0
        sta (pasp),y
        jmp preview
.)

; k_del : pas de note, pas de bruit ; ailleurs, dernier chiffre tapé, ou 0
k_del
.(
        lda zone
        bne no
        lda py
        cmp nst
        bne g
no      jmp light
g       lda px
        cmp #2
        bcs v
        lda #0
        sta ndig
        jsr sv
        lda px
        bne b
        ldy #1
        tya                     ; période 0, bit 7 : pas de note
        lda #0
        sta (pasp),y
        iny
        bne x
b       ldy #3
x       lda #$80
        sta (pasp),y
        rts
v       lda ndig
        beq z
        ldx #$FF                ; num / 10 (moins de 256)
        lda num
        sec
d       inx
        sbc #10
        bcs d
        stx num
        dec ndig
        jsr lighte
        jmp put_num
z       jsr sv
        lda #0
        sta num
        sta num+1
        sta nneg
        jmp put_num
sv      lda #1
        sta savd
        jsr touch
        jmp lighte
.)

; k_loop : le dernier pas : fin <-> boucle
k_loop
        lda #1
        sta savd
        jsr touch
        lda nst
        jsr step_adr
        ldy #0
        lda (rp),y
        eor #$FF
        sta (rp),y
        rts

; ---------------------------------------------------------------------
; Menu Pas
; ---------------------------------------------------------------------
; k_pins : un pas vide (ni note ni bruit) à la place du curseur
k_pins
.(
        lda #0
        sta zone
        ldx #7
l       lda st_new,x
        sta sbuf,x
        dex
        bpl l
        jmp ins_step
.)
st_new  .byt 2,0,$80,$80,12,0,0,0

k_pdel
.(
        lda py
        cmp nst
        bcs r
        lda nst
        cmp #2
        bcs g
        lda #<m_lastp
        ldy #>m_lastp
        jmp set_msg
g       lda #1
        sta savd
        jsr touch
        lda pasp
        sta ptr
        lda pasp+1
        sta ptr+1
        lda #8
        sta len
        lda #0
        sta len+1
        jsr mem_del
        ldy #0
        lda (spp),y
        sec
        sbc #1
        sta (spp),y
        lda cur
        jmp sel
r       rts
.)

; transpositions : le pas du curseur, ou le son entier depuis la liste
k_tup   lda #1
        .byt $2C
k_tdn   lda #$FF
        .byt $2C
k_oup   lda #12
        .byt $2C
k_odn   lda #$F4
.(
        sta tsp
        lda zone
        bne all
        lda py
        cmp nst
        beq r
        jsr sv
        lda py
        jsr step_adr
        jsr trans
        jmp preview
all     jsr sv
        lda #0
        sta rr
l       lda rr
        jsr step_adr
        jsr trans
        inc rr
        lda rr
        cmp nst
        bne l
r       rts
sv      lda #1
        sta savd
        jmp touch
.)

; trans : pas en rp transposé de tsp demi-tons ; une période qui n'est pas
;   celle d'une note est multipliée. Hors des octaves 1 à 8 : inchangé
trans
.(
        ldy #2
        lda (rp),y
        bmi r
        sta t0+1
        dey
        lda (rp),y
        sta t0
        jsr note_find
        bcs np
        adc tsp
        cmp #96
        bcs out
        tax
        lda nt_lo,x
        sta t0
        lda nt_hi,x
        sta t0+1
        jmp w
out     lda #<m_range
        ldy #>m_range
        jmp set_msg
r       rts
np      lda tsp
        cmp #12
        beq o1
        cmp #$F4
        beq o2
        sec                     ; t1 = période x 15 (x 14 vers l'aigu)
        lda t0
        sta t1
        lda t0+1
        ldx #4
m       asl t1
        rol
        dex
        bne m
        sta t1+1
        jsr sub
        lda tsp
        bmi low
        jsr sub
        sec                     ; + 1 demi-ton : période x 242 / 256
        lda t0
        sbc t1+1
        sta t0
        bcs w
        dec t0+1
        jmp w
low     clc                     ; - 1 demi-ton : période x 271 / 256
        lda t0
        adc t1+1
        sta t0
        bcc chk
        inc t0+1
chk     lda t0+1
        cmp #$10
        bcs out
        bcc w
o1      lsr t0+1
        ror t0
        jmp w
o2      asl t0
        rol t0+1
        jmp chk
w       ldy #1
        lda t0
        sta (rp),y
        iny
        lda t0+1
        sta (rp),y
        rts
sub     sec
        lda t1
        sbc t0
        sta t1
        lda t1+1
        sbc t0+1
        sta t1+1
        rts
.)

; ---------------------------------------------------------------------
; Annulation (un niveau, le son courant : pas et nom)
; ---------------------------------------------------------------------
; at_spp : ptr = le son courant, len = sa taille
at_spp  lda spp
        sta ptr
        lda spp+1
        sta ptr+1
        jmp snd_len

; save_undo : copie du son courant dans undobuf
save_undo
        jsr at_spp
        lda #<undobuf
        ldy #>undobuf
        jsr cur_to
        lda cur
        sta undoi
        lda #1
        sta undok
        rts

; cur_to : le son courant (len) copié en A/Y
cur_to  sta ptr
        sty ptr+1
        lda spp
        sta src
        lda spp+1
        sta src+1
        jmp copy_to

cur_to_tmp
        jsr at_spp
        lda #<tmpbuf
        ldy #>tmpbuf
        jmp cur_to

; k_undo : échange le son et sa copie (^Z de nouveau rétablit)
k_undo
.(
        lda undok
        beq no
        lda undoi
        cmp cur
        bne no
        jsr cur_to_tmp
        jsr at_spp
        jsr mem_del
        lda #<undobuf
        sta src
        ldy #>undobuf
        sty src+1
        jsr put_src
        lda #<tmpbuf            ; tmpbuf -> undobuf
        sta ptr
        sta src
        lda #>tmpbuf
        sta ptr+1
        sta src+1
        jsr snd_len
        lda #<undobuf
        sta ptr
        lda #>undobuf
        sta ptr+1
        jsr copy_to
        lda #1
        sta modif
        lda cur
        jmp sel
no      lda #<m_noundo
        ldy #>m_noundo
        jmp set_msg
.)

; put_src : insère le son en src à la place spp (la place vient d'être
;   rendue)
put_src lda spp
        sta t1
        lda spp+1
        sta t1+1
; put_at : insère le son en src en t1. C=1 : pas de place
put_at
.(
        lda src
        sta ptr
        pha
        lda src+1
        sta ptr+1
        pha
        jsr snd_len
        lda t1
        sta ptr
        lda t1+1
        sta ptr+1
        jsr mem_ins
        pla
        sta src+1
        pla
        sta src
        bcs r
        jsr copy_to
        clc
r       rts
.)

; ---------------------------------------------------------------------
; Mémoire : insertion et retrait d'octets dans le fichier (son coupé)
; ---------------------------------------------------------------------
; mem_ins : len octets libres en ptr (le reste remonte). C=1 : pas de place
mem_ins
.(
        jsr quiet
        clc
        lda fsize
        adc len
        sta t0
        lda fsize+1
        adc len+1
        sta t0+1
        clc                     ; BUF + fsize + len < cap ?
        lda t0
        adc #<BUF
        sta t1
        lda t0+1
        adc #>BUF
        cmp cap+1
        bcc ok
        lda #<m_mem
        ldy #>m_mem
        jsr set_msg
        sec
        rts
ok      lda #<BUF               ; src = fin actuelle, dst = fin + len
        clc
        adc fsize
        sta src
        lda #>BUF
        adc fsize+1
        sta src+1
        clc
        lda src
        adc len
        sta dst
        lda src+1
        adc len+1
        sta dst+1
        sec                     ; cnt = fin - ptr
        lda src
        sbc ptr
        sta cnt
        lda src+1
        sbc ptr+1
        sta cnt+1
        ldy #0
l       lda cnt
        ora cnt+1
        beq e
        lda src
        bne s1
        dec src+1
s1      dec src
        lda dst
        bne s2
        dec dst+1
s2      dec dst
        lda (src),y
        sta (dst),y
        lda cnt
        bne s3
        dec cnt+1
s3      dec cnt
        jmp l
e       lda t0
        sta fsize
        lda t0+1
        sta fsize+1
        clc
        rts
.)

; mem_del : retire len octets en ptr (le reste descend)
mem_del
.(
        jsr quiet
        clc
        lda ptr
        adc len
        sta src
        lda ptr+1
        adc len+1
        sta src+1
        lda ptr
        sta dst
        lda ptr+1
        sta dst+1
        sec                     ; cnt = BUF + fsize - src
        lda #<BUF
        adc fsize               ; (C=1 : + 1, corrigé ci-dessous)
        sta cnt
        lda #>BUF
        adc fsize+1
        sta cnt+1
        lda cnt
        bne c1
        dec cnt+1
c1      dec cnt
        sec
        lda cnt
        sbc src
        sta cnt
        lda cnt+1
        sbc src+1
        sta cnt+1
        ldy #0
l       lda cnt
        ora cnt+1
        beq e
        lda (src),y
        sta (dst),y
        inc src
        bne s1
        inc src+1
s1      inc dst
        bne s2
        inc dst+1
s2      lda cnt
        bne s3
        dec cnt+1
s3      dec cnt
        jmp l
e       sec
        lda fsize
        sbc len
        sta fsize
        lda fsize+1
        sbc len+1
        sta fsize+1
        rts
.)

; copy_to : len octets de src vers ptr
copy_to
.(
        lda ptr
        sta dst
        lda ptr+1
        sta dst+1
        lda len
        sta cnt
        lda len+1
        sta cnt+1
        ldy #0
l       lda cnt
        ora cnt+1
        beq r
        lda (src),y
        sta (dst),y
        inc src
        bne s1
        inc src+1
s1      inc dst
        bne s2
        inc dst+1
s2      lda cnt
        bne s3
        dec cnt+1
s3      dec cnt
        jmp l
r       rts
.)

; ---------------------------------------------------------------------
; Sons : insérer, retirer, déplacer
; ---------------------------------------------------------------------
; ins_after : insère le son en src après le courant, qui devient celui-là.
;   C=1 : pas fait (message posé)
ins_after
.(
        lda BUF+4
        cmp #255
        bne ab
        lda #<m_full
        ldy #>m_full
        jsr set_msg
        sec
        rts
ab      jsr after_cur
        jsr put_at
        bcs r
        inc BUF+4
        lda fondi               ; le fond suit son rang
        cmp #NOFOND
        beq f
        cmp cur
        bcc f
        beq f
        inc fondi
f       jsr chg
        ldx cur
        inx
        txa
        jsr sel0
        clc
r       rts
.)
; chg : fichier changé, plus d'annulation
chg     lda #1
        sta modif
        lda #0
        sta undok
        rts

; after_cur : t1 = juste après le son courant (garde src)
after_cur
        jsr at_spp
        jsr ptr_len
        lda ptr
        sta t1
        lda ptr+1
        sta t1+1
        rts

; del_cur : retire le son courant (il en reste au moins un)
del_cur
.(
        jsr at_spp
        jsr mem_del
        dec BUF+4
        lda fondi
        cmp #NOFOND
        beq f
        cmp cur
        bcc f
        bne d
        lda #0                  ; le fond lui-même : plus de fond (0 - 1)
        sta fondi
d       dec fondi
f       jsr chg
        lda cur
        cmp BUF+4
        bcc s
        ldx BUF+4
        dex
        txa
s       jmp sel0
.)

; k_sfwd / k_sback : le son courant avance ou recule d'un rang
k_sfwd
.(
        ldx cur
        inx
        cpx BUF+4
        bcs r
        jsr move_out            ; retiré, puis remis après le suivant
        lda cur
        jsr sel
        jsr after_cur
        ldx cur
        jsr f_swap
        ldx cur
        inx
        txa
        jmp put_tmp
r       rts
.)
k_sback
.(
        lda cur
        beq r
        jsr move_out            ; retiré, puis remis avant le précédent
        ldx cur
        dex
        txa
        jsr sel
        lda spp
        sta t1
        lda spp+1
        sta t1+1
        ldx cur
        jsr f_swap
        lda cur
        jmp put_tmp
r       rts
.)
move_out
        jsr cur_to_tmp
        jsr at_spp
        jsr mem_del
        jmp chg
; put_tmp : tmpbuf inséré en t1, puis le son A devient le courant
put_tmp pha
        jsr tmp_src
        jsr put_at
        pla
        jmp sel
tmp_src lda #<tmpbuf
        sta src
        lda #>tmpbuf
        sta src+1
        rts
; f_swap : les rangs X et X + 1 s'échangent ; le fond suit
f_swap
.(
        cpx fondi
        beq up
        inx
        cpx fondi
        bne r
        dec fondi
r       rts
up      inc fondi
        rts
.)

; ---------------------------------------------------------------------
; Menu Edit : le pas (grille) ou le son entier (liste)
; ---------------------------------------------------------------------
k_copy
.(
        lda zone
        beq p
        jsr at_spp
        lda #<clipbuf
        ldy #>clipbuf
        jsr cur_to
        lda #1
        sta clips
        bne m
p       lda py
        cmp nst
        beq r
        ldy #7
l       lda (pasp),y
        sta clipst,y
        dey
        bpl l
        lda #1
        sta clipp
m       lda #<m_copied
        ldy #>m_copied
        jmp set_msg
r       rts
.)

k_cut
.(
        lda zone
        beq p
        lda BUF+4
        cmp #1
        beq last
        jsr k_copy
        jmp del_cur
last    lda #<m_last
        ldy #>m_last
        jmp set_msg
p       lda py
        cmp nst
        beq r
        jsr k_copy
        jmp k_pdel
r       rts
.)

; k_paste : après le son ou le pas courant (ligne de fin : à sa place)
k_paste
.(
        lda zone
        beq p
        lda clips
        beq no
        lda #<clipbuf
        sta src
        lda #>clipbuf
        sta src+1
        jmp ins_after
p       lda clipp
        beq no
        ldx #7
l       lda clipst,x
        sta sbuf,x
        dex
        bpl l
        lda py
        cmp nst
        beq i
        inc py
        jsr fix_top
i       jmp ins_step
no      lda #<m_noclip
        ldy #>m_noclip
        jmp set_msg
.)

; k_erase : pas : ni note, ni bruit, ni glissement ; son : un pas vide
k_erase
.(
        lda zone
        bne s
        lda py
        cmp nst
        beq r
        jsr sv
        ldy #7
l       lda st_new,y
        sta (pasp),y
        dey
        bne l                   ; (la durée reste)
r       rts
s       jsr sv
        ldx nst
        dex
        beq one
        stx len                 ; (pas - 1) x 8 octets en trop
        lda #0
        sta len+1
        ldx #3
m       asl len
        rol len+1
        dex
        bne m
        lda #0
        jsr step_adr
        lda rp
        sta ptr
        lda rp+1
        sta ptr+1
        jsr mem_del
one     ldy #0
        lda #1
        sta (spp),y
        lda cur
        jsr sel0
        ldy #7
l2      lda st_new,y
        sta (pasp),y
        dey
        bpl l2
        rts
sv      lda #1
        sta savd
        jmp touch
.)

; ---------------------------------------------------------------------
; Menu Son
; ---------------------------------------------------------------------
k_snew
.(
        jsr ask_name
        bcs r
        ldx #23
l       lda snd0,x
        sta tmpbuf,x
        dex
        bpl l
        ldx #3
n       lda inbuf+16,x
        sta tmpbuf+4,x
        dex
        bpl n
        jsr tmp_src
        jmp ins_after
r       rts
.)

; k_sdup : copie du son juste après lui (le dernier chiffre du nom
;   augmente : PAS1 -> PAS2)
k_sdup
.(
        jsr cur_to_tmp
        lda tmpbuf+7
        cmp #"0"
        bcc i
        cmp #"9"
        bcs i
        inc tmpbuf+7
i       jsr tmp_src
        jmp ins_after
.)

k_sdel
.(
        lda BUF+4
        cmp #2
        bcc last
        lda #<q_del
        ldy #>q_del
        jsr ask_yn
        bcc r
        jmp del_cur
last    lda #<m_last
        ldy #>m_last
        jmp set_msg
r       rts
.)

k_sren
.(
        jsr ask_name
        bcs r
        lda #1
        sta savd
        jsr touch
        ldy #4
        ldx #0
l       lda inbuf+16,x
        sta (spp),y
        iny
        inx
        cpx #4
        bne l
r       rts
.)

; ---------------------------------------------------------------------
; Affichage
; ---------------------------------------------------------------------
render
.(
        lda dirty
        beq two
        lda #0
        sta rr
l       jsr draw_row
        inc rr
        lda rr
        cmp #GROWS
        bne l
        jsr draw_list
        jmp st
two     lda orow
        jsr one
        lda py
        cmp orow
        beq st
        jsr one
st      jsr draw_info
        jmp draw_status
one     sec
        sbc gtop
        sta rr
        jmp draw_row
.)

row_ptr lda row_lo,x
        sta scr
        lda row_hi,x
        sta scr+1
        rts

; draw_row : ligne rr de la grille, composée dans lb puis copiée
draw_row
.(
        ldx #LBW-1
        lda #" "
b       sta lb,x
        dex
        bpl b
        lda rr
        clc
        adc #GROW
        tax
        jsr row_ptr
        lda #0
        sta hl
        clc
        lda gtop
        adc rr
        bcs jc
        sta kk
        cmp nst
        bcc in
        beq in
jc      jmp copy
in      cmp py
        bne h0
        lda zone
        bne h0
        inc hl
h0      lda kk
        jsr step_adr
        lda kk
        cmp nst
        bne pas
        ldy #0                  ; ligne de fin : « fin » ou « boucle »
        lda (rp),y
        beq f
        lda #<s_boucle
        ldy #>s_boucle
        jmp f1
f       lda #<s_fin
        ldy #>s_fin
f1      sta src
        sty src+1
        ldy #0
f2      lda (src),y
        beq f3
        sta lb,y
        iny
        bne f2
f3      ldy #0                  ; vidéo inverse sur les 6 colonnes
        ldx #6
        jmp inv
pas     jsr put_nm
        ldy #3                  ; bruit
        lda (rp),y
        bpl b1
        lda #"-"
        sta lb+6
        sta lb+7
        bne b2
b1      ldx #7
        jsr num_8
b2      ldy #4
        lda (rp),y
        ldx #11
        jsr num_8
        ldy #0
        lda (rp),y
        ldx #15
        jsr num_8
        ldy #5
        lda (rp),y
        ldx #20
        jsr num_s
        ldy #6
        lda (rp),y
        ldx #25
        jsr num_s
        ldy #7
        lda (rp),y
        ldx #30
        jsr num_s
        ldx px
        ldy fcol,x
        lda fwid,x
        tax
inv     lda hl
        beq copy
i1      lda lb,y
        ora #$80
        sta lb,y
        iny
        dex
        bne i1
copy    ldy #2
        ldx #0
c1      lda lb,x
        sta (scr),y
        iny
        inx
        cpx #LBW
        bne c1
        rts
.)

; put_nm : la note du pas rp en lb : son nom et son octave, sa période
;   si ce n'est pas exactement celle d'une note, ou --
put_nm
.(
        ldy #1
        lda (rp),y
        sta t0
        iny
        lda (rp),y
        sta t0+1
        bpl n
        lda #"-"
        sta lb+2
        sta lb+3
        rts
n       jsr note_find
        bcc y
        ldx #3
        jmp num_r
y       ldx #"0"
s       inx                     ; octave
        cmp #12
        bcc o
        sbc #12
        bcs s
o       stx tmpb
        asl
        asl
        tay
        lda names,y             ; trois caractères au moins
        sta lb
        lda names+1,y
        sta lb+1
        lda names+2,y
        sta lb+2
        ldx #3
        lda names+3,y
        cmp #" "
        beq e
        sta lb+3
        inx
e       lda tmpb
        sta lb,x
        rts
.)

; num_r : t0 (non signé) en décimal dans lb, dernier chiffre en X ; X =
;   juste avant le premier. num_8 : A ; num_s : A signé
num_s
.(
        cmp #0
        bpl num_8
        eor #$FF
        clc
        adc #1
        jsr num_8
        lda #"-"
        sta lb,x
        rts
.)
num_8   sta t0
        lda #0
        sta t0+1
num_r
.(
        lda t0+1
        beq s
        ldy #16                 ; t0 / 10, reste dans A
        lda #0
d       asl t0
        rol t0+1
        rol
        cmp #10
        bcc d1
        sbc #10
        inc t0
d1      dey
        bne d
        ora #"0"
        sta lb,x
        dex
        jmp num_r
s       lda t0
        ldy #$FF
        sec
l       iny
        sbc #10
        bcs l
        adc #10+"0"
        sta lb,x
        dex
        sty t0
        tya
        bne s
        rts
.)

; pclear : ligne X du panneau de droite effacée ; Y = sa colonne
pclear
        jsr row_ptr
        ldy #PCOL
        lda #" "
pc1     sta (scr),y
        iny
        cpy #40
        bne pc1
        ldy #PCOL
        rts

; pstr : chaîne A/X (0 à la fin) à partir de la colonne Y ; Y avance
pstr
.(
        sta src
        stx src+1
        sty spos
        ldy #0
l       lda (src),y
        beq e
        sty jj
        ldy spos
        cpy #40
        bcs e
        sta (scr),y
        inc spos
        ldy jj
        iny
        bne l
e       ldy spos
        rts
.)

; pnum : t0 en décimal à partir de la colonne Y ; Y avance
pnum
.(
        sty spos
        ldx #LBW-1
        jsr num_r
        ldy spos
l       inx
        lda lb,x
        sta (scr),y
        iny
        cpx #LBW-1
        bne l
        rts
.)

; draw_list : nom du fichier (6 caractères), sons
draw_list
.(
        ldx #1
        jsr pclear
        lda hasname
        beq lst
        iny
        ldx #1
n       lda fcb_main,x
        and #$7F
        sta (scr),y
        iny
        inx
        cpx #7
        bne n
lst     lda ltop
        jsr snd_ptr
        lda ltop
        sta kk
        lda #0
        sta rr
l       lda rr
        clc
        adc #GROW
        tax
        jsr pclear
        lda kk
        cmp BUF+4
        bcs nx
        ldx #0                  ; vidéo inverse : le courant, dans la liste
        cmp cur
        bne nc
        lda #">"
        sta (scr),y
        lda zone
        beq nc
        ldx #$80
nc      stx tmpb
        ldy #4
c       lda (ptr),y
        ora tmpb
        pha
        tya
        clc
        adc #PCOL-3
        tay
        pla
        sta (scr),y
        tya
        sec
        sbc #PCOL-4
        tay
        cpy #8
        bne c
        jsr snd_len
        jsr ptr_len
        inc kk
nx      inc rr
        lda rr
        cmp #LROWS
        bne l
        rts
.)

; draw_info : rang, nombre de pas, durée, voix, fond
draw_info
.(
        ldx #20
        jsr pclear
        lda cur
        clc
        adc #1
        jsr p8
        lda #"/"
        sta (scr),y
        iny
        lda BUF+4
        jsr p8
        ldx #21
        jsr pclear
        lda nst
        jsr p8
        lda #<m_pas
        ldx #>m_pas
        jsr pstr
        jsr duree
        ldx #22
        jsr pclear
        lda cnt
        sta t0
        lda cnt+1
        sta t0+1
        jsr pnum
        lda cnt+1               ; moins de 100 s : les centièmes
        bne s
        lda cnt
        cmp #100
        bcs s
        lda #K_DEC
        sta (scr),y
        iny
        lda t1
        asl
        ldx #"0"-1
        sec
d       inx
        sbc #10
        bcs d
        adc #10+"0"
        pha
        txa
        sta (scr),y
        iny
        pla
        sta (scr),y
        iny
s       iny
        lda #"s"
        sta (scr),y
        ldx #23
        jsr pclear
        lda #<m_voix
        ldx #>m_voix
        jsr pstr
        lda voix
        ora #"0"
        sta (scr),y
        ldx #24
        jsr pclear
        lda fondi
        cmp #NOFOND
        beq r
        lda #<m_fond
        ldx #>m_fond
        jsr pstr
        sty spos
        lda fondi
        jsr snd_ptr
        ldy #4
f       lda (ptr),y
        sty jj
        ldy spos
        sta (scr),y
        inc spos
        ldy jj
        iny
        cpy #8
        bne f
r       rts
p8      sta t0
        lda #0
        sta t0+1
        jmp pnum
.)

; duree : somme des durées du son -> cnt = secondes, t1 = cinquantièmes
duree
.(
        lda #0
        sta t1
        sta t1+1
        sta cnt
        sta cnt+1
        jsr step_adr
        ldx nst
l       ldy #0
        clc
        lda (rp),y
        adc t1
        sta t1
        bcc ad
        inc t1+1
ad      clc
        lda rp
        adc #8
        sta rp
        bcc b
        inc rp+1
b       dex
        bne l
d       lda t1
        sec
        sbc #50
        tax
        lda t1+1
        sbc #0
        bcc r
        sta t1+1
        stx t1
        inc cnt
        bne d
        inc cnt+1
        bne d
r       rts
.)

; draw_hint : ligne au-dessus de l'état, les touches de la zone
draw_hint
.(
        ldx #4                  ; liste
        lda zone
        bne s
        ldx #2                  ; grille
        lda px
        bne s
        ldx #0                  ;   colonne Note
s       lda hints,x
        sta src
        lda hints+1,x
        sta src+1
        ldy #0
c       lda (src),y
        beq f
        sta SCREEN+(STROW-1)*40+2,y
        iny
        cpy #WIDTH
        bcc c
        rts
f       lda #" "
        sta SCREEN+(STROW-1)*40+2,y
        iny
        cpy #WIDTH
        bcc f
        rts
.)

; draw_status : message, ou pas, colonne et ses valeurs, octave, *
draw_status
.(
        jsr draw_hint
        jsr st_clear
        lda msgp+1
        beq info
        lda msgp
        ldy msgp+1
        jsr put0
        jmp st_flush
info    lda zone
        beq ed
        lda hasname             ; liste : NOM.EXT
        bne nm
        lda #<m_noname
        ldy #>m_noname
        jsr put0
        jmp mo
nm      ldx #1
        ldy #0
n1      lda fcb_main,x
        and #$7F
        cpx #9
        bne n2
        pha
        lda #"."
        sta stline,y
        iny
        pla
n2      cmp #" "
        beq n3
        sta stline,y
        iny
n3      inx
        cpx #12
        bne n1
        jmp mo
ed      lda py
        cmp nst
        bne pas
        lda #<m_end
        ldy #>m_end
        jsr put0
        lda px
        beq ov
        bne mo
pas     lda #<m_stp             ; « pas 12 »
        ldy #>m_stp
        jsr put0
        sty spos
        lda py
        clc
        adc #1
        ldx #LBW-1
        jsr num_8
        ldy spos
d       inx
        lda lb,x
        sta stline,y
        iny
        cpx #LBW-1
        bne d
        iny
        lda px
        asl
        tax
        lda cdesc,x
        sta src
        lda cdesc+1,x
        sta src+1
        jsr st_puts
        lda px
        bne mo
ov      lda oct
        ora #"0"
        sta stline,y
mo      lda modif
        beq f
        lda #"*"
        sta stline+WIDTH-1
f       jmp st_flush
put0    sta src
        sty src+1
        ldy #0
        jmp st_puts
.)

cur_hide
.(
        php
        sei
        lda #0
        sta CON_CUREN
        lda CON_CURVIS
        beq r
        ldx CON_CURY
        jsr row_ptr
        ldy CON_CURX
        lda (scr),y
        eor #$80
        sta (scr),y
        lda #0
        sta CON_CURVIS
r       plp
        rts
.)

st_clear
        ldy #WIDTH-1
        lda #" "
stc     sta stline,y
        dey
        bpl stc
        rts

st_flush
        ldy #WIDTH-1
stf     lda stline,y
        sta SCREEN+STROW*40+2,y
        dey
        bpl stf
        rts

; st_puts : chaîne (src) copiée en stline à partir de Y
st_puts
.(
        sty tmpb
        ldy #0
l       lda (src),y
        beq e
        sty jj
        ldy tmpb
        cpy #WIDTH
        bcs e
        sta stline,y
        inc tmpb
        ldy jj
        iny
        bne l
e       ldy tmpb
        rts
.)

set_msg
        sta msgp
        sty msgp+1
        rts

; ---------------------------------------------------------------------
; Questions sur la ligne d'état
; ---------------------------------------------------------------------
; ask : question A/Y, saisie dans inbuf/inlen (majuscules). C=1 si ESC.
ask
.(
        sta askp
        sty askp+1
        lda #0
        sta inlen
rd      jsr st_clear
        lda askp
        sta src
        lda askp+1
        sta src+1
        ldy #0
        jsr st_puts
        sty spos
        ldx #0
il      cpx inlen
        beq ie
        lda inbuf,x
        sta stline,y
        iny
        inx
        bne il
ie      cpy #WIDTH
        bcs nc
        lda #$A0                ; curseur : espace en vidéo inverse
        sta stline,y
nc      jsr st_flush
key     jsr B_CONIN
        cmp #CR
        beq ok
        cmp #ESC
        beq esc
        cmp #$7F
        beq bs
        cmp #$08
        beq bs
        cmp #" "
        bcc key
        cmp #$7F
        bcs key
        jsr upc
        ldx inlen
        cpx #MAXIN
        bcs key
        pha
        txa
        clc
        adc spos
        cmp #WIDTH-1
        pla
        bcs key
        sta inbuf,x
        inc inlen
        jmp rd
bs      lda inlen
        beq key
        dec inlen
        jmp rd
ok      ldx inlen
        lda #0
        sta inbuf,x
        clc
        rts
esc     sec
        rts
.)

; ask_yn : question A/Y, C=1 si la réponse est oui
ask_yn
.(
        sta src
        sty src+1
        jsr st_clear
        ldy #0
        jsr st_puts
        jsr st_flush
        jsr B_CONIN
        jsr upc
        cmp #K_YES
        beq y
        cmp #"Y"
        beq y
        clc
        rts
y       sec
        rts
.)

upc
        cmp #"a"
        bcc up_r
        cmp #"z"+1
        bcs up_r
        and #$DF
up_r    rts

; ask_name : 1 à 4 lettres ou chiffres -> inbuf+16..19 (espaces au bout)
ask_name
.(
        lda #<q_name
        ldy #>q_name
        jsr ask
        bcs r
        lda inlen
        beq bad
        cmp #5
        bcs bad
        ldx #0
l       lda inbuf,x
        beq pad
        cmp #"0"
        bcc bad
        cmp #"9"+1
        bcc ok
        cmp #"A"
        bcc bad
        cmp #"Z"+1
        bcs bad
ok      sta inbuf+16,x
        inx
        cpx #4
        bne l
        clc
        rts
pad     lda #" "
p       sta inbuf+16,x
        inx
        cpx #4
        bne p
        clc
r       rts
bad     lda #<m_badname
        ldy #>m_badname
        jsr set_msg
        sec
        rts
.)

; ---------------------------------------------------------------------
; Notes : périodes et noms
; ---------------------------------------------------------------------
; mk_notes : périodes des 96 notes (octave 1, puis moitié à chaque octave,
;   comme la ROM et tools/mksfx.py) ; noms par défaut
mk_notes
.(
        ldx #0
l       lda per1l,x
        sta nt_lo,x
        lda per1h,x
        sta nt_hi,x
        inx
        cpx #12
        bne l
m       lda nt_hi-12,x
        lsr
        sta nt_hi,x
        lda nt_lo-12,x
        ror
        sta nt_lo,x
        inx
        cpx #96
        bne m
        ldx #47
n       lda n_def,x
        sta names,x
        dex
        bpl n
        rts
.)

; cfg_load : noms des notes dans EDSOUND.CFG, sur le lecteur du .SFX puis
;   sur A: ; une ligne « NOTES » et douze noms (4 caractères au plus) ;
;   « ; » : commentaire. Absent ou incomplet : noms par défaut
cfg_load
.(
        lda fcb_main
        bne d
        ldx #F_CURDSK
        jsr BDOS
        clc
        adc #1
d       sta cdrv
        jsr try
        bcc go
        lda cdrv
        cmp #1
        beq r0
        lda #1
        jsr try
        bcc go
r0      rts
go      lda #128
        sta cidx
line    jsr word                ; premier mot de la ligne
        bcs end
        ldx #4
w       lda wbuf,x
        cmp t_notes,x
        bne skip
        dex
        bpl w
        lda #0                  ; les douze noms
        sta nidx
nm      jsr word
        bcs end
        ldx nidx
        ldy #0
c       lda wbuf,y
        sta ntmp,x
        inx
        iny
        cpy #4
        bne c
        stx nidx
        cpx #48
        bne nm
        ldx #47
cp      lda ntmp,x
        sta names,x
        dex
        bpl cp
end     jmp dma_def
skip    lda tmpb                ; jusqu'au bout de la ligne
sk1     cmp #CR
        beq line
        cmp #$0A
        beq line
        jsr getc
        bcs end
        jmp sk1

try     sta fcb_cfg
        ldx #11
t       lda t_cfg-1,x
        sta fcb_cfg,x
        dex
        bne t
        ldx #12
        lda #0
t2      sta fcb_cfg,x
        inx
        cpx #36
        bne t2
        ldx #F_OPEN
        lda #<fcb_cfg
        ldy #>fcb_cfg
        jsr BDOS
        cmp #$FF                ; C=1 si absent
        rts

; word : mot suivant dans wbuf (6 caractères, majuscules, complété par des
;   espaces) ; tmpb = le caractère qui le termine. C=1 à la fin du fichier
word    ldx #5
        lda #" "
wd1     sta wbuf,x
        dex
        bpl wd1
wd2     jsr getc
        bcs wr
        cmp #" "+1
        bcc wd2
        ldx #0
wd3     jsr upc
        cpx #6
        bcs wd4
        sta wbuf,x
        inx
wd4     jsr getc
        bcs wd5                 ; fin du fichier : le mot compte
        cmp #" "+1
        bcs wd3
        .byt $2C
wd5     lda #CR
        sta tmpb
        clc
wr      rts

; getc : caractère suivant (X gardé), C=1 à la fin
getc    ldy cidx
        cpy #128
        bcc have
        stx cx
        ldx #F_SETDMA
        lda #<recbuf
        ldy #>recbuf
        jsr BDOS
        ldx #F_READ
        lda #<fcb_cfg
        ldy #>fcb_cfg
        jsr BDOS
        ldx cx
        cmp #0
        bne eof
        ldy #0
        sty cidx
have    inc cidx
        lda recbuf,y
        cmp #$1A
        beq eof
        clc
        rts
eof     lda #128                ; (reste à la fin)
        sta cidx
        sec
        rts
.)
t_cfg   .asc "EDSOUND CFG"
t_notes .asc "NOTES"

; ---------------------------------------------------------------------
; Fichiers
; ---------------------------------------------------------------------
; def_ext : type vide -> SFX
def_ext
.(
        lda fcb_main+9
        cmp #" "
        bne r
        ldx #2
l       lda t_sfx,x
        sta fcb_main+9,x
        dex
        bpl l
r       rts
.)
t_sfx   .asc "SFX"

; new_file : un son SN01 d'un pas vide
new_file
.(
        ldx #31
h       lda nhead,x
        sta BUF,x
        dex
        bpl h
        lda #32
        sta fsize
        lda #0
        sta fsize+1
.)
; clean : fichier neuf ou chargé, curseur au début
clean   lda #0
        sta modif
        sta undok
        sta cur
        sta ltop
        sta gtop
        sta py
        sta px
        lda #NOFOND
        sta fondi
        rts
nhead   .asc "SFX",1,1,0,0,0
snd0    .byt 1,0,0,0
        .asc "SN01"
        .byt 2,0,$80,$80,12,0,0,0
        .byt 0,0,0,0,0,0,0,0

; load_file : fcb_main -> BUF. C=0 : chargé ; C=1, A=1 : introuvable,
;   A=2 : pas un fichier .SFX (ou trop gros)
load_file
.(
        ldx #12
        lda #0
z       sta fcb_main,x
        inx
        cpx #36
        bne z
        ldx #F_OPEN
        lda #<fcb_main
        ldy #>fcb_main
        jsr BDOS
        cmp #$FF
        bne op
        lda #1
        sec
        rts
op      lda #<BUF
        sta ptr
        lda #>BUF
        sta ptr+1
rd      lda ptr+1               ; place pour 128 octets ?
        cmp cap+1
        bcc ok
badj    jmp bad
ok      ldx #F_SETDMA
        lda ptr
        ldy ptr+1
        jsr BDOS
        ldx #F_READ
        lda #<fcb_main
        ldy #>fcb_main
        jsr BDOS
        cmp #0
        bne eof
        clc
        lda ptr
        adc #128
        sta ptr
        bcc rd
        inc ptr+1
        jmp rd
eof     jsr dma_def
        lda ptr                 ; fsl = fin de ce qui a été lu
        sta fsl
        lda ptr+1
        sta fsl+1
        ldx #3                  ; en-tête : SFX, version 1, 1 à 255 sons
h       lda BUF,x
        cmp nhead,x
        bne badj
        dex
        bpl h
        lda BUF+4
        beq badj
        sta rr
        lda #<(BUF+8)
        sta ptr
        lda #>(BUF+8)
        sta ptr+1
s       jsr inside              ; en-tête du son dans le fichier ?
        bcs badj
        ldy #0
        lda (ptr),y
        beq bad
        ldy #7                  ; nom affichable
n       lda (ptr),y
        cmp #" "
        bcc bad
        cmp #$7F
        bcs bad
        dey
        cpy #3
        bne n
        jsr snd_len             ; et le son entier
        lda ptr
        sta rp
        lda ptr+1
        sta rp+1
        jsr ptr_len
        jsr inside0
        bcs bad
        ldy #0                  ; durées : 1 à 254, puis 0 ou 255 au bout
        lda (rp),y
        tax
d       clc
        lda rp
        adc #8
        sta rp
        bcc d1
        inc rp+1
d1      lda (rp),y
        cpx #0
        beq last
        dex
        tay
        beq bad
        iny
        beq bad
        ldy #0
        beq d
last    cmp #0
        beq l2
        cmp #255
        bne bad
l2      dec rr
        bne s
        sec
        lda ptr
        sbc #<BUF
        sta fsize
        lda ptr+1
        sbc #>BUF
        sta fsize+1
        jsr clean
        clc
        rts
bad     jsr dma_def
        lda #2
        sec
        rts
; inside : C=0 si les 8 octets en ptr sont dans ce qui a été lu ;
; inside0 : C=0 si ptr n'est pas au-delà de la fin
inside  clc
        lda ptr
        adc #8
        tax
        lda ptr+1
        adc #0
        jmp in1
inside0 ldx ptr
        lda ptr+1
in1     sta t0
        cpx fsl
        beq in2
        lda t0
        sbc fsl+1
        rts                     ; C=1 : au-delà
in2     lda fsl+1               ; même octet bas : au-delà si haut > fin
        cmp t0
        bcs in3
        sec
        rts
in3     clc
        rts
.)

dma_def ldx #F_SETDMA
        lda #<DEF_DMA
        ldy #>DEF_DMA
        jmp BDOS

; save_file : écrit NOM.$$$ (BUF, complété par des 0 jusqu'à 128), puis
;   remplace NOM.SFX (comme EDIT)
save_file
.(
        clc                     ; zéros après la fin
        lda #<BUF
        adc fsize
        sta ptr
        lda #>BUF
        adc fsize+1
        sta ptr+1
        ldy #0
        tya
z       sta (ptr),y
        iny
        bpl z
        ldx #11                 ; fichier temporaire NOM.$$$
cp      lda fcb_main,x
        sta fcb_tmp,x
        dex
        bpl cp
        lda #"$"
        sta fcb_tmp+9
        sta fcb_tmp+10
        sta fcb_tmp+11
        jsr clr_tmp
        ldx #F_DELETE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        jsr clr_tmp
        ldx #F_MAKE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        cmp #$FF
        bne made
        lda #<m_dirfull
        ldy #>m_dirfull
        jmp set_msg
made    lda #<BUF
        sta ptr
        lda #>BUF
        sta ptr+1
        lda fsize               ; enregistrements : (fsize + 127) / 128
        clc
        adc #127
        sta cnt
        lda fsize+1
        adc #0
        sta cnt+1
        asl cnt
        rol cnt+1
        lda cnt+1
        sta cnt
wr      lda cnt
        beq closef
        ldx #F_SETDMA
        lda ptr
        ldy ptr+1
        jsr BDOS
        ldx #F_WRITE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        cmp #0
        bne fail
        clc
        lda ptr
        adc #128
        sta ptr
        bcc w1
        inc ptr+1
w1      dec cnt
        jmp wr
closef  jsr dma_def
        ldx #F_CLOSE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        cmp #$FF
        beq fail
        ldx #12                 ; remplace l'ancien fichier
        lda #0
z2      sta fcb_main,x
        inx
        cpx #36
        bne z2
        ldx #F_DELETE
        lda #<fcb_main
        ldy #>fcb_main
        jsr BDOS
        cmp #$FE                ; protégé : gardé, NOM.$$$ effacé
        bne del_ok
        lda #<m_ro
        ldy #>m_ro
        bne abort
del_ok  ldx #15
rn      lda fcb_tmp,x
        sta fcb_ren,x
        lda fcb_main,x
        sta fcb_ren+16,x
        dex
        bpl rn
        ldx #F_RENAME
        lda #<fcb_ren
        ldy #>fcb_ren
        jsr BDOS
        cmp #0
        beq ren_ok
        lda #<m_renf            ; (erreur disque : le fichier reste dans
        ldy #>m_renf            ;   NOM.$$$, qu'on ne perd pas)
        jmp set_msg
ren_ok  lda #0
        sta modif
        lda #<m_saved
        ldy #>m_saved
        jmp set_msg
fail    jsr dma_def
        lda #<m_dfull
        ldy #>m_dfull
abort   pha                     ; NOM.$$$ fermé puis effacé, message A/Y
        tya
        pha
        ldx #F_CLOSE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        jsr clr_tmp
        ldx #F_DELETE
        lda #<fcb_tmp
        ldy #>fcb_tmp
        jsr BDOS
        pla
        tay
        pla
        jmp set_msg
.)

clr_tmp
        ldx #12
        lda #0
ct1     sta fcb_tmp,x
        inx
        cpx #36
        bne ct1
        rts

; parse_name : inbuf -> fcb_new ([D:]NOM[.EXT], type SFX par défaut).
;   C=1 si invalide
parse_name
.(
        ldx #35
        lda #0
z       sta fcb_new,x
        dex
        bpl z
        ldx #11
        lda #" "
s       sta fcb_new,x
        dex
        bne s
        ldy #0
        lda inlen
        cmp #2
        bcc nod
        lda inbuf+1
        cmp #":"
        bne nod
        lda inbuf
        sec
        sbc #"@"
        beq bad
        cmp #5
        bcs bad
        sta fcb_new
        ldy #2
nod     ldx #1
nm      cpy inlen
        beq done
        lda inbuf,y
        iny
        cmp #"."
        beq ext
        jsr chk
        bcs bad
        cpx #9
        bcs nm
        sta fcb_new,x
        inx
        bne nm
ext     ldx #9
ex      cpy inlen
        beq done
        lda inbuf,y
        iny
        jsr chk
        bcs bad
        cpx #12
        bcs ex
        sta fcb_new,x
        inx
        bne ex
done    lda fcb_new+1
        cmp #" "
        beq bad
        lda fcb_new+9
        cmp #" "
        bne r
        ldx #2
t       lda t_sfx,x
        sta fcb_new+9,x
        dex
        bpl t
r       clc
        rts
bad     sec
        rts
chk     cmp #" "+1
        bcc ck_b
        cmp #"*"
        beq ck_b
        cmp #"?"
        beq ck_b
        cmp #":"
        beq ck_b
        clc
        rts
ck_b    sec
        rts
.)

; ---------------------------------------------------------------------
; Menu Fichier
; ---------------------------------------------------------------------
; keep_ok : C=1 si l'on peut abandonner le fichier en cours
keep_ok
        lda modif
        bne ko1
        sec
        rts
ko1     lda #<q_lose
        ldy #>q_lose
        jmp ask_yn

k_newf
.(
        jsr quiet
        jsr keep_ok
        bcc r
        jsr new_file
        lda #0
        sta hasname
        jmp sel
r       rts
.)

k_open
.(
        jsr quiet
        jsr keep_ok
        bcc r
        lda #<q_open
        ldy #>q_open
        jsr ask
        bcs r
        jsr parse_name
        bcs bad
        jsr take_nm
        jsr load_file
        bcc ok
        pha                     ; échec : fichier neuf, même nom
        jsr new_file
        pla
        cmp #1
        beq nf
        lda #0                  ; (pas un .SFX : sans nom, pour ne pas
        sta hasname             ;   l'écraser)
        lda #<m_bad2
        ldy #>m_bad2
        jsr set_msg
        jmp ok
nf      lda #<m_new
        ldy #>m_new
        jsr set_msg
ok      lda #0
        jmp sel
bad     lda #<m_badfn
        ldy #>m_badfn
        jmp set_msg
r       rts
.)

; take_nm : fcb_new devient le fichier en cours
take_nm
.(
        ldx #11
c       lda fcb_new,x
        sta fcb_main,x
        dex
        bpl c
        lda #1
        sta hasname
        rts
.)

k_save  jsr quiet
        lda hasname
        beq k_saveas
        jmp save_file

k_saveas
.(
        jsr quiet
        lda #<q_saveas
        ldy #>q_saveas
        jsr ask
        bcs r
        jsr parse_name
        bcs bad
        jsr dma_def             ; existe déjà ?
        ldx #F_SFIRST
        lda #<fcb_new
        ldy #>fcb_new
        jsr BDOS
        cmp #$FF
        beq go
        lda #<q_repl
        ldy #>q_repl
        jsr ask_yn
        bcc r
go      jsr take_nm
        jmp save_file
bad     lda #<m_badfn
        ldy #>m_badfn
        jmp set_msg
r       rts
.)

k_quit
.(
        lda modif
        beq go
        lda #<q_quit
        ldy #>q_quit
        jsr ask_yn
        bcc r
go      jsr sx_off
        lda wassplit
        beq cls
        ldx #F_GFX              ; retour au mode SPLIT, image intacte
        lda #<gq_split
        ldy #>gq_split
        jsr BDOS
        jmp WBOOT
cls     ldx #F_CONOUT
        lda #$0C
        jsr BDOS
        jmp WBOOT
r       rts
.)

; ---------------------------------------------------------------------
; Menus
; ---------------------------------------------------------------------
ed_bar  .byt 5
        .word mn_fic, mn_edi, mn_son, mn_pas, mn_vue

#include "edsound.msg"         ; menus et messages (progs/msg/fr, en)

c_81    .byt $81,0
c_82    .byt $82,0
c_83    .byt $83,0
c_84    .byt $84,0
c_85    .byt $85,0
c_86    .byt $86,0
c_87    .byt $87,0
c_88    .byt $88,0
c_89    .byt $89,0
c_8a    .byt $8A,0
c_8b    .byt $8B,0
c_8c    .byt $8C,0
c_8d    .byt $8D,0
c_8e    .byt $8E,0
c_8f    .byt $8F,0
c_90    .byt $90,0
c_91    .byt $91,0
c_92    .byt $92,0
c_93    .byt $93,0
c_94    .byt $94,0
c_95    .byt $95,0
c_96    .byt $96,0
c_97    .byt $97,0
c_98    .byt $98,0
c_99    .byt $99,0
c_9a    .byt $9A,0
c_9b    .byt $9B,0
c_9c    .byt $9C,0

gq_get   .byt G_GETMODE,0,0,0,0,0
gq_text  .byt G_MODE,0,0,0,0,0
gq_split .byt G_MODE,2,0,0,0,0

; ---------------------------------------------------------------------
; Tables
; ---------------------------------------------------------------------
; colonnes de la grille : octet du pas, minimum, maximum, place dans lb
fld     .byt 1,3,4,0,5,6,7
mnlo    .byt 0,0,0,1,0,0,0
mxlo    .byt <4095,31,16,254,127,127,127
mxhi    .byt >4095,0,0,0,0,0,0
fcol    .byt 0,5,9,13,17,22,27
fwid    .byt 5,3,3,3,4,4,4
; périodes de l'octave 1 (do à si)
per1l   .byt <1911,<1804,<1703,<1607,<1517,<1432
        .byt <1351,<1276,<1204,<1136,<1073,<1012
per1h   .byt >1911,>1804,>1703,>1607,>1517,>1432
        .byt >1351,>1276,>1204,>1136,>1073,>1012

#include "snd_inc.s"

; ---------------------------------------------------------------------
; Variables et tampons, après le programme (pas dans le fichier .COM)
; ---------------------------------------------------------------------
fin_prog
row_lo  = fin_prog
row_hi  = row_lo+28
inbuf   = row_hi+28     ; 24 octets
stline  = inbuf+24
lb      = stline+WIDTH  ; ligne de la grille
fcb_main = lb+LBW
fcb_tmp = fcb_main+36
fcb_new = fcb_tmp+36
fcb_ren = fcb_new+36    ; 32 octets
fcb_cfg = fcb_ren+32
recbuf  = fcb_cfg+36    ; 128 octets
wbuf    = recbuf+128
ntmp    = wbuf+6        ; 48 octets
names   = ntmp+48       ; noms des notes, 4 caractères chacun
nt_lo   = names+48      ; périodes des 96 notes
nt_hi   = nt_lo+96
sbuf    = nt_hi+96      ; un pas à insérer
clipst  = sbuf+8        ; presse-papiers : un pas
pvbuf   = clipst+8      ; note tapée : un pas et sa fin
undobuf = pvbuf+16
clipbuf = undobuf+MAXSND
tmpbuf  = clipbuf+MAXSND
BUF     = (tmpbuf+MAXSND+255)/256*256   ; le fichier : BUF à BUF+fsize
