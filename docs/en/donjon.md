# The dungeon: a roguelike in GRAPHER

> English translation of `docs/donjon.md`. File names and keys are those of the English disk,
> `cpa-donjon-en.dsk`; § 10 gives the names on the French one, `cpa-donjon.dsk`.

The game that shows what CP/A and GRAPHER can do (`docs/suite.md`, in French). Sources and data:
`files/donjon/`. Playable from start to finish: explore the floors, fight, pick up the loot,
visit the merchant, climb, win or die, and the best scores are kept. The game exists in English
and in French (§ 10).

## Changing the game without recompiling

The game reads its data again at every start: monsters, names, drawings and sounds can be
changed on the Oric, with the tools on the game disk,
[`cpa-donjon-en.dsk`](https://github.com/drpsy77/cpa-oric/raw/main/build/cpa-donjon-en.dsk)
(work on a copy). On the title screen, `Q` gives the prompt back; for example:

    EDIT MONSTERS.TXT      the monsters
    EDSPRITE DTILES        the scenery and the hero
    EDSOUND DSOUNDS        the sounds
    DONJON                 play again

| To change | File | Tool |
|---|---|---|
| monsters: floors, life, attack, defence, experience, gait (§ 5) | `MONSTERS.TXT` | EDIT |
| names of the monsters, 16 characters at most, including `the ` | `MONNAMES.TXT` | EDIT |
| names of the 7 weapons, then of the 7 armours, 12 characters at most | `ITEMS.TXT` | EDIT |
| rock, wall, floor, corridor, door, stairs, hero facing right, facing left | `DTILES.SPR` | EDSPRITE |
| the ten monsters | `DMONST.SPR` | EDSPRITE |
| gold, potion, weapon, armour, Amulet | `DITEMS.SPR` | EDSPRITE |
| tombstone and Amulet of the ending | `DEND.SPR` | EDSPRITE |
| letters, accents and symbols (§ 7) | `FONT.SPR` | EDSPRITE |
| sounds (§ 6) | `DSOUNDS.SFX` | EDSOUND |
| title picture, HIRES (lines 164 to 199: the menu) | `TITLE.HIR` | GRAPHER (`GSAVE`) |

Rules to follow:

- **Order and number**: the game finds everything by its rank. The rat can become a spider (its
  line, its name, its drawing), but there is no eleventh monster, and no line may move. The
  dragon stays last.
- **Size of the drawings**: 2 × 2 cells for the scenery, the monsters and the objects, 1 × 1 for
  the letters; elsewhere, the original size.
- **Floors**: at least one possible monster on every floor, from 1 to 8.
- **Sounds** 3 to 8 never loop (the game would wait for ever); 109 steps in all.
- **Accents**: `{` gives é, `}` gives è, in the names too; table in § 7.

In a game already started, the monsters already placed keep their kind and their life; the rest
changes at once.

These need recompiling (`GRXASM DJEU /C` on the Oric, or `tools/donjon.sh`): the rules (combat,
number of monsters, prowlers), the value of weapons and armours (their rank, +1 to +6), the
merchant's prices, the texts, the colours and the keys.

## 1. Programs

| Program | Role | Hands over (`RUN`) to | Status |
|---|---|---|---|
| `DONJON` | title screen, new game or saved game | `DETAGE`, `DJEU` or `DFIN` (scores) | done |
| `DETAGE` | draws a floor at random, fills it, saves it | `DJEU` (`DPLAN` if `E(16)` = 1) | done |
| `DJEU` | the game | `DMARCH` (stairs), `DETAGE` (no floor ready) or `DFIN` | done |
| `DMARCH` | the merchant, between two floors | `DETAGE` | done |
| `DFIN` | death or victory, best scores | `DONJON` | done (provisional drawings) |
| `DTITLE` | tool: draws the title picture, `TITLE.HIR` | — | done |
| `DPLAN` | tool: the whole map of a floor in HIRES | `DETAGE` | done |

`tools/donjon.sh` translates the programs and makes `build/cpa-donjon.dsk` and
`build/cpa-donjon-en.dsk`, kept in the repository: to be rebuilt and committed with the game (CP/A, `.COM`, `.GRX`, data); it only
translates again what has changed (`build/donjon/`). `AUTO.BAT` starts the game at boot; after
`Q`, `DONJON` starts it again. `DJEU` calls `DETAGE` if no floor is ready. `DPLAN` shows the map
of the current floor (it reveals everything): hero as a filled disc, monsters as crosses, objects
as small squares, stairs as a triangle, Amulet as a circle; SPACE: another draw, up and down
arrows: another floor (the current game is replaced), Q: end.

The game is meant to be translated: interpreted, `DETAGE` works too, but takes one to two
minutes (less than 8 s translated, loading and writing included).

## 2. Rules

- Turn by turn; walking into a monster attacks it.
- 8 floors, you climb and never go back down; the game is won by taking the Amulet, on the last
  one, guarded by the dragon.
- You only see what you have explored.
- One weapon and one armour (the best is kept), potions, gold; experience raises life and
  strength.
- No resting: life only comes back through potions and levels; prowlers come after those who
  linger.
- Death is final: the saved game is for stopping and resuming.

## 3. Floor: `FLOOR.DAT`

`C$(48,32)`: one character per tile, plus 128 as long as the hero has not seen it. A byte
missing from the `TILESET` list is shown as tile 0: what has not been seen stays black with
nothing more to do.

| Character | Tile |
|---|---|
| space | rock |
| `#` | wall |
| `.` | floor of a room |
| `:` | corridor |
| `+` | door |
| `>` | stairs |
| `a` to `e` | object lying on the floor: gold, potion, weapon, armour, Amulet |

Random draw: nine cells of 16 × 10 tiles (3 × 3). A random walk links each new cell to the
previous one, so everything can be reached; then each other link is added one time out of four.
Three cells at most become plain crossings: 6 to 9 rooms, from 4 × 3 to 12 × 6 tiles.

## 4. Game: `GAME.DAT`

`E(6,47)`, integers. A single file for the game, the monsters, the objects and the rooms: each file written
costs more than a second.

| Element | Contents |
|---|---|
| `E(0)` | 0 no game, 1 floor to be drawn, 2 floor ready, 3 dead, 4 won (0, 3 or 4: `DETAGE` starts a new game) |
| `E(1)` | floor, 1 to 8 |
| `E(2)`, `E(3)` | life, maximum life |
| `E(4)` | strength |
| `E(5)`, `E(6)`, `E(7)` | gold, experience, level |
| `E(8)`, `E(9)`, `E(10)` | value of the weapon, of the armour (0 to 6), number of potions |
| `E(11)`, `E(12)` | tile of the hero |
| `E(13)`, `E(14)` | number of monsters, of objects |
| `E(15)` | turns played |
| `E(16)` | 1: `DETAGE` goes back to `DPLAN` |
| `E(17)` | monster that killed the hero (line of `MONSTERS.TXT`) |
| `E(18)`, `E(19)` | turns before the next prowler, then before the one after |
| `E(20)` | 2: version of the file, with the rooms (otherwise `DJEU` has the floor drawn again, the hero is kept) |
| `E(0..3,6+i)` | monster i (16 at most): kind (line of `MONSTERS.TXT`, from 0), column, row, life (0: dead) |
| `E(4,6+i)` | 1: monster i is awake; 2: it is a prowler |
| `E(0..3,22+i)` | object i (16 at most): kind (1 gold, 2 potion, 3 weapon, 4 armour, 5 Amulet; 0 picked up), column, row, value |
| `E(0..3,38+a)` | room of cell a (0 to 8): left and right columns, top and bottom rows, walls included; 0: no room |
| `E(4,38+a)` | 1: room discovered |

The cell of a tile is column/16 + 3 × (row/10): `DJEU` reads the hero's room in the list instead of
looking for it in the map, which may therefore have pillars or water. `DONJON`, `DMARCH`, `DFIN` and
`DPLAN` only read and write the first 38 lines: a new draw always follows.

## 5. Monsters: `MONSTERS.TXT`

One line per monster, editable in EDIT: first floor, last floor, life, attack, defence,
experience, gait (0 normal, 1 flutters at random, 2 slow: every other turn, 3 fast: twice per
turn). Names: `MONNAMES.TXT`, same order, 16 characters at most. In order: rat, bat, goblin,
skeleton, orc, zombie, wolf, ghost, troll, dragon (floor 9: never drawn, `DETAGE` places it near
the Amulet). There must be at least one possible monster on every floor from 1 to 8. Starting
values, to be tuned by playing.

## 6. `DJEU`

- Screen (LORES): line 0, floor, life, gold; lines 1 to 24, 19 × 12 tiles of 2 × 2 characters,
  the hero in the middle; line 25, what the hero does and what lies underfoot; line 26, the blows
  received; line 27, the potions, the weapon and the armour.
- Keys: arrows; `SPACE` waits for a turn; `P` drinks a potion; `C` climbs, on the stairs; `S`
  saves and quits.
- Discovery (`VOIR`): the eight tiles around the hero; the whole room, walls included, from its
  door. About 0.15 s for a room.
- Pace: one press, one step; key held down, one step every 7/50 s (140 ms) after a delay of
  10/50 s, with no delay when changing arrows without letting go; 20/50 s when a monster appears
  or strikes. A turn lasts 70 ms without monsters, 85 with nine asleep, 155 with nine awake
  (simulated 6502; before: 85, 147, 310).
- Living monsters are always in the first lines (6 to `MF`): `RETIRE` puts the last one in place
  of the dead one. `P$(48,32)` tells which monster is on each tile (bits 0 to 4); `X$`, `Y$` duplicate their
  position in bytes, faster to read than `E`.
  `INKEY` only keeps the last key: `TOUCHE` polls it during the step, so that a quick press is not
  lost (without this, a key pressed again while a room was being discovered was taken for a key
  held down).
- Drawings, provisional, to be redone in EDSPRITE (type 1, 2 × 2 cells); their source as text is
  in `tools/donjon/` (`tools/mkspr.py`). `DTILES.SPR`: rock, wall, floor, corridor, door, stairs,
  hero facing right, facing left; `DMONST.SPR`: the ten monsters, in the order of `MONSTERS.TXT`;
  `DITEMS.SPR`: gold, potion, weapon, armour, Amulet.
- Hero and monsters are **tiles**, put in the map for the time of the `TMAP`, not sprites:
  everything is drawn at once, without flicker (a sprite has to be removed before each `TMAP`).
  Codes of the alternate character set: 32-63 scenery and hero, 64-91 the monsters of the floor
  (seven kinds at most, copied one by one), 92-111 the objects.
- No longer fits when interpreted (text and arrays: more than the 13.6 KB free): `DJEU.COM`.

### Monsters and combat

- **Seen** if they are next to the hero or in the same room. A sleeping monster that is seen wakes
  up two times out of three at each turn, or when it is struck.
- **Chase**: in the same room, straight ahead; elsewhere, it follows the hero's trail, so in the
  corridors too: bits 5 to 7 of `P$` keep the side by which the hero last left each tile. Each step
  leads to a tile left later: the trail never goes round in circles. A monster beside the trail steps
  onto it. The trail is not saved.
- **Hero's blow**: f/2 + random from 0 to f, minus the monster's defence, with
  f = strength + weapon. **Monster's blow**: random from 0 to attack + 1, minus a random number
  from 0 to the armour. Zero or less: missed or parried.
- **Next level** at 6 × level² experience points: life + 6, strength + 1. Life does not come back
  by itself; `SPACE` lets a turn go by.
- **Number**: 5 + floor + random from 0 to 3, 15 at most (plus the dragon).
- **Prowlers** (`RODEUR`): after 180 turns on a floor, an awake monster arrives from where
  the hero came in (“Footsteps behind you...”) and follows the trail; the
  next one 70 turns later, then a quarter less each time, 30 at least. 16 living monsters at most.
  A prowler is of a kind already present (tiles loaded), never a dragon, and brings no experience.
  As the trail is not saved, after resuming a game they arrive from the tile where it resumed.
- **Balance**: `tools/donjon/equilibre.py` plays whole games (floors, rules and prices rewritten in
  Python, to be kept in step with the game) with two automatic players. Chosen goal: about 5
  victories out of 10. Measured on 600 games each: 30% for the player who rushes, 79% for the
  careful one (before the merchant, the prowlers and the end of resting: 77% and 92%, on 40 games).
- Death: `E(0)` = 3, saved at once; then `DFIN`.

### Objects

- An object is in the map (`a` to `e`): it shows as soon as its tile has been seen, at no cost per
  turn. It is picked up by walking on it.
- Weapon and armour: taken if better than the hero's, left otherwise. Their value (1 to 6) grows
  with the floor. Names: `ITEMS.TXT`, 7 weapons then 7 armours, 12 characters at most; the first
  ones (`dagger`, `tunic`) are those of the start.
- Potion: 10 to 20 life points, up to the maximum; drinking it takes a turn; one per press, and
  none if life is at its maximum.
- **Merchant** (`DMARCH`), at each staircase: `P` potion, 20 + 5 per finished floor; `W` weapon,
  `A` armour, one notch above the hero's, 25 × their value; `SPACE` climbs. Gold spent no longer
  counts in the score. `GAME.DAT` is only written if something was bought; if the machine is
  switched off there, the game resumes on the next floor, without the merchant.
- The Amulet: `E(0)` = 4, game won, at once (the monsters do not play any more).

### Sounds: `DSOUNDS.SFX`

Outside the program, like the monsters: `EDSOUND DSOUNDS` changes them without recompiling
anything. The game calls them by their **rank**: they can be edited and renamed, not moved.

| Rank | Name | When | Voice |
|---|---|---|---|
| 0 | `PAS` | a step | 0 |
| 1 | `EPEE` | missed blow | 0 |
| 2 | `TOUC` | monster hit or killed | 0 |
| 3 | `BLES` | hero wounded (nothing if the blow is parried) | 1 |
| 4 | `OR` | object taken (gold, potion, weapon, armour, Amulet); purchase from the merchant | 1 |
| 5 | `POTI` | potion drunk | 1 |
| 6 | `PORT` | going through a door (instead of the step) | 1 |
| 7 | `ESCA` | climbing to the next floor | 1 |
| 8 | `MORT` | death | 1 |

- Two voices for the hero: the blow given and the blow received are heard together, and a step does
  not cut a longer sound. The AY has a single noise generator for the three voices: step and door
  are not played together.
- Before each write, `SILENCE` waits for the end of the sound on voice 1, then cuts everything (a
  note would be held during the disk access): a longer sound 7 or 8 delays what follows by as
  much, and **sounds 3 to 8 must not loop** (the game would wait for ever).
- Array of 1,024 bytes: with nine sounds, 109 steps in all. A longer file would be cut.
  Without `DSOUNDS.SFX`, or with the remote console active, the game is silent. First version: the
  copy of `DUN.SFX`, without the water drops: no background sound (voice 2 is free).

## 7. Title, ending, font

- **`DONJON`**: picture `TITLE.HIR` (HIRES), greetings on pixel line 166, menu on 177 and 188.
  `SPACE` starts or resumes the game, `N` starts another one (asks for confirmation: the current
  one is lost), `C` shows the commands and the rules (shown automatically at the very first start,
  without `GAME.DAT`; to be kept in step with `DJEU`), `S` shows the scores, `Q` quits.
- **`DTITLE`** draws the picture before your eyes and saves it (`GSAVE`); to be run again only when
  the drawing changes (a key to finish). The letters are strokes of a broad pen, described in
  `LETTERS.TXT`: one stroke per line, `letter x1 y1 x2 y2` (0 D, 1 O, 2 N, 3 J), in a cell of 37 by
  50 pixels. Lines 164 to 199 stay free for the menu. The grain of the stone and the glow are
  random each time.
- **`DFIN`**: death, a tombstone where the typed name is written; victory, the Amulet. Name of 10
  characters at most (letters, digits, space, hyphen). Then the eight best scores, the new one in
  yellow. Drawings: `DEND.SPR` (skull, Amulet, corners of the tombstone, solid, grass), source
  `tools/donjon/dfin.txt`.
- **New Year stars**, magenta, without text, on every screen except the title (“Happy New Year 2027”,
  in a gradient, `DONJON` after `GLOAD`): always an odd number, spaced out, 7 at most
  per line. Seven in `DFIN` (`ETOILES`), seven then three in `DETAGE` (`*` of the system font), three
  in `DJEU` (`ETAT`, top right; the status line covers them if it is too long).
- **Score**: gold + experience + 100 per floor climbed + 1,000 for the Amulet.
- **`HEROES.DAT`**: `H$(16,9)`, one line per hero (the ninth is not used): name (0 to 10, ended by
  0), score (11 high, 12 low), floor (13), monster that killed them (14; 10: Amulet). The file is
  written before `E(0)` = 0: a game is only counted once.
- **Font** `FONT.SPR`: characters 33 to 126, one per 1 × 1 tile, to be retouched in EDSPRITE;
  first version in `tools/donjon/police.txt` (`tools/mkspr.py`). Codes not used in the texts of the
  game carry the accents and some drawings:

| Code | Shown | Code | Shown | Code | Shown |
|---|---|---|---|---|---|
| `{` | é | `[` | â | `*` | heart (life) |
| `}` | è | `]` | ô | `$` | coin (gold) |
| `^` | ê | `~` | î | `%` | potion |
| `@` | à | `` ` `` | û | `&` | sword |
| <code>&#124;</code> | ù | `\` | ç | `#` | shield |
| `_` | É | `=` | star | `<` | solid cell |

  `ITEMS.TXT` and `MONNAMES.TXT` follow the same rule (French disk: `{p{e courte`).

## 8. Testing

    python3 tools/test_donjon.py [-n N] [-v] [DETAGE.COM]
    python3 tools/test_djeu.py [-n N] [-t KEYS] [FOLDER]

Draws N floors of each depth in the simulated 6502 and checks each one: everything within walking
reach, number of rooms, nothing on top of anything else, monsters of the floor, stairs or Amulet
far from the hero, list of rooms in step with the map. `-v` shows the maps.

The second one plays `DJEU`: N random walks, then a check of the memory (monsters in place, trail
leading to the hero, rooms discovered), and a zombie that has to join the trail from the side (about
1 min 30 s for 8 walks).

## 9. What the game taught about GRAPHER

To be taken up in `docs/suite.md` when the game is finished (method: write with what exists, note
each difficulty).

- `INKEY` only returns the last key: two presses during a long computation count as one. What is
  missing is a key-by-key read that does not wait.
- A sprite has to be removed before each `TMAP`: it flickers. Worked around with tiles put in the
  map for the time of the drawing.
- `TFONT` copies a whole file: choosing a few tiles means rebuilding a `.SPR` in memory (`TUILES` in
  `DJEU`).
- `GTEXT` keeps the font the system had when the program started, and `TFONT` needs LORES: no font
  of one's own in the picture. Worked around in `DONJON` (`ECRIT`): the characters are put in an
  array, laid down by `PASTE`.
- `&` and `|` have the same rank, read from left to right: `A | B & C` means `(A | B) & C`. Use
  brackets whenever they are mixed.
- Bug found and fixed in `GRX.INC`: a translated program that did a `GSAVE` of a HIRES screen
  without any `GLOAD` wrote `TITRE.Err`, empty, instead of `TITLE.HIR`
  (`tools/grapher_tests/gsave.grx`).
- No constants and no long names: `E(8)`, `E(9)` are hard to read.
- Bug found and fixed in GRXASM: beyond 100 labels, a zero could be missing from a number, hence a
  jump to the wrong place (`tools/grapher_tests/etiq.grx`).
- Translating `DJEU` (12 KB) in the simulated 6502 takes about 5 minutes on the Pi.

## 10. English version

A single set of programs, in French: `files/donjon/*.grx`. The English is put in when the disk is
built, not loaded by the game: no extra memory, no extra loading time.

- `files/donjon/en/textes.txt` gives the English for each text, for the keys and for the file
  names (format at the top of the file); `monnames.txt` and `items.txt`, the names.
- `tools/donjon_en.py` writes the English programs. It stops if a text has no translation, if a
  translation is no longer used, or if a line is wider than the screen: a text changed in a
  program is therefore changed in `textes.txt` too.
- Different keys: `C` climbs (`E` in French), `Y` confirms (`O`); at the merchant's, `W` weapon
  (`A`), `A` armour (`R`).
- The names of the monsters begin with `the `: `DFIN` removes these four characters.
- The comments in the `.GRX` files remain in French. The programs keep their names,
  except `DTITRE`; the data files change theirs:

| French disk | English disk |
|---|---|
| `DTITRE.GRX`, `DTITRE.COM` | `DTITLE.GRX`, `DTITLE.COM` |
| `MONSTRES.TXT` | `MONSTERS.TXT` |
| `MONNOMS.TXT` | `MONNAMES.TXT` |
| `OBJETS.TXT` | `ITEMS.TXT` |
| `LETTRES.TXT` | `LETTERS.TXT` |
| `DTUILES.SPR` | `DTILES.SPR` |
| `DOBJETS.SPR` | `DITEMS.SPR` |
| `DFIN.SPR` | `DEND.SPR` |
| `POLICE.SPR` | `FONT.SPR` |
| `DSONS.SFX` | `DSOUNDS.SFX` |
| `TITRE.HIR` | `TITLE.HIR` |
| `NIVEAU.DAT` | `FLOOR.DAT` |
| `PARTIE.DAT` | `GAME.DAT` |
| `HEROS.DAT` | `HEROES.DAT` |
