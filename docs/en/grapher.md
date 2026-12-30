# GRAPHER — reference

> English translation of `docs/grapher.md`. GRAPHER's commands are English words in both
> languages; the messages quoted here are those of `cpa-en.dsk` (GRAPHER, GRXASM and the
> libraries of translated programs speak French on `cpa.dsk`).

GRAPHER runs a `.GRX` text file (written with EDIT): one command per line, in English. It is
a low-level language, close to the screen. It handles integers, variables of one or two
letters, arrays, the HIRES or SPLIT picture and the text screen. It is used to make screens
(title, scenery) and small games. The same file can be **interpreted**, or **translated** into
assembly by GRXASM and then assembled into a standalone `.COM`, 5 to 20 times faster (§ 12).

This document is the only reference for GRAPHER. The README only gives an overview. HELP and
README.TXT (on the disk) give a summary (`tools/gen_readme_txt.py`).

    ; a fan, full screen
    HIRES
    FOR X 0 239 6
      LINE X 0 239-X 199
    NEXT
    WAIT

## 1. Starting

| Command | Effect |
|---|---|
| `GRAPHER NAME [p1 ... p9]` | loads `NAME.GRX` (drive optional) into memory and runs it; `p1`-`p9` replace `$1`-`$9` |
| `GRXASM NAME [p1 ... p9]` | does not run it: writes `NAME.ASM`, to be assembled with `ASM NAME` (§ 12) |
| `GRAPHER NAME /A [p1 ... p9]` | the same thing: GRAPHER hands over to GRXASM (`/A` right after the name) |
| `GRXASM NAME /C [p1 ... p9]`, `GRAPHER NAME /C [...]` | translates, then chains `ASM NAME /E`: only `NAME.COM` is left (`NAME.ASM` is erased if assembly succeeds; an error leaves it, to read it) |
| `GRXASM NAME /O [p1 ... p9]`, `GRAPHER NAME /O [...]` | translates for a bare Oric, then chains `ASM NAME /E /T`: `NAME.TAP`, which any Oric loads with `CLOAD""`, without CP/A or BASIC (§ 12.1) |

## 2. Writing a program

- One command per line, 126 characters at most (`line over 126 chars`). Indentation is
  free. The text stops at the first `^Z`. A tab (TAB, code 9) counts as a space (the Oric has
  none; `IMPORT name /T` already replaces them on arrival).
- `;` starts a comment, at the start or the end of a line.
- `$1` to `$9` are replaced by the parameters of the command line, with their original case
  (`X = $1`, `GTEXT 2 90 $2`).
- **Space rule**: a space separates parameters; an expression among several parameters
  therefore contains no space, except inside brackets (`LINE X 0 (239 - X) 199`). An
  expression alone at the end of the line (`X = ...`, `IF`, `WHILE`) may contain some, like
  the items of `PRINT`.
- **Display**: `PRINT e1 e2 ...` writes one after the other numbers (calculations), strings
  (`A$`, `M$(l)`) and texts within quotes, with nothing between them: `PRINT "V= " V`,
  `PRINT A " " B`. Items are separated by spaces; a calculation stops where it cannot go on
  (`PRINT A - B " points"`). In the console (`TEXT`, `SPLIT`), `PRINT` goes to the next line
  at the end, except with a final `;` (`PRINT "Total: " ;`, then `PRINT T`); for a comment
  after it, `;;` (`PRINT X ;; stays on the line`). In LORES it never goes to the next line
  (§ 7); in full-screen HIRES it displays nothing. `PRINT` alone goes to the next line. A
  string followed by `=`, `<` or `>` is a comparison (`PRINT A$ = B$` shows 1 or 0).
  `ECHO text` writes the text of the line, then goes to the next line in the console; within
  quotes, the text alone, spaces included.

## 3. Numbers, variables, expressions

- Signed 16-bit integers (-32768 to 32767); variables start at 0.
- Variable name: one letter (`A` to `Z`), optionally followed by a letter or a digit (`PX`,
  `PY`, `N1`), that is 961 variables. Upper and lower case are the same. `IF` is reserved.
  Two-character names are for simple variables only: an array or a string keeps one letter
  (`AX(3)` and `AX$` are refused).
- Good practice: named variables for what is unique (the player `PX PY`, the score `SC`), an
  array for what is walked through in a loop (monsters `X(3) Y(3)`), and constants written
  out. In a translated program, a simple variable is read in one instruction; an element of
  an array declared at the top of the program, of constant size, is read almost as fast
  (§ 12).
- Assignment: `V = expr` or `LET V = expr`.
- Operators, from strongest to weakest: `-` (sign); `*` `/` `%` (`/` truncates towards 0, `%`
  is the remainder); `+` `-`; comparisons `=` `<>` `<` `<=` `>` `>=` (1 if true, 0
  otherwise); `&` `|` (bitwise and, or).
- Brackets: `(X * 2)`.

| Function | Value |
|---|---|
| `RND(n)` | random number from 0 to n-1 (successive draws are independent: no bands or patterns when they are used as coordinates) |
| `ABS(n)` | absolute value |
| `POINT(x,y)` | 1 if the point of the picture is lit (HIRES or SPLIT) |
| `SCRN(col,lin)` | byte of a cell of the text screen (LORES) |
| `INKEY` | key, 0 if none; does not wait; no repeat delay (§ 8) |
| `TIMER` | the system's 50 Hz counter (§ 8) |
| `PLAYING(v)` | 1 if voice v is still playing (§ 8.1) |
| `NOTE(o,n)` | period of a note, for `SOUND` (§ 8.1) |
| `FOUND` | 1 if the last `LOAD` or `BLOAD` found its file, 0 otherwise (§ 10) |
| `LEN(A$)` | length of a string (§ 9) |

A letter followed by `(` is an array; functions have names of three letters or more.

## 4. Control

| Block | Effect |
|---|---|
| `REPEAT n` ... `NEXT` | n times (nothing if n ≤ 0) |
| `FOR V a b [step]` ... `NEXT` | V from a to b, step 1 by default, negative to go down; nothing if a is already past b; zero step: `zero step` |
| `WHILE expr` ... `NEXT` | as long as the expression is not zero (`WHILE 1`: endless; ESC stops it when interpreted, § 8) |
| `IF expr` ... [`ELSE` ...] `ENDIF` | if the expression is not zero |
| `SUB NAME` ... `ENDSUB` | subroutine, called with `CALL NAME`; `RETURN` leaves it before the end; met on the way, it is skipped (it can be placed anywhere) |
| `END` | end of the program |

Blocks nest up to 16 levels (loops and calls).

## 5. Screen modes

| Command | Effect |
|---|---|
| `HIRES` | full-screen HIRES, 240 × 200 points, picture cleared; no console |
| `SPLIT` | 240 × 128 points, console below, picture cleared |
| `LORES` | the whole text screen for the program (§ 7); it is cleared (`CLS`) |
| `TEXT` | back to the console |

- **End of the program** (end of the file or `END`): HIRES and LORES give the console back at
  once, without waiting. To leave the screen displayed, the program ends with `WAIT` or
  `GET`. A SPLIT picture stays above the prompt.
- Started in SPLIT mode, GRAPHER draws on the picture already there (after a LOGO program, for
  instance).
- In full-screen HIRES, `ECHO`, `PRINT` and `CLS` display nothing (no console).

## 6. Drawing (HIRES and SPLIT)

| Command | Effect |
|---|---|
| `GCLS` | clears the picture |
| `PEN m` | pen: 0 erases, 1 draws, 2 inverts (other value: `parameters?`) |
| `PLOT x y` | point (x 0-239; y 0-199, or 0-127 in SPLIT) |
| `LINE x1 y1 x2 y2` | line |
| `BOX x1 y1 x2 y2`, `FBOX x1 y1 x2 y2` | rectangle, filled rectangle |
| `CIRCLE x y r` | circle (r ≤ 127) |
| `PAINT x y` | fills, with the pen, the area connected to point (x, y) and in the same state as it: the unlit points of a closed shape (`PEN 1`), or the lit points (`PEN 0`: the shape and its outline vanish); lines, attribute cells and edges stop the filling; more than 63 openings on one line (hatching): partly filled, do it again in what is left; `progs/pnt_inc.s`, also in LOGO (`FILL`) and `HIRES.INC` (`h_paint`) |
| `GTEXT col y text` | text in the picture: cell `col` (0-39, 6 points), point line `y` |
| `GNUM col y n` | number in the picture (a score) |
| `ATTR col y1 y2 v` | attribute in cell `col`, lines `y1` to `y2`: ink 0-7, paper 16-23 |

Drawing parameters go from 0 to 255 (`value not in 0-255`). Outside HIRES and SPLIT:
`HIRES or SPLIT first`. Pictures and animations: § 10.

## 7. Text screen (LORES)

`LORES` gives the program 40 columns (0-39) on 28 lines (0-27), line 0 and columns 0-1
included. There is no console, no menus, no console cursor: FUNCT and CTRL-T reach the program
as ordinary keys. The program sets the colour attributes itself, wherever it wants.

| Command | Effect |
|---|---|
| `CLS` | attribute 16 (black paper) in all 1,120 cells; writing cursor at (0, 0). Outside LORES: clears the console |
| `LOCATE col lin` | places the writing cursor |
| `CHAR col lin code` | writes the byte `code` (0-255) into the cell: character 32-127, +128 in reverse video, or attribute (ink 0-7, paper 16-23...); the cursor does not move |
| `SCRN(col,lin)` | function: the byte of the cell |
| `ECHO text` | writes the text at the cursor, which moves on. Without quotes, leading spaces are skipped; within quotes, the text is taken as is (`ECHO "  Score : "`) |
| `ECHO` (alone) | column 0 of the next line; after line 27: line 0; nothing is cleared |
| `PRINT e1 e2 ...` | writes at the cursor, one after the other, numbers, strings and texts within quotes (`PRINT "Score: " S`), without a new line |
| `SPC n [x]` | writes byte x n times (32 by default): to clear, to restore attribute 16, to draw a line |
| `TAB n` | moves the cursor n columns on without writing (relative: `LOCATE` gives the absolute column) |
| `PRINTV`, `ECHOV`, `SPCV` | like `PRINT`, `ECHO` and `SPC`, but the cursor **goes down**: one character per line, in the same column (a column of digits, a vertical word, a wall: `SPCV 20 35`). `ECHOV` alone: line 0 of the next column |

- **Right edge**: nothing is written past column 39. What goes beyond is lost, without an
  error; the cursor stays at the end until the next `LOCATE` or lone `ECHO`. Nothing wraps to
  the next line and nothing scrolls the screen. Vertically (`PRINTV`...), nothing is written
  below line 27, in the same way.
- Column or line off the screen: `value out of range`; `n` of `SPC` and
  `TAB`, `x` and `code`: 0-255 (`value not in 0-255`).
- Outside LORES, `LOCATE`, `CHAR`, `SCRN`, `SPC`, `TAB`, `PRINTV`, `ECHOV` and `SPCV` give
  `LORES first`. In LORES, the drawing commands give `HIRES or SPLIT first`.
- `HIRES` or `SPLIT` from LORES: the text screen is lost. `GLOAD` of an `.IMG` picture from
  LORES gives the console back first.

### 7.1 Sprites

A sprite is a small character of 1 to 4 columns by 1 to 4 lines of cells, drawn in a `.SPR`
file (format: § 10.1), loaded with `BLOAD` into a `$` array. It moves from cell to cell over
the text-screen scenery without damaging it: each cell it covers receives a redrawn character,
a combination of the cell's scenery and the sprite.

    displayed cell = (scenery AND NOT silhouette) OR drawing

The scenery stays visible around the sprite's silhouette, within its own cells. The colour is
that of the line (attributes): the sprite takes the colour of the lines it crosses.

    DIM S$(112) T(16)
    BLOAD S$ HERO.SPR
    FOR I 0 15
      T(I) = 112+I          ; codes 112-127 kept for the sprites
    NEXT
    LORES
    ...                     ; the scenery
    SPRITES 2
    SPOOL T
    SSHOW 0 S$ 0 X Y        ; sprite 0 of the file, slot 0

| Command | Effect |
|---|---|
| `SPRITES n` | reserves n slots (0 to n-1, n from 1 to 255), once, before `SPOOL`; a slot is an object on display |
| `SPOOL T [ALT]` | the integer array T (declared, or read with `LOAD`) gives the codes sprites may take: 32 to 127 (`ALT`: secondary set, 32 to 111), 96 at most, in any order; they all become free. It is the character set's **pool** |
| `SSHOW k S$ n col lin [ALT]` | shows sprite n (rank in the file, from 0) of array `S$` in slot k, top-left corner at (col, lin), with the pool of the given set. On a slot already in use, the old sprite is removed first: this is also how you move it and show the next frame of an animation |
| `SHIDE k` | removes the sprite of slot k: the scenery comes back, the codes go back to the pool (nothing if the slot is free) |

`SSHOW` and `SHIDE` need LORES (`LORES first`).

**Rules for the programmer** (the translated program checks nothing, § 12):

- A pool code never appears in the scenery; keep at least the digits, the capital letters and
  the space (59 codes remain: 33-47, 58-64, 91-127). A sprite on display takes one code per
  covered cell; there must be enough codes for all the sprites shown at the same time
  (`no more characters for sprites`).
- **Attributes take priority**: a cell holding an attribute (code 0-31) is never covered, the
  sprite is invisible there. Now `CLS` puts attribute 16 everywhere: the area where sprites
  move must be filled with spaces (or scenery), for example `SPC 40` on each line. Colour
  attributes go where sprites do not pass (columns 0-1, edge of the playing area).
- The sprite must fit on the screen (`value out of range`).
- Two overlapping sprites share the common character (the second is drawn over the first).
  Removing one restores the scenery on the common part: show the other again. No code is
  lost, whatever the order of removals.
- Do not change the scenery under a sprite on display (remove it first), nor the pool array
  while sprites are displayed. A new `SPOOL` makes all the pool's codes free: sprites still
  displayed with it must be shown again.
- The pool matches the character set of the lines the sprite crosses (attribute 8: standard,
  9: secondary). A character straddling two sets is split into two sprites. The secondary set
  has no drawings of its own (the system keeps the line being edited and the history there):
  tiles draw it (`TFONT ... ALT`, § 7.3). An `INPUT` damages its codes 64 to 111; at the end of a
  program that used it, the line history is emptied.

**In the picture (HIRES, SPLIT)**: the same `.SPR` files (kind 0) and the same slots
(`SPRITES n`) work in the picture, with no pool of codes.

| Command | Effect |
|---|---|
| `HSHOW k S$ n col y` | draws sprite n of `S$` in the picture, slot k: top-left corner in byte column `col` (0-39, 6 dots), at dot line `y`. Each byte covered becomes `(scenery AND NOT silhouette) OR drawing`; the scenery is kept. On a slot in use, the old sprite is removed first: this is also how it moves |
| `HHIDE k` | removes the sprite of slot k: the kept scenery comes back (nothing if the slot is free) |

- `HSHOW` and `HHIDE` need HIRES or SPLIT (`HIRES or SPLIT first`); the sprite must fit in
  the picture (40 columns, 200 lines, 128 in SPLIT: `value out of range`).
- The first `HSHOW` reserves 128 bytes per slot below the arrays, for the kept scenery
  (`memory full` if they do not fit): declare just enough slots.
- The sprite is placed to the byte (6 dots) across and to the dot down.
- An attribute byte is never covered (the colour stays that of the picture); the inverse
  video bit of the scenery is kept.
- Two overlapping sprites: the second keeps the first in its scenery. Remove them in the
  reverse order of display; to move one, first remove those drawn over it. Do not draw under
  a shown sprite (remove it first); a mode change or `GCLS` leaves the slots in use: `HHIDE`
  would put back the old scenery.

    DIM S$(256)
    BLOAD S$ DUN.SPR        ; the knight, 4 x 3 cells
    SPRITES 1
    FOR X 2 35              ; walks across the picture in place (SPLIT left by LOGO)
      HSHOW 0 S$ 0 X 100
      DELAY 4
    NEXT
    HHIDE 0

### 7.2 Rectangles: copy, scrolling, rotation

These commands work on the text screen (LORES) as well as on the picture (HIRES, SPLIT). In
LORES, a cell is a character (or an attribute); in the picture, a cell is a byte of 6 points
in width (columns 0-39) and one point line in height (lines 0-199, or 0-127 in SPLIT). Bytes
are copied as they are, attributes included. In the console: `LORES first`.

| Command | Effect |
|---|---|
| `PASTE T$(c,l) col lin wid hgt` | pastes on the screen, top-left corner at (col, lin), the rectangle of `wid` × `hgt` cells of the two-dimensional `$` array starting at `T$(c,l)` (column c, line l of the array) |
| `GRAB T$(c,l) col lin wid hgt` | the reverse: copies the rectangle of the screen into the array |
| `SCROLH n [c1 l1 c2 l2 [x]]` | slides the rectangle by n cells: n > 0 to the right, n < 0 to the left. The freed cells receive byte x: a space by default in LORES, the empty byte (64) in the picture |
| `SCROLV n [c1 l1 c2 l2 [x]]` | the same in height: n > 0 downwards, n < 0 upwards |
| `ROTH n [c1 l1 c2 l2]`, `ROTV n [c1 l1 c2 l2]` | rotation: what goes out on one side comes back on the other (n modulo the size) |

- Without a rectangle, it is the whole screen. The rectangle is given by its corners, as for
  `BOX`: columns c1 to c2, lines l1 to l2. Off the screen, or c2 < c1, or l2 < l1: `value
  out of range`. n = 0, or a rotation of a whole turn: nothing. A scroll of at least the size
  of the rectangle fills it with x.
- `PASTE` and `GRAB`: the rectangle must fit on the screen (`value out of range`) and in the
  array (`index out of range`); `wid` and `hgt` are at least 1. There is
  no automatic clipping at the edges: the program keeps its own camera in bounds.
- **Sprites**: do not slide or cover scenery under a sprite on display. Remove the sprites
  (`SHIDE`), then `PASTE` or `SCROL...`, then show them again (§ 7.1).
- `CLS` puts attribute 16 everywhere: scenery pasted with `PASTE` replaces it in its area,
  and columns 0-1 keep their attributes if the rectangle starts at column 2.

**A map larger than the screen.** The map is in a `$` array (one byte per cell, attributes
allowed); after each step, `PASTE` redraws the window from the camera's corner. This is the
normal method: the camera position is enough to describe the screen (diagonal moves, jumps,
back to the start: the same line).

    DIM T$(128,64)
    BLOAD T$ MAP
    LORES
    ...
    WHILE 1
      K = INKEY
      IF K>7 & K<12
        ...                     ; player's step, CX, CY: camera corner, bounds
        PASTE T$(CX,CY) 2 1 38 26
      ENDIF
    NEXT

The redraw happens only after a step (§ 8, "Game loop"). For a much larger map in the same
memory, tiles (§ 7.3).

**Scroll, then fill in.** When the scenery is not entirely in memory (computed as you go,
drawn at random, endless), slide the playing area by one cell and write the strip that comes
in: a line with `LOCATE` and `SPC` or `PRINT A$`, a column with `PRINTV A$` or `SPCV`, or a
`PASTE` of one line or one column. Example: `ROAD.GRX` (§ 14).

### 7.3 Tiles: a large map in little memory

A **tile** is a small drawing of 1 to 4 columns by 1 to 4 lines of characters. The map is a
two-dimensional `$` array in which each byte names a tile: a map of 64 × 32 tiles of 2 × 2
(2 KB) gives a world of 128 × 64 characters (8 KB with `PASTE`). `TMAP` draws a window of
it; the camera moves by one character, not one tile.

    DIM T$(64,32) D$(4,5) S$(152)
    BLOAD S$ TILES.SPR        ; drawings of the characters (kind 1)
    FOR J 0 3                 ; codes of each tile, line by line
      D$(J,0) = 34            ; water
      D$(J,1) = 33            ; grass
      ...
    NEXT
    TILESET D$ 2 2 "~ #^M"    ; 2 x 2 tiles; characters of the map
    LOAD T$ LEVEL1            ; the map, written in plain text in EDIT
    LORES
    TFONT S$ 33 ALT           ; drawings copied into the secondary set
    ...
    TMAP T$ X-19 Y-13 2 1 38 26
    IF TILE(NX,NY) = 1        ; grass under the step?

| Element | Effect |
|---|---|
| `TILESET D$ wid hgt [K$]` | declares the tiles: each line of `D$` (two-dimensional `$` array) gives the `wid` × `hgt` codes of one tile, line by line (1 to 4 of each, 256 tiles at most); `K$` (text in quotes or a string) lists the map bytes in the order of the tiles: `"~ #^M"` makes `~` tile 0, the space tile 1... Without `K$`, the map byte is the tile number |
| `TMAP T$ X Y col lin wid hgt` | draws on the screen, corner at (col, lin), the window of `wid` × `hgt` cells of the map `T$` (two-dimensional `$` array) whose corner is character (X, Y) of the world; X and Y may leave the map, even be negative |
| `TFONT S$ code [ALT]` | copies into the font (standard set, or secondary with `ALT`) the drawings of a kind-1 `.SPR` file loaded in `S$` (§ 10.1): all the cells of all its tiles, in file order, onto consecutive codes from `code` (32 to 127; `ALT`: 32 to 111) |
| `TILE(X,Y)` | function: number of the tile under character (X, Y) of the world, on the map of the last `TMAP`; 0 outside the map, or before any `TMAP` |

- **Tile 0 fills everything**: a map byte missing from `K$` (or, without `K$`, larger than
  the last number), and everything outside the map, is shown as tile 0. This is handy for a
  map written in EDIT (`LOAD` puts 0s at the end of short lines) and for an island
  surrounded by water: the camera need not be kept in bounds. A byte present twice in `K$`:
  the first one wins.
- **Coordinates**: character (X, Y) of the world is in tile (X / wid, Y / hgt). Neither
  `TMAP` nor `TILE` divides: a few subtractions, once per command.
- **Codes**: tiles share their characters (water or a wall: a single repeated character).
  `TFONT` only copies the drawings; `D$` assembles the codes. In a kind-1 `.SPR`, a 1 × 1
  "tile" is simply a character: the file may contain only characters, which `D$` assembles
  into larger tiles.
- **Secondary set**: the map lines start with attribute 9 (`CHAR 0 L 9`); the whole set
  (codes 32 to 111) then belongs to the tiles, and the text of the other lines keeps the
  standard set. The secondary set has no drawings of its own: even the empty cell (the grass)
  must be given one. Same reservations as for sprites (§ 7.1): `INPUT` damages codes 64 to
  111, and the line history is emptied at the end.
- **Memory**: `TILESET` reserves below the arrays (wid × hgt + 1) × 256 bytes (2 × 2:
  1,280; 4 × 4: 4,352), aligned on a page, once; a later `TILESET` reuses them, or reserves
  again if it needs more. It prepares one table per place in the tile (map byte → displayed
  code): about 50 ms for 2 × 2 tiles.
- **Speed** of `TMAP` (38 × 26 window, translated or interpreted program: it is the same
  routine): 1 × 1 tiles, about 35 ms; 2 × 2, 55 ms; 4 × 4, 43 ms (`PASTE`: 22 ms). Redraw
  only after a step (§ 8, "Game loop").
- **Sprites**: a sprite crosses tiles as it crosses any scenery (§ 7.1): the tile stays
  visible around its silhouette. On map lines in the secondary set, its pool is declared
  with `ALT` (`SPOOL T ALT`, `SSHOW ... ALT`), on codes the tiles do not use. As for `PASTE`
  (§ 7.2), remove the sprites before `TMAP`, then show them again.
- `TMAP` and `TFONT` need LORES (`LORES first`). Errors (interpreted): `TILESET first`;
  `value out of range` (tile larger than 4, window off the screen,
  `TFONT` codes outside the set); `index out of range` (line of `D$` too short, `K$` longer
  than the list of tiles, one-dimensional map); `.SPR file?` (`TFONT` on a file that is
  not of kind 1). Translated: nothing is checked; `TMAP` without `TILESET` does nothing.

Complete example: `MAP.GRX` (§ 14).

## 8. Keys and time

| Element | Effect |
|---|---|
| `INKEY` | function, like BASIC's `KEY$`: empties the keyboard buffer and returns the key typed since the last `INKEY`, otherwise the one still held down, otherwise 0. No repeat delay: for action games |
| `GET V` | waits for a key and stores its code in V; follows the keyboard's repeat delay and rate (Clavier menu) |
| `WAIT` | waits for a key, without keeping it |
| `DELAY n` | waits n fiftieths of a second, without looking at the keyboard |
| `TIMER` | function: the system's 50 Hz counter, which goes up by one every fiftieth of a second, on 16 bits (it goes back through 0 after about 22 minutes, and its value turns negative halfway); only the difference of two readings counts |

**Keeping pace with real time.** `DELAY` waits a fixed time, to which the drawing time is
added, and it varies. For a clock or a game whose pace must not drift, aim at an instant of
the counter rather than a duration: `TIMER-U` stays right when the counter goes back through
0, as long as the gap is under 655 seconds.

    U = TIMER
    REPEAT 60
      ...                       ; drawing, however long it takes
      U = U+50                  ; one second later
      WHILE TIMER-U < 0
      NEXT
    NEXT

Arrow codes: 8 left, 9 right, 10 down, 11 up; with SHIFT 240 to 243, with CTRL 244 to 247
(same order). CTRL + letter: 1 to 26, except CTRL-H to CTRL-K: 28 to 31. A key typed while the
program runs is kept for `WAIT`, `GET` or `INKEY`.

**ESC is the interpreter's key, not the program's.**

- **When interpreted**, ESC stops the program at any moment: between two lines, in a loop,
  during `GET`, `WAIT`, `INPUT` and `ANIM` (message `Interrupted`). The program
  never sees it: it is the emergency exit while debugging.
- **In a translated program** (§ 12), ESC no longer stops anything: the program is in charge
  of everything. `INKEY`, `GET` and `WAIT` return it like any other key (27), `INPUT` ignores
  it, `ANIM` stops as on any other key. A loop with no planned way out only stops with the
  RESET button, which gives the system back.
- **So a game is left with another key**, chosen by the program (Q in the examples,
  `IF K = 81 | K = 113` for upper- or lower-case Q), which works the same way in both modes. A
  translated program can also give ESC a role (menu, inventory) with `IF K = 27`, which never
  fires when interpreted.

**Game loop: only redraw what changes.** With `INKEY`, the loop runs without waiting: if it
redraws the screen on every turn (`PASTE`, `CLS`, a score), the picture flickers, because it
is constantly erased and rewritten while the beam displays it. `GET` hid the problem by
stopping the loop until the next key, but it suffers the keyboard's repeat delay and rate.
The right shape: read the key, and only compute and redraw if it changed something; the
drawing goes into a subroutine, called once before the loop.

    CALL DRAW                 ; first display
    WHILE 1
      K = INKEY
      IF K>7 & K<12             ; an arrow: move, then draw
        ...                     ; new position, checked
        CALL DRAW
      ENDIF
      IF K = 81 | K = 113       ; Q or q: end
        END
      ENDIF
    NEXT

A key held down is returned on every turn by `INKEY`: the movement follows the speed of the
loop, much higher in a translated program. A `DELAY n` after the drawing sets the game's
speed.

### 8.1 Sound

Three voices (0, 1, 2), played at 50 Hz while the program goes on: **no command waits**. A new
sound on a voice replaces the current one; the other voices do not change. The choice of the
voice is the program's. Everything stops at the end of the program (normal end, error, ESC).

| Command | Effect |
|---|---|
| `SOUND v p vol d` | note of period p on voice v, volume vol, for d fiftieths of a second |
| `NOISE v p vol d` | noise of period p (0 high, 31 low) |
| `ENV f p` | starts the AY's envelope, of shape f (0 to 15) and period p: voices of volume 16 follow it |
| `SFX v S$ n` | plays on voice v sound n (rank in the file, from 0) of the `.SFX` file read into `S$` by `BLOAD` (EDSOUND: `edsound.md`) |
| `QUIET` | cuts the three voices; `QUIET v`: voice v |
| `PLAYING(v)` | function: 1 if voice v is still playing, 0 otherwise (a held or looping sound stays at 1) |
| `NOTE(o,n)` | function: period of note n (1 C, 2 C#, 3 D... 12 B) of octave o (1 to 8; middle C is `NOTE(4,1)`); beyond 12, the next octave: `NOTE(4,13)` = `NOTE(5,1)` |

- p: 0 to 4095 (frequency = 62,500 / p: 142 gives A 440); vol: 0 (silent) to 15, or 16 to
  follow the envelope; d: 1 to 254, or **0: held** until `QUIET` or the voice's next sound.
- The AY has a single noise generator and a single envelope for the three voices: the last
  setting holds for all of them.
- Shapes of `ENV`: 0 falls then silence; 4 rises then silence; 8 falling sawtooth; 10
  triangle; 11 falls then stays at maximum; 12 rising sawtooth; 13 rises then stays at
  maximum; 14 triangle that starts by rising (1 to 3 and 9 are like 0, 5 to 7 and 15 like
  4). A ramp lasts p × 256 millionths of a second: one second for p = 3906.
- **Before a disk access**, `QUIET`: interrupts are off during it and a current note would be
  held.
- An array `S$` reloaded or changed while one of its sounds is playing changes what is
  played.
- Remote console active (`REMOTE ON`): the program runs without sound, `PLAYING` is 0.
- Not yet with `GRXASM /O` (`not with /O`).

    DIM S$(1024)
    BLOAD S$ DUN.SFX
    SFX 0 S$ 1                  ; a sound effect, the program goes on
    SOUND 1 NOTE(4,10) 12 25    ; an A for half a second
    WHILE PLAYING(1)            ; wait for its end
    NEXT
    ENV 0 1500                  ; struck note, dying away
    SOUND 2 NOTE(3,1) 16 0

### 8.2 Phases of a program: `RUN`

`RUN NAME` ends the program and starts `NAME` in its place: a game is cut into phases (title,
level generation, game, end), each with the whole memory. The name is written as for `BLOAD`
(drive optional), with no type and no parameters (otherwise `parameters?`).

- When interpreted, `RUN LEVEL` starts `LEVEL.GRX` (`GRAPHER LEVEL`); in a translated program,
  `LEVEL.COM`. The same source thus serves both; each phase is translated separately.
- Variables, arrays, screen and sound are lost. What must survive goes through a file, written
  before (`BSAVE`), read back by the next phase (`BLOAD`).
- Between two phases, the console appears while loading: 2 to 4 seconds, writing the state
  included.
- Missing phase: back to the prompt, with the message of the system or of GRAPHER.
- Not with `GRXASM /O` (`not with /O`).

    BSAVE E STATE               ; life, gold, floor
    RUN LEVEL

## 9. Arrays and strings

**Names.** Each letter serves three independent purposes: `A` (integer), `A(...)` (array of
16-bit integers), `A$` (array of bytes 0-255: a string or a grid of characters).

**DIM.** `DIM S(10) N$(12,10) M$(38,25)`

- One or two dimensions. Two dimensions are written in the order of the Oric's screen
  (`LOCATE col lin`, `SCRN(col,lin)`): columns, then lines. `DIM M$(38,25)` gives 25 lines
  of 38 cells, and `M$(X,Y)` is the cell of column X in line Y. In memory, the lines follow
  each other, each with its 38 cells. A `.GRX` written in the (line, column) order of
  earlier versions is converted on the PC by `tools/grx_colig.py`. Several arrays per line. Sizes are expressions, at least 1.
- Indices from 0 to n-1, as in C: `DIM A(10)` gives `A(0)` to `A(9)`. Elements at 0.
- An array is declared only once (`already dimensioned`) and before use
  (`array not dimensioned`). No room: `memory full`,
  at the `DIM` itself. Memory is never freed or grown.

**Elements.**

- `A(i)`, `A(c,l)`: in a calculation, or on the left of `=` (`A(I,J) = A(I,J) + 1`).
- `A(k)` on a two-dimensional array: element k of the flattened array, line after line
  (`G(7)` is `G(3,1)` with `DIM G(4,3)`).
- `A$(i)` (one dimension) and `M$(c,l)`: the code of a cell, for reading and writing
  (`M$(X,Y) = 35`).

**Strings.** `A$` (one-dimensional `$` array) and `M$(l)` (line l of a two-dimensional `$`
array) are strings. A string stops at the first 0, or at the end of its capacity if it is
full: `DIM N$(12)` holds 12 characters at most. A string is at most 255 characters; a larger
`$` array is read cell by cell. An array of strings is a two-dimensional `$` array
(`N$(12,10)`: 10 names of 12 characters at most).

| Element | Effect |
|---|---|
| `A$ = "text"`, `A$ = B$`, `M$(I) = A$` | assignment; the rest of the capacity is set to 0; too long: `string too long` |
| `=` `<>` `<` `<=` `>` `>=` | comparison of two strings, or of a string and a text (`IF R$ = "O"`), in code order (`"AB" < "ABC"`); 1 or 0 |
| `LEN(A$)`, `LEN(M$(I))` | length |
| `PRINT A$` | in LORES: at the cursor, codes 0-31 written as they are (a level line keeps its colours). In the console: codes 0-31 replaced by a space. With other items: `PRINT "Name: " A$` (§ 2). `PRINT A$ = B$` prints the comparison |
| `INPUT A$`, `INPUT M$(I)` | input. In LORES: at the cursor (cell in reverse video), characters 32-126, DEL erases, RETURN confirms, stops at the capacity or the right edge. Elsewhere: console line input, cut at the capacity |
| `INPUT V` | integer from -32768 to 32767: digits and `-`, 6 characters at most; empty or out of range: a beep, and try again |
| `FILL A v`, `FILL M$ 32` | the whole array set to v |

- A string does not mix with calculations (`string in a calculation`). There is no
  concatenation or conversion in memory; for display, `PRINT` puts texts, numbers and strings
  end to end (§ 2).
- `ECHO` only writes the program's text (`ECHO A$` writes "A$").
- Attribute 0 cannot be displayed with `PRINT` (it is the end of a string): write it with
  `CHAR` or `M$(X,Y) = 0`.
- No `INPUT` of an element: `INPUT V` then `A(I) = V`.
- When interpreted, every access checks the array and its indices (`index out of range`). A
  translated program checks nothing (§ 12).

## 10. Files: pictures, animations, data

| Command | Effect |
|---|---|
| `GLOAD name` | loads a picture: `.HIR` (or compressed `.HIZ`) in HIRES, `.IMG` in SPLIT; from text mode, the type chooses the mode (`.HIR` by default) |
| `GSAVE name` | saves the picture in the mode's format (`.HIR` or `.IMG`) |
| `ANIM name [n]` | plays the animation `name.ANI` n times (0 or nothing: until a key); full-screen HIRES only (refused in SPLIT); ESC stops the program when interpreted; in a translated program, ESC ends the animation like any other key |
| `SAVE A name`, `LOAD A name` | array as **text** (`.TXT` by default), editable with EDIT |
| `BSAVE A name`, `BLOAD A name` | array as **binary** (`.DAT` by default), bytes as they are, editable with HEX; integers: low byte then high byte |
| `BSAVE SCREEN name`, `BLOAD SCREEN name` | the whole text screen, 1,120 bytes (`.SCR` by default); LORES only (`LORES first`); the cursor does not move |
| `FOUND` | function: 1 if the last `LOAD` or `BLOAD` found its file, 0 otherwise (0 at start) |

The name is written without quotes, with an optional drive; `$1`-`$9` are allowed. `.HIZ` and
`.ANI` formats, tools to make them: `manuel.md`, "Full-screen HIRES".

**Data files.** `A` is the name of the array (`SAVE N$ HOF`, `BLOAD M NIVEAU1`). `SAVE` and
`BSAVE` replace an existing file without asking, with no risk of losing it: they write
`NAME.$$$`, then erase the old file and rename (like EDIT). The new file therefore needs room in
addition to the old one. `disk full` (or `code 0-31: BSAVE` while writing): the old file
has not changed, `NAME.$$$` is erased. `directory full`, `read-only file`
(read-only): nothing is written. A RESET while writing leaves the old file or the new one; at
worst the new one is complete in `NAME.$$$` (`REN NAME.EXT=NAME.$$$`).

- **Missing file** at `LOAD` or `BLOAD`: no error, the array (or the screen) does not change,
  and `FOUND` is 0. Other errors stop the program.

      LOAD S SCORES
      IF FOUND = 0
        FILL S 0
      ENDIF

- **Text**, in CP/M format like EDIT. `SAVE` ends each line with CR LF and pads the last
  record with `^Z`; `LOAD` accepts CR LF, LF or CR, and stops at the first `^Z`.
- A line of the file always matches a line of the array (no comments). `$` array: the line as
  it is, spaces included, up to the first 0. Integer array: the numbers separated by spaces (a
  tab counts as a space), `-` sign allowed. A one-dimensional array fits on a single line (all
  its numbers, or its whole string).
- `LOAD` first sets the array to 0: a shorter line leaves the end of its line at 0; missing
  lines leave the rest of the array at 0. Extra empty lines are ignored.
- `LOAD` errors, with the line of the file: `line too long : L n` (too many
  characters or numbers), `too many lines : L n`, `number? : L n` (not an
  integer from -32768 to 32767). What was read before stays in the array.
- `SAVE` of a `$` array that contains a code 1-31: `code 0-31: BSAVE` (these codes cannot be
  typed in EDIT: attributes go through `BSAVE`).
- **Binary**: CP/M files have no byte-exact size (128-byte records). `BSAVE` pads the last
  record with 0s. `BLOAD` sets the array to 0, then reads its size: a shorter file leaves the
  end at 0, anything beyond is ignored. `BLOAD SCREEN` does not clear the screen first.
- What the file contains for each command, and the pitfalls (CR LF, attributes, widths):
  § 10.2.
- Nothing else is saved (neither the variables `A`-`Z`, nor the font): a program that wants to
  keep variables stores them in an array.

### 10.1 Sprite files (`.SPR`)

A `.SPR` file is loaded as it is into a large enough `$` array (`BLOAD S$ HERO.SPR`: the type
must be written, `BLOAD` uses `.DAT` by default). Everything is aligned on 8 bytes, the width
of a HEX line: each block starts at the beginning of a line, each cell of a sprite takes two
lines (drawing, silhouette). Sprites follow each other without gaps, of different sizes; their
name helps to find them in HEX and will be used by the editor.

**File header (8 bytes)**: `SPR` (signature), version 1, number of sprites (1 to 255), kind
(0: sprites, 16-byte cells; 1: tiles, 8-byte cells, drawing only, copied into the font by
`TFONT`, § 7.3), then two bytes at 0 (reserved).

**Each sprite**: an 8-byte header (width in columns 1-4, height in lines 1-4, two reserved
bytes at 0, 4-character ASCII name padded with spaces: `HER1`), then its cells, line by line
then column by column (2 × 2: top-left, top-right, bottom-left, bottom-right), 16 bytes each:
the **drawing** (8 bytes, from the top line to the bottom one), then the **silhouette** (8
bytes, 1 = the point belongs to the character).

| Drawing | Silhouette | On screen |
|---|---|---|
| 0 | 0 | the scenery (transparent) |
| 1 | 0 or 1 | point lit |
| 0 | 1 | point off: the scenery is hidden there (eyes, black outline) |

Each byte: 6 points in bits 5 to 0 (bit 5 on the left, like the Oric font), bits 7 and 6 at 0.
Size: 8 bytes, then per sprite 8 + 16 × width × height (1 × 1: 24 bytes; 4 × 4: 264). An
animation is a series of sprites (`HER1`, `HER2`...) shown in turn in the same slot.

Example: a little man of 1 column by 2 lines, alone in his file (48 bytes, in HEX):

    0000  53 50 52 01 01 00 00 00   SPR.....   version 1, 1 sprite, kind 0
    0008  01 02 00 00 48 45 52 4F   ....HERO   1 column, 2 lines, HERO
    0010  1E 12 1E 0C 3F 2D 0C 12   ........   cell (0,0): drawing
    0018  1E 1E 1E 0C 3F 2D 0C 12   ........   cell (0,0): silhouette (opaque eyes)
    0020  12 12 33 00 00 00 00 00   ..3.....   cell (0,1): drawing
    0028  12 12 33 00 00 00 00 00   ..3.....   cell (0,1): silhouette

The silhouette follows the convention "1 = the character" (the opposite of Oricium's mask,
`tile AND mask OR sprite`). A `.SPR` is drawn in EDSPRITE (`edsprite.md`); it can also be
made in HEX, by a small program that fills a `$` array and does `BSAVE`, or on the PC by
`tools/mkspr.py` (from a drawing in text).

### 10.2 From array or screen to file: what you get

A `$` array declared `DIM T$(c,l)` has `l` lines (0 to l-1) of `c` bytes (columns 0 to c-1);
the bytes are stored line after line. What each command does with it:

| | `SAVE T$ name` (text) | `BSAVE T$ name` (binary) | `BSAVE SCREEN name` |
|---|---|---|---|
| Contents | one file line per array line: its bytes up to the first 0, at most `c` | the `l` × `c` bytes, one after another, no separator | the 28 lines of 40 cells of the screen, columns 0-1 (attributes) included: 1,120 bytes |
| Line ending | CR LF, **added by `SAVE`** | none | none |
| Bytes allowed | 32-255; a code 1-31 stops the program (`code 0-31: BSAVE`) | all | all |
| End of file | last record padded with `^Z` | padded with 0s | padded with 0s |
| For | EDIT, `LOAD` | HEX, `BLOAD` | HEX, `BLOAD SCREEN` |

In practice:

- **Do not write CR and LF yourself** into an array meant for `SAVE`: they are codes 0-31,
  refused; `SAVE` adds them to each line.
- **`BSAVE` does not write a text.** Opened in EDIT, a `.DAT` is a single paragraph (no CR
  LF), ending with null bytes; if you store CR and LF yourself, EDIT understands them, but the
  end is still made of 0s instead of `^Z`. EDIT reads CR LF or a lone LF as the end of a
  paragraph, and a CR not followed by LF as one more end (so LF then CR gives an empty line
  between two lines).
- **Spaces are written, 0s are not**: a line stops at the first 0, but trailing spaces stay in
  the file.
- **Widths**: the screen has 40 columns, the first two of which are attributes; EDIT shows 38.
  A 38-column array taken from columns 2-39 of the screen gives lines that exactly fill an
  EDIT line. A line longer than the array's columns stops `LOAD` (`line too long : L n`).
- **LORES screen**: after `LORES` or `CLS`, each cell contains attribute 16 (black paper), not
  a space. `GRAB` of an area never written to, then `SAVE`, gives `code 0-31: BSAVE`: fill
  the area with spaces first (`SPC`). Columns 0-1 contain attributes: start the `GRAB` at
  column 2. A character in reverse video (code + 128) goes through as it is.
- **Integer array**: `SAVE` writes the numbers of a line separated by a space (`DIM N(3,2)`
  gives two lines `0 0 0`); `BSAVE` writes each integer as two bytes, low then high (-5:
  `FB FF`).
- **Size on the disk**: always a multiple of 128 bytes (`BSAVE SCREEN`: 1,152). `BLOAD` only
  reads the size of the array; the rest is ignored.

Example: the text screen as a file readable and editable in EDIT, then read back.

    DIM T$(38,28)
    LORES
    FOR Y 0 27
      LOCATE 2 Y
      SPC 38             ; spaces, not attribute 16
    NEXT
    ; ... text drawn with LOCATE, ECHO, CHAR ...
    GRAB T$(0,0) 2 0 38 28
    SAVE T$ TITLE        ; TITLE.TXT: 28 lines of 38 characters + CR LF
    ; later, or in another program:
    LOAD T$ TITLE
    PASTE T$(0,0) 2 0 38 28

Colours (attributes, codes 0-31) do not go through `SAVE`: for a screen in colour, use
`BSAVE SCREEN` (the whole screen) or `BSAVE` of an array, touched up with HEX.

## 11. Errors

An error stops the program: back to the console, then `L n COMMAND : message`
(`L 3 LINE : value not in 0-255`). A translated program checks nothing while running (§ 12);
only the errors that are not the program's fault remain, without a line number: files
(`Error: disk full`...), `memory full` at a `DIM` of computed size (of constant size, it is
checked during translation). ESC does not stop it (§ 8). The messages are in English on `cpa-en.dsk`, in French on `cpa.dsk`
(so are those of GRXASM and of translated programs).

| Topic | Messages |
|---|---|
| Reading | `unknown command`, `parameters?`, `line over 126 chars`, `expression?`, `variable? (A, AB or A1)` |
| Values | `value not in 0-255`, `value out of range`, `division by zero`, `zero step` |
| Modes | `HIRES or SPLIT first`, `LORES first` |
| Blocks | `NEXT without loop`, `missing NEXT`, `block not closed`, `extra end of block`, `too many nested blocks`, `RETURN without CALL`, `SUB not found` |
| Arrays | `already dimensioned`, `array not dimensioned`, `index out of range`, `memory full`, `string too long`, `string in a calculation` |
| Sprites | `SPRITES first`, `SPOOL first`, `.SPR file?` (not a sprite `.SPR`, or malformed sprite), `no more characters for sprites` (empty pool); `value out of range`: slot, sprite rank, pool code, sprite off the screen |
| Files | `File not found` and `File too big` for the `.GRX`, `picture not found`, `disk full`, `directory full`, `read-only file`, `animation not found`, `animation too big`; data (§ 10): `line too long : L n`, `too many lines : L n`, `number? : L n`, `code 0-31: BSAVE` |
| Sound | `.SFX file?` (not a `.SFX`, or array too small); `value out of range`: voice, period, volume, shape, octave, note, sound rank |
| Bare Oric (GRXASM `/O`, § 12.1) | `not with /O`, `too many files (/O)`; `NAME.EXT missing: not included` (warning) |

An `ENDIF` forgotten after a true `IF` is not reported: the rest runs normally.

## 12. Translation into assembly (GRXASM)

    A>GRXASM PATTERNS
    PATTERNS.ASM written: ASM PATTERNS
    A>ASM PATTERNS
    A>PATTERNS

- Translation is done by `GRXASM.COM`, a separate program (the interpreter does not keep its
  code in memory). `GRAPHER NAME /A` starts it through CHAIN: the line becomes
  `GRXASM NAME /A ...`, 78 characters at most (`Line too long`). GRXASM must be on a
  drive where commands are searched for.
- Translation does the same analysis as the interpreter. Syntax and block errors are reported
  with the line, and `NAME.ASM` is then not written.
- The `.ASM` is readable: each line of the `.GRX` appears in it as a comment. Variables `V_A`
  to `V_Z` (in `GRX.INC`) and `V_PX`, `V_N1`... (reserved at the end of `NAME.ASM`, only those
  the program uses), labels `L3T`, `L3E`, `L3X` for blocks, `P_NAME` for subroutines, `B1`,
  `B2`... for `FOR` and `REPEAT` loops. To take little room on the disk, an instruction is
  preceded by a single space; labels and directives (`.byt`, `.word`, `*=`) are in column 1.
- Code produced, besides the constants computed:
  - a simple right operand (a number or a variable, with nothing binding more tightly after
    it: `K = 9`, `X - Y`, `N + 1`) goes straight into `g_et`, without going through the value
    stack; the operation is done the other way round (`<` becomes `>`, `X - 2` becomes
    `X + (-2)`, `X - Y` calls `g_rsub`). `/` and `%` always go through the stack;
  - the condition of an `IF` or a `WHILE` is translated into branches: a comparison is done
    inline on its operands where they are, without building a 0 or 1 or calling `g_cmp`
    (`IF L<8`: `lda V_L / cmp #$08 / lda V_L+1 / sbc #$00`, then the branch; `IF K = 5`:
    `lda V_K / eor #$05 / ora V_K+1`). In a chain of `|`, a true term goes straight to the
    body (label `L3B`); in a chain of `&` between comparisons, a false term leaves. Still
    computed as a value (`g_cmp`, `g_and`, `g_or`, Z flag): mixed `&` and `|`, a comparison
    in parentheses, an `&` with a term that is not a comparison (it works bit by bit:
    `IF A & 4`), a chain containing `RND` or `INKEY` (a skipped term would not call them),
    and a comparison outside a condition (`V = A < B`);
  - `FOR` with a constant step: the loop is inline, tested at the bottom, without `g_forok`
    or `g_forstep`. From 0-254 to 0-254 by steps of 1, constant bounds: a one-byte counter
    (`inc V_I / lda V_I / cmp #$0A`), if the body does not write the variable, does not
    pass its address and calls no subroutine. Otherwise 16 bits: `inc` or `dec` for a step
    of 1 or -1, an addition for the others, then a signed comparison with the limit
    (constant, or kept in `Bn` when computed). Constant start and limit are compared at
    translation. Computed step: `g_forok` and `g_forstep`;
  - `REPEAT` with a constant count: `dec Bn / beq` (1 to 255), 16 bits beyond; computed
    count: `g_rept`;
  - `V = V + 1` and `V = V - 1` (nothing else on the line) become `inc` and `dec`;
  - a constant whose two bytes are equal (`0`, `-1`, `257`) is loaded once.
- The constant parts of expressions are computed during translation (`120+8` gives `128`); a
  constant outside 0-255 is reported at once.
- `$1`-`$9` are replaced at translation time.
- **No checks at run time.** The interpreter is for debugging; the translated program goes
  straight to the point, under the programmer's responsibility (as in C). If a translated
  program misbehaves, run it again interpreted to find the error.
  - Checked during translation (with the line number): syntax and blocks, a constant outside
    0-255 (parameter or byte of a `$` array), a constant zero step, a division by a constant
    zero, the depth of expressions, the constant sizes of a `DIM` (`value out of range`
    outside 1-32767; `memory full` if the array exceeds 32,767 bytes, or if the fixed
    arrays go down below the program).
  - No longer checked at all: a computed parameter outside 0-255 (only its low byte counts), a
    column or a line off the screen, a LORES command outside LORES, indices and arrays, a
    string too long (cut at the capacity), a division by zero (the result is meaningless), a
    computed zero step (the loop never ends), a loop by steps of 1 or -1 taken to the end
    of the integers by a computed limit (32767, -32768) or by the body, which puts the
    variable there (it never ends: when interpreted, the overflow stops it; a constant
    limit at the end of the integers is handled), ESC (a key like any other, § 8).
  - A parameter that is a simple variable is read in one instruction (`lda V_L`, its low
    byte).
- An array must be declared by a `DIM` placed higher up in the file (translation reads the file
  in order).
- **Fixed-address arrays.** A `DIM` of constant sizes (`DIM X(8) G$(16,16)`), outside any
  block (no `IF`, loop or `SUB`), the first `DIM` of that array, is reserved when the program
  starts, before the first line: its address is known at translation time (`T_X` for `X()`,
  `C_G` for `G$()`, written at the end of `NAME.ASM`). Its elements are then read and written
  without going through the descriptor:
  - constant indices: a fixed address (`S(3)`: `lda T_S+6`); `A - S(3)` goes straight into
    the right operand, like a variable;
  - array of 256 bytes at most (128 integers), computed indices: the offset is put in Y
    (`lda T_X,y`); with two indices, a table of the start of each line (`TR_G`, a few bytes in
    the file) avoids the multiplication. `X(I)` or `G(I,J)` (constant indices or simple
    variables) also goes straight into the right operand;
  - larger array, computed indices: through the descriptor.

  The descriptor is written too (`LOAD`, `SAVE`, `FILL`, `SPRITES` and strings use it). A
  `DIM` of computed size, or inside a block, is still executed in its place. Measured example:
  8 "monsters" moved 50 times (arrays `X Y D E` of 8 integers, grid `G$(16,16)`): 3.2 times
  fewer instructions than through the descriptors, and a slightly smaller program.
- **Libraries.** GRXASM copies at the end of `NAME.ASM` only the routines the program needs
  (those it calls, and those they call), taken from `GRX.INC` and `HIRES.INC` always
  (`HIRES.INC` also holds the text screen: `h_init`, `h_text`, `PRINT`), plus `ARR.INC` if the
  program has arrays or strings (a `PRINT "..."` is enough), `FIL.INC` if it reads or writes data files (`SAVE`... `FOUND`),
  `SPR.INC` if it has sprites, `SND.INC` if it has sound and `ANIM.INC` if it animates (with `/O`: `ORIC.INC` too,
  § 12.1). The interpreter's checks are not there: the disk copies are stripped of them
  (§ 15). These files are looked for on the
  drive of the `.GRX`, then on the drives already read from A: to D: (system disk in A:,
  project in B:); otherwise: `GRX.INC missing (library)`. ASM then only
  needs `CPA.INC`, looked for the same way. **Precompiled libraries**: if `GRX.LIB` is found
  (looked for like the `.INC`s, before them), GRXASM opens no `.INC`: it reads the needs and
  names of the routines in `GRX.LIB`, chooses the same ones, and ends `NAME.ASM` with a single
  line `#lib "GRX.LIB",SSBB...` (libraries read, routines kept) instead of their lines. ASM
  takes the already assembled bytes of these routines from it and links them at that point:
  the `.COM` (the `.TAP` with `/O`) is the same, byte for byte. `GRX.LIB` (37 KB) holds the
  eight libraries; `NAME.ASM` becomes short (the program only), translating and assembling
  are two to five times faster depending on the size of the program (instructions run,
  measured in the simulated 6502: `MAP`, GRXASM 2.2 million instead of 5.9, ASM 3.7 instead
  of 8.9; a small test program, GRXASM 4 to 5 times fewer). Without `GRX.LIB`, everything
  goes through the `.INC`s as before; they stay on the same disks. Such a `NAME.ASM` no longer assembles with xa
  (which does not know `#lib`). For MAP, `NAME.ASM` is 46 KB: `/C` only leaves
  `NAME.COM` (8 KB). They are, with GRXASM, on the complete disk, the Assembler disk and the
  Animations disk (not on the Logo disk, which has no ASM).
- Size of a translated `.COM`: 1.2 KB for `SKETCH`, 1.7 KB for `DRAWING`, 1.9 KB for `PATTERNS`,
  3.6 KB for `SNAKE`, 5.5 KB for `PUZZLE`, 5.3 KB for `SPRITES` (removing the checks took 4
  to 15% off, taking the interpreter's checks out of the libraries up to 4% more, inline
  loops and conditions 15 to 27% of the program's part: 667 bytes for `PUZZLE`).
  `NAME.ASM` is longer (10 KB for `DRAWING`, 30 KB for `SPRITES`): the
  room is needed on the disk during translation. ASM takes less than a minute for
  `PATTERNS`.

- **Trimming on the PC** (`tools/grxopt.py INPUT.ASM OUTPUT.ASM`): removes the useless
  instructions from a complete `NAME.ASM` (translated without `GRX.LIB`), leaving GRXASM
  untouched; the output assembles with xa. Zero-page addresses of the libraries defined
  first (the program's accesses to `g_ev` and `g_et` go from 3 to 2 bytes), left operand
  of `/` and `%` put straight into `g_et` instead of the stack, direct copy instead of the
  detour through `g_ev` (`A = B`), multiplication by 2 or 4 by shifts, addition of a
  constant inline, jumps never executed, short branches when the target is in range,
  routines nothing calls any more. Gain measured on the test programs and the examples:
  2.3% of the bytes on average, 10% for `CLOCK` (4,485 to 4,033), 13% for a program made
  of conditions and calculations; execution time changes little (it is mostly spent in
  the libraries). `tools/test_grxopt.py` runs the original and the trimmed program in the
  simulated 6502 and compares display, memory and variables.

### 12.1 For a bare Oric (`/O`)

    A>GRXASM MAP /O
    MAP.ASM written: ASM MAP
    A>ASM MAP /E /T
    ...
    MAP.TAP $04F1-$2BCB : 9947 bytes

`GRXASM NAME /O` translates the program for an Oric without CP/A: `NAME.TAP`, a tape that
starts by itself, which any Oric (Atmos or Oric-1) loads with `CLOAD""`. The program takes
the whole machine: no CP/A, no BASIC, no ROM while it runs. Transport: `EXPORT NAME.TAP` to
the LOCI's USB key, tape mounted from the LOCI's menu; in Oricutron, `-t NAME.TAP`.

- **One command**: GRXASM chains `ASM NAME /E /T`, which writes `NAME.TAP` and erases
  `NAME.ASM` (an error leaves it). `NAME.ASM` carries the `.TAP` header itself; ASM's `/T`
  option only names the file written (`docs/en/manuel.md`, ASM).
- **Same translation** as without `/O`, same libraries; only the base changes: `ORIC.INC`,
  copied like the others (useful routines only, about 1.2 KB), instead of `CPA.INC`. It
  takes up CP/A's routines (keyboard, 50 Hz counter, console, return to text) and never
  calls the ROM: the same `.TAP` works under BASIC 1.0 and 1.1.
- **Memory**: the program starts at `$0503` (before running it, the ROM puts `$00` at
  `$0500-$0502`); arrays stay below `$9D60`, as under CP/A. Program and copied files must
  end before `$96C9`, to leave room for the tables that follow it; beyond that, ASM rejects
  the header's `.byt` line, which carries `O_PLACE`, and writes no `.TAP`.
- **Files**: `LOAD`, `BLOAD` (`SCREEN` included), `GLOAD` and `ANIM` read files **copied
  into the program**: GRXASM reads them from the disk during translation (the drive
  written, otherwise the current drive; default type as at run time: `TXT`, `DAT`, `SCR`,
  `HIR`, `ANI`). A missing file is reported (`NAME.EXT missing: not included`); at run
  time, `FOUND` is then 0, and `GLOAD` or `ANIM` stop on their error. A file read takes its
  room twice: in the program, then in the array or picture where it is read (a 12 KB
  animation takes 24). 16 files at most (`too many files (/O)`), 32 KB each.
- **Refused during translation** (`not with /O`): sound (§ 8.1), `RUN`, `SPLIT`, `SAVE`, `BSAVE`, `GSAVE`, and
  `GLOAD` of an `.IMG` picture (the SPLIT format): a bare Oric has neither a console below
  the picture nor a disk to write to.
- **Console**: in text mode (at start, and after `TEXT`), 27 lines (lines 1 to 27, columns 2
  to 39, black paper, white ink) receive `PRINT`, `ECHO`, `INPUT` and error messages
  (`Error: memory full`). Keyboard as under CP/A: capitals at start (CTRL-T switches them,
  in the console only), repeat after half a second, arrows and CTRL; FUNCT does nothing. A
  number refused by `INPUT` gives a beep.
- **End**: `END`, or the end of the text, restarts the Oric (the ROM, as at power-on). If
  the console has text (a final `PRINT`, an error message), a key is awaited first;
  otherwise (HIRES, LORES) the restart is immediate. The RESET button restarts too. No
  return to BASIC.
- **Examples**: `build/tap/` holds `MAP.TAP`, `SNAKE.TAP` and `ROAD.TAP`, and their French
  twins `CARTE.TAP`, `SERPENT.TAP` and `DEFILE.TAP` (4.5 to 10 KB), rebuilt and tried
  under BASIC 1.1 by `tools/test_oric.sh`.

## 13. Memory, speed, limits

- **Memory** (interpreted): GRAPHER.COM (20,870 bytes) at `$0500`, then the tables of
  `hires.inc`, the buffers and the variables. The text of the `.GRX` comes next and ends at
  `$9D60` at the latest. Arrays are reserved below `$9D60`, downwards, as far as the end of
  the text. An animation or a `.HIZ` picture is loaded after the text, never covering the
  arrays. The array descriptors take `$9D60-$9EFF`. `SPRITES n` reserves, below the arrays, 5
  bytes per slot and 192 bytes for the two pools, the first `HSHOW` 128 bytes per slot;
  `TILESET`, (wid × hgt + 1) pages (§ 7.3).
  The free area for the text, the arrays and an animation is about 13.6 KB (text from
  `$66EF`): `SHIP.ANI` (12.5 KB) plays there, not `CUBE.ANI` or `BALL.ANI` (18 and
  21 KB), which need translation.
- **Memory** (translated): the program at `$0500` (`$0503` for a bare Oric, § 12.1), then
  the tables of `hires.inc`. Arrays are reserved below `$9D60` as when interpreted: fixed
  arrays (§ 12) at start, in the order of the `DIM`s, then the others at their `DIM`.
- **Sizes of a translated program** (measured on the thirteen examples, `files/*.grx`; the
  program's part separated from the libraries'):

  | | Per byte of `.GRX` | Per line of `.GRX` | MAP (104 lines, 2.1 KB) |
  |---|---:|---:|---:|
  | `NAME.ASM`, program | 5.1 to 5.7 bytes | ~7 lines, ~95 bytes | 11.8 KB |
  | `NAME.ASM`, libraries | — | — | 29.5 KB |
  | `NAME.COM`, program | 0.95 to 1.05 bytes | ~16 bytes | 2.1 KB |
  | `NAME.COM`, libraries | — | — | 5.3 KB |

  (The most common values; extremes: 0.4 bytes of `.COM` per byte of `.GRX` for a heavily
  commented program, 1.5 for `PUZZLE`.) The compiled program is thus roughly the `.GRX` in clear, plus the
  library routines it
  uses: 0.8 KB (SKETCH) to 5.3 KB (MAP) in the examples. The intermediate `.ASM` is about
  5.5 times the `.GRX`, plus the text of the copied routines (5 to 32 KB; the eight libraries
  are 80 KB on the disk, no program takes them all). A `.GRX` does not exceed ~13.5 KB
  interpreted (text and arrays together) nor ~16.3 KB for GRXASM (text from `$5BDE` to
  `$9CE0`). Worst case for a 16.7 KB `.GRX`: a 125 to 160 KB `.ASM` and a ~25 KB `.COM`, both
  present during assembly, so ~185 KB on the project disk (658 KB); `/C` then leaves only
  the `.COM`. The limit that matters is memory: the `.COM` and its arrays fit between
  `$0500` and `$9D60` (~38 KB); 25 KB of code leave ~13 KB of arrays.
- **Speed**: 150 to a few hundred lines per second interpreted (a sky of 400 stars,
  `PLOT 1+RND(238) 1+RND(198)`: 5 s; translated: 0.6 s). A sprite of 1 × 2 cells moved with
  `SSHOW`: 2.3 ms in a translated program (about 1.1 ms per cell: removal then display). The
  knight of `DUN.SPR` (4 × 3 cells, 96 bytes) moved with `HSHOW`: about 9,000 instructions,
  ~25 to 30 ms (1.5 frames). An
  area of 38 × 26 cells (translated program, measured in the simulated 6502, estimated in
  cycles): `PASTE` or `SCROLV`, about 20 ms (one frame); `TMAP`, 35 to 55 ms depending on
  the tile size (§ 7.3); `SCROLH`, `ROTH`, about 40 ms (each
  line goes through a buffer); `ROTV n`: n passes of one line, in the shorter direction. In
  the picture, count 8,000 bytes for the whole HIRES screen: about 150 ms. Without run-time
  checks (§ 12), a loop of 1,000 `RND` and `CHAR` runs 2.2 times faster than with them, and
  1,064 `LOCATE` and `CHAR` 1.65 times (simulated 6502, in instructions).
- **Limits**: integers only, variables of one or two letters (arrays and strings: one
  letter), two dimensions at most, no string concatenation or conversion.

### 13.1 Compacting a program: GRXPACK

When interpreted, the whole text of the `.GRX` is in memory, comments, blank lines and
indentation included, and each line run is first copied in full, comment included.
`GRXPACK` writes a copy of the program without what is not needed to run it; the commented
source remains the working file. A translated program gains nothing (the `.COM` holds
neither comments nor spaces): GRXPACK is for the programs that stay interpreted, those
that take parameters `$1`-`$9` for instance.

| Command | Effect |
|---|---|
| `GRXPACK SOURCE DEST` | writes `DEST.GRX` (optional drive, type `.GRX` by default), the compact program of `SOURCE.GRX`; `DEST` is required and must be another file (`DEST must be another file`); an old `DEST.GRX` is replaced |
| `GRXPACK SOURCE /L n` | shows the line of `SOURCE.GRX` that gave line `n` of the compact program: its number, then its text |

- **Removed**: comments; lines that are blank or only a comment; indentation; spaces at
  the end of a line and those that follow another one; in a calculation where GRAPHER
  ignores them (the whole line for an assignment, `LET`, `IF`, `WHILE`, `PRINT` and
  `PRINTV`; elsewhere, between parentheses), the spaces next to an operator, a comma or
  the inside of a parenthesis, except against a quotation mark: `X = A + B ; sum` becomes
  `X=A+B`, `LINE X 0 (239 - X) 199` becomes `LINE X 0 (239-X) 199`.
- **Kept as is**: the text between quotation marks; that of `ECHO`, `ECHOV` and `GTEXT`
  (a `;` there is text, and so are the trailing spaces; after `ECHO "text"`, what follows
  the closing quotation mark is removed, GRAPHER does not read it); the final `;` of
  `PRINT` (`PRINT X ;; stays` becomes `PRINT X ;`); the spaces that separate parameters;
  the case of letters; the line ends (CR, LF or CR LF, as in the source). Nothing is
  renamed or moved.
- **Line numbers**: an error from GRAPHER or GRXASM (`L 37 PLOT : ...`, § 11) counts the
  lines of the file being run. For a compact program, `GRXPACK SOURCE /L 37` gives the
  line of the source (`Line 37 : line 52 of the source`, then its text), as long as the
  source has not changed since it was compacted; beyond the last line:
  `No line with that number`.
- **Summary** displayed: `Read  : 104 lines, 2214 bytes`, `Wrote : 96 lines, 1104 bytes`
  (MAP). The thirteen examples provided lose 45 % of their text (20 % for PUZZLE, 70 % for
  ROTSCROL). Speed when interpreted (simulated 6502, in instructions): a loop of 200 turns
  with a comment on every line runs 1.7 times faster; a program with few comments gains 5
  to 10 %.
- **Limits**: a line of more than 255 characters stops everything (`Line too long : n`,
  nothing is written; GRAPHER already refuses more than 126). The file is read and written
  record by record: its size is not limited by memory. The result is written to
  `DEST.$$$`, renamed at the end: disk full, nothing is written
  (`Disk full : nothing written`); `DEST.GRX` read-only, the result stays in `DEST.$$$`.
- `tools/grxpack.py` does the same work on the PC (`grxpack.py SOURCE.GRX DEST.GRX`,
  `grxpack.py SOURCE.GRX -l n`).

## 14. Examples provided

| File | Contents |
|---|---|
| `DRAWING.GRX` | SPLIT mode, with a parameter |
| `TITLE.GRX` | title screen coloured with attributes (HIRES) |
| `PATTERNS.GRX` | fan, circles, starry sky: loops, random numbers, subroutine |
| `SKETCH.GRX` | etch-a-sketch: the arrows draw, SPACE clears, Q ends (`INKEY`) |
| `ARROWS.GRX` | LORES: an `@` moved with the arrows inside a frame, `SCRN` for the walls |
| `SNAKE.GRX` | LORES: snake (body in two ring arrays, `SCRN` for collisions) |
| `SCORES.GRX` | high scores: `INPUT` of the name, sorting, title coloured by an attribute at the start of the string; the best five kept in `HOFN.TXT` and `HOFS.TXT` (`LOAD`, `SAVE`, `FOUND`) |
| `SPRITES.GRX` | LORES: a little man led with the arrows (two walking frames) and a bouncing ball, on two-colour scenery; sprites from `HERO.SPR` |
| `MAP.GRX` | LORES: an island of 64 × 32 tiles of 2 × 2 (128 × 64 characters) drawn at random in `T$` (lakes, trees, mountains, walls), written in plain text (`TILESET` with `K$`), seen through a 38 × 26 window centred on the player (`TMAP`; outside the island, tile 0: the sea); drawings from `TILES.SPR` in the secondary set (`TFONT ... ALT`); you walk only on grass (`TILE`); arrows (`INKEY`, redraw only after a step, subroutine `CALC`), Q: end |
| `ROAD.GRX` | LORES: a road scrolling downwards (`SCROLV`, then the new line at the top); left and right arrows, `INKEY` |
| `ANIMS.GRX` | animations (Animations disk) |
| `ROTSCROL.GRX` | LOAD, PASTE, SCROLV/H, ROTV/H demo |
| `PUZZLE.GRX` | FILL, PASTE, ROTV/H local. Put the colors back to their initial location |

## 15. Implementation

| File | Role |
|---|---|
| `progs/grapher.s` | interpreter (`GRAPHER.COM`); `/A`: CHAIN to GRXASM |
| `progs/grxasm.s` | translator (`GRXASM.COM`) |
| `progs/grxpack.s` | compactor (`GRXPACK.COM`, § 13.1): one line at a time, from the record read to the record written; it only knows the words whose line reads differently (`ECHO`, `ECHOV`, `GTEXT`, `PRINT`, `PRINTV`, `IF`, `WHILE`, `LET`); twin on the PC: `tools/grxpack.py` |
| `progs/grxd_inc.s`, `progs/grxc_inc.s` | shared by both: constants and zero page; reading the `.GRX` and its lines, parameters, table of command names (the frequent ones first), parsing of names, numbers and functions, constant folding, subroutines, errors. Each program has its own `cadr` table of command addresses, in the order of the name table, and its own assignments (`x_asg`, `x_aasg`), `ANIM` (`an_val`, `an_none`), `ndim_s`, `to_text`, `o_drop` and buffers |
| `progs/grx.inc` (`GRX.INC`) | run-time library of translated programs |
| `progs/msg/fr/`, `progs/msg/en/` | messages, same labels in both languages: `grapher.msg`, `grxasm.msg` (and the comments of the `.ASM` it writes), `grxc.msg` (shared), one per library (`grx.msg`, `arr.msg`, `fil.msg`, `spr.msg`, `anim.msg`). GRAPHER, GRXASM and VOIR include them separately (ASM has only one level of inclusion); in the library, a `;#msg name.msg` line marks their place, and `tools/strip_inc.py` copies them there in the language of the disk (`build/src`, `build/src-en`). `g_m_el`: length of the error prefix of `GRX.INC`, which `FIL.INC` skips |
| `progs/arr.inc` (`ARR.INC`) | arrays and strings, shared by both (`r_chk`: checks when interpreted); descriptors at `$9D60`; screen rectangles (`r_blit`, `r_scrl`, `r_sdef`, `r_rows`) |
| `progs/hires.inc` (`HIRES.INC`) | screen: drawing, LORES (`h_lores`, `h_loc`, `h_chr`...), vertical writing (`h_lvon`, `h_lvoff`), pictures; `h_buf`: 40 free bytes after its tables (buffer of `r_scrl`) |
| `progs/anim.inc` (`ANIM.INC`) | `.ANI` animations; the `ANIM` of translated programs (`a_grx`) is in `GRX.INC`, so that it costs nothing to the interpreter or to VOIR |
| `progs/spr.inc` (`SPR.INC`) | sprites (`s_res`, `s_pool`, `s_show`, `s_hide`; in the picture: `s_hshow`) and tiles (`t_set`, `t_map`, `t_get`, `t_font`; `g_tmap` of `GRX.INC` for translated programs), shared by both; uses `arr.inc` (descriptors, room below the arrays) and `hz_tad`, `h_ylo`, `h_yhi`, `h_lines` (`hires.inc`); asks the program for the byte `s_hst` |
| `progs/snd.inc` (`SND.INC`) | sound (`sn_snd`, `sn_nse`, `sn_env`, `sn_sfx`, `sn_stop`, `sn_act`, `sn_note`), shared by both, on top of the player `progs/snd_inc.s`; uses `arr.inc` (`rz_desc`) and `g_sp`. `sn_on`, at the first sound, hooks the player to the IRQ and replaces the return address to the system, at the top of the stack, with `sn_bye`, which unhooks it: a program without sound carries nothing. `SOUND` and `NOISE` write a step into the buffer of their voice; held: a looping step. Tests: `son*.grx`, `e_son*.grx` (AY registers recorded by `run_com.py`, `SON=1`) |
| `progs/fil.inc` (`FIL.INC`) | data files (`SAVE`... `FOUND`), shared by both; records in `DEF_DMA`; asks the program for its FCB (`f_fcb`), number writing (`f_fmt`, `f_nbuf`) and two messages |
| `progs/oric.inc` (`ORIC.INC`) | base of programs translated for a bare Oric (`/O`), instead of `CPA.INC`: taking over the machine (`o_init`), interrupt (`o_irq`), keyboard (`o_kscan`), reduced BDOS (`BDOS`, `o_ftab`), console (`o_con`, `o_rdl`), copied files (`o_open`, `o_read`), return to text (`o_text`), beep (`o_snd`), end (`o_end`, `o_nmi`) |

Buffers (file names, parameters, words...) come after the end of the program, set to 0 at
start: they are not in the file.

**Variables**: `getvar` (a statement: `FOR`, `GET`, `INPUT`, assignment) and `kw_var` (in an
expression, after `parse_id`) return the first letter in `vix` (0-25) and the second
character in `vc` (0: none, 1-26: letter, 27-36: digit); `IF` is refused (`not_if`). The
interpreter stores the 962 variables in a `vars` table of 1,924 bytes (between `lbuf` and the
text, set to 0 at start): `vaddr` computes `vars + 2 * (26 * vc + vix)`, with no search, so as
fast as with one letter; a `FOR` loop keeps the address of its variable (`cs_v`, `cs_vh`). The
translator writes `V_` then the name (`o_sym`); it notes the two-character variables it meets
(`kvu`: 5 bytes per letter, one bit per second character) and reserves them at the end of
`NAME.ASM` (`o_vars`, `.word 0`). A `Bn` loop block is 6 bytes: limit, step, then the address
of the variable, written on entering the `FOR`; `g_forok` and `g_forstep` read it there. Loops
have their own number (`knb`, `k_newloop`, kept in `cs_bl`/`cs_bh`), distinct from that of
blocks (`kn`, labels `L`): only `REPEAT` and a `FOR` with a computed limit or step have a
`Bn`.

**Inline loops** (GRXASM): `k_for` keeps in the control stack the variable (`cs_fv`,
`cs_fc`), the limit (`cs_pl`, `cs_ph`), the step (`cs_sl`, `cs_sh`) and the form (`cs_v`: 0
through the routines, 1 constant limit, 2 one-byte counter, 3 limit in `Bn`, 4 constant
limit at the end of the integers, where the addition keeps its overflow test); `k_next`
writes the step and the test. `o_ins_sym` reports to `f_dirty` any write to a variable
(`sta`, `inc`, `dec`) and any use of its address (`lda #<`), `k_call` any call (`f_dall`):
a loop in progress on that variable goes back from 2 to 1. The lines are written by `o_q`
on two operands `qa` and `qb` (kind in `qd`: `g_ev`, `g_et`, variable, constant, `Bn`);
`o_scmp` writes a signed comparison, `o_br5` a branch over a `jmp`.

**Translated conditions** (`k_cond`, for `IF` and `WHILE`): `kc_scan` reads the line and
picks branches (one term, a chain of `|`, a chain of `&` between comparisons) or the
computation of a value (`k_lexpr`, then `o_skipz`). `k_cterm` translates a term: a lone
variable on the left of a comparison is not loaded (`kv_rel`), a constant stays a constant,
the rest goes through `g_ev` (and `g_et`, or the stack, as in `k_apply`); `o_cmpq` writes
the comparison and returns in `kbt` the branch taken when it is true.

**Translated expressions**: the left side of an operation stays a constant (`vs_f` = 1), goes
through `g_push` (`vs_f` = 0), or stays in `g_ev` when `k_simple` sees, reading the rest of
the line, that the right side is a number or a variable with no stronger operator behind it
(`vs_f` = 2): `kdst` then sends the variable into `g_et` (`ld_var`), and `k_apply` (`lreg`)
puts the constant there, then picks the reversed operation (`cswp` for comparisons, `"r"` for
`g_rsub`). `kz` is 1 right after a `jsr g_cmp`, `g_and` or `g_or`; any other instruction
resets it to 0 (`o_tab`); `o_skipz` then only writes `bne *+5` / `jmp`. `k_incdec` recognises
`V = V + 1` and `V = V - 1`.

**Copied libraries** (GRXASM): `build.sh` passes the disk's stripped copies
(`tools/strip_inc.py`) through `tools/mark_inc.py`, which cuts the eight libraries of translated
programs into routines (from a label in column 0, outside a `.( .)` block, to the next one),
numbers them in sequence in the order of `NAME.ASM` (GRX, ARR, FIL, SPR, ANIM, SND, ORIC, HIRES) and
writes comment lines: `;@#NNN` (the file's first routine is NNN+1), `;@DDDEEE` before each
routine (the routines it needs: what its instructions and data name, and the next one if it
ends neither with `rts`, nor `jmp`, nor data; `;@*`: always kept, `g_init` and `o_init`), `;@+DDD`
(continued), `;@=NNN` (lines of another routine: a constant equal to a label, such as
`a_fail = g_stop`, is a name of that routine; `000`: always copied). During translation, `oc`
records the names written that start with a lower-case letter and contain `_` (`kcapt`, list
`kroot`). At the end, `kl_libs` reads the useful libraries a first time (`kl_run` 0): a routine
whose label, or a constant equal to it, is a recorded name is kept (`KMK`, one mark per
number), and each need gives an edge (`KEDG`, 4 bytes); `kl_clos` walks the edges until
nothing changes; the second read (`kl_run` 1) copies the lines of the kept routines. These
tables take the place of the `.GRX` text, no longer needed. `tools/test_inc.sh` checks that the
marked copies assemble like the originals and that each translated program assembles, with
and without `/O` (a forgotten routine gives an undefined label); `test_grapher.sh` translates
with them. Three annotations of the sources, which `strip_inc.py` keeps and `mark_inc.py`
reads then removes:

- `;[` ... `;]` (`ARR.INC`): the interpreter's checks (`lda r_chk` and what it controls, up
  to the error message). The lines between the two are removed from the marked copies, so
  never copied: a translated program checks nothing, and these lines were dead code, with
  their messages (221 bytes less for `PUZZLE`, 125 for `SNAKE`). A line that follows a
  fragment must stay right without it (`r_fill`: `bne qa` after `cmp #2`).
- `;>a b` (`ORIC.INC`): routine `a`, of another library, needs `b`; it calls `BDOS` with
  the number of a function that `b` handles (`;>rz_get o_rdl`: `INPUT` in the console;
  `;>h_load o_open o_read`).
- `;&name` ... `;&` (`ORIC.INC`): the lines belong to routine `name`, without being a need
  of the routine they are in: the entries of the table `o_ftab` (function, address) are only
  copied with their routine.

**Precompiled libraries** (`GRX.LIB`): `tools/mk_lib.py` (run by `build.sh` after
`mark_inc.py`, in `build/src` and `build/src-en`) assembles the eight marked libraries, in
the order and with the lines GRXASM would copy, with an assembler of ASM's subset that keeps
for each byte the expression it comes from. The lines are grouped into fragments
(consecutive lines of the same routine of the same library; routine 0: the lines always
copied); a byte that depends on a label becomes a relocation (word, low byte, high byte,
relative branch; to a fragment + offset, or to an external name). The constants of
`CPA.INC` are copied as numbers, except those `ORIC.INC` defines otherwise (`BDOS`,
`B_CONIN`, `B_CONST`: labels with `/O`), and `O_FILES`, written by GRXASM: these names are
looked up at link time. The tool assembles twice (CP/A with `CPA.INC`, `/O` with `ORIC.INC`)
and refuses code that differs between the two outside `ORIC.INC`; with `--verifie` it checks
that linking all the routines gives xa's bytes in both cases. Format (at the top of
`tools/mk_lib.py`): GRXASM's directory (first routine and count per library, then each
routine's flag and needs), fragment table (library, routine, size), external names, global
symbols (name, flags including "routine name", routine, value or fragment + offset), then
each fragment's code (runs of plain bytes and relocations). GRXASM (`kb_lib`, before
`kl_run`) reads the directory and the symbols: it marks the "always" routines and those
whose name was recorded, adds the edges, closes (`kl_clos`), then writes the `#lib` line. ASM
(`lib_dir`) skips the directory; in pass 1 it computes the address of each kept fragment (a
2-byte table per fragment, taken below `outlim`) and defines the symbols of the kept
routines; in pass 2 it resolves the external names, checks the symbols (phase error
otherwise) and writes the relocated bytes. A relocation to a fragment not kept gives
"Unknown symbol", a truncated file or one of another format "Bad library".
`tools/test_lib.sh` translates every program of `tools/grapher_tests` and every example,
with and without `/O`, through the `.INC`s (assembled by xa) and through `GRX.LIB`
(assembled by ASM.COM), and compares the bytes.

**Two dimensions**: the program writes (column, line); `ARR.INC` keeps in memory and in the
descriptor the order (lines, columns): `r_dim2` and `r_ea2` (hence `r_get2`) swap `r_i` and
`r_j` on entry, and the translators pass the indices in the order of the text. Only GRXASM
deals with it, for fixed arrays: the table of lines `TR_S` is indexed by the second index,
and the first one is added to it (`kf_ix`); when both are calculated, the column waits on the
6502 stack, then in `g_et`. `tools/grx_colig.py` moves a `.GRX` written in the old order
(line, column) to the new one.

**Fixed arrays** (GRXASM): `kf_new` checks the constant sizes of a `DIM` (1 to 32767, bytes
of the array, room below `$9D60` down to `$0500`), decides that an array is fixed and computes
its address as `r_dim` will (`kftop` follows `r_top`, from `$9D60`); nothing is written at the
`DIM` line. The header of `NAME.ASM` calls `G_INIT`: without a fixed array, `G_INIT = g_init`
(written after `HIRES.INC`); otherwise a routine (`kf_init`) that calls `g_init`, corrects
`g_sp` (two `inc`: the start-up stack), then does the `r_dim1` / `r_dim2` of the fixed arrays
from the highest to the lowest, that is in the order of the `DIM`s. Then come the tables of
the lines used (`TR_G .byt`) and the addresses (`T_G = $9D38`). `kf_*` slots: 0-25 integers,
26-51 `$` arrays; an array is small (`kf_sm`) if it is 256 bytes at most. An access (`kf_get`,
`kf_put`) reads its indices through `kf_ix`: each one is computed (`g_ev`), a simple variable
(read later, without code; small array only) or a constant (`kcl`); the result is a fixed
address (`kfm` = 0, `kfo`), an offset in A (1) or to be loaded into Y from the operand (3,
bytes), or the descriptor (2). The destination `ksym` = 3 writes `T_S+kfo` then `,y` (`kyx`),
which lets `ld_var` and `o_st16` be reused. An assignment keeps the offset on the 6502 stack
(`pha` / `pla`) only if the value needs a calculation (`kf_look`); an integer received from a
variable is copied directly (`kf_cpv`). `kf_get` keeps its state (`kfst`, `KFN` bytes) on the
stack: an index can read another fixed array. `ks_arr` extends `k_simple` to elements with
constant indices, or with simple variables in a small integer array. Tests: `fix.grx`,
`e_fix.grx`.

**Checks**: a translated program makes none (§ 12). GRXASM writes `lda g_ev` (or `lda V_x`
for a single variable: `kv_one`) where it used to write `jsr g_byte`, calls `h_loc`, `h_chr`,
`h_ltab`, `h_lvon`, `r_scrl` directly, and no longer writes `jsr g_brk` at each `NEXT`.
`GRX.INC` no longer has `g_byte`, `g_needlo`, `g_chk`, `g_brk`, nor the tests of `g_push`,
`g_sdiv`, `g_forok`, `g_scrn`. In `arr.inc`, `r_chk` (0 when translated) also controls the
0-255 range of `r_stb` and `r_fill`, and `r_copy` cuts a string that is too long instead of
stopping. `k_apply` refuses a division by a constant zero; the depth of expressions is bounded
during translation (`NVS`), like the value stack of `GRX.INC` (24).

**Random numbers**: 32-bit xorshift (`x ^= x << 8`, `x ^= x >> 9`, `x ^= x << 23`), of period
2³² − 1. The shifts were chosen among those that give this period so as to work by bytes: byte
copies and a single one-bit shift (63 bytes, no loop). `RND(n)` takes one step, then
returns (high word × n) / 65,536 (a 16-step multiplication): the high-order bits, without the
bias of a division remainder, whatever n (up to 32,767). Seed: the 50 Hz counter, completed
with `$5A` `$A5` (never zero), then 4 steps, without which two runs one tick apart start with
close values. The interpreter (`rand`, `f_rnd`) draws the seed at start; `GRX.INC` (`g_rnd`)
at the first `RND`, so that a program without `RND` does not carry the generator. A 16-bit
generator (seed × 5 + 13849, for example) ties each draw to the previous one: coordinates
drawn in pairs line up in bands; no 16-bit generator holds in three dimensions. Tests:
`rnd.grx` (values, bounds), `rnd2.grx` (pairs of draws: 64 cells all filled), `rnd3.grx`
(n ≥ 256: `RND(20000)` as often below 10,000 as above), `e_div0.grx`.

**Rectangles** (`arr.inc`): they are in `ARR.INC` rather than in `HIRES.INC`, which other
programs include (VOIR) without using them; a translated program that scrolls therefore
includes `ARR.INC`, of which GRXASM copies only the useful routines.

- `rz_ra`: address of the start of a line at column `h_x1` (LORES: `hz_rows`; picture:
  `h_ylo`, `h_yhi`). `rz_mv` copies `rz_bn` bytes from `hp` to `hq` (`lda (hp),y` /
  `sta (hq),y`, about 18 cycles per byte); `rz_fl` fills.
- `r_blit` (`PASTE`, `GRAB`): one screen line per array line; memory moves on by `r_bst`
  bytes (size 2 of the array, read in its descriptor), the screen by one line. The interpreter
  checks the opposite corner with `r_ea2` before copying; the indices are kept in `flim` and
  `fstep` (`FOR` temporaries) while the four other parameters are computed. Translated, the
  two indices go through the value stack (`g_push`), then `g_paste` or `g_grab` takes them
  back.
- `r_scrl`: `|n|` brought back to the size (modulo for a rotation). In width, each line goes
  through `h_buf`, then comes back shifted in two pieces (the rest, then the k freed cells:
  `r_sf`, or the start of the buffer for a rotation). In height, whole lines are copied in the
  right order (bottom to top to go down); a rotation does k passes of one line, k brought down
  to at most half the height by changing direction, the line that goes out passing through
  `h_buf`.
- `r_sdef` sets the rectangle of the whole screen and the default byte; the parameters given
  then replace them (interpreted and translated do the same).
- `PRINTV`, `ECHOV`, `SPCV`: `h_lv` (`h_lvon` / `h_lvoff`) only changes the cursor's advance
  in `h_lput` and the direction of `h_lnl`; GRXASM wraps the translation of `PRINT`, `ECHO` or
  `SPC` in `jsr g_vlon` and `jsr h_lvoff`.
- Tests: `lo_rect.grx` (LORES: rectangles, signs, byte, rotations, vertical writing, `PASTE`,
  `GRAB`), `rect.grx` (picture, through `POINT`), `e_rect*.grx` (errors).

Zero page: `$10-$5C` for GRAPHER and GRXASM, plus `$5E-$61` (GRAPHER: random seed; GRXASM:
pointers), `$5D` and `$62` (GRXASM: `/O`, sound), `$10-$2C` for `GRX.INC`, `$B0-$BF` for `spr.inc`, `$C0-$C7`
for `hires.inc`, `$C8-$CF` for `arr.inc`, `$D0-$DF` for `fil.inc`, `$E0-$EF` and `$FA` for
`oric.inc`.

**Bare Oric** (`/O`, GRXASM and `oric.inc`):

- GRXASM: `cmode` 3 (`get_params`, shared with GRAPHER, which passes `/O` through CHAIN),
  `korc` = 1. `ko_head` writes the `.TAP` header (sync, `$24`, code, auto-start, end
  `h_end - 1`, start `$0503`, name) as `.byt` just before `$0503` (`*=` computed from the
  length of the name), then `jsr o_init` and `jsr G_INIT`; no `#include "CPA.INC"`. `ko_no`
  refuses `SPLIT`, writes and `.IMG`; `ko_add` notes each file read (default type put into
  `ifcb`, hence also into the name written after the call), once per name (16 at most,
  `kof`); `ko_files` writes `O_FILES` before the libraries: for each file, its name
  (8 + 3), its number of records (function 35), then its records as `.byt` (16 bytes per
  line), finally a 0. `ORIC.INC` is the sixth library read by `kl_libs` (flag `korc`),
  before `HIRES.INC` (its tables follow `h_end`). The CHAIN is `ASM NAME /E /T`.
- `o_init`: stack emptied (the program will come back into `o_end`), a `JMP` to `o_irq`
  and `o_nmi` where the ROM vectors point (`$FFFE`, `$FFFA`: `$0244` and `$0247` on the
  Atmos, `$0228` and `$022B` on the Oric-1), the VIA and the AY as CP/A's `hw_init`, T1 at
  one frame, text screen cleared, attribute `$1A` at `$BFDF`. Public variables at CP/A's
  addresses (`SYS_TICKS` `$021B`, `KB_HELD` `$0217`, `SCR_PROG` `$020E`...), internal ones at
  `$0215-$023F` (away from the Oric-1 vectors), default DMA at `$0480`.
- `BDOS` handles functions 2 (`o_con`), 115 (`o_gfx`), 26 and 16 itself; the others go
  through `o_ftab` (function, address - 1), each entry of which belongs to its routine
  (`;&`): a program without `INPUT` in the console does not carry `o_rdl`.
- `o_open` looks for the name (8 + 3 characters, drive ignored) in `O_FILES` and puts into
  the FCB the address of the data (bytes 16-17) and the records left (18); `o_read` copies
  128 bytes to the DMA. `o_gfx`: operation 11 (mode) returns 0, operation 10 (mode) calls
  `o_text`: font copied back from `h_fnt` (`h_init`'s copy, at start), console cleared,
  `$1A` at `$BFDF` last, then two clock ticks so that the video chip has read it (otherwise
  it would stay in HIRES).
- `o_end`: if `o_used` (a character shown since the last clear), a key; then `o_nmi`: VIA
  interrupts off, sound off, `$1A` at `$BFDF`, `JMP ($FFFC)`. A `BRK` leads there too
  (`o_irq`).
- Tests: `tools/test_oric.sh` (refusals, missing file, ASM `/T` against xa, then under BASIC
  1.1 in Oricutron: `tools/oric_tests/o_cons.grx` and the six examples); `tools/test_inc.sh`
  assembles GRAPHER's tests translated with `/O`; `e_dim0.grx`, `e_mem.grx`, `e_mem2.grx`
  (`DIM` sizes).

**Sprites** (`spr.inc`):

- One **pool** per character set: the programmer's array is used as a stack (the first `top`
  elements are the free codes; take: `top - 1` then read; give back: write then `top + 1`; the
  order of the codes changes, which does not matter), its top, its size (96 at most), and
  `SOUS`: 96 bytes, for each code from 32 to 127 the scenery byte hidden by the character that
  carries this code (0: free code). The two `SOUS` and the slots are reserved by `SPRITES`,
  below the arrays.
- A **slot**: 5 bytes, pool + 1 (0: free), column, line, width, height. The sprite's rank is
  not kept: `SHIDE` only needs the rectangle; the codes taken are read on the screen, what
  they hide in `SOUS`.
- `SSHOW`: removes the slot's old sprite; walks the file up to sprite n (size of each sprite in
  its header); when interpreted, checks the file and the screen, then counts the codes to take
  before drawing anything (nothing is half-placed); for each cell: attribute → nothing; code
  already taken in this pool (`SOUS` not zero) → draw over it; otherwise a code is taken from
  the pool, `SOUS` receives the scenery byte. The character is drawn
  (`(scenery AND NOT silhouette) OR drawing`, 8 lines) before being shown; bit 7 (reverse
  video) of the scenery is kept. Translated, an empty pool leaves the cell without a sprite.
- `SHIDE`: for each cell of the rectangle, if its code has a non-zero `SOUS`: the scenery comes
  back, `SOUS` at 0, the code goes back to the pool.
- **In the picture** (`s_hshow`): the slot holds `$80` instead of pool + 1, and its height
  in dot lines. The scenery buffers (128 bytes per slot: 4 columns × 32 lines at most) are
  reserved below the arrays at the first `HSHOW`. `hz_each` walks the rectangle line by line
  (address from `h_ylo` / `h_yhi` of `hires.inc`): to show, the screen byte goes to the
  buffer then receives `(scenery AND NOT silhouette) OR drawing` (nothing if it is an
  attribute, `(byte AND $60) = 0`); to remove, the buffer comes back as is. `sz_off`
  (removal shared by `SHIDE`, `HHIDE`, `SSHOW` and `HSHOW`) chooses from the first byte of
  the slot.
- **Line history**: `SPOOL ... ALT` sets `s_hst` to 1; when giving the console back (`to_text`
  in GRAPHER, `g_totext` in `GRX.INC`), the program then empties the history (`$BA80`),
  covered by the drawings of the secondary set. The system has nothing to do with it (no
  resident byte); after a crash or CTRL-C, the history may keep meaningless lines, with no
  other effect.
- Tests: `lo_spr.grx` (display, moving, overlap, attribute, reverse video; drawings checked
  on a dummy font, `NAME.env`), `lo_spr2.grx` (secondary set, history emptied), `e_spr*.grx`
  (errors).

**Tiles** (`spr.inc`, same zero page as the sprites):

- `TILESET` (`t_set`) reserves (wid × hgt + 1) aligned pages below the arrays (`tz_res`,
  `t_tb`, `t_np`: again only if a `TILESET` asks for more). Page 0: map byte → tile number
  (0 everywhere, then the numbers; with `K$`, from the last character to the first, so that
  the first one wins; `t_z`: a byte that gives tile 0). Page 1 + p, for each place
  p = line × wid + column in the tile: map byte → displayed code, filled byte by byte
  (address of the `D$` line by `rz_mul`, kept while the tile does not change). `TMAP` has no
  tile number left to look up: it translates, as for a 1 × 1 map.
- `tz_div`: X / wid (1 to 4, signed, rounded down) by 16 shifts and subtractions, once per
  command (`tz_cut`: tile and place for X and Y).
- `TMAP` (`t_map`): number of tile columns touched (`t_nt`), and the first and last ones in
  the map (`t_jl`, `t_jh`), once; then for each screen line, three pieces: before the map,
  in the map, after (outside the map: `t_z`). One-column tiles: `lda (map),y` / `tax` /
  `lda table,x` / `sta (screen),y` (about 35 cycles per cell). Wider: the bytes of the line's
  tiles go into `h_buf` (21 at most), then four `lda table,x` instructions (one per place,
  page modified on each line) follow each other; a counter tells when to move to the next
  tile (about 55 cycles per cell for 2 × 2). The map line (`t_mp`) moves on by one line of
  tiles every `hgt` lines; a line outside the map has only `t_z`.
- `TILE` (`t_get`): `tz_cut`, then the map byte and page 0; the map (address, lines,
  columns) is the one kept by the last `TMAP` (`t_ma`, `t_mr`, `t_mc`).
- `TFONT` (`t_font`, `tz_walk`): a first pass counts the cells (and checks the file when
  interpreted: `sz_find0`, kind 1, sizes, room in the array), the second copies them to
  `$B400` or `$B800` + 8 × code. `ALT` sets `s_hst` to 1 (history emptied).
- GRXASM copies only the useful routines: `tz_in` and `tz_inc` (two entries of the same test)
  are written so that `tz_in` can come without `tz_inc` (no `BIT abs` between them).
- Tests: `lo_tile.grx` (`K$`, camera straddling tiles, outside the map, unknown byte, short
  line, 3 × 1 tiles without `K$`, `TILE`), `lo_tile2.grx` (`TFONT` in both sets, `K$` in an
  array, 1 × 1 tiles), `lo_tile3.grx` (sprite on tiles, in both sets: drawings redrawn
  with the mask, tile restored when it moves), `e_tile*.grx` (errors); `TUIL.SPR` made by `tools/mkspr.py` (source
  `tuil_spr.txt`), `TUIL.TXT` and `MAPT.TXT` read by `LOAD`.

Tests: `tools/test_grapher.sh` checks the CHAIN of `/A`, then runs each case interpreted
(GRAPHER) then translated (GRXASM), in the simulated 6502 (`tools/run_com.py`, no emulator),
and compares with the expected result (`.ref`, `.kref`, inputs in `NAME.in`). Then the
examples are tried in Oricutron.
`python3 tools/test_grxpack.py` (GRXPACK, simulated 6502; long: each program is translated
twice): the rules one by one and files at the limits (`cas`); then, for each case of
`test_grapher.sh`, each example provided and those of the showcase, GRXPACK.COM writes the
same file as `tools/grxpack.py`, `/L` returns the right line, the compact program
translated by GRXASM gives the same `.COM` byte for byte (apart from the text that follows
the closing quote of an `ECHO`, which GRXASM copies although it is never displayed), and
interpreted it displays what the `.ref` expects (apart from the line number).

## 16. Decided, not done yet

- Characters animated at the 50 Hz rate (rippling water), without touching the map.
- `HSHOW` to the dot across (sprite shifted by 0 to 5 dots, one more column).
- Sound with `/O`: the player hooked to the interrupt of the `ORIC.INC` base (`o_irq`).

## 17. Open questions

- **Game phases**, beyond the minimal `RUN` (§ 16): handing over while keeping variables,
  arrays and screen (LORES, HIRES, sprites). When interpreted, only the text would be
  replaced (it must fit below the arrays). When translated: the variables in a fixed area
  common to all the `.COM`s (stored as in the interpreter), the arrays already below
  `$9D60`, a loader copied to `$9F00` that reads the `.COM` at `$0500` and jumps to it
  without resetting the variables; each phase keeps its libraries; a phase declares the
  arrays it receives with an identical `DIM` accepted without clearing, or with `COMMON`.
  To be done only if the rogue-like shows that the minimal `RUN` is not enough.
- If `SSHOW` walking through the file is too slow for the last sprites: a table of positions
  built at load time.
- Later: sprites that bring their own colour ("attribute" cells in the file, placed as they
  are, restored on removal).
