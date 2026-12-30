; =====================================================================
;  snd.inc — son de GRAPHER (SOUND, NOISE, ENV, SFX, QUIET, PLAYING, NOTE),
;  commune à l'interpréteur (GRAPHER.COM) et aux programmes traduits
;  (GRXASM : SND.INC, dont seules les routines utiles sont recopiées).
;
;  Tout passe par le joueur de séquences snd_inc.s (50 Hz sous l'IRQ), qui
;  suit : SOUND et NOISE sont des sons d'un pas. Aucune commande n'attend :
;  le son joue pendant que le programme continue ; un nouveau son sur une
;  voix remplace celui en cours. La voix est au choix du programme.
;
;     sn_snd   SOUND : voix sn_v, période sn_p, volume sn_vl, durée sn_d
;              (1/50 s ; 0 : tenu jusqu'à QUIET ou au son suivant)
;     sn_nse   NOISE : de même, sn_p = période du bruit (0-31)
;     sn_env   ENV : forme sn_v, période r_j
;     sn_sfx   SFX : voix sn_v, descripteur du tableau en A/Y, rang sn_n
;     sn_stop  QUIET v : voix A ; sx_quiet : les trois
;     sn_act   PLAYING(v) : r_j <- 1 si la voix r_j joue, 0 sinon
;     sn_note  NOTE(o,n) : r_j <- période de la note r_j (1 à 12, do à si ;
;              13 : le do de l'octave suivante...) de l'octave r_i (1 à 8)
;
;  Le joueur est accroché à l'IRQ au premier son. Il est décroché à la fin
;  du programme, quelle qu'elle soit : l'adresse de retour au système, en
;  haut de la pile (g_sp), est remplacée par sn_bye. Un programme muet n'a
;  donc rien à faire à sa fin. Le démarrage à chaud remet l'IRQ lui-même.
;  Demande : g_sp (pile au lancement), r_i, r_j, rz_desc et r_dp (arr.inc).
;  Les lignes entre « ;[ » et « ;] » ne servent qu'à l'interpréteur.
; =====================================================================

; sn_on : au premier son, accroche le joueur et la sortie du programme
sn_on
.(
        lda sn_ini
        bne r
        inc sn_ini
        ldx g_sp
        lda $0101,x             ; retour au système
        sta sn_ra
        lda $0102,x
        sta sn_ra+1
        lda #<(sn_bye-1)
        sta $0101,x
        lda #>(sn_bye-1)
        sta $0102,x
        jmp sx_on
r       rts
.)

; sn_bye : le programme est fini : son coupé, IRQ rendue, puis le système
sn_bye
        jsr sx_off
        lda sn_ra+1
        pha
        lda sn_ra
        pha
        rts

; sn_snd, sn_nse : un son d'un pas, écrit dans le tampon de sa voix
sn_snd
        lda sn_p+1              ; la note, sans bruit
        ldy #$80
        bne sn_go
sn_nse
        lda #$80                ; le bruit, sans note
        ldy sn_p
sn_go
.(
        sta sn_hi
        sty sn_nz
        jsr sn_on
        ldx sn_v
        ldy sn_bo,x
        php                     ; (la voix lit peut-être ce tampon)
        sei
        ldx #0                  ; après le pas : 0 fin, 255 reprise
        lda sn_d
        bne d1
        dex                     ; durée 0 : tenu
        txa
d1      cmp #255
        bne d2
        lda #254                ; (254 au plus dans un pas)
d2      sta sn_b,y
        txa
        sta sn_b+8,y
        lda sn_p
        sta sn_b+1,y
        lda sn_hi
        sta sn_b+2,y
        lda sn_nz
        sta sn_b+3,y
        lda sn_vl
        sta sn_b+4,y
        tya
        clc
        adc #<sn_b
        tax
        lda #>sn_b
        adc #0
        tay
        lda sn_v
        jsr sx_play
        plp
        rts
.)

; sn_env : enveloppe de l'AY, relancée (volume 16 : la voix la suit)
sn_env
        jsr sn_on
        lda sn_v
        ldx r_j
        ldy r_j+1
        jmp sx_env

; sn_stop : coupe la voix A
sn_stop
        tax
        jmp sx_stop

; sn_act : la voix r_j joue-t-elle ?
sn_act
        ldx r_j
        lda sx_act,x
        sta r_j
        lda #0
        sta r_j+1
        rts

; sn_note : période d'une note, celle d'EDSOUND (octave 1, puis la moitié
;   à chaque octave)
sn_note
.(
        ldx r_i
        ldy r_j
        dey
        tya
l       cmp #12                 ; au-delà du si : octave suivante
        bcc k
        sbc #12
        inx
        bne l
k       asl
        tay
        lda sn_per,y
        sta r_j
        lda sn_per+1,y
        sta r_j+1
s       dex
        beq r
        lsr r_j+1
        ror r_j
        jmp s
r       rts
.)

; sn_sfx : le son sn_n (à partir de 0) du fichier .SFX lu par BLOAD dans
;   le tableau de descripteur A/Y, sur la voix sn_v. Fichier : en-tête de 8
;   octets, puis par son : 8 octets (nombre de pas, nom), les pas de 8
;   octets, un pas de fin
sn_sfx
.(
        jsr rz_desc
        ldy #0
        lda (r_dp),y
        sta sn_q
        iny
        lda (r_dp),y
        sta sn_q+1
;[
        jsr sn_chk              ; en-tête et rang vérifiés (interprété)
;]
        ldx sn_n
        inx
        lda #8                  ; en-tête du fichier
        jsr sn_adv
l
;[
        jsr sn_in               ; le son est entier dans le tableau
;]
        dex
        beq f
        jsr sn_len              ; son suivant
        jsr sn_adv
        lda sn_t
        clc
        adc sn_q+1
        sta sn_q+1
        bne l                   ; (toujours)
f       jsr sn_on
        lda #8                  ; premier pas
        jsr sn_adv
        ldx sn_q
        ldy sn_q+1
        lda sn_v
        jmp sx_play
.)

; sn_len : longueur du son sn_q, (pas + 2) * 8 -> sn_t (octet haut), A
;   (octet bas) ; garde X
sn_len
        ldy #0
        sty sn_t
        lda (sn_q),y
        clc
        adc #2
        rol sn_t
        asl
        rol sn_t
        asl
        rol sn_t
        asl
        rol sn_t
        rts

;[
; sn_chk : sn_e = fin du tableau r_dp ; en-tête (SFX, version 1) et rang
sn_chk
.(
        ldy #2
        lda (r_dp),y
        sta rz_a
        iny
        lda (r_dp),y
        sta rz_a+1
        iny
        lda (r_dp),y
        sta rz_b
        iny
        lda (r_dp),y
        sta rz_b+1
        ora rz_b
        bne m
        inc rz_b                ; une dimension
m       jsr rz_mul
        clc
        lda sn_q
        adc rz_p
        sta sn_e
        lda sn_q+1
        adc rz_p+1
        sta sn_e+1
        jsr sn_r8
        ldy #3
c       lda (sn_q),y
        cmp sn_sig,y
        bne sn_bad
        dey
        bpl c
        ldy #4                  ; rang < nombre de sons
        lda sn_n
        cmp (sn_q),y
        bcs l
        rts
l       jmp rz_lim
.)
sn_bad  lda #<sn_m_sfx
        ldy #>sn_m_sfx
        jmp r_fail
; sn_in : le son sn_q finit-il avant sn_e ? garde X
sn_in   jsr sn_r8
        jsr sn_len
        jmp sn_rm
sn_r8   lda #0                  ; 8 octets en sn_q
        sta sn_t
        lda #8
sn_rm                           ; sn_t, A octets en sn_q
.(
        clc
        adc sn_q
        tay
        lda sn_t
        adc sn_q+1
        bcs sn_bad
        cmp sn_e+1
        bcc r
        bne sn_bad
        cpy sn_e
        beq r
        bcs sn_bad
r       rts
.)
sn_sig  .asc "SFX",1
sn_e    .word 0
;]

; sn_adv : sn_q <- sn_q + A (garde X)
sn_adv
.(
        clc
        adc sn_q
        sta sn_q
        bcc r
        inc sn_q+1
r       rts
.)

sn_q    = $C0           ; pointeur de travail (hp de hires.inc)

sn_per  .word 1911,1804,1703,1607,1517,1432
        .word 1351,1276,1204,1136,1073,1012
sn_bo   .byt 0,9,18             ; tampon d'une voix dans sn_b
sn_ini  .byt 0                  ; 1 : joueur accroché (ou refusé : REMOTE)
sn_ra   .word 0                 ; retour au système
sn_v    .byt 0                  ; paramètres des commandes
sn_n    .byt 0
sn_p    .word 0
sn_vl   .byt 0
sn_d    .byt 0
sn_hi   .byt 0
sn_nz   .byt 0
sn_t    .byt 0
sn_b    .dsb 27,0               ; un pas et sa fin par voix

;#inc snd_inc.s
