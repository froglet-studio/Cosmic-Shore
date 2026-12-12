#!/usr/bin/env python3
"""author_title_catalog.py - writes Assets/Resources/Titles/TitleCatalog.asset (TitleCatalogSO) from Docs/Titles/titles.json.

The design record is Docs/Titles/titles.json (written by Docs/MenuRedesignB/rounds/r174_titles.py) and
Docs/Titles/TITLE_CODEX.md. This writer turns it into the asset the game loads: the 25 match titles with the stat each
measures and its floor, the 8 lifetime ladders with the number each counts, the rarity counts and every word a player
reads. The words belong to whoever authors them in the asset: once the asset exists, a word that differs from what
this writer would write is kept (it stands down on words) and only the numbers are rewritten.

It also checks Tools/UGS/CloudCode/titles.js agrees with the catalog: the same match keys and the same rarity counts
(the server keeps its own copy, because Cloud Code cannot read a Unity asset).

    python3 Tools/Build/author_title_catalog.py           # write the asset (and its .meta the first time)
    python3 Tools/Build/author_title_catalog.py --check   # fail if the asset or titles.js drifted from titles.json
"""
import json
import os
import re
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JSON = os.path.join(ROOT, "Docs/Titles/titles.json")
ASSET = os.path.join(ROOT, "Assets/Resources/Titles/TitleCatalog.asset")
SCRIPT_META = os.path.join(ROOT, "Assets/_Scripts/Game/Titles/TitleCatalogSO.cs.meta")
SERVER = os.path.join(ROOT, "Tools/UGS/CloudCode/titles.js")

FAMILIES = ["victory", "flight", "combat", "builder", "collector", "spirit"]        # TitleFamily values 0..5
RARITY = {"Common": 0, "Rare": 1, "Epic": 2, "Legendary": 3}
RARE_AT, EPIC_AT, STREAK, STREAK_OMNI = 10, 50, 10, 5

# TitleStat values (Assets/_Scripts/Game/Titles/TitleStat.cs) and each title's floor (Docs/Titles/build_codex.py DETAIL).
STAT = dict(FirstPlace=1, CloseSecond=2, LastAndFinished=3, FurthestBehindAtHalf=4, WinningTeamNoOther=5,
            FirstMatchOfMode=6, LongestDrift=20, LongestBoost=21, Skims=22, SwitchesThreaded=23, CleanStreak=24,
            Jousts=25, WeaponHits=26, PetalsTaken=27, RivalPrismsDestroyed=28, LifeformsKilled=29, FusesBeaten=30,
            VolumeBuilt=31, PrismsStolen=32, VolumeRestored=33, GoalsScored=34, CrystalsCollected=35,
            OmniCrystalsCollected=36, ElementalCrystalsCollected=37, AbilityTime=38)
RULE = {
    "mvp": ("FirstPlace", 0, "Finish first", "First place"),
    "photo": ("CloseSecond", 0.02, "Within 2% of the winner's score or time", "Second, within 2% of the winner"),
    "drifter": ("LongestDrift", 3, "A drift of 3 s or more", "A {value} s drift"),
    "burner": ("LongestBoost", 4, "A boost held 4 s or more", "A {value} s boost"),
    "shave": ("Skims", 3, "3 skims or more", "{value} skims"),
    "needle": ("SwitchesThreaded", 3, "3 switches or more", "{value} switches threaded"),
    "clean": ("CleanStreak", 10, "A clean run of 10 or more", "{value} clean in a row"),
    "jouster": ("Jousts", 2, "2 jousts or more", "{value} jousts won"),
    "sharp": ("WeaponHits", 5, "5 hits or more", "{value} hits landed"),
    "petal": ("PetalsTaken", 1, "1 petal or more", "{value} petals taken"),
    "wrecker": ("RivalPrismsDestroyed", 10, "10 rival prisms or more", "{value} rival prisms destroyed"),
    "hunter": ("LifeformsKilled", 3, "3 lifeforms or more", "{value} lifeforms taken down"),
    "fuse": ("FusesBeaten", 1, "1 fuse or more", "{value} fuses beaten"),
    "architect": ("VolumeBuilt", 0, "The most volume built, any amount", "{value} volume built"),
    "thief": ("PrismsStolen", 5, "5 prisms or more", "{value} prisms stolen"),
    "mender": ("VolumeRestored", 0, "Any volume restored", "{value} volume restored"),
    "goal": ("GoalsScored", 1, "1 goal or more", "{value} goals"),
    "magpie": ("CrystalsCollected", 3, "3 crystals or more", "{value} crystals"),
    "omni": ("OmniCrystalsCollected", 1, "1 omni crystal or more", "{value} omni crystals"),
    "keeper": ("ElementalCrystalsCollected", 3, "3 elemental crystals or more", "{value} elemental crystals"),
    "scenic": ("LastAndFinished", 0, "Last place and still finished", "Last, and still finished"),
    "neverquit": ("FurthestBehindAtHalf", 0, "Furthest behind at the half, still flying at the end",
                  "{value} behind at the half, flew to the end"),
    "wingman": ("WinningTeamNoOther", 0, "On the winning team with no other title", "On the winning team"),
    "busy": ("AbilityTime", 0, "The most time with an ability held, any amount", "{value} s with an ability held"),
    "first": ("FirstMatchOfMode", 0, "Your first match of this game", "First match of this game"),
}
# TitleLadderSource values (Assets/_Scripts/Game/Titles/TitleLadderSource.cs).
LADDER = {"joust": 1, "mvps": 2, "drift": 3, "hull": 4, "prisms": 5, "steal": 6, "crystals": 7, "hours": 8}
PER_VESSEL = {"hull": "Manta"}      # the example vessel the codex names, written as {vessel}
SHORT = {"joust": "Jousts", "mvps": "MVPs", "drift": "Long drifts", "hull": "Matches", "prisms": "Prisms broken",
         "steal": "Prisms stolen", "crystals": "Crystals", "hours": "Hours"}
RARITY_WORDS = ["Common", "Rare", "Epic", "Legendary"]
UNBROKEN = "Unbroken {title}"


def q(s):
    return json.dumps(s, ensure_ascii=True)


def number(s):
    return int(re.sub(r"[^0-9]", "", s))


def fmt(x):
    return ("%g" % x) if isinstance(x, float) else str(x)


def build(data):
    fams = data["families"]
    match = []
    for m in data["match_titles"]:
        stat, floor, floor_words, reason = RULE[m["id"]]
        match.append(dict(Key=m["id"], Family=FAMILIES.index(m["family"]), Stat=STAT[stat], Floor=floor,
                          Name=m["name"], How=m["how"], FloorWords=floor_words, Reason=reason))
    ladders = []
    for l in data["lifetime_ladders"]:
        example = PER_VESSEL.get(l["id"])
        steps = [dict(Name=s["name"].replace(example, "{vessel}") if example else s["name"], At=number(s["at"]),
                      Rarity=RARITY[s["rarity"]]) for s in l["steps"]]
        ladders.append(dict(Key=l["id"], Family=FAMILIES.index(l["family"]), Source=LADDER[l["id"]],
                            PerVessel=1 if example else 0, Steps=steps, Counts=l["counts"],
                            Short=SHORT[l["id"]]))
    families = [dict(Family=i, Name=fams[k]["name"], Theme=fams[k]["theme"]) for i, k in enumerate(FAMILIES)]
    gifts = [dict(Key=g["id"], Family=FAMILIES.index(g["family"]), Rarity=RARITY[g["rarity"]], Name=g["name"],
                  How=g["how"]) for g in data.get("gift_titles", [])]
    return families, match, ladders, gifts


WORD_FIELDS = {"families": ["Name", "Theme"], "matchTitles": ["Name", "How", "FloorWords", "Reason"],
               "ladders": ["Counts", "Short"], "giftTitles": ["Name", "How"]}


def read_existing_words():
    """The words already in the asset, by list and key, so an authored word is kept."""
    if not os.path.exists(ASSET):
        return None
    words, section, key = {}, None, None
    for line in open(ASSET, encoding="utf-8"):
        m = re.match(r"^  (\w+):", line)
        if m:
            section, key = m.group(1), None
            if section in ("rarityNames",):
                words["rarityNames"] = []
            if section in ("unbrokenName", "giftName"):
                words[section] = json.loads(line.split(":", 1)[1].strip() or '""')
            continue
        if section == "rarityNames":
            m = re.match(r"^  - (.*)$", line)
            if m:
                words["rarityNames"].append(json.loads(m.group(1)))
            continue
        m = re.match(r"^  - (Key|Family): (.*)$", line)
        if m and section in WORD_FIELDS:
            key = (section, m.group(2).strip())
            words.setdefault(key, {})
            continue
        m = re.match(r"^    (\w+): (\".*\")$", line)
        if m and key and m.group(1) in WORD_FIELDS.get(section, []):
            words[key][m.group(1)] = json.loads(m.group(2))
        m = re.match(r"^    - Name: (\".*\")$", line)
        if m and key and section == "ladders":
            words[key].setdefault("Steps", []).append(json.loads(m.group(1)))
    return words


def render(families, match, ladders, gifts, gift_word, script_guid, kept):
    def word(section, key, field, value):
        if kept is None:
            return value
        return kept.get((section, str(key)), {}).get(field, value)

    out = ["%YAML 1.1", "%TAG !u! tag:unity3d.com,2011:", "--- !u!114 &11400000", "MonoBehaviour:",
           "  m_ObjectHideFlags: 0", "  m_CorrespondingSourceObject: {fileID: 0}", "  m_PrefabInstance: {fileID: 0}",
           "  m_PrefabAsset: {fileID: 0}", "  m_GameObject: {fileID: 0}", "  m_Enabled: 1", "  m_EditorHideFlags: 0",
           "  m_Script: {fileID: 11500000, guid: %s, type: 3}" % script_guid, "  m_Name: TitleCatalog",
           "  m_EditorClassIdentifier: ", "  families:"]
    for f in families:
        out += ["  - Family: %d" % f["Family"],
                "    Name: %s" % q(word("families", f["Family"], "Name", f["Name"])),
                "    Theme: %s" % q(word("families", f["Family"], "Theme", f["Theme"]))]
    out.append("  matchTitles:")
    for m in match:
        out += ["  - Key: %s" % m["Key"], "    Family: %d" % m["Family"], "    Stat: %d" % m["Stat"],
                "    Floor: %s" % fmt(m["Floor"])]
        for fld in WORD_FIELDS["matchTitles"]:
            out.append("    %s: %s" % (fld, q(word("matchTitles", m["Key"], fld, m[fld]))))
    out.append("  ladders:")
    for l in ladders:
        kept_steps = (kept or {}).get(("ladders", l["Key"]), {}).get("Steps")
        out += ["  - Key: %s" % l["Key"], "    Family: %d" % l["Family"], "    Source: %d" % l["Source"],
                "    PerVessel: %d" % l["PerVessel"], "    Steps:"]
        for i, s in enumerate(l["Steps"]):
            name = kept_steps[i] if kept_steps and i < len(kept_steps) else s["Name"]
            out += ["    - Name: %s" % q(name), "      At: %d" % s["At"], "      Rarity: %d" % s["Rarity"]]
        out.append("    Counts: %s" % q(word("ladders", l["Key"], "Counts", l["Counts"])))
        out.append("    Short: %s" % q(word("ladders", l["Key"], "Short", l["Short"])))
    out.append("  giftTitles:" + ("" if gifts else " []"))
    for g in gifts:
        out += ["  - Key: %s" % g["Key"], "    Family: %d" % g["Family"], "    Rarity: %d" % g["Rarity"]]
        for fld in WORD_FIELDS["giftTitles"]:
            out.append("    %s: %s" % (fld, q(word("giftTitles", g["Key"], fld, g[fld]))))
    rarity = (kept or {}).get("rarityNames") or RARITY_WORDS
    unbroken = (kept or {}).get("unbrokenName", UNBROKEN) if kept else UNBROKEN
    out += ["  rareAt: %d" % RARE_AT, "  epicAt: %d" % EPIC_AT, "  streakLength: %d" % STREAK,
            "  streakOmni: %d" % STREAK_OMNI, "  rarityNames:"]
    out += ["  - %s" % q(r) for r in rarity]
    out.append("  unbrokenName: %s" % q(unbroken))
    out.append("  giftName: %s" % q((kept or {}).get("giftName", gift_word) if kept else gift_word))
    return "\n".join(out) + "\n"


def script_guid():
    m = re.search(r"guid: ([0-9a-f]{32})", open(SCRIPT_META).read())
    return m.group(1)


def server_problems(match):
    """titles.js must list the same match keys and rarity counts as the catalog."""
    if not os.path.exists(SERVER):
        return ["Tools/UGS/CloudCode/titles.js is missing"]
    src = open(SERVER).read()
    problems = []
    m = re.search(r"const MATCH_KEYS = \[([^\]]*)\]", src)
    keys = re.findall(r'"([a-z]+)"', m.group(1)) if m else []
    if keys != [t["Key"] for t in match]:
        problems.append("titles.js MATCH_KEYS differ from titles.json's match titles")
    for name, want in (("RARE_AT", RARE_AT), ("EPIC_AT", EPIC_AT), ("STREAK_LENGTH", STREAK), ("STREAK_OMNI", STREAK_OMNI)):
        m = re.search(r"%s: (\d+)" % name, src)
        if not m or int(m.group(1)) != want:
            problems.append("titles.js RULES.%s is not %d" % (name, want))
    return problems


def main():
    check = "--check" in sys.argv
    data = json.load(open(JSON))
    families, match, ladders, gifts = build(data)
    kept = read_existing_words()
    text = render(families, match, ladders, gifts, data.get("gift_word", ""), script_guid(), kept)
    problems = server_problems(match)
    if check:
        if not os.path.exists(ASSET) or open(ASSET).read() != text:
            problems.append("TitleCatalog.asset is not what titles.json writes: run author_title_catalog.py")
        for p in problems:
            print("FAIL", p)
        print("title catalog: %s" % ("ok" if not problems else "%d problem(s)" % len(problems)))
        return 1 if problems else 0
    with open(ASSET, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    if not os.path.exists(ASSET + ".meta"):
        with open(ASSET + ".meta", "w", newline="\n") as fh:
            fh.write("fileFormatVersion: 2\nguid: %s\nNativeFormatImporter:\n  externalObjects: {}\n"
                     "  mainObjectFileID: 11400000\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
                     % uuid.uuid4().hex)
    folder_meta = os.path.dirname(ASSET) + ".meta"
    if not os.path.exists(folder_meta):
        with open(folder_meta, "w", newline="\n") as fh:
            fh.write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n"
                     "  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % uuid.uuid4().hex)
    print("wrote", os.path.relpath(ASSET, ROOT), "-", len(match), "match titles,", len(ladders), "ladders,",
          len(gifts), "gift titles")
    for p in problems:
        print("WARN", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
