# EDSOUND — reference

> English translation of `docs/edsound.md`. Screens, menus, questions and messages are those
> of the English disks (`cpa-en.dsk`...); on the French disks (`cpa.dsk`...), EDSOUND speaks
> French.

Full-screen editor for `.SFX` files: the sound effects and short sequences of a game, played
by `progs/snd_inc.s` (format and player: `docs/son.md` § 1, in French). One `.COM` (8,533
bytes; 8,648 in French), nothing resident. The editor plays the sounds with the same library
as the programs. On `cpa-en.dsk`, `cpa-examples-en.dsk`, `cpa-anim-en.dsk` and their French
twins; `DUN.SFX` (`cpa-en.dsk`) holds ten example sounds.

## 1. Starting it

    EDSOUND              new file (no name: asked for when saving)
    EDSOUND DUN          opens DUN.SFX (the type is added), or creates it

A new file has one sound, `SN01`, with one empty step. A file that is not a `.SFX`
(signature, version, lengths, step durations, names) is refused: `Not a .SFX file`. Started
in SPLIT mode, EDSOUND switches to text and goes back to it on leaving, the picture intact.

## 2. Screen

     0|  File Edit Sound Step View           A
     1|  Note Nse Vol Len Sl-p Sl-v Sl-n  DUN
     2|  C  5  --  12   2    0    0    0  PAS
     3|  E  5  --  12   2    0    0    0  EPEE
     4|  G  5  --  12   2    0    0    0  TOUC
     5|  C  6  --  12   9    0  -24    0  BLES
     6|  end                             >OR
    20|                                 5/10
    21|                                 4 st.
    22|                                 0.30 s
    23|                                 voice 1
    24|                                 bg GOUT
    26|  SPC:play RET:from Z-M:notes ^I:list
    27|  step 2 Note  octave 5                *

- **Grid** (24 steps visible, it scrolls): one line per step, then `end` or `loop`. The
  cursor's cell is in inverse video; the step number is on the status line.

  | Column | Contents |
  |---|---|
  | Note | name and octave (1 to 8, `C  4` = middle C) if the period is exactly that of a note, otherwise the period (0 to 4095); `--`: no note |
  | Nse | noise period, 0 to 31 (0: the highest); `--`: no noise |
  | Vol | volume, 0 to 15; 16: the AY envelope |
  | Len | duration, 1 to 254 fiftieths of a second |
  | Sl-p | pitch slide: added to the period every fiftieth (-128 to 127; positive: downwards) |
  | Sl-v | volume slide, in sixteenths of a level per fiftieth (-16: one level less each time) |
  | Sl-n | noise slide, in sixteenths of a level per fiftieth (positive: downwards; stops at 0 and 31); no effect if Nse is `--` |

- **List** of the sounds (17 visible); `>`: the current sound. Above it, the file name (6
  characters; in full on the status line when in the list).
- **Below**: rank and number of sounds, number of steps, total duration, test voice,
  background sound.
- **Status line**: the step, what the column accepts, the piano octave, `*` if the file has
  changed; questions and messages.

## 3. Keys

Two areas: the grid and the list; `^I` goes from one to the other.

| Key | Grid | List |
|---|---|---|
| arrows | step, column | ↑ ↓: previous / next sound |
| SHIFT + arrows | ↑ ↓: 24 steps; ← →: first / last column | ↑ ↓: 17 sounds |
| CTRL ← / CTRL → | previous / next sound | same |
| CTRL ↑ / CTRL ↓ | first / last sound | same |
| SPACE | plays the whole sound | same |
| RETURN | plays from the cursor's step | goes to the grid |
| ESC | stops the sound | stops the sound; if nothing plays: goes to the grid |
| `^Z` `^X` `^C` `^V` | undo, cut, copy, paste the step | the whole sound |
| `^N` `^O` `^S` `^Q` | new file, open, save, quit | same |

**Note column**:

- `Z S X D C V G B H N J M`: C, C#, D, D#, E, F, F#, G, G#, A, A#, B (a piano on the bottom
  row), in the octave shown on the status line;
- a digit from 1 to 8: the octave, and the step's note moves to it; two digits or more typed
  in a row: any period (`0` first for a one-digit period). After a second and a half, or
  another key, a new digit is an octave again;
- `+` and `-`: the period changes by one (detuning; `+`: lower);
- DEL: no note.

**Other columns**: type the number (a digit that would exceed the maximum is ignored; DEL
removes the last digit), `+` and `-` adjust it. For a negative slide, `-` then the number.
DEL: no noise, or 0 (length: 1). Noise: `-` on 0 gives `--` (no noise), `+` on `--` gives 0.

**End line**: a piano note, or a number, adds a step (a copy of the last one). After a note
the cursor stays on the end: notes can be typed one after another. `+` or `-`: `end` becomes
`loop`, and back.

**What you hear**: a note or noise that changes is played at once, with the rest of its step
(half a second at most; volume 0 is played at 10). While a sound plays, values changed without
an immediate sound (volume, length, slides) are heard the next time it reaches the step: handy
with a loop. Adding or removing a step stops the sound.

## 4. Menus (FUNCT)

- **File**: New `^N`, Open... `^O`, Save `^S`, Save as..., Quit `^Q`. A modified file asks for
  confirmation before being dropped.
- **Edit**: Undo `^Z`, Cut `^X`, Copy `^C`, Paste `^V` (after the current step or sound), Clear
  (the step: no note, no noise, no slide; the sound: a single empty step). Undo restores the
  sound as it was before the last change (one level; not the adding, deleting or moving of
  sounds). The copied step and the copied sound are kept separately; they go from one file to
  another through `^O`.
- **Sound**: New... (name of 1 to 4 letters or digits; it goes after the current one),
  Duplicate (`PAS1` → `PAS2`), Delete (confirmation), Rename..., Move down / Move up one rank
  in the file (the rank is what the program gives the player), End / loop, List/steps `^I`.
- **Step**: Insert (an empty step, before the cursor), Delete, Semitone + / -, Octave + / -.
  Transposing applies to the step in the grid, to the whole sound in the list. A note that
  would leave octaves 1 to 8 stays as it is (message); a period that is not a note is
  multiplied.
- **View**: Play, Test voice (0, 1, 2 in turn), Backgr.: this, No background. The background
  sound starts with the next sound played, on voice 2 (1 if the test voice is 2), and goes on:
  the effect is heard as in the game. ESC stops both.

## 5. EDSOUND.CFG: note names

Without this file, notes are called `DO`, `RE`... on the French disks, `C`, `D`... on the
English ones. A text `EDSOUND.CFG` (made in EDIT), looked for at start-up on the drive of the
`.SFX` then on `A:`, gives others: the word `NOTES` and twelve names of four characters at
most.

    ; note names
    NOTES DO DO# RE RE# MI FA FA# SOL SOL# LA LA# SI

`;` starts a comment. An incomplete list is ignored. The `.SFX` only keeps periods: it does
not depend on the names.

## 6. Files and safety

- The whole file is in memory: about 28 KB (23 KB when started in SPLIT mode); 255 sounds at
  most, 255 steps at most per sound. Beyond: `Memory full`, `255 steps at most`.
- Saving as in EDIT: `NAME.$$$` written in full, then the old file erased and the new one
  renamed. Disk full, directory full, read-only file: a message, the old file stays intact.
  The last record is padded with zeros.
- The sound is stopped before any disk access.
- Remote console active (`REMOTE ON` before starting): everything works except listening
  (`No sound: remote console`).

## 7. Implementation

- `progs/edsound.s`, messages in `progs/msg/fr/edsound.msg` and `progs/msg/en/edsound.msg`.
  Memory, questions and saving come from EDSPRITE.
- The player reads the steps in the file's memory: `mem_ins` and `mem_del`, which move bytes,
  stop the sound first. RETURN starts the player at the cursor's step, then sets the loop
  address (`sx_slo`, `sx_shi`) back to the first step.
- Display: a key that only changes the cursor or its step redraws two lines (`dirty` at 0);
  during a burst of keys, nothing is redrawn.
- Volume 16: the envelope is the program's (it is not in the `.SFX`); the editor sets shape 0
  (falling) with period 3000, that is 0.8 s.
- In octave 8 the periods are so short that neighbouring notes share one (C and C#): the grid
  shows the first.
- Tests: `python3 tools/test_edsound.py` (simulated 6502: random keys against a model,
  display, listening, damaged files, `EDSOUND.CFG`), `tools/test_fichiers.py` (disk full,
  directory full, read-only, RESET).
