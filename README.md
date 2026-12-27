# Zoids Battle Card Game: Western Continental War

![Zoids Battle Card Game: Western Continental War](assets/generated_ui/title_screen_en.png)

A full English localization and HD OpenGL texture pack for the Japanese PlayStation release of ***Zoids: Battle Card Game — Seihou Tairiku Senki*** (`SLPS-03255`), built for the Windows [PSXRecomp](https://github.com/mstan/psxrecomp) `REFERENCE` runtime.

---

## Highlights

| Area | Status |
| --- | --- |
| **Script & UI Text** | **100%** — 2,462 tracked strings, 139 dynamic dialogue fragments, 15 scripted Yes/No prompts, 63 battle objectives, 238 battle voice lines, and 4 Supply Shop packs |
| **Card Localization** | **274 / 274 cards** — 3× supersampled HD card faces (`384×480`), 2× HD thumbnails (`96×128`), 674 card-text slots, 82 Zoid type/ability slots, and unified English card terminology |
| **HD UI & Graphics** | **1,847 / 1,847 textures** — 4× HD Title Screen, Battle Results, Battle Phase Plaques, Briefing Map Callouts, Route Map Labels, Stage Banners, and 2× HD Credits & Memory Card headers (**422.9 MiB**, 0 spilled over the 512 MiB OpenGL preload cap) |
| **Movies & Credits** | 153 Movie Album clips verified, opening FMV English overlays, and 5 localized 2× HD ending-credit pages |
| **Windows Support** | One-click `Play Zoids.bat` launcher, PowerShell 5.1+ `run_recomp.ps1`, SDL3 WASAPI audio, seeded `input.ini`/`keybinds.ini`, and cross-language `.mcd` Memory Card saves |

---

## Quick Start (Windows)

### Prerequisites
- **Windows 10 / 11** with an OpenGL 3.3+ GPU (or `-Renderer software` fallback).
- **Python 3.11+** on `PATH` (install `Pillow` only if you plan to rebuild texture packs).
- A **PSXRecomp `REFERENCE` build** of `SLPS-03255` (see [Prepare the REFERENCE Runtime](#prepare-the-reference-runtime) below).
- Your own retail **`SLPS-03255` CUE/BIN** disc image named:
  - `Zoids - Battle Card Game - Seihou Tairiku Senki (Japan).cue`
  - `Zoids - Battle Card Game - Seihou Tairiku Senki (Japan).bin`

### Launch the Game
1. Place your retail CUE/BIN pair in the repository root (verify the `.cue` `FILE` entry matches your `.bin` filename).
2. Extract the retail disc metadata once:
   ```powershell
   python -B -X utf8 tools/extract.py
   ```
3. **Double-click `Play Zoids.bat`**, or run from PowerShell:
   ```powershell
   & .\tools\run_recomp.ps1
   ```

The first English launch compiles the isolated localization runtime objects (`work/localization-build/`) and stages everything under `work/localization-runtime/<port>/`.

### Launcher Options (`tools/run_recomp.ps1`)

All flags below can also be passed to `Play Zoids.bat`.

| Flag | Default | Description |
| --- | --- | --- |
| `-Launcher` | off | Open the PSXRecomp pre-game GUI launcher (audio, video, controller, and mod settings) |
| `-Lang en\|jp` | `en` | Launch in English (`en`) or original Japanese (`jp`) |
| `-Renderer opengl\|software\|vulkan` | `opengl` | Override the graphics backend |
| `-SaveDir <path>` | `work\localization-runtime\<port>\saves` | Custom directory for Memory Card `.mcd` saves and savestates |
| `-Port <1..65535>` | `4371` | Isolated runtime stage and TCP debug-server port |
| `-Log <path>` | *(none)* | Write runtime stdout/stderr to `<path>.out` and `<path>.err` (relative paths resolve from your current directory) |
| `-Wait` | off | Wait for the game window to exit before returning |
| `-NoTextures` | off | Disable HD texture replacements |
| `-ProjectDir <path>` | `~\zoids-recomp\zoids-battle-card-game` | Path to the PSXRecomp game project |
| `-BuildDir <name>` | `build-reference` | CMake build directory inside `-ProjectDir` |
| `-ToolchainBin <path>` | `~\.local\share\retcomm\toolchains\cmake-clang-v1\latest\bin` | Retcomm Windows Clang/Ninja toolchain directory |

---

## Prepare the REFERENCE Runtime

Generate a PSXRecomp game project for `SLPS-03255` named `ZoidsBattleCardGame` using the Retcomm Windows CMake/Clang toolchain (see the [PSXRecomp project setup guide](https://github.com/mstan/psxrecomp/blob/3bf9c8659362b106071862d3f9a3daa293d45506/docs/GAME_PROJECT_SETUP.md)), with default location `~/zoids-recomp/zoids-battle-card-game`.

1. Apply the localization runtime patch (adds pointer-table support for English dialogue and the memory-card event stub):
   ```powershell
   $project = Join-Path $env:USERPROFILE "zoids-recomp/zoids-battle-card-game"
   $framework = Join-Path $project "psxrecomp"
   $patch = (Resolve-Path tools/psxrecomp-reference.patch).Path
   git -C $framework switch --detach 3bf9c8659362b106071862d3f9a3daa293d45506
   git -C $framework apply --check $patch
   git -C $framework apply $patch
   ```
2. In the Retcomm toolchain shell, configure and build `psx-runtime`:
   ```powershell
   cmake -S $project -B "$project/build-reference" -G Ninja `
     -DCMAKE_BUILD_TYPE=Release `
     -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ `
     -DPSX_EXECUTION_PROFILE=REFERENCE -DPSX_DEBUG_TOOLS=ON
   cmake --build "$project/build-reference" --target psx-runtime
   ```
3. Run `Play Zoids.bat` or `& .\tools\run_recomp.ps1`. The launcher automatically compiles the localization overlay objects and links an isolated English binary without modifying your stock build.

---

## What's Localized

- **Story, Tutorials & Menus**: Complete English script across both Republic and Empire campaigns, tutorials, battle voice lines, Operations Base HQ, Deck Editor, Trade Mode, Album Mode, Options, and Memory Card prompts. See [GLOSSARY.md](GLOSSARY.md) for canonical Zoid, character, and rules terminology.
- **Cards & Battle UI**:
  - All **274 card faces** (Zoid, Custom, Event, and Pilot) with supersampled 3× HD typography, English stats/dimensions/terrain badges, and matching 2× HD hand/album thumbnails.
  - HD battle phase plaques (`PLAYER TURN`, `ENEMY TURN`, `DRAW/CUSTOM/MOVE/BATTLE/END PHASE`, `PLAY CARD`), phase headers, unit nameplates, and Victory/Defeat results screens.
- **Boosters & Supply Shop**: Moonbay's Supply Shop features English pack names (`Starter Pack`, `Booster Pack 1`/`2`/`3`), descriptions, prices, receipts, and gift rewards.
- **Quality of Life**:
  - **Latin-first `ABC` Name Entry** keypad enabled by default in English mode (`mods/zoids.localization.latin-keypad`).
  - Dynamic runtime line wrapping for player names, card names, and numeric values inside battle text panels.
  - Default `input.ini`, `keybinds.ini`, and `overlay_captures.json` seeded on first launch without overwriting your custom settings.

---

## Saves & Compatibility Notes

- **Memory Card Saves (`.mcd`)**: Fully compatible between `-Lang en` and `-Lang jp` (and Trade Mode).
- **Savestates (`.pst`)**: English mode enables 8 MiB expanded RAM for safe pointer-redirect scratch space, so savestates are only compatible with matching RAM configurations. When copying an English checkpoint, keep its `.pst` and matching `.hdres` file together so HD textures restore cleanly.
- **Deck Select**: The retail Deck Editor does not provide a delete command for occupied deck slots; to replace a deck, select it, confirm its name, and save a new 40-card list.
- **Verification**: Detailed test logs and edge-case checks are documented in [TESTING.md](TESTING.md).

---

## Repository Layout

```text
├── Play Zoids.bat                  # One-click Windows launcher
├── README.md                       # Project overview & setup guide
├── GLOSSARY.md                     # Canonical Zoid, character & rules terminology
├── TESTING.md                      # Detailed verification & playtest logs
├── translations/                   # Live PSXRecomp TOML tables & movie captions
├── tools/                          # Launcher, runtime builder, text & HD texture builders, audits
├── assets/generated_ui/            # High-res UI masters (title screen, results, phase plaques)
├── mods/                           # Latin-first keypad & battle-label runtime mods
├── work/localization-textures/     # Ready-to-load OpenGL HD texture pack (SLPS-03255)
└── analysis/                       # Master text/card/movie trackers & pointer maps
```

---

## Editing, Rebuilding & Auditing

After editing any Python dictionary in `tools/translations_*.py`, rebuild and audit the translation tables:

```powershell
python -B -X utf8 tools/build_phase2.py
python -B -X utf8 tools/build_card_short.py
python -B -X utf8 tools/update_text_tracker.py
python -B -X utf8 tools/audit_translations.py
```

To regenerate HD textures (requires `Pillow` and locally extracted disc assets under `extracted/`):

```powershell
python -B -X utf8 tools/build_ui_textures.py
python -B -X utf8 tools/build_stage_titles.py
python -B -X utf8 tools/build_card_faces.py
python -B -X utf8 tools/build_credits.py
```

---

## Legal

This repository contains only original translation scripts, runtime patches, tooling, and replacement UI/card lettering assets. **No copyrighted retail disc images, BIOS files, extracted binaries, or game saves are included.** You must supply your own legal copy of *Zoids: Battle Card Game — Seihou Tairiku Senki* (`SLPS-03255`).
