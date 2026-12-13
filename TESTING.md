# TESTING.md — Running and Verifying the Build

---

## 1. Launch commands

### Windowed English build (normal play)

```powershell
powershell -ExecutionPolicy Bypass -File tools\run_recomp.ps1 `
  -BuildDir build-reference -Port 4371 -Lang en
```

A fresh copy of the tracked files extracted 198 game files from the retail image and built the English runtime using the prepared Zoids REFERENCE objects. Launching without `-Lang` loaded 1,580 texture replacements. Mode Select displayed all five options in English and the runtime reported 2,581 redirected pointers with zero pending. A second boot with `-Lang jp` displayed the Japanese labels and applied zero redirects. The framework patch was separately applied to pristine copies of both affected files at the pinned revision. Both resulting sources matched the tested framework checkout.

### Headless build (automation / screenshots)

```powershell
powershell -ExecutionPolicy Bypass -File tools\run_recomp.ps1 `
  -Headless -BuildDir build-reference -Port 4371 -Lang en -Capture
```

`-Capture` enables the string inventory scan. Leave it off for normal play; it costs CPU.

### Staged build

The launcher uses the REFERENCE build as input and stages the executable, config, current tables, and mod catalog under `work/localization-runtime/<port>/`. English uses the local CMake/Ninja toolchain to rebuild the translation runtime on the first launch. It reserves expanded guest RAM for translated strings, away from the original game's asset buffers and stack. The stage uses the config from its own directory. Test saves are scoped to the port. Use `-SaveDir` to point to a copy of an existing memory card.

Use the in-game memory-card save to move between Japanese and English. Emulator savestates record RAM geometry, so a 2 MiB state from an older English build or the Japanese launch cannot load in the current 8 MiB English runtime. Start from a fresh boot when the translation tables change between test runs.

When moving an English emulator checkpoint between test sessions, copy the slot's `.pst` and matching `.hdres` together. The English runtime records which native VRAM uploads correspond to DuckStation replacement textures. The renderer resolves those uploads against the installed pack on load. Older checkpoints without this file can display the original Japanese artwork until the game uploads those textures again.

For a regression check, save on Mode Select, enter Scenario Mode, then restore the checkpoint. All five English mode labels matched the pre-save capture, both in the same session and after transferring the file pair to a fresh emulator. Loading a copy of the same `.pst` alone displayed the five Japanese labels. On Republic Stage 2, the Custom Phase heading and the seven card thumbnails in Hand also matched their pre-save captures after transfer.

To test the original UI, launch with `-Lang jp`. To test English without the texture pack, add `-NoTextures`. To collect more OpenGL textures, use `-TextureDump`. The dump and replacement folders live under `work/localization-textures/SLPS-03255/`.

```powershell
python -B -X utf8 tools\build_ui_textures.py
python -B -X utf8 tools\build_stage_titles.py
python -B -X utf8 tools\build_card_faces.py
```

The renderer uses the staged OpenGL pack automatically in English. Use `present_shot` in a windowed session to inspect replacement pixels. `screenshot_file` captures native VRAM with the original artwork.

---

## 2. Debug server

The runtime listens on TCP `4371` (one JSON command per connection).

Useful commands:

| Command | Purpose |
|---|---|
| `{"cmd":"xlate","sub":"stats"}` | translation counters and pointer status |
| `{"cmd":"xlate","sub":"reload"}` | reload TOMLs (pointer tables may need a moment to repair) |
| `{"cmd":"screenshot_file","path":"..."}` | write a 320×240 PNG from VRAM |
| `{"cmd":"read_ram","addr":2147585248,"len":64}` | read guest RAM |
| `{"cmd":"get_registers"}` | PC/SP/GPR snapshot |
| `{"cmd":"savestate","op":"save","slot":0}` | save a state |
| `{"cmd":"savestate","op":"load","slot":0}` | load a state |
| `{"cmd":"set_input","buttons":"0xDFFF"}` | hold Circle (PS1 active-low) |
| `{"cmd":"clear_input"}` | release the input override |
| `{"cmd":"vram_peek","x":0,"y":0,"w":128,"h":128}` | VRAM dump |

Button bits: Start `0x0008`, Up `0x0010`, Right `0x0020`, Down `0x0040`, Left `0x0080`, Triangle `0x1000`, Circle `0x2000`, Cross `0x4000`, Square `0x8000`. Clear a bit from `0xFFFF` to press that button. Circle confirms and Cross goes back in the stock menu controls.

Helper scripts:

```powershell
python -X utf8 tools\recomp_input.py --port 4371 --press start:0.8 --wait 5 --shot work/test.png
python -X utf8 tools\ram_probe.py regs --port 4371
python -X utf8 tools\ram_probe.py read --port 4371 --addr 0x800EAB2C --len 16
```

For English texture checks, add `--hires` to `--shot` with the OpenGL renderer. This captures the rendered surface, including translated textures, in hidden OpenGL sessions as well. The default capture reads native VRAM. Relative output paths resolve from the directory where the helper runs.

The input helper sends active-low masks and reports rejected requests with the command and port. Use `sub` to choose an `xlate` action and check for `xlate.reloaded: true` after a reload. Use `op` for `savestate`, choose a slot from `0` through `11`, and check that the reply echoes the requested slot and operation. Wait for a completed file after requesting a save state or `present_shot` capture.

---

## 3. Fast memory-card check

The original test savestate slot 0 is at the memory-card dialog in the 2 MiB runtime. For English, use a fresh boot or save a new snapshot at the same dialog in its 8 MiB runtime.

```python
{"cmd":"savestate","op":"load","slot":0}
```

Wait a few seconds. Expected text:

- `Checking card`
- `Please wait...`
- `Don't remove card`
- `No Zoids Battle Card Game data on this card.`
- `No scenario.`

The saved state may be from an older table; the runtime's idle sweep repairs the pointers within a few frames.

Two disposable card images exercised failure paths. Changing one byte of the saved Empire point balance made Scenario Load show “Could not load game data.” Retrying produced the same message and Back returned to the title. The fixture still differed from the earned card by that one byte. On a separate formatted card, fifteen single-block files occupied all the space. Choosing Save at Operations Base showed “Not enough free space.” Confirming returned to the same 12,500-point base and the entire card remained byte-identical. An OpenGL capture of the load failure included the English SAVE DATA heading above the message.

To exercise native saves, launch English with the full translation and texture packs and a disposable `-SaveDir`. Clear Republic training and use **Operations Base → Save**. Confirm the first write, then return to **Save** and confirm **Overwrite save?**. Both operations should return to Operations Base. In the regression test, both writes produced the same 128 KiB `card1.mcd` as the control run from the same checkpoint with translations disabled. The card contained one `BISLPS-03255` save block.

To boot with an archived native save, copy it to `card1.mcd` in the test `-SaveDir`. The runtime opens `card1.mcd` and `card2.mcd`. From the title screen, choose **Scenario Mode → Load Game**, move to the occupied campaign row, and confirm with Circle. A cold English boot with the full translation and texture packs restored the saved commander and 2,000 points at Operations Base.

---

## 4. Test checklist

### Battle startup regression

In Free Mode, select the Republic and Ocean World. Sortie with the Republic deck and place a Shield Liger. Confirm deployment and wait for the opening objective panel. It should display `Rout/raze base` and `Lose: Wipeout`. Confirm the panel and check that the renderer keeps advancing on the battle map.

The retail battle script renderer uses a 30-byte stack buffer for each line. The objective and deployment rows allow fourteen fullwidth glyphs plus the terminator. The translation audit checks those emitted rows against this limit. Use `python -B -X utf8 tools/audit_battle_script.py --csv` to list lines that exceed the original width in script groups that wait for confirmation.

The advance icon leaves thirteen cells on the third row. In the Brachios orders, “Our base falls” wrapped its final word onto a second page. The revised “Our base lost” fits on the first page. The audit checks the third pointer in each three-row objective and deployment script. It flagged 42 slots with the earlier translations and zero with the revised table.

An isolated briefing replay displayed the orders to defeat Gustav, three Ligers, Red Horn, four foes, four Gators and Brachios. The Gojulas Ogre, Red Horn and deployment panels also showed their final conditions on one page. Two ruins exchanges were replayed in retail fragment order, including the order to grab the loot and the report of the Gaigalus force's defeat.

The English runtime wraps those groups to fourteen glyphs and displays up to three lines per page. For a pagination regression test, use a disposable English stage and two objective lines that wrap to five lines total. Confirm only after the indicator appears. The first confirmation should advance to page two and the second should resume the battle. Save and reload on the second page to check that confirmation still returns to the original script. Keep the fixture text and save files local.

Add `--choices` to the script audit to scan prompts followed by Yes/No. Choose Pass from the empty-tile command menu and wait for both answers. Repeat from the same battle checkpoint to test declining and accepting the prompt.

For dialogue with substituted values, check a greeting after naming the commander, a card acquisition or equip message, and the shop price prompt. Check that the name or number appears and that confirmation returns to the original script. In a disposable test, use a card name that pushes the message onto a second page and check each line against the fourteen-glyph limit.

In Scenario Mode, start a new Empire campaign. Accept the built-in name and check `Welcome, Commander.` in the briefing. Repeat with names entered on the Latin and kana keypads. The runtime check confirmed that `AB` and `あ` each appeared in the greeting and matched the values in the profile and active scenario. The translation hook excludes both native name-copy calls. It renders the exact Japanese default as `Commander` when expanding briefing dialogue.

### Campaign briefing map

From a fresh English boot, select Scenario Mode, New Game, and the Republic. Enter a commander name and advance the opening briefing until the map appears. The red Gaigalus and blue New Helic City labels fit their original boxes. The OpenGL check used that route and reloaded the texture pack while the briefing was on screen. The six overlays cover three original palettes in both draw modes.

The same campaign continued into the training mission through the original controls. The briefing review rewrote 35 text entries in display order. A running English build resolved sampled lines from the operation briefing to the updated English and reported zero pending pointer redirects. In the training mission, check the `PLN` terrain badge during Move, then select a destination and confirm the Zoid's facing. The OpenGL test moved a unit and displayed the localized badge on its new tile.

Moving the lead Zoid into enemy territory on turn two opened the combat lesson. The movement and combat pass rewrote 32 entries, including instructions for facing, melee, counterattacks, and the `Fix` command. A replay from a disposable checkpoint showed the revised combat pages in the game. On Republic Stage 2, deploy Shield Liger and Command Wolf, then choose End in Custom Phase. Save on the Move command menu and transfer the checkpoint and its texture file to another English emulator. The restored `MOVE PHASE` heading matched the live heading pixel for pixel.

The combat lesson uses `Atk`, matching the command menu. The running campaign resolved the revised prompt and opened the green targeting overlay for Godos and Gojulas. On turn five, Shield Liger moved adjacent to Iguan, resolved the Normal Attack dice and animation, and opened the card lesson. The revised draw, discard, and equipment prompts fit the fourteen-character dialogue rows. Check that the discard instruction appears as a single page and that the equipment prompts name `Gear` and `Rmve`, matching the Custom Phase command menu.

From a fresh English boot, enter Free Mode as the Republic, choose Ocean World, and deploy Shield Liger in the first slot. The opening objective camera shows `SHL` on shallow water. End the Custom Phase, enter Move, and move the cursor up three tiles to see `DEP` on deep water. Both badges appeared in the live OpenGL renderer.

In Republic training on turn six, equipping Missile Pod on Shield Liger raises `WR` from `0/3` to `1/3`. Open `Rmve` and select Shield Liger to see Missile Pod in its occupied slot. Confirm removal and check that `Rmve` is disabled when the last card is removed. Both actions were tried on the campaign checkpoint.

After defeating the first Iguan, check the Event Card lesson. It should explain the limit of three Event cards on either turn, how to select a card through `Hand`, and when to press Triangle during the enemy turn. Two Japanese sentence endings are shared with the Custom and deck lessons. The revised English endings were checked at all four live pointer slots so each lesson reads correctly.

The Republic training mission was cleared through regular gameplay on turn eight. The live English Battle Results plate displayed 1,000 Assault Points and 1,000 from two defeated Zoids, for 2,000 Total Points. Confirming the results opened the next Republic briefing.

Empire training ended on turn six after Saber Tiger defeated the second Godos. Battle Results showed 1,000 Assault Points, two Zoids at 500 each, zero base points and 2,000 Total Points. Confirm opened Prozen's debriefing. Operations Base retained the points and Sortie opened the Stage 2 route at Midas Estuary.

The Empire victory run resumed a checkpoint after a card draw stalled. To check the repair separately, replay turn four from before the first Godos falls. The English runtime reads the drawn card's artwork from the mounted disc. With capture logging enabled, the replay recorded page 98 of `TIM/ZOIDCARD.TIM` and reached the turn-five Custom Phase without a reload.

The two route atlases in `W_MES.TIM` contain 14 and 16 engraved place plaques. All 30 English replacements were inspected together. Midas Estuary was also checked on the Empire route. Returning to Operations Base with Save highlighted showed all five command labels in English.

After the post-training briefing, check `Sortie`, `Info`, `Hand`, `Supply`, and `Save` at Operations Base. Supply displays `Buy` and `Cancel`. Choose Sortie and check `New Helic City` on the Stage 2 route map. The OpenGL run verified these labels and the shorter acquisition and supply instructions.

The memory-card regression covers both writing after restoring an Operations Base checkpoint and loading through Scenario Mode after a fresh boot. See the native save checks above for the expected card contents and restored profile.

The Stage 13 `Road to Gaigalus` and Stage 5 `Imperial Capital Gaigalus` overlays match the city spelling in the briefing map and dialogue. A pixel comparison confirmed that the corrections only change the title line. Live playback of both later stage captions is still pending.

### Movie inventory and opening playback

`analysis/MOVIE_INVENTORY.csv` records 155 clips from the retail disc. The opening has 1,544 frames at nominal 15 fps. The TOMY logo and 153 small clips use nominal 30 fps. `duration_seconds` describes the encoded clip. The game can leave playback earlier. Every clip has an XA audio stream. Two pairs have identical encoded audio, recorded under `matching_xa`. Whether a clip contains speech or readable text still requires review.

Run the inventory against the original BIN. To review a clip locally, extract it into the ignored `work/` directory. The clip export preserves 2,352-byte sectors, including the XA audio. Ordinary file extraction uses 2,048-byte sectors and truncates audio data.

```powershell
$DiscPath = 'Zoids - Battle Card Game - Seihou Tairiku Senki (Japan).bin'
python -B -X utf8 tools/audit_movies.py $DiscPath
python -B -X utf8 tools/audit_movies.py $DiscPath --album-exe extracted/SLPS_032.55
python -B -X utf8 tools/audit_movies.py $DiscPath --extract M/OP_MOVIE.STR --output work/opening-review.str
```

For an in-game playback check, start a fresh English stage. During the opening, `cdrom_state` reports mode `0xE0`, seek MSF `[2, 19, 51]` (LBA 10326), and a `last_sector.lba` inside the opening extent. `fmv_state` reports active XA and an increasing MDEC decode count. The test run observed 1,415 sectors over 566 emulator frames, which agrees with 150 sectors per second at 60 Hz.

`translations/zoids.movie_captions.json` maps the captions to zero-based movie frames. The start frame is inclusive and the end frame is exclusive. Caption boxes use the original clip's pixel grid. For banners that rise, `top_rows` sets the vertical position for each frame. Card faces share a motion track for their horizontal position and fade. The renderer clips face lettering at the right edge of the movie while preserving its position on the card. The opening's delivered disc position typically leads the visible frame by four frames in the tested runtime. During the moving-card shot, short luma signatures identify the displayed frame when disc timing is off by a frame. The English build checks frame ranges, box placement and text fit before linking. OpenGL draws captions at presentation time with the original XA audio.

Use `present_shot` to inspect the composed image. The movie title appears around LBA 15446. Two briefing shots follow around 15796 and 16076. During a passage with captions, skip with Start and confirm the next screen has no movie text. For a resume test, save in a disposable slot during the title and restore the state after leaving playback. Confirm the title captions reappear at the same position in the movie.

The opening's map shows Gaigalus and New Helic City. In the battle preview, inspect the Battle Phase heading and the English names and rules on both the blue name banners and the card faces. Whale King moves one allied Zoid six squares regardless of terrain. Missile Pod adds 100 attack and one range and shows its ranged and melee markings. Check movement and the transition to the following shot around LBA 16986–17360. The windowed REFERENCE run returned to the localized interactive title after normal playback and cleared the movie overlay immediately after a Start skip. The first interactive title frame sampled after skipping from a restored state still showed the Japanese title artwork.

A new windowed REFERENCE pass used a disposable state to reach the opening. The English rules boxes landed at the source card positions in all six sampled frames while the cards slid and clipped into view. The Missile Pod lettering faded with the card and had cleared by the following dialogue shot.

The `--album-exe` report reads the original executable's catalog order and checks every tile against the disc. The 17 pages contain 63 melee, 63 ranged, 11 special, and 16 Custom/Event clips. TOMY and the opening are boot clips. In Album Mode, select Movie Album. Use L1 and R1 to change pages. A disposable RAM fixture unlocked the 153 original grid entries. Each tile was selected with the directional controls in the English OpenGL build. The CD reader advanced inside the corresponding STR extent, a playback frame was captured, and the clip finished without a skip input. After each clip the cursor returned to the same tile, and the nine-tile image region matched the pre-playback capture. The first and last sampled sectors and the mean pixel difference on return are listed in [the playback audit](analysis/MOVIE_ALBUM_PLAYBACK.csv). The locked tile next to Death Saurer displayed `SECRET` and did not seek to a clip on confirm. Geno Saurer displayed the red `SP` badge beside its English name.

Death Saurer's ranged clip on page 8 previously stalled in the guest file search. The staged English runtime resolves small STR paths against the mounted disc's filesystem and passes the result to the original movie player. The boot clips use the guest file search. On a fresh English run, Death Saurer's ranged clip sought to LBA 93501, displayed decoded frames with XA active, and returned to page 8. Geno Saurer's special and All-Direction Shot replayed with XA active in the same run. A disposable opening state also showed the English movie title and returned to the localized interactive title after Start.

The TOMY logo's visible wording is already English. Sampled frames across all 153 small clips showed Zoid and weapon animations.

### Movie audio screening

`analysis/MOVIE_AUDIO_REVIEW.csv` covers all 155 STRs. FFmpeg decoded the single XA stream in each clip at 16 kHz. Silero VAD 6.2.1 screened 261 distinct left and right signals and marked runs of five or more 32 ms windows at or above 0.35. Whisper.cpp 1.9.6 ran Japanese recognition on every clip and a second pass on 101 channels across 59 flagged clips. The Audio Spectrogram Transformer scored speech and other sound events on each mix. The review includes the clips with a speech class score of 0.05 or above. [Silero VAD](https://github.com/snakers4/silero-vad/tree/v6.2.1) · [Whisper.cpp](https://github.com/ggml-org/whisper.cpp/tree/v1.9.6) · [Audio Spectrogram Transformer](https://arxiv.org/abs/2104.01778)

The opening's strongest tag was music and neither channel produced a voice interval. The logo's short flagged interval corresponded to percussion tags and transcriptions that described music. Most flagged clips had strong effects tags or recognition that changed between channels. The pass found no dialogue reliable enough to subtitle. The 59 flagged clips still require listening. The remaining 96 were unflagged by the screen. It did not cover the separate in-game sound banks.

To listen to a flagged clip, use the file path and times in the CSV. The timestamps are relative to the start of its decoded audio. Extract the STR from your own disc with `tools/audit_movies.py --extract` and use FFmpeg to play or decode its audio stream.

### Ending credits

`W_MES3.TIM` holds five 256×256 texture pages. Each page supplies two successive columns to the credit roll. `python -B -X utf8 tools/build_credits.py` rebuilds both draw modes from the retail archive and preserves the Japanese release's order, colors, and existing Latin labels. Two given-name readings, Naruko Nishikubo and Hisanao Takahashi, remain provisional. [Retail credit transcription](https://raido.moe/staff/ps1/ps1_zoids_battle_card_game.html) · [Act Japan staff records](https://gdri.smspower.org/wiki/index.php/Act_Japan_%28credits%29) · [Related TOMY credits](https://www.mobygames.com/game/62328/fighting-fury/credits/ps2/)

The English runtime reads the requested background page from `TIM/W_MES4.TIM` through the mounted disc and leaves the credits' drawing and audio sequencing in the game. A disposable REFERENCE fixture opened the original credits routine from deployment. In windowed OpenGL, the original backgrounds changed behind the English scroll. The publisher credit appeared on the last page and the original English TOMY card followed. The full campaign route still needs a separate pass.

### Text

The complete Zoid album check opened each of the 81 full-size faces from a disposable album save. The rendered portrait and measurement strip were compared with their corresponding pack texture. Bear Fighter TP lists quadrupedal and bipedal measurements in that order. Its weight is 45.6 t in either stance. The card-by-card sources and variant notes are in `analysis/ZOID_PRINT_REFERENCES.csv`.

Four further dimension strips were checked against printed cards. Shield Liger weighs 92 t and Dibison weighs 230 t. Gojulas the Ogre and Gojulas HG-1 both measure 26 m long and 21 m high, but their printed weights are 230 t and 235 t respectively. Pixel comparisons on the regenerated full-size and miniature textures confined the changes to the measurement strip. [Shield Liger](https://ameblo.jp/bluekoara/entry-12251255197.html) · [Dibison](https://ameblo.jp/bluekoara/entry-12251885771.html) · [Gojulas the Ogre](https://ameblo.jp/bluekoara/entry-12256766101.html) · [Gojulas HG-1](https://ameblo.jp/bluekoara/entry-12257648175.html)

Open Hand in Republic Stage 2 and compare the selected Zoid Core Booster with the six dimmed cards. Its rule and equipment badges should appear inside the thumbnail. Move the cursor to check the adjoining cards. Open the same card in the Card Album for the larger lettering. The thumbnail builder uses the matching English face for the printed panels and the retail miniature for the surrounding picture and frame. Compare each generated thumbnail's alpha channel with its original palette capture or disc miniature at the same scale. A fully transparent palette should also hide the name and rules.

In the Card Album, Geno Saurer's specification strip reads 23 m long, 11.7 m high, and 112.8 t. The compact Geno Breaker RS face has its strip directly beneath the caption “Piloted by Raven.” The Death Stinger cards distinguish land and sea dimensions. The two lengths are 19.4 m and 28.8 m, the heights are 10.7 m and 4.6 m, and weight is 320 t in either form. The measurements and captions were checked against photographs of the printed cards. [Geno Saurer](https://ameblo.jp/bluekoara/entry-12253089685.html) · [Geno Breaker RS](https://ameblo.jp/bluekoara/entry-12367147043.html) · [Death Stinger](https://ameblo.jp/bluekoara/entry-12262353989.html)

The Zoid face pass compared the game's printed rules against matching retail card photographs. Check the built-in weapon label and HP cost on Geno Saurer, a preserved targeting diagram on Gojulas V1, and the denser rules on the compact Geno Breaker RS and Blade Liger BS faces. Liger Zero cards 79 and 80 have identical effect bytes `1C 25` in the six-byte records at `0x800ECB98 + 6 × card ID`. For frontal melee, effect `0x25` shares the Black Rhimos handler at `0x800753D8`. The instruction at `0x80075430` adds 200 to attack power. For an L-type target, effect `0x1C` sets melee power to 700 at `0x800750D4` before directional bonuses. Both lines were visible on the Imperial and Republic detail faces in the running Card Album and on both rebuilt thumbnails. Check the frontal qualifier on Iron Kong PK, Black Rhimos, and Hammer Rock. [Geno Saurer card](https://ameblo.jp/bluekoara/entry-12253089685.html) · [Republic booster photographs](https://jp.mercari.com/item/m65897994071) · [Geno Breaker RS card](https://ameblo.jp/bluekoara/entry-12367147043.html) · [Blade Liger BS card](https://ameblo.jp/bluekoara/entry-12368697968.html)

The OpenGL album test opened Geno Saurer, Gojulas V1, Geno Breaker RS, Blade Liger BS, Heldigunner DT and Ultrasaurus. A disposable state exposed locked entries and the two compact variants for rendering. A pixel comparison with the prior pack found changes limited to the rule bands of 29 faces and confirmed that the targeting diagrams were preserved.

The first Custom, Event, and Pilot review checked 31 distinct rules against the Japanese game text. These rules appear on 59 faces. A pixel comparison across all 274 full-size textures found changes confined to the rule boxes on 49 faces. A disposable Card Album fixture verified readable rules on Long Cannon, Float Unit, Self-Destruct, External Charged Particle Cannon, and Irvine. A fresh English launcher resolved all five revised live text slots. Check that Float Unit says Saboteur cannot discard it and that Self-Destruct includes nearby allies and bases.

The next review checked 28 more rules used by 52 faces. In the Card Album, compare Flamethrower's forest squares with Coolant Sprayer's water squares. Both convert the affected squares to plains. Check that Pile Bunker can discard the target's Armor Custom Card and that Laser Sword ignores the target's equipped Custom Card effects. The fresh English launcher resolved the corrected live rule fragments. Check the complete name band on both Assault Landing Capsule variants. All 70 Event name bands now use their full width, which covers the original lettering on long titles.

The third review checked 33 more rules on 45 faces. In the Card Album, one Moonbay variant reduces incoming damage by a die roll times 100. The other transfers that much HP from Gustav to an adjacent Zoid instead of attacking. Hanna Hanna refers to Prozen, and Security Unit names Diversion Agent and Saboteur. A fresh English launcher resolved the shared Moonbay, Whale King, and Neo Turtle Ship fragment in context. The terrain exception appears in the two transport rules. The complete English names on the gold-framed Organoid Shadow and Organoid Zeke faces were verified in the same disposable album fixture.

The final rule review checked 27 more records used by 37 faces. The face builder requires reviewed wording for every rule mapped by the original executable, covering all 119 distinct rules and 193 faces. In a disposable Card Album fixture, verify Lightning Strike's neutral-territory targets, Lady Coral's incoming penalties, Lilie Hartmann's attack-only healing, and the variant of Strike Long Claw that excludes Gustav and Stealth Viper. A fresh English run resolved the corrected live lines for Lightning Strike, Lady Coral, and both Strike Long Claw restrictions.

The 32 Pilot terrain badges use `MTN`, `FOR`, `SND`, `AIR`, and `WTR`. Check Moonbay, Karl L. Schwarz, Kirsche Hartriegel, Sulis Claret, and Burgan Dane for one of each label. Schwarz's printed badge is Forest, matching the rule text and the original green badge. Raven has an empty badge area. The image audit isolates these edits to the badge interiors.

The 88 Custom faces use `R` for ranged, `M` for melee, `MOV` for movement, `DEF` for defense, `MOD` for modification, and `REP` for repair. `SET` marks a standalone effect that uses the card's own values, while `1X` marks a consumable. Check All-Direction Shot for `1X` and two attack categories, External Charged Particle Cannon for `SET`, and Organoid Zeke for all three of its equipment categories. The 38 property marks were checked against the source artwork. [Printed card legend and examples](https://ameblo.jp/bluekoara/entry-12333276193.html) · [Organoid Zeke retail card](https://ameblo.jp/bluekoara/entry-12368425484.html)

Scroll through the Card Album to check `Zoids`, `Pilots`, `Custom`, and `Events`. All four headers were verified in the native OpenGL renderer after loading a disposable album state. The renderer now receives an eight-cell label specific to the album's drawing calls. The separate `Event Card` and `Pilot Card` text slots retained their full wording in the same run.

- [ ] Memory-card dialog is clean English, no tail bleed.
- [ ] Opening story: 10–20 consecutive lines, no clipping.
- [ ] Battle voice/tutorial prompts are English.
- [ ] Card album: 10+ cards across Zoid/Pilot/Custom/Event.
- [ ] Card detail: effect text reads in order.
- [x] Deck selection, name entry, category list, card preview and registration displayed in English.
- [x] Supply greeting, pack selection, price, purchase receipt, insufficient-points warning, and exit prompt displayed in English.

### Runtime

- [ ] `ptr_pending = 0`.
- [ ] `msg_inplace = 0`.
- [ ] No crash during scene transitions.
- [ ] Savestate load repairs pointers.
- [ ] Stack/scratch doesn't collide during battle/FMV.

### UI/graphics

- [ ] Title and Mode Select labels are English throughout the fade and selection states.
- [ ] Result, trade, and memory-card headings render in English.
- [ ] In the Stage 2 deployment roster, use Left and Right to cycle stat pages. Check `MOV` on the movement page, `RNG` beside `FWD` on the range page, and `HP`/`WR` and the terrain badges on their own pages.
- [ ] Name entry opens the Latin table in English and can switch to both kana tables.
- [ ] Card-face localization and the remaining texture discovery are tracked in the completion plan.

---

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| Build link fails with “Permission denied” | Stop the running `ZoidsBattleCardGame.exe`; the exe is locked. |
| Game exits after ~14–19 s | Starvation watchdog. `run_recomp.ps1` sets `PSX_STARVATION_TIMEOUT_US=0`; if launching manually, set it too. |
| No window | Check the process; run without `-Headless`. Look at the `.err`/`.out` log. |
| Port 4371 already in use | Kill the old process or use another `-Port`. |
| D-pad doesn't move a menu via debug input | Use a real controller/keyboard; debug injection is not equivalent for all menu code. |
| Pointers look original after loading a savestate | Wait a moment; the idle sweep re-applies them. |
| Translations not loading | Check the staged config path in the log and the three TOMLs under `work/localization-runtime/<port>/translations/`. |

---

## 6. Evidence capture

- Screenshots: `work/*.png`
- Memory-card evidence: `analysis/phase2_hash_memory_card.png`, `work/audit_mem.png`
- Translation stats: `analysis/PHASE4_VALIDATION.txt`
- Build logs: `.err` and `.out` files at the prefix given to `-Log`.

When reporting a bug, include:
- screen/scene,
- card or line ID if known,
- screenshot,
- `xlate stats` output,
- whether it reproduces after a fresh boot.

## Card and menu audit

The SLPS-03255 catalog contains 81 Zoid, 88 Custom, 70 Event, and 35 Pilot cards. Check both the 512 × 640 detail face and the 192 × 256 thumbnail. The thumbnail pack includes 505 normal and captured palette variants. The full face carries the complete English name. A thumbnail can use the existing compact card label when the full name exceeds its printed band.

All 274 detail faces have been checked in the running OpenGL Card Album. The first 230 used an album-selection fixture. The remaining 44 used an unlocked test collection and the original Pilot, Custom and Event rows. The game stores Zoid IDs and the other three card types' IDs in separate ranges in its album list. Its ordinary grid contains 268 positions.

The capture comparison aligned each portrait and checked the nameplate. It also compared 678 printed regions against the English replacement and the Japanese disc image. These covered titles, dimensions, stat panels and printed special rules on Zoids, plus titles and printed rules on Custom, Event and Pilot cards. Every region was closer to the English image. This checks which artwork the game presents. The rule and stat values have separate source checks.

| Menu family | Evidence | Coverage still open |
| --- | --- | --- |
| Mode Select, Scenario, Free Mode | Opened all five branches from Mode Select. Checked Scenario commands, the empty-card message, nation selection and the names of all eight Free Mode maps. | Playing each Free Mode map |
| Trade | Exchanged Iguan for Shield Liger between two populated memory cards. Checked both offer lists, overwrite prompts, saved inventories and cancellation with two offers on the table. | — |
| Album | Opened the English album selector. Card detail, Zoid Album and Movie Album have in-game captures. All 153 Movie Album clips returned to their selected tiles. | Unlock progression through normal campaigns |
| Options | Changed sound, button mapping and battle animations in a battle, saved to a native card and checked all three after a cold restart. | Info actions under alternate layouts |
| Deployment, deck and gameplay | Checked deck creation and editing, the registered-slot controls, card targeting, turn banners and all four battle phases. See the scripted choice checks below. | Triggering the situational card effects in ordinary battles |
| Operations Base, Supply, Save | Checked all five Operations Base commands, both shops' stage requirements and the battle save overwrite prompt. | Playing the late unlock missions through victory and checking other card errors |
| Battle Results | Both training victories displayed English results, awarded 2,000 points and opened the debriefing. | Full campaign playthroughs |

To reproduce the trade check, put a copy of the same campaign save in each slot. Each copy in this test held two Iguan and two Shield Liger cards. Select an empty offer space in each row and press Circle to choose a card. Offer Iguan from slot 1 and Shield Liger from slot 2. Press Start, confirm the exchange, and save to each card. At each overwrite prompt, move up from No to Yes and confirm. The resulting memory-card files held one Iguan and three Shield Ligers in slot 1, and three Iguan and one Shield Liger in slot 2. The other 272 inventory counters on each card matched the starting save.

To check cancellation, propose a trade with one card in each row. With Type A controls, Cross at “Trade cards?” returned to both offers. Start reopened the same confirmation. Declining again and accepting “Exit Trade Mode?” returned to the title screen. SHA-256 checks of both memory-card files matched their respective starting copies.

The text audit checks 59 menu, 228 UI and 67 system records alongside 1,231 story records. Its pointer and coverage checks complement the screen checks above. A translated record alone cannot verify its order or fit in a scene.

### Deck editor and Free Mode

From Operations Base, select Hand and open an existing deck. Confirm the name to enter Deck Making. In the All list, Circle opens the card face and Cross closes it. Left added a third Chobham Armor and raised the deck count from 40 to 41. Right removed that copy and restored the count to 40. After renaming the deck to `RepublicA`, saving at Operations Base and cold-loading the native card, Deck Select showed the new name, 20 Custom cards and 20 Event cards.

An empty slot reads `New Deck`. Its former label clipped to `Register N`. Select the slot, confirm the default name and check that OK is disabled at zero cards. Adding 20 Custom and 20 Event cards enabled OK. Confirming it registered `Deck 2` in slot 2 alongside the original deck.

At Lake Hesperides, selecting the deployed Saber Tiger displayed Replace Zoid. Targeting an empty slot displayed Move Zoid and kept the deployment total at 16. With Red Horn in the other slot, Swap Zoids exchanged their positions and kept the total at 30. Moving Red Horn to the bottom-right removal target displayed Remove Zoid. Confirming emptied its slot, restored both Red Horns in the picker and reduced the total to 16. The deployment screen loads these captions when it opens.

**Registered deck deletion.** The retail Deck Select input handler at `0x8006B340` checks Confirm, Back, Up and Down. With a second registered deck highlighted, Circle opened Name Entry. Square, Triangle, Select, Start, Left, Right and all four shoulder buttons each left the selector pixel-identical to the starting screen. Repeated backspaces on the default deck name left its first character, and confirming entered Deck Making. Removing all 40 cards disabled OK. Confirming at zero left both registered flags set. Deck Select references the packed Change/Delete/Back text at `0x8001FF14` from `0x8006B264`. That text includes a `Del` label, but the tested selector offers no command to delete an occupied slot. Players can reuse the slot by renaming and editing the deck. In edit mode, Confirm on a registered slot selects state `0x80` at `0x8006B470`. Its transition calls Name Entry at `0x8006693C` with the selected slot index. The packed labels are loaded before the input loop.

On the Free Mode stage selector, cycle through all eight maps with Right, then reverse with Left. Check Forest Lake → Title Logo → Ancient and Ocean World → Octagon in particular. The selector reuses one texture row. Each English label writes all eleven cells to clear the previous name. After entering Free Mode with the rebuilt table, all eight name strips matched pixel for pixel between the two directions.

### Battle settings and save

On the Republic Stage 2 map with Type A controls, close the Move command list with Cross, move to an empty tile and press Circle. This opens Bin, Opts, Save and Pass. The command formerly labeled Swap ends the player's turn. In Opts, set Sound to Mono, Button to Type B and Battle to Off. Select Exit and confirm with Circle. In Save, the native card overwrite prompt defaults to No. Choosing Yes returned to the battle map.

Two fresh boots used copies of that same memory card. Scenario Mode → Load Game opened Operations Base. Scenario Mode → Continue restored the battle map with the deployed Zoids. Opening Opts there showed all three saved settings, including Square for Back and Cross for Info.

In title-screen Options, the Sound, Button, Battle and Exit help captions displayed in full at their retail widths of 14, 18, 17 and 8 glyphs. A shorter six-letter test caption on Exit exposed an extra glyph after the text. The builder now pads shorter captions and rejects longer ones for these four fields. The button legend showed Cross for OK on both Type C and Type D. After applying each layout, Cross opened Scenario Mode. Circle returned to Mode Select under Type C and Square returned under Type D.

In the resumed battle, Pass displayed “End your turn and let the enemy act?” across three lines with both answers on screen. Square declined and returned to the same map. From the same checkpoint, Circle accepted and the enemy's Custom Phase began.

### Scripted Yes/No choices

The retail script scan found 15 text groups immediately followed by the Yes/No command (`0x13`). Eleven cover battle prompts: using a named card, passing the turn, confirming a selection, using a card, the generic effect confirmation, Support Unit, recovery of another Zoid, Security Unit, Final Blow, Double Agent and the missile target. Supply has three purchase confirmations and one exit confirmation. The translation audit matches each prompt fragment to its retail pointer slot in the active English tables. The width audit includes the supplemental card-name token in the named-card prompt.

Eight related effect messages were checked in retail script order using a battle checkpoint. The hit bonus, shoreline movement, base HP transfer, four-card ordering instruction and its confirmation, territory damage, drawing after discards, and territory healing each fit on one page. The damage and healing reports say “All Zoids in your territory” because the affected area can also contain enemy Zoids.

At a disposable battle checkpoint, each group ran through the English interpreter twice. The test waited for the Yes/No overlay to render, pressed Circle for Yes or Cross for No under Type A controls, and verified that the interpreter left the choice command. All 30 inputs advanced. Every final prompt fit in the visible three-line panel. The situational card tests exercised the prompts directly. Testing their downstream effects in ordinary battles requires the relevant cards, targets and board state.

The repair, Final Blow, Double Agent and missile prompts now ask “Repair another Zoid?”, “Ally defeated. Play Final Blow?”, “Play Double Agent?” and “Fire a missile at this tile?” Each fit on one page with the Yes/No overlay. Both answers advanced each revised script. The generic selection and use prompts retain their original English wording at their other pointer slots.

On turn 11 at Lake Hesperides, open Hand during Move Phase and play Repair Unit. Select Red Horn, answer Yes to “Repair another Zoid?” and select Brachios. Answering No to “Is this okay?” returned to target selection. Selecting Brachios again and confirming restored Red Horn from 1,400 to 1,700 HP and Brachios from 200 to 500 HP. With a second Repair Unit, selecting Brachios first and declining another target immediately played the card. Brachios reached 800 HP and Red Horn stayed at 1,700 HP.

The compact labels are `SELF-REPAIR` for Self-Repair Unit and `REPAIR UNIT` for Repair Unit. The audit checks each of the 274 raw card name fields against the generated hash table. Substituting the old label in memory caused the audit to flag both Self-Repair Unit records, CEP 3 and 75.

The checkpoint also exercised 31 instructions for choosing cards, allies, tiles and firing directions. All 31 fit on one page. A separate replay of the revised High-Speed Beagle instruction showed the short card name and the complete question about which ally receives the pilot, with the advance marker visible. The script-width audit resolves the English at each pointer slot so it measures the wording used by that particular effect.

For all 15 prompts, a second check read the signed 16-bit answer at `0x80109682` after the overlay closed. With Type A controls, Circle returned +1 for Yes and Cross returned −1 for No in all 30 trials. The retail choice handler writes this field at `0x8004C3C8` and `0x8004C3B0`, respectively.

During Empire Stage 2 at Midas Estuary, ending the turn with eight cards opened the discard picker. Selecting Core Booster and declining confirmation returned to the same eight cards. Confirming the discard advanced to the enemy turn. On turn three, Saber Tiger attacked a Godos at 1,100 HP. From the same combat checkpoint, declining Support Unit left the Godos at 600 HP after a hit. Accepting it left the Godos at 400 HP. On the branch that declined, the game offered the effect again on the next player turn. The English effect description fits on one page. On turn four the hand held nine cards. The picker required two discards before it offered confirmation.

On turn nine, Guard triggered while Red Horn fought the last Barigator. Choosing Yes added Iguan and the English GUARD badge under Red Horn. Choosing No from the same checkpoint displayed only Red Horn and Barigator. The neighboring SUPPORT ATTACK badge was checked in the battle atlas. The replacements cover all ten retail palettes, including the palettes that use transparent lettering.

Red Horn defeated the last Barigator on turn ten. Battle Results showed 1,000 Assault Points, five defeated Zoids at 500 points each, zero base points and a total of 3,500. Operations Base and the native memory card both showed the balance rising from 2,000 to 5,500. Sortie opened Stage 3, Nizam Highlands. The turn-nine checkpoint was replayed on the current English build after an older build stalled during a draw. The current build read artwork pages 106 and 105 from the mounted card archive and reached the turn-ten Custom Phase.

At Nizam Highlands (Empire Stage 3), the deployment panel showed a five-Zoid limit and barred L-types. Two Saber Tigers, two Red Horns and one Iguan cost 70 points. On the previous build, confirming this roster once left a black screen with three CD sectors pending. The retail caller at `0x80071D8C` was loading page 81 of `TIM/ZU.TIM`; a later attempt on the same build succeeded. The corrected build read the 6,144-byte page from the mounted disc, displayed “Beat Cmd Wolf” and “Lose: All down”, then reached the turn-one Custom Phase. Its capture log also recorded card artwork pages 101 and 105.

Red Horn destroyed Command Wolf on turn four while other enemy Zoids remained. Battle Results awarded 1,000 Assault Points and 500 for the defeated Zoid. Operations Base showed 7,000 points. A separate cold boot and an older English Name Entry checkpoint both resolved the keypad page captions to ABC, Hira and Kata. At the restored checkpoint, selecting A appended it to Commander.

At Red Last (Empire Stage 4), the briefing led to Deck Select and a five-Zoid deployment with no type restrictions. A 65-point team reached the first Custom Phase. Replaying from Operations Base with one Saber Tiger also reached the mission orders. The lookout reported “Enemy Zoids!” and the officer replied “Laughable. Hold the base with so few?” in a single three-line panel. The mission orders then showed “Rout foes/base” and “Lose: All down”.

During the second enemy turn at Red Last, the “Use it?” prompt appeared during a Stealth Viper attack. Cross declined the optional card and combat resumed with Iguan at 1,100 HP. At the next player turn, Iguan had 700 HP. On turn eleven, selecting Support Unit from the hand displayed its name above the card-use prompt. Confirming displayed the single-attack bonus of +200. A separate "Use a card?" prompt appeared when Saber Tiger attacked the Republic base. From the same checkpoint, Yes opened the Hand/End menu and No returned to the Normal Attack panel with the base still at 1,500 HP.

On turn thirteen at Red Last, Saber Tiger destroyed the Republic base with four enemy Zoids still on the board. Battle Results awarded 1,000 Assault Points, 1,500 for three defeated Zoids and 3,000 for the base. The reward screens showed one Brachios and one Burgan Dane. Comparing all 274 inventory counters on the native cards before and after the battle showed three gains of one card each: Brachios, Pile Bunker and Burgan Dane. Operations Base showed 12,500 points. After confirming the native save, the Empire clearance mask was 0x0F and the stored balance was 12,500. Sortie opened Stage 5, Lake Hesperides. A separate script replay displayed both rows of the revised mission objective and the complete Burgan assignment in three rows at each of its two script locations.

Replaying the Red Last victory checkpoint showed the complete Brachios arrival report on one page. A single confirmation advanced to the question about Brigadier General Burgan. At Lake Hesperides, the campaign briefing reached Deck Select and the Across the Lake title card. The 90-point roster of two Saber Tigers, two Red Horns, Brachios and two Saicurtises reached turn two with all seven Zoids on the board.

The Death Saurer V1 discovery report, the route-retreat message and the base-defense report were checked against their Japanese fragments in script order. A disposable copy replayed each record in the briefing window. Each complete English message fit on one three-line page.

During ordinary Republic Stage 2 play, Barricade placed an obstacle on the chosen tile and reduced the hand from seven cards to six. Discarding this Event card alone left Junk Dealer unavailable. Equipping and then removing Core Booster supplied an eligible Custom card. Junk Dealer offered Core Booster in the discard picker and returned it to the hand after confirmation.

After a fresh English boot, restoring the Junk Dealer checkpoint displayed `DISCARDS` above Core Booster and the receipt “CORE BOOSTER returned to your hand.” Five related instructions each fit on one dialogue page in a battle checkpoint. They explain the seven-card hand limit, sharing damage with Guard, removing Long Cannon to use another attack, discarding Long Cannon, and discarding a single-use Custom card.

Thirteen Pilot and movement messages were checked against their Japanese script groups and displayed in a battle checkpoint. The deck prompts distinguish looking at the top four enemy cards from reordering the top three. The draw prompts and receipts distinguish one card from two. Twelve messages fit on one page. The 300 HP hit bonus uses two pages to state that it applies in the next Battle Phase.

The transport capacity, passenger selection and landing prompts each fit on one page at a battle checkpoint. The capacity message excludes L-types and allows up to two M-types or four S-types. The next prompt identifies Start as the button that finishes passenger selection. Lightning Saix's Ambush and the effect that breaks one equipped Custom card also fit on one page. Death Stinger's berserk attack on an ally uses two pages.

Eleven battle reports and prompts were displayed at a checkpoint. Test values showed Irvine piloting Shield Liger on one page, Security Unit canceling Saboteur, and forest and water conversion counts of 1 and 12. The paralysis message took two pages to explain that attacks and counters are unavailable until the next turn. The translation audit also checks the name and number placeholders in each alternate wording for shared Japanese text.

### Supply purchases and rewards

At Republic Stage 2, a Starter Pack cost the full 2,000-point balance. The English picker and receipt both displayed `Starter Pack`. A second purchase at zero points displayed Moonbay's insufficient-points message. Cross leaves the reward grid. At Operations Base, choose Save, move the overwrite selection from No to Yes, and confirm.

One saved Starter Pack contained Shield Liger, Jump Booster, Long Cannon, Spy, and two Zoid Core Boosters. The five affected inventory counters increased by six cards in total. The other 269 counts matched the starting save. A cold boot from the resulting native memory card restored all 274 counts and a zero-point balance.

With later campaign flags and points set in disposable RAM, the Republic shop offered Booster Pack 1 for 4,000 points and Booster Pack 2 for 6,000. Each purchase added six cards and deducted the displayed price. The selector returned to Starter Pack after Booster Pack 2. The disc also contains a fourth pack-name pointer for Booster Pack 3. The translation audit checks all four retail pointers.

| Pack | Available after clearing | Republic mission | Empire mission | Price |
| --- | --- | --- | --- | ---: |
| Booster Pack 1 | Stage 7 | Land Blockade | Ruins Base | 4,000 points |
| Booster Pack 2 | Stage 13 | Activation | Road to Gaigalus | 6,000 points |

The stage numbers above come from the retail title cards. Branches share display numbers. In SLPS-03255 the campaign selects one of 24 records per faction from `0x800E9794`. On first clearance it adds the record's mask at offset `0x2C` to the completed-stage flags at `0x8014BD3C`. The shop checks `0x80` for the first booster in both campaigns. For the second it checks `0x4000` in the Republic and `0x10000` in the Empire.

Six in-game shop checks covered the starter-only, first-booster and second-booster states for each faction. Each selector cycled through the expected packs and returned to the starter. These tests staged the faction and completion flags on a copy of an early save. The normal late-stage victory and first shop visit are still open for direct playthrough verification. The retail carousel stops at Booster Pack 2 for both factions.

A separate checkpoint set the shop visit counter to 19. On the next visit, Moonbay offered a Twin Rapid-Fire Gun. The game keeps separate copies of this card for the two factions. The gift dialogue and related campaign messages use the name printed on the card.

### Shared campaign dialogue

The Empire opening review covered 44 revised text records. From a name-entry checkpoint, the game accepted the default commander name, played Prozen and Major Hanna’s briefing, and entered the training map with “Now, let’s begin the drill.” A separate dialogue checkpoint displayed the final wording of the two passages about the invasion routes and five post-training passages, including the transfer of command and the receipt for Zoids, Custom cards and Event cards.

The Republic campaign review covered 39 passages from the approach to Grey Last through the ending. The landing orders tell the main force to come ashore under fire, then hurry north off the battlefield. The underground base report identifies four rampaging Death Stingers and explains the restriction on deploying L-types and larger Zoids. The ending follows the Imperial withdrawal to Nix and the Republic officer's doubts about how long the victory will last. Each passage was read back and displayed in the game's dialogue panel at a checkpoint. Six passages were shortened and displayed again. Five fit on one page, and the underground bay report fit on two.

In the Empire drill, the lead Zoid moved through the highlighted tiles on turn one. Confirming its facing advanced the lesson. On turn two it moved beside an enemy and the command menu highlighted End. The next campaign dialogue review covered the riverbank encounter, the Command Wolf scouts and the Red Last decoy. All 21 dialogue groups were checked against the running English text. Ten were displayed at a separate battle checkpoint, including both versions of the delivery from home, the restriction on deploying L-types during maintenance, and the report on the desert base.

On turn three of the Empire drill, Gear equipped Missile Pod on Saber Tiger. The English receipt appeared and its weapon load rose from 0/4 to 1/4. On turn four Saber Tiger attacked the adjacent Godos at 500/1,100 HP. The Godos left the map and the Event card lesson began.

The Empire base and radar-base scripts share Burgan’s recruitment scene. All 29 dialogue groups from the first base sighting through the alternate recruitment were read back from a running English game. Eight groups were also displayed at a checkpoint. Both versions of “Commander, Burgan will report to you.” fit on one page. The Pilot lesson explains when to play the card, the one-pilot limit per Zoid, and the one-copy limit for each named pilot in a deck.

The Grey Last route and its alternate branch were checked in retail order at a battle checkpoint. The captured pilot reports a weapons lab developing a new combat Zoid system. The order to test Lightning Saix K names Grey Last, while the earlier order sharing its Japanese ending still names Mount Olympus. Both branches award Lightning Saix K. The civilian blocking the road explains his debt to the Republic.

Twelve campaign passages contain a translated Japanese fragment represented by a space because the preceding English text already supplies its meaning. Each passage was displayed at a checkpoint. In the Grey Last briefing, confirming the last visible sentence now opens the order to test the new Zoid without an intervening blank page.

The Empire damaged-hatch briefing now says that L-types cannot deploy. In three pilot lessons the same Japanese ending completes a different rule, one copy of each pilot per deck. All three lessons fit on one page each. In a copied battle checkpoint, the hatch briefing and both versions of the External Charged Particle Cannon report took two pages each.

The Empire Death Stinger briefing orders the player to protect the other Zoids, even if that means destroying Death Stinger. The flying-Zoid deployment restriction fits on one page. The aquatic ambush report explains that the underwater approach delayed detection. A copied battle checkpoint displayed 25 passages across 32 pages, including the Republic underground-bay warning that shares the Japanese ending for going berserk.

In the Empire command handover, Prozen takes command of the South Europa campaign. The officer watching him privately objects to his taking credit for the fighting in West Europa. In the convoy mission, the report gives about 15 minutes until the Republic troops meet the Gustav. That report, Prozen's orders and the shop's new-pack invitation each fit on one dialogue page. A copied battle checkpoint displayed the 24 passages from the West Europa assault order through the convoy debriefing.

Both factions' deployment lessons now show three pages. The first explains that each Zoid has a point cost, the second asks the player to add the costs, and the third says deployment is unavailable above the stage limit. The retail counterattack lesson shares a Japanese sentence ending with this lesson. Check both factions at a checkpoint to verify that only the counterattack lesson mentions enemy range.

The West Europa checks displayed 23 dialogue groups over 38 pages, including the barricade report, radio jamming, the warning about attacking the base, and the request to stand watch. On a page waiting for Confirm, the Continue marker occupies the last cell of the third row. The barricade report now carries the entire word “up” onto the next page. Both reinforcement reports move the 14-letter word intact to the next page. The final Yes/No overlay retains the full text width.

At an English battle checkpoint, 18 Empire dialogue groups from the Mount Olympus, Lake Hesperides and Rob Plain briefings and debriefings displayed across 25 pages. Check that the Lake Hesperides report places the base on the far shore and that Prozen expects prepared defenders. Before Rob Plain, the warning about reinforcements should take two pages and the 20-minute arrival report should fit on one.

The campaign award scripts name 47 distinct cards across 63 awards. The audit compares each English award name with the Card Album catalog. All 63 names also matched when read back from the running English game. Six award screens were opened at a checkpoint, including both appearances of Burgan Dane, Twin Heavy Cannon, Ceres Ardoise, Marin Bluegar and Shield Liger DCS-J.

The Republic Activation briefing identifies the enemy base on the Bront Plain, reports that Death Saurer is powering up and orders a strike before it deploys. The subsequent pack announcement addresses the commander and fits on one page. The West Europa checkpoint review also covered the orders to concentrate the enemy in the northwest, the defenders' retreat and the discovery of an Ultrasaurus in storage.

The game reuses short Japanese sentence endings across briefings and battle reports. The English ending can depend on the preceding line. For example, the same Japanese record completes both the report about New Helic City and the order limiting Zoid deployment. The tracker lists the English for the primary pointer. The pointer-redirection plan lists the wording at each script location.

The build checks the configured endings against the retail pointer map. The audit checks the original pointers against the extracted executable and the English text against both generated tables. A Republic training checkpoint was used to read back all 18 contextual endings across six shared Japanese records, along with the surrounding tracked lines. The retreat report was also checked at both of its script locations.

All five uses of なるだろう。 were also displayed in the native battle panel. The test fixture loaded the retail dialogue and speaker portrait for each passage and advanced when the continue prompt appeared. The report about Republic losses took two pages. The supplies, New Helic City, deployment and final-battle messages each fit on one page.

The North Europa dialogue review followed the retail script order through Lake Hesperides, Mount Olympus, and the Bront Plain. It corrected duplicated sentences and restored context to reports about scouts, the sand ambush, and enemy bases. All 96 revised records were read back at their 101 affected pointer slots in the running English game. The scout encounter, Bront Plain base report, and withdrawal order each rendered on one page with the speaker portrait. The ambush took two pages and the charged particle cannon briefing took three. These five checks used the native battle panel at a campaign checkpoint.

A battle checkpoint was used to review 33 Empire campaign passages from the Ruins Base briefing and debriefing, the final mission briefing and the ending. At Ruins Base, Schwarz introduces himself as the officer in charge of the West Europa campaign. Kirsche says she is honored to serve in his unit. In the ending, the speaker privately wonders who benefited most from the war as Prozen gains the public's trust. Each revised passage was displayed in the native dialogue panel with its speaker on the side specified by the retail script. Five ending passages were shortened and checked again to fit on one page each.
