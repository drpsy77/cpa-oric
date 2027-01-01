# CP/A — Control Program for Atmos

[Version française](README.fr.md)

*My Oric back to life: create, develop and publish — all on the lovely little machine itself.*

<p><img src="cpa-logo-oricutron.png" width="320" alt="LOGO draws a tree"> <img src="cpa-menus-oricutron.png" width="320" alt="Pull-down menus at the A> prompt"></p>
<img src="sprites.png" width="320" alt="EDSPRITE, the sprite editor with mask management in LORES mode"></p>

- **Your Oric becomes a real workstation**: pull-down menus, command history, completion, a
  full-screen editor and file manager.
- **Write a game, draw it, compile it** to fast 6502 code, without ever leaving the machine.
- **Then share it**: through the LOCI's USB stick today, on a plain cassette for any Oric soon.
- **Rock solid**: on a real Atmos with a LOCI, whole working sessions without a single
  crash or reboot.

**Try it in five minutes.** Download [`cpa-examples-en.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-examples-en.dsk), put it on the USB stick of your LOCI
and boot, or run it in Oricutron (see below). The disk opens on a welcome
screen that shows what to type. At the `A>` prompt:

    DIR               what's on the disk
    HELP              help pages (HELP COPY: the page of a command)
    GRAPHER MAP       explore a random island of tiles (arrows, Q to quit)
    GRXASM SNAKE      translate the snake game into assembly...
    ASM SNAKE         ...assemble it on the Oric...
    SNAKE             ...and play the compiled version
    CMDER             full-screen file manager (ESC to quit)

The FUNCT key opens the menus everywhere. Then [`cpa-anim-en.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-anim-en.dsk):
`DEMO` (pictures and animations); [`cpa-logo-en.dsk`](https://github.com/drpsy77/cpa-oric/releases/latest/download/cpa-logo-en.dsk): `LOGO DEMO`, then
`DEMO` (the turtle draws a tree).

**Play DONJON**, a roguelike written in GRAPHER: [`cpa-donjon-en.dsk`](https://github.com/drpsy77/cpa-oric/raw/main/build/cpa-donjon-en.dsk)
starts on the game (in French: [`cpa-donjon.dsk`](https://github.com/drpsy77/cpa-oric/raw/main/build/cpa-donjon.dsk)). Monsters, drawings and sounds can be changed on the Oric itself, without
recompiling: see [`docs/en/donjon.md`](docs/en/donjon.md).

**See it run**: GRAPHER and the scrolling road of `ROAD.GRX` (video, French version of the disk).

[![CP/A: GRAPHER demo with ROAD](https://img.youtube.com/vi/ax6hLICHst0/hqdefault.jpg)](https://www.youtube.com/watch?v=ax6hLICHst0)

A small "CP/M-like" system for the Oric Atmos, written in 6502 assembly. Version 0.9.

The disks (except the game's) are not in the repository: download them from the
[Releases](https://github.com/drpsy77/cpa-oric/releases/latest) page (one by one, or all of
them in an archive), or build them with `./build.sh`.

- **`cpa-en.dsk`**, the main disk: a bootable disk in the Microdisc controller's
  format, for the LOCI (Microdisc: see below). The system loads into the 16 KB of overlay RAM
  (`$C000-$FFFF`) hidden under the BASIC ROM: no EPROM to burn, and the program space stays
  intact. This is the system disk: every program (except LOGO) and all the help, no
  examples. Four more disks, by use, start on their own with their tools: `cpa-anim-en.dsk`
  (the demonstration), `cpa-logo-en.dsk` (LOGO), `cpa-examples-en.dsk` (GRAPHER and ASM
  examples), `cpa-notes-en.dsk` (writing); and a blank one, `cpa-project-en.dsk`, for your
  work in `B:` next to the system disk in `A:`. Every disk exists in English and in French (`cpa.dsk`, `cpa-logo.dsk`...):
  the same programs and the same examples, with the messages, menus, help and examples in the
  language of the disk; the examples have English names on the English disks (`MAP.GRX` is
  `CARTE.GRX` in French; the list is in `files/en/noms.txt`). LOGO speaks the language of the
  disk too (`FORWARD`, `TO ... END` in English), and `LOGOTR` translates a program from one
  to the other.

## What's inside

- A system in the spirit of CP/M 2.2: `A>` prompt, CP/M files on four drives, `.COM`
  programs loaded at `$0500`, `.BAT` scripts, pull-down menus (FUNCT), line editing with
  history and TAB or ESC completion, the same keys in every program (SHIFT and CTRL with the
  arrows, CTRL-X/C/V), printer, graphics and sound.
- File and disk commands that work with one drive or several (COPY, FORMAT, DISKCOPY...),
  and **CMDER**, a full-screen two-panel file manager.
- File exchange with the LOCI's USB stick (EXPORT, IMPORT, USBDIR, CMDER; accented text from a Mac or Windows turned into ASCII on the way, or afterwards by TXTASCII), with CP/A's own current directory on the stick and all its devices (several sticks, the LOCI's internal memory), USBMOUNT to mount disk and tape images (and start BASIC on a tape), **TERM**, a serial terminal for a WiFi modem on the LOCI, and **XFER**, file transfer over that modem (XMODEM) with a small server for the Mac or a Raspberry Pi, `tools/xfer_server.py` (`docs/en/loci-modem-wifi.md`); both dial by name thanks to a `HOSTS` file (`TERM MAC`, `XFER R FILE.TXT @MAC`); and **REMOTE**, the remote console: the Mac types and reads the Oric's screen, whatever the program, through a system driver and the `tools/remote.py` daemon, in a browser (computer or phone) or a window (`REMOTE MAC`), and the Oric redials by itself when the link drops; a showcase (`tools/vitrine.py`) shows CP/A in a loop to read-only spectators.
- Tools to develop on the Oric itself: **EDIT** (text editor), **HEX** (hex editor),
  **ASM** (6502 assembler), **DEBUG** (monitor, disassembler, single step), and **MKTAP**,
  which makes a `.TAP` tape that any Oric loads under BASIC with `CLOAD""` (machine code, data,
  or a BASIC program typed in EDIT and encoded exactly as the Oric's ROM would), and
  **UNTAP**, which does the reverse: the blocks of a `.TAP` tape, an old BASIC program turned
  into text for EDIT (which MKTAP encodes back identically), the code as `.BIN`; and **DIS**,
  the disassembler: machine code (a tape block, a `.COM`, the ROM) becomes a source that ASM
  reassembles identically, with the ROM's addresses named.
- **LOGO** in English and in French (turtle, decimals, words and lists, sound; `LOGOTR`
  translates a program from one to the other) and **GRAPHER**, a small
  language for drawings and games (text-mode sprites, tile maps larger than the
  screen, scrolling), interpreted or translated into assembly, with **EDSPRITE**, a
  full-screen editor for its sprites and characters, and **EDSOUND**, a sound effect
  editor; `GRXPACK` strips comments and
  useless spaces from a program that stays interpreted. `GRXASM GAME /O` makes a translated
  game a `.TAP` that runs on any Oric without CP/A (`CLOAD""`): ready-made examples in
  `build/tap/`.
- Compressed HIRES pictures and full-screen animations (VOIR).

## Stability

On a real Oric Atmos with a LOCI, whole sessions go by without a single crash or reboot:
importing sources from the USB stick with CMDER, editing them, assembling a program on the
Oric itself (`LOGOTR.COM`), adding a score to a GRAPHER game, playing the animations, opening
every menu of every program, even pulling the USB stick out in the middle of the work. On
the Oric, where a reboot after a program has trampled the memory is a familiar ritual, this
is the first thing you notice. It comes from the design:

- **a memory contract**: the system lives in the overlay RAM, outside the program space;
  every program is loaded at `$0500` and talks to the system through the BDOS and the
  documented page 2 variables (`docs/en/architecture.md`);
- **a warm start after every program**: text screen and console are put back, even after a
  full-screen HIRES picture or a game in text mode;
- **recovery**: free memory is left filled with `$00` (`BRK`), so a program that runs astray
  stops on `*BRK* at xxxx`; the RESET button gives the prompt back (`*RESET* at xxxx`) and,
  during a disk access, waits for the end of the sector, so the directory is never left
  half-written;
- **errors are reported, not fatal**: an empty LOCI drive, or the USB stick pulled out, gives
  a BDOS error and the prompt; put the stick back and `DIR` reads the disk again;
- **safe saving**: EDIT and GRAPHER write through `NAME.$$$`, so a full disk or a RESET
  leaves the old file or the new one, whole (at worst under `NAME.$$$`).

## Documentation

The user documents, the dungeon game, the vision, the architecture, the USB stick, the WiFi modem and the remote console are in English in `docs/en/`; the others are in French.

| Document | Contents |
|---|---|
| [`docs/en/manuel.md`](docs/en/manuel.md) | user manual: commands, drives, scripts, EDIT, HEX, ASM, DEBUG, pictures, sound, programming |
| [`docs/en/logo.md`](docs/en/logo.md) | LOGO |
| [`docs/en/grapher.md`](docs/en/grapher.md) | GRAPHER |
| [`docs/en/cmder.md`](docs/en/cmder.md) | CMDER |
| [`docs/en/edsprite.md`](docs/en/edsprite.md) | EDSPRITE, the sprite and character editor |
| [`docs/en/edsound.md`](docs/en/edsound.md) | EDSOUND, the sound editor |
| `docs/son.md` | sound: sequence player, `.SFX` files, EDSOUND and GRAPHER commands (working specification, in French) |
| [`docs/en/donjon.md`](docs/en/donjon.md) | DONJON, the dungeon game written in GRAPHER: changing it without recompiling, rules, files |
| `docs/donjon2.md` | DONJON 2, base of the next episodes: water, pillars, L-shaped rooms (in French) |
| [`docs/en/console-distance.md`](docs/en/console-distance.md) | remote console: the Mac types and reads in place of the Oric's keyboard and screen (REMOTE, `tools/remote.py`, protocol, showcase, read-only publishing; animated diagram: `docs/en/console-distance.html`) |
| [`docs/en/vision.md`](docs/en/vision.md) | what CP/A is for, who it is for, principles, what it is not, version 1.0 |
| [`docs/en/architecture.md`](docs/en/architecture.md) | layers, interface contract (BIOS, BDOS, page 2), memory map, conventions |
| `docs/systeme.md` | how the system works inside |
| `docs/memoire-pages-2-3.md` | page 2 and page 3 variables |
| `docs/carte-memoire.html` | visual map of the resident system, `$C000-$FFFF` (made by `tools/carte_memoire.py`; in French) |
| `docs/etat.md` | project status, version 1.0 checklist (in French) |
| `docs/suite.md` | what comes next, by priority (in French) |
| `docs/place.md` | space reserves: system, disks (in French) |
| `docs/oric-basic.md` | CP/A for the Oric under BASIC: `.TAP` output (MKTAP), standalone GRAPHER games (`GRXASM /O`, `ORIC.INC`), routines for BASIC later (specification) |
| `docs/atelier.md` | building and testing (tools, emulators, test benches) |
| `docs/essais-materiel.md` | tests on a real Oric |
| `docs/points-de-fonction.md` | measurement: IFPUG function points, algorithms, lines, bytes, documentation |
| `docs/revue.md` | project review: findings, fixes, decided batches (in French) |
| `docs/fausses-bonnes-idees.md` | ideas examined and rejected, with the reasons (in French) |
| `docs/etude-stockage.md` | room on the disks: the 80-track format (done), the remaining options (in French) |
| [`docs/en/usb.md`](docs/en/usb.md) | the LOCI's USB sticks from CP/A: current directory, mounting disks and tapes, duplicating, renaming, erasing (reference of level 1) |
| [`docs/en/loci-modem-wifi.md`](docs/en/loci-modem-wifi.md) | connecting a WiFi modem (Pico W) to the LOCI: firmware, set-up, TERM, XFER |

## Building

You need Python 3 and the OSDK `xa` assembler. `tools/build_xa.sh` downloads and compiles it
into `tools/xa` (macOS or Linux; needs git and a C++ compiler):

    ./tools/build_xa.sh
    ./build.sh

`build.sh` uses `tools/xa` if it exists; otherwise the `XA` variable or the `xa` on the PATH.

On Linux (Raspberry Pi included), `tools/setup_linux.sh` installs the whole test bench at
once: xa, py65 and a script-driven Oricutron. See `docs/atelier.md`.

## Running in Oricutron

Disk version: the Microdisc EPROM calls the BASIC 1.1 ROM, so keep
`atmosrom = 'roms/basic11b'` and have `roms/microdis.rom`.

    oricutron -m atmos -k microdisc -d build/cpa-en.dsk


On real hardware, copy `cpa-en.dsk` to the USB stick of the LOCI and boot from it. Disks have
2 sides of 80 tracks (658 KB for files); the 42-track disks of earlier versions are no longer
read, `tools/mkdisk.py conv` copies their files onto a new one (`docs/en/manuel.md`). CP/A runs
in emulators and on a real Oric Atmos fitted with a LOCI; the menu colours, hard to read in
some emulators, are sharp on a real screen.

**Microdisc.** The original 3″ Microdisc drive is single-sided (42 tracks under SEDORIC): it
cannot read CP/A disks (2 sides of 80 tracks, 1 MB images). Cumulus, Gotek, HxC or a double-sided 3.5″
drive: never tried, and without a LOCI there is no USB stick and no network. No Microdisc port is planned; if you
want one, open an issue on this repository to talk about it. There is a demonstration,
though: the **Microdisc edition**, a stand-alone LOGO disk on a single side of 42 tracks
(the SEDORIC geometry), in English and in French, with no LOCI and no USB stick; tried in
Oricutron only, frozen (`microdisc` branch):
[CP/A, Microdisc edition](https://github.com/drpsy77/cpa-oric/releases/tag/microdisc-logo).

**Several drives.** CP/A handles four drives, `A:` to `D:`, like the Microdisc
controller, the LOCI and Oricutron (one `-d` per drive:
`oricutron -m atmos -k microdisc -d build/cpa-en.dsk -d data.dsk`); see `docs/en/manuel.md`.

**Clock Signal** (macOS, Linux) also boots `cpa-en.dsk`, and its drive timing is closer to the
hardware than Oricutron's. The application only puts a disk in `A:`;
`tools/build_clk_mac.sh` builds a four-drive version on a Mac (with Xcode).

On the Oric, `HELP` followed by a command gives its help (`HELP COPY`, `HELP GRAPHER PLOT`;
`HELP` alone: the list of pages).

## Licence

CP/A is distributed under the MIT licence (see `LICENSE`). The disk images (`build/*.dsk`) are ready to use; `./build.sh` rebuilds them.
