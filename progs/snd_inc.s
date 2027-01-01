; =====================================================================
;  snd_inc.s — joueur de séquences sonores (bibliothèque incluse par un
;  programme, jamais assemblée seule ; essai : tools/test_snd.py).
;
;  Un son est une suite de pas de 8 octets, joués à 50 Hz sous
;  l'interruption pendant que le programme continue : hauteur qui
;  glisse, volume qui tombe, arpège, bruit. Une voix de l'AY-3-8912 par
;  son (0 à 2) ; un nouveau son sur une voix remplace celui en cours.
;
;  Pas (SX_STEP = 8 octets) :
;     0  durée en 1/50 s (1 à 254) ; 0 : fin du son ; 255 : reprise au
;        premier pas (son en boucle)
;     1  période de la note, octet bas   (fréquence = 62 500 / période)
;     2  période, octet haut (0 à 15) ; bit 7 : pas de note
;     3  période du bruit (0 à 31) ; bit 7 : pas de bruit
;     4  volume 0 à 15 (16 : la voix suit l'enveloppe, sx_env)
;     5  glissement de la hauteur : ajouté à la période à chaque trame
;        (signé ; un résultat hors de 0-4095 est refusé, la hauteur reste)
;     6  glissement du volume : ajouté à chaque trame, en seizièmes de
;        cran (signé ; -16 = un cran de moins par trame ; arrêt à 0 et 15)
;     7  glissement du bruit : ajouté à chaque trame, en seizièmes de cran
;        (signé ; positif : plus grave ; arrêt à 0 et 31 ; sans effet
;        dans un pas sans bruit)
;  Le pas dure « durée » trames : celle où il est pris, puis durée - 1
;  trames où les glissements s'appliquent. Le générateur de bruit et
;  l'enveloppe sont communs aux trois voix.
;
;  Appels :
;     sx_on    accroche le joueur à l'IRQ ($0206), coupe les voix
;     sx_off   coupe les voix, rend l'IRQ
;     sx_play  A = voix, X/Y = adresse du premier pas : part à la
;              prochaine trame
;     sx_stop  X = voix : coupe (garde X)
;     sx_quiet coupe les trois voix
;     sx_env   A = forme (0-15), X/Y = période : enveloppe de l'AY
;     sx_tick  une trame (appelé par l'IRQ ; un programme qui a sa
;              propre interruption l'appelle lui-même)
;     sx_act,x 0 : la voix x est libre ; un son en boucle reste à 1
;  Console à distance active (REMOTE ON) : sx_on n'accroche rien et
;  sx_play ne fait rien ; le programme tourne sans son, sans rien
;  changer (sx_act reste à 0). Le son ne passe pas par la console, et
;  son service occupe déjà l'IRQ.
;  Le programme ne passe pas par la fonction 116 du BDOS tant que le
;  joueur est en place (deux copies du mélangeur). Pendant un accès au
;  disque les interruptions sont coupées : le son se fige, donc
;  sx_quiet avant. Le démarrage à chaud remet le vecteur de l'IRQ et
;  coupe l'AY : un programme qui sort sans sx_off ne laisse rien.
;  Ni page zéro ni tampon : variables à la fin de la bibliothèque.
; =====================================================================

SX_STEP = 8
SX_BDOS = $0203
SX_VIRQ = $0206         ; JMP de l'IRQ (page 2 de CP/A)
SX_PCR  = $030C
SX_IFR  = $030D
SX_ORA  = $030F

; ---------------------------------------------------------------------
; sx_on : accroche le joueur à l'IRQ (une fois), tout coupé
; ---------------------------------------------------------------------
sx_on
.(
        lda sx_inst
        bne e
        lda #<sx_blk            ; état de la console à distance
        ldy #>sx_blk            ; (fonction 117, op 0 ; $FF : pas de
        ldx #117                ; port série dans ce système)
        jsr SX_BDOS
        cmp #$FF
        beq go
        and #2
        bne e                   ; active : pas de son
go      php
        sei
        lda SX_VIRQ+1
        sta sx_old+1
        lda SX_VIRQ+2
        sta sx_old+2
        lda #<sx_irq
        sta SX_VIRQ+1
        lda #>sx_irq
        sta SX_VIRQ+2
        inc sx_inst
        lda #$7F
        sta sx_mix
        jsr sx_qt
        plp
e       rts
.)

; ---------------------------------------------------------------------
; sx_off : coupe les voix, rend l'IRQ
; ---------------------------------------------------------------------
sx_off
.(
        lda sx_inst
        beq e
        php
        sei
        jsr sx_qt
        lda sx_old+1
        sta SX_VIRQ+1
        lda sx_old+2
        sta SX_VIRQ+2
        dec sx_inst
        plp
e       rts
.)

; ---------------------------------------------------------------------
; sx_play : A = voix (0-2), X/Y = adresse du premier pas
; ---------------------------------------------------------------------
sx_play
.(
        pha
        lda sx_inst
        bne go
        pla                     ; joueur absent : rien
        rts
go      pla
        php
        sei
        sta sx_t
        txa
        ldx sx_t
        sta sx_slo,x
        sta sx_plo,x
        tya
        sta sx_shi,x
        sta sx_phi,x
        lda #0
        sta sx_cnt,x
        lda #1
        sta sx_act,x
        plp
        rts
.)

; ---------------------------------------------------------------------
; sx_stop : coupe la voix X ; sx_quiet : les trois
; ---------------------------------------------------------------------
sx_stop
        php
        sei
        jsr sx_cut
        plp
        rts

sx_quiet
        php
        sei
        jsr sx_qt
        plp
        rts

sx_qt
.(
        ldx #2
l       jsr sx_cut
        dex
        bpl l
        rts
.)

; sx_cut : voix X libre, volume 0, note et bruit retirés du mélangeur
;   (interruptions masquées ; garde X)
sx_cut
.(
        lda #0
        sta sx_act,x
        sta sx_vol,x
        jsr sx_wvol
        lda sx_mix
        ora sx_tb,x
        ora sx_nb,x
        sta sx_mix
.)
; sx_wmix : écrit le mélangeur (garde X)
sx_wmix
        txa
        pha
        ldx #7
        lda sx_mix
        jsr sx_ay
        pla
        tax
        rts

; ---------------------------------------------------------------------
; sx_env : A = forme, X/Y = période de l'enveloppe (relancée)
; ---------------------------------------------------------------------
sx_env
        php
        sei
        pha
        txa
        ldx #11
        jsr sx_ay
        tya
        ldx #12
        jsr sx_ay
        pla
        ldx #13
        jsr sx_ay
        plp
        rts

; ---------------------------------------------------------------------
; sx_irq : sur l'IRQ du timer 1 (50 Hz), une trame, puis le système
; ---------------------------------------------------------------------
sx_irq
.(
        pha
        txa
        pha
        tya
        pha
        tsx
        lda $0104,x             ; P empilé : BRK ?
        and #$10
        bne e
        bit SX_IFR
        bvc e                   ; pas le timer 1
        jsr sx_tick
e       pla
        tay
        pla
        tax
        pla
.)
sx_old  jmp $FFFF               ; (adresse posée par sx_on)

; ---------------------------------------------------------------------
; sx_tick : une trame pour chaque voix occupée
; ---------------------------------------------------------------------
sx_tick
.(
        ldx #2
tk      lda sx_act,x
        beq nx
        lda sx_cnt,x
        bne gl
        jsr sx_load             ; pas suivant, ou fin
        lda sx_act,x
        beq nx
        bne dc
gl      jsr sx_glide
dc      dec sx_cnt,x
nx      dex
        bpl tk
        rts
.)

; sx_load : prend le pas suivant de la voix X (garde X)
sx_load
.(
        lda #2                  ; une reprise au plus (boucle vide)
        sta sx_try
again   lda sx_plo,x
        sta sx_rd+1
        lda sx_phi,x
        sta sx_rd+2
        ldy #0
        jsr sx_rd               ; durée
        beq stop
        cmp #255
        bne ok
        dec sx_try
        beq stop
        lda sx_slo,x
        sta sx_plo,x
        lda sx_shi,x
        sta sx_phi,x
        jmp again
stop    jmp sx_cut
ok      sta sx_cnt,x
        iny
        jsr sx_rd
        sta sx_lo,x
        iny
        jsr sx_rd
        sta sx_hi,x
        iny
        jsr sx_rd
        sta sx_nz,x
        iny
        jsr sx_rd               ; volume : 0-15 en seizièmes, sinon enveloppe
        cmp #16
        bcc v
        lda #$FF
        bne v1
v       asl
        asl
        asl
        asl
v1      sta sx_vol,x
        iny
        jsr sx_rd
        sta sx_gh,x
        iny
        jsr sx_rd
        sta sx_gv,x
        iny
        jsr sx_rd
        sta sx_gb,x
        lda #0
        sta sx_nf,x
        clc
        lda sx_plo,x
        adc #SX_STEP
        sta sx_plo,x
        bcc m
        inc sx_phi,x
m       lda sx_mix              ; mélangeur : la voix coupée, puis
        ora sx_tb,x             ; note et bruit selon le pas
        ora sx_nb,x
        ldy sx_hi,x
        bmi nt
        eor sx_tb,x
nt      ldy sx_nz,x
        bmi nn
        eor sx_nb,x
nn      sta sx_mix
        jsr sx_wmix
        lda sx_nz,x
        bmi nb
        stx sx_v
        ldx #6
        jsr sx_ay
        ldx sx_v
nb      jsr sx_wper
        jmp sx_wvol
.)

sx_rd   lda $FFFF,y             ; (adresse du pas posée par sx_load)
        rts

; sx_glide : glissements de la voix X (garde X)
sx_glide
.(
        lda sx_gh,x
        beq v
        ldy sx_hi,x
        bmi v                   ; pas de note
        ldy #0
        cmp #$80
        bcc p
        dey                     ; signe étendu
p       clc
        adc sx_lo,x
        sta sx_t2
        tya
        adc sx_hi,x
        cmp #$10
        bcs v                   ; hors de 0-4095 : la hauteur reste
        sta sx_hi,x
        lda sx_t2
        sta sx_lo,x
        jsr sx_wper
v       lda sx_gb,x             ; bruit, en seizièmes : sx_nz et sx_nf
        beq vo                  ;   (seizièmes dans le quartet haut)
        ldy sx_nz,x
        bmi vo                  ; pas de bruit
        asl
        asl
        asl
        asl
        clc
        adc sx_nf,x
        sta sx_nf,x
        php
        lda sx_gb,x             ; / 16, signe étendu
        lsr
        lsr
        lsr
        lsr
        cmp #8
        bcc np
        ora #$F0
np      plp
        adc sx_nz,x
        bmi lo
        cmp #31
        bcc nw
        lda #31                 ; arrêt à 31
        bne cl
lo      lda #0                  ; arrêt à 0
cl      pha
        lda #0
        sta sx_nf,x
        pla
nw      cmp sx_nz,x
        beq vo
        sta sx_nz,x
        stx sx_v
        ldx #6
        jsr sx_ay
        ldx sx_v
vo      lda sx_vol,x
        cmp #$F1
        bcs e                   ; enveloppe
        lda sx_gv,x
        beq e
        bmi neg
        clc
        adc sx_vol,x
        bcs top
        cmp #$F1
        bcc st
top     lda #$F0
        bne st
neg     clc
        adc sx_vol,x
        bcs st
        lda #0
st      sta sx_vol,x
        jmp sx_wvol
e       rts
.)

; sx_wper : écrit la période de la voix X, si elle a une note (garde X)
sx_wper
.(
        lda sx_hi,x
        bmi e
        stx sx_v
        txa
        asl
        tax
        ldy sx_v
        lda sx_lo,y
        jsr sx_ay
        inx
        lda sx_hi,y
        jsr sx_ay
        ldx sx_v
e       rts
.)

; sx_wvol : écrit le volume de la voix X (garde X)
sx_wvol
.(
        stx sx_v
        lda sx_vol,x
        cmp #$F1
        bcc n
        lda #16
        bne w
n       lsr
        lsr
        lsr
        lsr
w       pha
        txa
        clc
        adc #8
        tax
        pla
        jsr sx_ay
        ldx sx_v
        rts
.)

; sx_ay : registre X de l'AY <- A (garde A et X)
sx_ay
        stx SX_ORA
        pha
        lda #$FF                ; sélection du registre
        sta SX_PCR
        lda #$DD
        sta SX_PCR
        pla
        sta SX_ORA
        pha
        lda #$FD                ; écriture
        sta SX_PCR
        lda #$DD
        sta SX_PCR
        pla
        rts

sx_tb   .byt $01,$02,$04        ; bit de la note d'une voix (mélangeur)
sx_nb   .byt $08,$10,$20        ; bit du bruit

sx_blk  .dsb 6,0                ; bloc de la fonction 117 (op 0)
sx_inst .byt 0                  ; 1 : accroché à l'IRQ
sx_mix  .byt $7F                ; copie du mélangeur
sx_t    .byt 0
sx_t2   .byt 0
sx_v    .byt 0
sx_try  .byt 0
sx_act  .dsb 3,0                ; voix occupée
sx_cnt  .dsb 3,0                ; trames qui restent au pas
sx_plo  .dsb 3,0                ; pas suivant
sx_phi  .dsb 3,0
sx_slo  .dsb 3,0                ; premier pas (boucle)
sx_shi  .dsb 3,0
sx_lo   .dsb 3,0                ; période (bit 7 de sx_hi : pas de note)
sx_hi   .dsb 3,0
sx_nz   .dsb 3,0                ; bruit (bit 7 : aucun)
sx_vol  .dsb 3,0                ; volume en seizièmes ($FF : enveloppe)
sx_gh   .dsb 3,0
sx_gv   .dsb 3,0
sx_gb   .dsb 3,0
sx_nf   .dsb 3,0                ; fraction du bruit
