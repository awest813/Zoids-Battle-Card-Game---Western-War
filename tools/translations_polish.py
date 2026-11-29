"""Short story lines and pointer-specific translations for the English text tables."""

from translations_memory import MEMORY_SLOT_TEXT

POLISH = {
    "TXT-0616": "order and discipline to Europa.",
    "TXT-0617": "It's our duty to bring",
    "TXT-0638": "Our Empire advanced, and from the east",
    "TXT-0677": "Only the Command Wolf is a threat.",
    "TXT-0700": "It is a key point overlooking the area.",
    "TXT-0701": "That place is key to Europa.",
    "TXT-0740": "Enemy base activity has stopped.",
    "TXT-0770": "A Twin Rapid-Fire Gun? We'll take it.",
    "TXT-0807": "Your Excellency, reinforcements are here.",
    "TXT-0849": "There is still time before the operation.",
    "TXT-0855": "Reports say Grey Last has weapons",
    "TXT-0856": "According to the captured pilot",
    "TXT-0862": "The Zoid that arrived needs adjustment",
    "TXT-0903": "Now's our chance while it's being serviced.",
    "TXT-0920": "Assemble in South Europa by sea.",
    "TXT-0942": "Used well, it could be a fine weapon.",
    "TXT-0950": "They approached underwater, so detection was",
    "TXT-0963": "In time for the South Europa operation",
    "TXT-1000": "Nothing should trouble Your Excellency.",
    "TXT-1038": "There's still time before the operation.",
    "TXT-1089": "The search found the Zoid and the girl",
    "TXT-1137": "Sorry, but I need you to run a drill.",
    "TXT-1142": "But there truly isn't much time.",
    "TXT-1281": "I am Lt. Col. Schwarz of the Imperial Army.",
    "TXT-1290": "You two will defend the new base.",
    "TXT-1294": "A base at South Europa's northern tip.",
    "TXT-1307": "Keep them away from the new base!",
    "TXT-1347": "Good, the North Europa base is",
    "TXT-1410": "Then if we're going to strike,",
    "TXT-1482": "Send the Imperials northwest of West Europa.",
    "TXT-1536": "Imperial Zoids closing from four sides.",
    "TXT-1551": "Little time remains before the operation.",
    "TXT-1560": "Deployment preparations aren't complete,",
    "TXT-1577": "With the units from the northern route",
}

# Some Japanese endings complete different English sentences at each script pointer.
STORY_SLOT_ENDINGS = {
    "TXT-0609": {
        0x800C9920: "So, then,",
        0x800CA944: "As for you...",
    },
    "TXT-1121": {
        0x800CCB04: "at Emperor Rudolf's side",
        0x800E85E8: "Supporting Emperor Rudolf",
    },
    "TXT-0478": {
        0x800C5BF4: "around a leader.",
        0x800CB2D4: "from home.",
    },
    "TXT-0528": {
        0x800C6D20: "spotted around our scouts!",
        0x800CE948: "from beneath the sand!",
    },
    "TXT-0695": {
        0x800C9C2C: "in the desert they fled to.",
        0x800CE868: "on Mount Olympus.",
    },
    "TXT-0816": {
        0x800CA868: "Landing again will be hard.",
        0x800CA8B4: "wisely now.",
        0x800CD90C: "for now.",
        0x800CE0F8: "Zoids anymore.",
        0x800CFD98: "our last battle here.",
    },
    "TXT-0960": {
        0x800CB8C8: "from home.",
        0x800CC17C: "from Gaigalus.",
        0x800CC3AC: "from Gaigalus.",
        0x800CEE14: "it just arrived.",
    },
    "TXT-1007": {
        0x800CBC70: "from Gaigalus.",
        0x800CF034: "in West Europa.",
    },
    "TXT-1049": {
        0x800CC310: "of the Ubas Mountains.",
        0x800CEF3C: "base on the Bront Plain.",
        0x800CF664: "the enemy main force arrived.",
        0x800D1328: "the damage.",
    },
    "TXT-1013": {
        0x800CBF7C: "soon.",
        0x800CC4B8: "survey the ruins.",
        0x800CC694: "soon. Time is short.",
    },
    "TXT-1341": {
        0x800CE2EC: "on the Rob Plain.",
        0x800CF250: "to West Europa.",
    },
}

# Shared Japanese targeting instructions take different endings in English.
TARGET_SLOT_TEXT = {
    "TXT-1686": {
        0x800D1078: "was used.",
        0x800D1840: "played Spy.",
    },
    "TXT-0368": {
        0x800C49DC: "are usable.",
        0x800C4ACC: "are usable.",
        0x800C649C: "are usable.",
        0x800C658C: "are usable.",
        0x800D1DF8: "Zoid.",
        0x800D1EFC: "deck's top 4.",
    },
    "TXT-0377": {
        0x800C4974: "can be played.",
        0x800C4AE8: "can be played.",
        0x800C6434: "can be played.",
        0x800C65A8: "can be played.",
        0x800D241C: "together.",
        0x800D2044: "pilot to deck.",
    },
    "TXT-1754": {
        0x800D1F84: "1 card.",
        0x800D2148: "2 cards.",
    },
    "TXT-1652": {
        0x800D0804: "to move.",
        0x800D08D4: "to move.",
        0x800D097C: "Custom card to your hand.",
        0x800D0AD4: "pick an ally.",
        0x800D0B44: "enemy's hand.",
        0x800D0BF4: "Custom card.",
        0x800D0C34: "to remove.",
        0x800D0CDC: "to remove.",
        0x800D0DEC: "to repair.",
        0x800D0EFC: "barricade?",
        0x800D1160: "Event card to your hand.",
        0x800D1550: "Pick an ally.",
        0x800D1590: "to remove.",
        0x800D15D4: "a Custom card.",
        0x800D16EC: "turn order.",
        0x800D1730: "second ally.",
        0x800D1904: "enemy's hand.",
        0x800D1CF8: "for the pilot.",
        0x800D1E38: "to repair.",
        0x800D2208: "to guard.",
        0x800D2568: "or rear.",
    },
    "TXT-1654": {
        0x800D0844: "destination.",
        0x800D0914: "destination.",
        0x800D0E94: "for a barricade.",
        0x800D19B0: "missile target.",
        0x800D24E0: "landing tile.",
    },
    "TXT-1659": {
        0x800D09BC: "returned to",
        0x800D0B84: "was",
        0x800D0D1C: "was",
        0x800D11A0: "returned to",
        0x800D1944: "was",
    },
    "TXT-1673": {
        0x800D0C98: "Pick an enemy",
        0x800D1548: "Remove a",
    },
    "TXT-1695": {
        0x800D127C: "your base.",
        0x800D1F40: "press Start.",
    },
    "TXT-1713": {
        0x800D154C: "Custom card.",
        0x800D15D0: "to equip with",
        0x800D16E8: "to change its",
    },
}

SLOT_TRANSLATIONS = MEMORY_SLOT_TEXT | STORY_SLOT_ENDINGS | TARGET_SLOT_TEXT
