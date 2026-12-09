; =====================================================================
;  asc_inc.s — texte du Mac ou de Windows rendu en ASCII de l'Oric.
;  Inclus par TXTASCII, IMPORT et CMDER (option /T) ; jamais assemblé
;  seul.
;
;  Le texte est donné octet par octet à asc_in ; ce qui en sort est dans
;  asc_ob (asc_on octets, 0 à 12). À la fin du texte, asc_end rend ce
;  qui restait d'une suite inachevée.
;    - UTF-8 : lettres accentuées du Latin-1 (U+00A0-U+00FF) réduites à
;      leur lettre (é -> e, ç -> c), lettres liées dépliées (oe, ae,
;      ss), guillemets, apostrophes et tirets typographiques simplifiés,
;      espaces insécables en espaces, EUR, (c), (r), TM, ... ; accents
;      séparés (U+0300-U+036F : textes décomposés du Mac) et marque de
;      début de fichier (U+FEFF) retirés ; tout autre caractère : « ? » ;
;    - un octet de $80 et plus qui n'est pas de l'UTF-8 est lu comme du
;      Windows-1252 (mêmes règles) ;
;    - TAB (9) -> espace ; LF seul -> CR LF.
;  Mêmes résultats que ascii_oric de tools/xfer_server.py pour ces
;  caractères (tools/test_txtascii.py). asc_n compte les changements
;  (arrêté à 65 535).
;
;  Valeur d'une table : $20 et plus, le caractère ; 0, rien ; sinon la
;  position + 1 d'un texte de asc_s (fini par un caractère au bit 7 mis).
; =====================================================================

; asc_init : avant le premier octet d'un texte
asc_init
        lda #0
        sta asc_st
        sta asc_nb
        sta asc_last
        sta asc_n
        sta asc_n+1
        rts

; asc_end : fin du texte -> asc_ob, asc_on (suite UTF-8 inachevée)
asc_end
        lda #0
        sta asc_on
        jmp asc_fl

; asc_in : A = octet du texte -> asc_ob, asc_on
asc_in
        ldx #0
        stx asc_on
        ldx asc_st
        beq asc_i1
        cmp #$80                ; octet de suite attendu ($80-$BF)
        bcc asc_i0
        cmp #$C0
        bcs asc_i0
        ldx asc_nb
        sta asc_pb,x
        inc asc_nb
        dec asc_st
        beq asc_dec
        rts
asc_i0  pha                     ; pas de l'UTF-8 : les octets gardés
        jsr asc_fl              ; sont du Windows-1252
        pla
asc_i1  cmp #$80
        bcs asc_i2
        jmp asc_em
asc_i2  cmp #$C2
        bcc asc_wl
        cmp #$F5
        bcs asc_wl
        sta asc_pb              ; premier octet d'une suite UTF-8 :
        ldx #1                  ; 1, 2 ou 3 octets de suite attendus
        stx asc_nb
        cmp #$E0
        bcc asc_i3
        inx
        cmp #$F0
        bcc asc_i3
        inx
asc_i3  stx asc_st
        rts

; asc_wl : A ($80-$FF) lu en Windows-1252
asc_wl  tax
        cmp #$A0
        bcs asc_w1
        lda asc_w-$80,x
        jmp asc_val
asc_w1  lda asc_l-$A0,x
        jmp asc_val

; asc_fl : les octets gardés (asc_pb), un par un en Windows-1252
asc_fl  ldx #0
asc_f1  cpx asc_nb
        beq asc_f2
        lda asc_pb,x
        stx asc_x
        jsr asc_wl
        ldx asc_x
        inx
        bne asc_f1
asc_f2  lda #0
        sta asc_nb
        sta asc_st
        rts

; asc_dec : suite UTF-8 complète dans asc_pb -> caractère (asc_x : poids
;   fort, Y : poids faible)
asc_dec ldx asc_nb
        lda #0
        sta asc_nb
        cpx #4
        beq asc_unk             ; au-delà de U+FFFF
        cpx #3
        beq asc_d3
        lda asc_pb+1            ; 2 octets : comme 3, le premier nul
        sta asc_pb+2
        lda asc_pb
        sta asc_pb+1
        lda #0
        sta asc_pb
asc_d3  lda asc_pb+1
        and #$3F
        sta asc_pb+1
        lsr
        lsr
        sta asc_x
        lda asc_pb
        asl
        asl
        asl
        asl
        ora asc_x
        sta asc_x
        lda asc_pb+1
        lsr
        ror
        ror
        and #$C0
        sta asc_pb+1
        lda asc_pb+2
        and #$3F
        ora asc_pb+1
        tay
        ldx asc_x
        bne asc_d4
        cpy #$A0                ; U+00A0-U+00FF : Latin-1
        bcc asc_unk
        lda asc_l-$A0,y
        jmp asc_val
asc_d4  cpx #3                  ; U+0300-U+036F : accent séparé, retiré
        bne asc_d5
        cpy #$70
        bcs asc_unk
        jmp asc_chg
asc_d5  ldx #ASC_NU-1
asc_d6  tya
        cmp asc_ul,x
        bne asc_d7
        lda asc_x
        cmp asc_uh,x
        beq asc_d8
asc_d7  dex
        bpl asc_d6
asc_unk lda #"?"
        jmp asc_val
asc_d8  lda asc_uv,x

; asc_val : A = valeur d'une table -> asc_ob
asc_val jsr asc_chg
        cmp #$20
        bcs asc_p
        tax
        beq asc_v2
asc_v1  stx asc_i
        lda asc_s-1,x
        and #$7F
        jsr asc_p
        ldx asc_i
        lda asc_s-1,x
        bmi asc_v2
        inx
        bne asc_v1
asc_v2  rts

; asc_em : A = caractère ASCII -> asc_ob (TAB, LF seul)
asc_em  cmp #9
        bne asc_e1
        lda #" "
        bne asc_e2
asc_e1  cmp #10
        bne asc_p
        ldx asc_last
        cpx #13
        beq asc_p
        lda #13
        jsr asc_p
        lda #10
asc_e2  jsr asc_chg
asc_p   sta asc_last
        ldx asc_on
        sta asc_ob,x
        inc asc_on
        rts

; asc_chg : un changement de plus (A conservé)
asc_chg inc asc_n
        bne asc_c1
        inc asc_n+1
        bne asc_c1
        dec asc_n
        dec asc_n+1
asc_c1  rts

; Windows-1252, $80-$9F
asc_w   .byt $12,$3F,$27,$3F,$22,$0F,$3F,$3F
        .byt $3F,$3F,$53,$27,$03,$3F,$5A,$3F
        .byt $3F,$27,$27,$22,$22,$2A,$2D,$2D
        .byt $20,$1B,$73,$27,$01,$3F,$7A,$59
; Latin-1, U+00A0-U+00FF (et Windows-1252, $A0-$FF)
asc_l   .byt $20,$3F,$3F,$4C,$3F,$3F,$3F,$53
        .byt $20,$15,$61,$22,$3F,$3F,$18,$20
        .byt $6F,$3F,$32,$33,$20,$3F,$3F,$2E
        .byt $20,$31,$6F,$22,$3F,$3F,$3F,$3F
        .byt $41,$41,$41,$41,$41,$41,$07,$43
        .byt $45,$45,$45,$45,$49,$49,$49,$49
        .byt $44,$4E,$4F,$4F,$4F,$4F,$4F,$78
        .byt $4F,$55,$55,$55,$55,$59,$0D,$09
        .byt $61,$61,$61,$61,$61,$61,$05,$63
        .byt $65,$65,$65,$65,$69,$69,$69,$69
        .byt $64,$6E,$6F,$6F,$6F,$6F,$6F,$2F
        .byt $6F,$75,$75,$75,$75,$79,$0B,$79
; autres caractères : poids faible, poids fort, valeur
; (U+0152 OE, U+0153 oe, U+0160 S, U+0161 s, U+0178 Y, U+017D Z,
; U+017E z, U+02DC, espaces U+2002 U+2003 U+2009 U+202F, tirets
; U+2010 U+2011 U+2013 U+2014 U+2212, apostrophes U+2018 U+2019 U+201A
; U+2032 U+2039 U+203A, guillemets U+201C U+201D U+201E U+2033,
; U+2022 puce, U+2026 ..., U+20AC EUR, U+2122 TM, U+FEFF)
ASC_NU  = 32
asc_ul  .byt $52,$53,$60,$61,$78,$7D,$7E,$DC
        .byt $02,$03,$09,$10,$11,$13,$14,$18
        .byt $19,$1A,$1C,$1D,$1E,$22,$26,$2F
        .byt $32,$33,$39,$3A,$AC,$22,$12,$FF
asc_uh  .byt $01,$01,$01,$01,$01,$01,$01,$02
        .byt $20,$20,$20,$20,$20,$20,$20,$20
        .byt $20,$20,$20,$20,$20,$20,$20,$20
        .byt $20,$20,$20,$20,$20,$21,$22,$FE
asc_uv  .byt $03,$01,$53,$73,$59,$5A,$7A,$20
        .byt $20,$20,$20,$2D,$2D,$2D,$2D,$27
        .byt $27,$27,$22,$22,$22,$2A,$0F,$20
        .byt $27,$22,$27,$27,$12,$1B,$2D,$00
; textes : oe OE ae AE ss th TH ... EUR (c) (r) TM
asc_s   .byt $6F,$E5,$4F,$C5,$61,$E5,$41,$C5
        .byt $73,$F3,$74,$E8,$54,$C8,$2E,$2E
        .byt $AE,$45,$55,$D2,$28,$63,$A9,$28
        .byt $72,$A9,$54,$CD

asc_st  .byt 0          ; octets de suite encore attendus
asc_nb  .byt 0          ; octets gardés dans asc_pb
asc_pb  .dsb 4,0
asc_last .byt 0         ; dernier caractère sorti
asc_x   .byt 0
asc_i   .byt 0
asc_n   .word 0         ; changements
asc_on  .byt 0          ; caractères dans asc_ob
asc_ob  .dsb 12,0
