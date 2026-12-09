; =====================================================================
;  TXTASCII.COM — met un texte venu du Mac ou de Windows en ASCII de
;  l'Oric (asc_inc.s : le traitement de l'option /T d'IMPORT et de CMDER,
;  pour un fichier déjà sur la disquette)
;
;  TXTASCII fic [dest]
;    fic   fichier(s) texte, jokers * et ? admis, lecteur facultatif
;    dest  nom du texte converti, ou lecteur seul (TXTASCII *.TXT B:
;          garde les noms), ou modèle avec jokers (TXTASCII *.TXT *.ASC :
;          un ? prend le caractère de la source) ; absent, ou le fichier
;          lui-même : le fichier est remplacé (écrit sous NOM.$$$, puis
;          renommé ; laissé tel quel s'il n'y a rien à changer)
;  Accents retirés et caractères hors de l'ASCII simplifiés (UTF-8 ou
;  Windows-1252), LF seul -> CR LF, TAB -> espace. Le texte s'arrête au
;  premier ^Z ; le dernier enregistrement est complété par des ^Z. Un
;  fichier protégé (R/O) est laissé ; l'attribut SYS d'un fichier
;  remplacé est gardé. ESC entre deux fichiers.
; =====================================================================

#include "cpa.inc"

MAXF    = 128           ; noms retenus au plus

cnt     = $10           ; noms trouvés
i       = $11
ncp     = $12           ; fichiers convertis
cur     = $13           ; lecteur courant (1 = A:)
lp      = $14           ; 2 octets : liste des noms
sptr    = $16           ; 2 octets
pch     = $18
inpl    = $19           ; 1 = le fichier est remplacé
rp      = $1A           ; position dans rbuf
wp      = $1B           ; position dans wbuf
dx      = $1C           ; position dans asc_ob
num     = $1D           ; 2 octets : nombre affiché
sys     = $1F           ; bit 7 : attribut SYS de la source

        *= $0500
start
.(
        lda FCB1+1
        cmp #" "
        bne s1
        lda #<m_use
        ldy #>m_use
        jmp puts
s1      ldx #F_CURDSK
        jsr BDOS
        clc
        adc #1
        sta cur
        lda FCB1                ; lecteur de la source, résolu
        bne sd
        lda cur
sd      sta sfcb
        ldx #11                 ; modèle de destination
c1      lda FCB2,x
        sta dtpl,x
        dex
        bpl c1
        lda dtpl+1
        cmp #" "
        bne named
        ldx #11                 ; pas de nom : mêmes noms, sur le lecteur
        lda #"?"                ; donné, sinon celui de la source
q       sta dtpl,x
        dex
        bne q
        lda dtpl
        bne dd
        lda sfcb
        sta dtpl
named   lda dtpl
        bne dd
        lda cur
        sta dtpl
dd

        ; noms des fichiers source (premier extent de chacun), avec
        ; leurs attributs
        ldx #11
c2      lda FCB1,x
        sta sfcb+0,x
        dex
        bne c2
        lda #0
        sta sfcb+12
        sta cnt
        lda #<DEF_DMA
        ldy #>DEF_DMA
        ldx #F_SETDMA
        jsr BDOS
        lda #<sfcb
        ldy #>sfcb
        ldx #F_SFIRST
        jsr BDOS
sl      cmp #$FF
        beq listed
        lda cnt
        cmp #MAXF
        bcs nx
        jsr lname
        ldy #1
c3      lda DEF_DMA,y
        dey
        sta (lp),y
        iny
        iny
        cpy #12
        bne c3
        inc cnt
nx      ldx #F_SNEXT
        jsr BDOS
        jmp sl
listed  lda cnt
        bne go
        lda #<m_none
        ldy #>m_none
        jmp puts

go      lda #0
        sta i
        sta ncp
each    jsr B_CONST             ; ESC : arrêt
        cmp #0
        beq noesc
        jsr B_CONIN
        cmp #27
        beq fin
noesc   jsr one
        bcs fin                 ; erreur grave : on s'arrête
        inc i
        lda i
        cmp cnt
        bne each
fin     lda ncp
        sta num
        lda #0
        sta num+1
        jsr pnum
        lda #<m_done
        ldy #>m_done
        jmp puts
.)

; one : conversion du fichier i -> C=1 si l'on doit s'arrêter
one
.(
        lda i
        jsr lname
        ldx #35                 ; deux FCB vides, lecteurs résolus
        lda #0
z       sta sfcb+1,x
        sta dfcb,x
        dex
        bpl z
        lda dtpl
        sta dfcb
        ldy #10
n       lda (lp),y
        and #$7F
        sta sfcb+1,y
        tax
        lda dtpl+1,y            ; ? : caractère de la source
        cmp #"?"
        bne lit
        txa
lit     sta dfcb+1,y
        dey
        bpl n
        jsr pname               ; « B:NOM.EXT » (source)
        lda #0
        sta inpl
        ldy #11                 ; même lecteur et même nom : remplacé
s       lda sfcb,y
        cmp dfcb,y
        bne diff
        dey
        bpl s
        inc inpl
        ldy #8                  ; fichier protégé : laissé
        lda (lp),y
        bmi ro
        iny
        lda (lp),y
        sta sys
        lda #"$"                ; écrit sous NOM.$$$
        sta dfcb+9
        sta dfcb+10
        sta dfcb+11
diff    lda #<dfcb
        ldy #>dfcb
        ldx #F_DELETE
        jsr BDOS
        cmp #$FE                ; destination protégée : laissée
        bne del
ro      lda #<m_ro
        ldy #>m_ro
        jmp msg_ok
del     lda #<sfcb
        ldy #>sfcb
        ldx #F_OPEN
        jsr BDOS
        cmp #$FF
        bne opened
        lda #<m_rerr
        ldy #>m_rerr
        jmp msg_ok
opened  lda #<dfcb
        ldy #>dfcb
        ldx #F_MAKE
        jsr BDOS
        cmp #$FF
        bne made
        lda #<m_dir
        ldy #>m_dir
        jmp msg_stop
made    jsr conv
        php
        lda #<dfcb
        ldy #>dfcb
        ldx #F_CLOSE
        jsr BDOS
        plp
        bcc ok
        jsr deld                ; disque plein : texte commencé effacé
        lda #<m_full
        ldy #>m_full
        jmp msg_stop
ok      lda inpl
        beq cnted
        lda asc_n
        ora asc_n+1
        bne repl
        jsr deld                ; rien à changer : le fichier reste
        lda #<m_nil
        ldy #>m_nil
        jmp msg_ok
repl    lda #<sfcb              ; l'ancien texte effacé, le nouveau
        ldy #>sfcb              ; prend son nom
        ldx #F_DELETE
        jsr BDOS
        ldx #11
r1      lda sfcb,x
        sta dfcb+16,x
        dex
        bpl r1
        lda #<dfcb
        ldy #>dfcb
        ldx #F_RENAME
        jsr BDOS
        lda sys                 ; attribut SYS gardé
        bpl cnted
        lda sfcb+10
        ora #$80
        sta sfcb+10
        lda #<sfcb
        ldy #>sfcb
        ldx #F_ATTRIB
        jsr BDOS
cnted   inc ncp
        lda #<m_sep
        ldy #>m_sep
        jsr puts
        lda asc_n
        sta num
        lda asc_n+1
        sta num+1
        jsr pnum
        lda #<m_chg
        ldy #>m_chg
        ; (suite dans msg_ok)
.)

; msg_ok : message A/Y, on continue ; msg_stop : message, on s'arrête
msg_ok  jsr puts
        clc
        rts
msg_stop
        jsr puts
        sec
        rts

; deld : efface le fichier de dfcb
deld    lda #<dfcb
        ldy #>dfcb
        ldx #F_DELETE
        jmp BDOS

; conv : sfcb -> dfcb, en ASCII -> C=1 si écriture impossible
conv
.(
        jsr asc_init
        lda #0
        sta wp
rd      lda #<rbuf              ; un enregistrement du texte
        ldy #>rbuf
        ldx #F_SETDMA
        jsr BDOS
        lda #<sfcb
        ldy #>sfcb
        ldx #F_READ
        jsr BDOS
        cmp #0
        bne eof
        sta rp
by      ldx rp
        lda rbuf,x
        cmp #$1A                ; ^Z : fin du texte
        beq eof
        jsr asc_in
        jsr drain
        bcs r
        inc rp
        bpl by
        bmi rd
eof     jsr asc_end             ; suite UTF-8 inachevée
        jsr drain
        bcs r
z       lda wp                  ; dernier enregistrement, complété de ^Z
        beq ok
        lda #$1A
        jsr putb
        bcc z
        rts
ok      clc
r       rts
.)

; drain : écrit ce que asc_in a rendu (asc_ob) -> C=1 si le disque est
;   plein
drain
.(
        ldx #0
l       cpx asc_on
        beq ok
        lda asc_ob,x
        stx dx
        jsr putb
        bcs r
        ldx dx
        inx
        bne l
ok      clc
r       rts
.)

; putb : ajoute A à wbuf, écrit l'enregistrement s'il est plein -> C=1
;   si le disque est plein
putb
.(
        ldx wp
        sta wbuf,x
        inx
        stx wp
        bpl ok
        lda #0
        sta wp
        lda #<wbuf
        ldy #>wbuf
        ldx #F_SETDMA
        jsr BDOS
        lda #<dfcb
        ldy #>dfcb
        ldx #F_WRITE
        jsr BDOS
        cmp #1                  ; 0 : écrit
        rts
ok      clc
        rts
.)

; lname : lp <- liste + 11 x A
lname
.(
        tax
        lda #<list
        sta lp
        lda #>list
        sta lp+1
        cpx #0
        beq r
l       lda lp
        clc
        adc #11
        sta lp
        bcc n
        inc lp+1
n       dex
        bne l
r       rts
.)

; pname : nom de sfcb (B:NOM.EXT)
pname
.(
        lda sfcb
        clc
        adc #"A"-1
        jsr putc
        lda #":"
        jsr putc
        ldx #1
l1      lda sfcb,x
        cmp #" "
        beq ex
        jsr putc
        inx
        cpx #9
        bne l1
ex      lda sfcb+9
        cmp #" "
        beq r
        lda #"."
        jsr putc
        ldx #9
l2      lda sfcb,x
        cmp #" "
        beq r
        jsr putc
        inx
        cpx #12
        bne l2
r       rts
.)

; pnum : num (2 octets, détruit) en décimal
pnum
.(
        lda #0
        sta pch
        ldy #8
d       ldx #"0"
s       lda num
        cmp p10,y
        lda num+1
        sbc p10+1,y
        bcc o
        sta num+1
        lda num
        sbc p10,y
        sta num
        inx
        bne s
o       cpx #"0"
        bne pr
        lda pch
        bne pr
        cpy #0
        bne nx
pr      txa
        jsr putc
        inc pch
nx      dey
        dey
        bpl d
        rts
.)
p10     .word 1,10,100,1000,10000

putc
.(
        sta sptr+1
        pha
        txa
        pha
        tya
        pha
        lda sptr+1
        ldx #F_CONOUT
        jsr BDOS
        pla
        tay
        pla
        tax
        pla
        rts
.)
puts
.(
        sta lp
        sty lp+1
        ldy #0
l       lda (lp),y
        beq r
        jsr putc
        iny
        bne l
r       rts
.)

#include "txtascii.msg"
#include "asc_inc.s"

dtpl    .dsb 12,0       ; modèle de destination
sfcb    .dsb 36,0
dfcb    .dsb 36,0
endp
rbuf    = endp          ; enregistrement lu
wbuf    = endp+128      ; enregistrement écrit
list    = endp+256      ; noms et attributs (11 octets chacun)
