"""Audit translation tables, TOML metadata, and card text coverage."""
import csv
import re
import tomllib
from collections import Counter

from battle_script import dialogue_groups, short_dialogue_slots
from card_catalog import card_records, english_names, zoid_label_slots
from card_text_table import EXE, RAM_BASE, card_text_slots
from translations_card_labels import COMPACT_CARD_LABELS
from translations_polish import SLOT_TRANSLATIONS
from translations_dialogue_short import SHORT_DIALOGUE
from translations_objectives import OBJECTIVES, fits_objective

print("== TEXT_TRACKER ==")
rows = list(csv.DictReader(open("analysis/TEXT_TRACKER.csv", encoding="utf-8")))
print("rows", len(rows))
ids = [r["id"] for r in rows]
print("duplicate ids", [i for i, n in Counter(ids).items() if n > 1])
translated = [r for r in rows if r["status"] == "translated"]
layout = [r for r in rows if r["status"] == "input_layout"]
remaining = [r for r in rows if r["status"] not in ("translated", "input_layout")]
print("translated", len(translated), "input layout", len(layout), "remaining", len(remaining))

jp_re = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
token_re = re.compile(r"[@αβγδ]")
empty, jp_left, too_long = [], [], []
for r in translated:
    en = r["english"]
    if not en.strip():
        empty.append(r["id"])
    if jp_re.search(en):
        jp_left.append((r["id"], en))
    # flag very long story/UI lines (not card fragments)
    if r["category"] in ("story", "ui", "system") and len(en) > 44:
        too_long.append((r["id"], len(en), en))
print("empty en", empty[:20], "count", len(empty))
print("Japanese left in en", len(jp_left), jp_left[:10])
print("very long lines", len(too_long))
for x in too_long[:15]:
    print("  ", x)

print("\n== category counts ==")
print(dict(Counter(r["category"] for r in translated)))
print("remaining by category", dict(Counter(r["category"] for r in remaining)))

print("\n== TOML ==")
live_files = (
    "translations/zoids.phase2_hash.toml",
    "translations/zoids.pointer_pending.toml",
    "translations/zoids.card_short.toml",
)
executable = EXE.read_bytes()
# The award script places the card name immediately before the quantity receipt.
reward_receipt = next(int(row["ram_addr"], 16) for row in rows if row["id"] == "TXT-0413")
catalog_names = english_names()
reward_aliases = {"シールドライガーＤＣＳＪ": "シールドライガーＤＣＳ−Ｊ", "ニ連大型キャノン": "二連大型キャノン"}
reward_names = {}
choice_groups = {}
objective_addresses = {int(row["ram_addr"], 16): row["id"] for row in rows
                       if row["id"] in OBJECTIVES}
third_row_slots = set()
for group, followup, sources in dialogue_groups(executable):
    if len(sources) == 3 and all(source in objective_addresses for source in sources):
        third_row_slots.add(group + 20)
    if followup == 0x13:
        choice_groups[group] = [(group + 12 + 4 * i, source) for i, source in enumerate(sources)]
    if len(sources) >= 2 and sources[-1] == reward_receipt:
        source = sources[-2]
        offset = source - RAM_BASE
        name = executable[offset:executable.index(b"\0", offset)].decode("shift_jis").strip("『』")
        slot = group + 12 + 4 * (len(sources) - 2)
        reward_names[slot, source] = catalog_names[reward_aliases.get(name, name)]
verified_rewards = set()
covered = set()
with open("mods/zoids.localization.latin-keypad/1.0.0/manifest.toml", "rb") as manifest:
    keypad_bytes = {patch["address"] + index
                    for patch in tomllib.load(manifest)["patch"] if patch["target"] == "main_exe"
                    for index in range(len(bytes.fromhex(patch["replace"])))}
keypad_captions = {0x8001F36C: "ABC", 0x8001F38C: "Hira", 0x8001F3AC: "Kata"}
verified_captions = set()
objective_entries = set()
slot_text = {slot: (int(row["ram_addr"], 16), english)
                 for row in rows for slot, english in SLOT_TRANSLATIONS.get(row["id"], {}).items()}

errors = bool(empty or jp_left or remaining or len(ids) != len(set(ids)))
for row in translated:
    source_tokens = Counter(token_re.findall(row["japanese"].replace("＠", "@")))
    variants = {row["english"], *SLOT_TRANSLATIONS.get(row["id"], {}).values()}
    for english in variants:
        if source_tokens != Counter(token_re.findall(english)):
            print(f"  {row['id']} dialogue tokens differ in {english!r}")
            errors = True
for f in ("translations/zoids.master.toml", *live_files):
    with open(f, "rb") as table:
        d = tomllib.load(table)["entry"]
    if f == "translations/zoids.phase2_hash.toml":
        # Match the raw DAT field used by the game, including faction variants.
        labels = {}
        for entry in d:
            labels.setdefault(bytes.fromhex(entry["src_hex"]), []).append(entry["en"])
        checked_cards = 0
        for kind, index, _, japanese, record in card_records():
            source = record[:0x26].split(b"\0", 1)[0]
            english = catalog_names[japanese]
            expected = COMPACT_CARD_LABELS.get(english, english.upper())
            actual = labels.get(source, [])
            if actual != [expected]:
                print(f"  {kind} {index} expected one label {expected!r}, found {actual!r}")
                errors = True
            checked_cards += 1
        print("compact card labels checked", checked_cards)
    no_ptr = [e for e in d if "ptr_addrs" not in e]
    no_src = [e for e in d if "src_addr" not in e]
    no_pad = [e for e in d if "pad" not in e]
    ram = [e for e in d if "ram_addr" in e]
    bad_addrs = []
    # The memory dialog clears each row to its original fixed width.
    for entry in d:
        if (0x80011874 < entry.get("src_addr", 0) <= 0x80011C40 and
                len(entry.get("en", "")) > len(entry["src_jp"])):
            print(f"  memory-card dialog exceeds its retail row at {entry['src_addr']:#010x}")
            errors = True
    found_slots = set()
    for e in d:
        objective = objective_addresses.get(e.get("src_addr"))
        if f in live_files and objective:
            objective_entries.add(objective)
            if not fits_objective(e.get("en", "")):
                print(f"  {objective} exceeds the battle panel's text buffer in {f}")
                errors = True
        for a in e.get("ptr_addrs", []):
            slot_address = int(a, 0)
            # The advance icon occupies the last cell on the third row.
            if f in live_files and slot_address in third_row_slots and len(e.get("en", "")) > 13:
                print(f"  objective wraps beside the advance icon at {slot_address:#010x} in {f}")
                errors = True
            if f in live_files:
                if keypad_bytes.intersection(range(slot_address, slot_address + 4)):
                    print(f"  keypad mod overlaps translation pointer at {slot_address:#010x}")
                    errors = True
                if slot_address in keypad_captions:
                    offset = slot_address - RAM_BASE
                    original = int.from_bytes(executable[offset:offset + 4], "little")
                    if (e["src_addr"], e["en"].rstrip()) == (original, keypad_captions[slot_address]):
                        verified_captions.add(slot_address)
                    else:
                        print(f"  incorrect keypad caption at {slot_address:#010x}")
                        errors = True
            if slot_address in slot_text:
                expected_source, expected_text = slot_text[slot_address]
                slot_offset = slot_address - RAM_BASE
                original = int.from_bytes(executable[slot_offset:slot_offset + 4], "little")
                if (slot_address in found_slots or original != expected_source or
                        (e.get("src_addr"), e.get("en")) != (expected_source, expected_text)):
                    print(f"  incorrect context-specific translation at {slot_address:#010x} in {f}")
                    errors = True
                found_slots.add(slot_address)
            if not (0x80000000 <= slot_address <= 0x801FFFFC) or slot_address % 4:
                bad_addrs.append((e.get("src_jp", "")[:20], a))
            elif f in live_files and e.get("en") and "src_addr" in e:
                source = e["src_addr"]
                offset = source - RAM_BASE
                source_bytes = bytes.fromhex(e["src_hex"])
                if executable[offset:offset + len(source_bytes)] == source_bytes:
                    covered.add((slot_address, source))
                    if reward_names.get((slot_address, source)) == e["en"]:
                        verified_rewards.add((slot_address, source))
    if f in ("translations/zoids.master.toml", "translations/zoids.pointer_pending.toml"):
        missing_slots = slot_text.keys() - found_slots
        print("  context-specific translations", len(found_slots), "missing", len(missing_slots))
        errors |= bool(missing_slots)
    errors |= bool(ram or bad_addrs)
    print(f, "entries", len(d), "en", sum(bool(e.get("en")) for e in d),
          "no_ptr", len(no_ptr), "no_src", len(no_src), "no_pad", len(no_pad),
          "ram_addr", len(ram), "bad_ptr", len(bad_addrs))
    if bad_addrs[:3]:
        print("   bad sample", bad_addrs[:3])

missing_captions = keypad_captions.keys() - verified_captions
print("keypad captions verified", len(verified_captions), "missing", len(missing_captions))
errors |= bool(missing_captions)

print("\n== scripted Yes/No prompts ==")
missing_choices = [(group, slot) for group, slots in choice_groups.items()
                   for slot, source in slots if (slot, source) not in covered]
print("choice groups", len(choice_groups), "uncovered text slots", len(missing_choices))
for group, slot in missing_choices:
    print(f"  choice {group:#010x} has no live translation at {slot:#010x}")
errors |= len(choice_groups) != 15 or bool(missing_choices)

missing_objectives = OBJECTIVES.keys() - objective_entries
print("\n== battle objectives ==")
print("checked", len(objective_entries), "uncovered", len(missing_objectives))
if missing_objectives:
    print("  missing objective rows", sorted(missing_objectives))
    errors = True

print("\n== card records ==")
slots = list(card_text_slots(executable))
missing = [(card, slot, source) for card, slot, address, source in slots
           if (address, source) not in covered]
print("card text slots", len(slots), "uncovered", len(missing))
for card, slot, source in missing:
    offset = source - RAM_BASE
    end = executable.find(b"\0", offset)
    japanese = executable[offset:end].decode("shift_jis", "replace")
    print(f"  card {card} slot {slot} {source:#010x} {japanese!r}")
zoid_slots = list(zoid_label_slots(executable))
for kind in ("type", "ability"):
    slots = [(address, source) for group, address, source in zoid_slots if group == kind]
    missing_labels = [(address, source) for address, source in slots if (address, source) not in covered]
    print(f"Zoid {kind} slots", len(slots), "uncovered", len(missing_labels))
    for address, source in missing_labels:
        print(f"  slot {address:#010x}, source {source:#010x}")
    errors |= bool(missing_labels)

missing_rewards = reward_names.keys() - verified_rewards
print("campaign award names", len(reward_names), "unverified", len(missing_rewards))
for key in sorted(missing_rewards):
    print(f"  award slot {key[0]:#010x} should display {reward_names[key]!r}")
errors |= bool(missing_rewards)

print("\n== supply packs ==")
missing_packs = []
for index in range(4):
    slot = 0x8001CDD0 + 4 * index
    offset = slot - RAM_BASE
    source = int.from_bytes(executable[offset:offset + 4], "little")
    if (slot, source) not in covered:
        missing_packs.append(f"{slot:#010x}")
print("pack name slots", 4, "uncovered", len(missing_packs), missing_packs)
errors |= bool(missing_packs)

print("\n== short dialogue outside the tracker ==")
short_sources = {}
checked_short = 0
missing_short = []
for address, source in short_dialogue_slots(executable, {int(row["ram_addr"], 16) for row in rows}):
    if source not in short_sources:
        offset = source - RAM_BASE
        short_sources[source] = executable[offset:executable.index(b"\0", offset)].decode("shift_jis")
    if short_sources[source] in SHORT_DIALOGUE:
        checked_short += 1
        if (address, source) not in covered:
            missing_short.append(address)
print("translated pointer slots", checked_short, "uncovered", len(missing_short))
remaining_short = sorted(set(short_sources.values()) - SHORT_DIALOGUE.keys())
print("remaining sources", len(remaining_short), remaining_short)
for address in missing_short:
    print(f"  slot {address:#010x}")
for japanese, english in SHORT_DIALOGUE.items():
    if Counter(token_re.findall(japanese.replace("＠", "@"))) != Counter(token_re.findall(english)):
        print(f"  short dialogue changed a token in {japanese!r}")
        errors = True
errors |= bool(missing_short or remaining_short)
raise SystemExit(1 if errors or missing else 0)
