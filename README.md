# Zoids Battle Card Game — Western War

An English localization for the Japanese PlayStation release of *Zoids Battle Card Game: Seihou Tairiku Senki* (SLPS-03255), running on the Windows PSXRecomp REFERENCE build.

The project includes English text tables, a staged launcher, and an edited OpenGL texture pack. The stock disc image, extracted game files, runtime binaries, and saves are supplied locally.

## Run the English build

1. Prepare the Zoids Windows REFERENCE build using [the runtime setup below](#prepare-the-reference-runtime). If you already have the patched build, continue with your retail disc.
2. Place your SLPS-03255 CUE/BIN pair in this directory. Keep the CUE's track reference correct and use the base name `Zoids - Battle Card Game - Seihou Tairiku Senki (Japan)` for both files.
3. Run the following in PowerShell with Python 3.11 or later available.

```powershell
python -B -X utf8 tools/extract.py
& .\tools\run_recomp.ps1
```

On Windows, you can also double-click `Play Zoids.bat` to launch the English build directly without changing your PowerShell execution policy. Pass `-Launcher` to open the PSXRecomp pre-game launcher (for audio, video, controller, and mod settings), `-Renderer opengl|software|vulkan` to override the graphics backend, or `-ProjectDir`, `-BuildDir`, and `-ToolchainBin` to select a different build location. The launcher stages its own configuration, runtime, and test saves under `work/localization-runtime/<port>/`. English is the default. Pass `-Lang jp` to play in Japanese. In-game memory-card saves work across languages. Emulator savestates must match the runtime's RAM size. When copying an English emulator checkpoint, keep its `.pst` and matching `.hdres` together to preserve translated menu and card artwork.

### Prepare the REFERENCE runtime

The launcher uses the Zoids game project's generated C, matching Ninja objects and runtime source. Generate the game project for SLPS-03255 with the name `ZoidsBattleCardGame` and the Retcomm Windows CMake/Clang toolchain. The default project directory is `~/zoids-recomp/zoids-battle-card-game`. [PSXRecomp project setup guide](https://github.com/mstan/psxrecomp/blob/3bf9c8659362b106071862d3f9a3daa293d45506/docs/GAME_PROJECT_SETUP.md)

For a fresh project, run these commands from the localization directory before building the game. The patch adds the pointer-table support for English dialogue and the memory-card event stub used by the REFERENCE build.

```powershell
$project = Join-Path $env:USERPROFILE "zoids-recomp/zoids-battle-card-game"
$framework = Join-Path $project "psxrecomp"
$patch = (Resolve-Path tools/psxrecomp-reference.patch).Path
git -C $framework switch --detach 3bf9c8659362b106071862d3f9a3daa293d45506
git -C $framework apply --check $patch
git -C $framework apply $patch
```

In the Retcomm toolchain shell, configure and build the generated game project. The first English launch then compiles the localization-specific runtime files in this checkout.

```powershell
cmake -S $project -B "$project/build-reference" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ -DPSX_EXECUTION_PROFILE=REFERENCE -DPSX_DEBUG_TOOLS=ON
cmake --build "$project/build-reference" --target psx-runtime
```

## Status

- The audit covers 2,462 tracked translations, 13 functional keypad records, all 674 mapped card text slots, and all 82 Zoid type and ability slots. The runtime includes 19 Zoid labels outside the original inventory.
- Republic training ended on turn eight and Empire training on turn six. Each English Battle Results screen awarded 2,000 points and advanced to the campaign debriefing. A Stage 2 battle verified the English Custom and Move Phase headings and seven hand thumbnails after transferring a checkpoint to another emulator. Full campaign playthroughs remain open.
- A normal Free Mode sortie displayed English objectives, Player Turn and Enemy Turn banners, and the Draw, Custom, Move and Fight phases. Card selection and the equip-target screen were spot-checked in-game.
- All 15 scripted Yes/No prompts displayed in English at a battle checkpoint. Both answers advanced every prompt. During ordinary play, declining Pass returned to the map and accepting it started the enemy turn. [Scripted choice checks](TESTING.md#scripted-yesno-choices)
- To reuse a registered deck slot, open Hand at Operations Base, choose the deck, confirm its name and finish editing with 40 cards. Deck Select offers no delete command for an occupied slot. [Deck editor checks](TESTING.md#deck-editor-and-free-mode)
- The audit covers 139 references to short dialogue fragments outside the original inventory. The English runtime inserts player names, card names, and amounts before wrapping the text to fit the battle panel.
- Moonbay’s Supply shop displays English pack names, prices, receipts, and rewards. In both campaigns, Booster Pack 1 unlocks after Stage 7 and Booster Pack 2 after Stage 13. The stage title cards and six in-game shop checks establish the milestones. See the [mission names and test conditions](TESTING.md#supply-purchases-and-rewards).
- Trade Mode loads the eligible cards from both saves. An Iguan for Shield Liger exchange was verified in both saved inventories. Memory-card prompts use separate English wording for loading, saving and overwriting.
- All 274 card thumbnails carry the English rule or stat panel from the matching full-size face, including captured dimmed variants. The full-size Zoid cards include 49 printed special rules, 81 English dimension strips, and twelve pilot or variant captions. Both Liger Zero variants show the +200 frontal melee bonus from the retail combat calculation. Range and movement modifiers on 67 Zoid faces use the values in the game's card records. All 119 Japanese rule records used by the 193 Custom, Event, and Pilot faces have been reviewed. The 32 Pilot terrain badges and the equipment and property markings on 88 Custom faces are in English. All 274 full-size faces have in-game captures. Their artwork and nameplates matched the English pack. The printed regions on every face also matched the English rendering more closely than the original disc artwork.
- Revised 96 English records across the North Europa campaign and related messages. The scout encounter, Bront Plain base report, and Imperial withdrawal order each fit on one page.
- All 153 Movie Album entries played through in the English game and returned to the selected tile. Special clips use an English SP badge. The Zoid Album has also been spot-checked. The English OpenGL runtime overlays the opening's title, dialogue, map labels, and battle phase. Both the moving banners and the printed text on the Whale King and Missile Pod faces show English names and rules.
- The five ending-credit textures have English titles, roles, and names. The English runtime reads the original background pages from the mounted disc so the roll can continue after the campaign.
- The offline audio screen covers all 155 movie clips. The per-clip review records 59 candidates for listening. It found no dialogue reliable enough to add a subtitle.

## Edit and audit

Run these commands after editing the Python translation dictionaries. Texture builders use Pillow and the locally extracted files. Rebuilding captured fade variants also requires local texture dumps from a `-TextureDump` run.

```powershell
python -B -X utf8 tools/build_phase2.py
python -B -X utf8 tools/build_card_short.py
python -B -X utf8 tools/update_text_tracker.py
python -B -X utf8 tools/audit_translations.py
```

The texture builders are `tools/build_ui_textures.py`, `tools/build_stage_titles.py`, `tools/build_card_faces.py`, and `tools/build_credits.py`. The launcher loads the three live translation tables and the pack under `work/localization-textures/SLPS-03255/`.
