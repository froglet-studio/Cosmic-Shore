#!/usr/bin/env python3
"""Rev 174-179: match titles (Shombith, 2026-12-08).

"At the end of each game every user should get a tag or a title. So the player who wins get the MVP tag but everyone
else should get different kinds of titles for the match as well. Even the player who played it in a worst way there
should be some title like longest drift recorded, jousts done now these should be uploaded to a server or backend so if
a user is too good at jousting they can get a title reward called the master squirrel jouster, now these titles will
show up in the player profile, the player can customize which titles they can use as their display so others see it.
Each title will have a cool icon, background and different kind of texts and it should show up in the pregame screen
as well." Then: profile card themes in a new Customize tab under Profile, an Apex-style card intro before each game,
the scoreboard, the profile (yours and as others see you), and 5 omni crystals for the same title ten matches running.

Six rounds, one generator, one kit (the title plate, the banner card, the theme backgrounds):
  174 Titles tab        the Title Codex: moved off Frogma to its own artifact (Docs/Titles/build_codex.py, Title Codex)
  175 Profile Cards tab Customize: A Dressing room (rec), B Theme rail, C Locker, D Front and back, Notes
  176 Match Intro tab   A Line-up (rec), B Face-off, C One by one, D Hangar row, Notes
  177 Scoreboards tab   A Podium with titles (rec), B Title reveal, C Ranked rows, D Awards, Notes
  178 Profile tab       A Banner (rec), B Trophy wall, C Dossier, D Centre stage, Seen, Notes
  179 Rewards tab       A Ten pips (rec), B The plate ascends, C Streak header, D On the profile, Notes

The codex's data is Docs/Titles/titles.json (written by this script too, so the boards and the doc never disagree).

    python3 r174_titles.py <out project dir> [--json Docs/Titles/titles.json]
"""
import html
import json
import math
import os
import sys

OUT = sys.argv[1]
JSON_OUT = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
os.makedirs(OUT, exist_ok=True)

B = "/_blob/"
HULL = {
    "Squirrel": B + "0cf5a57af3dbaad11165c49990bd0016", "Sparrow": B + "b68ae240642441fc90eb53ca2e69a473",
    "Manta": B + "cf7612420cdd319bba6f961079cfb655", "Dolphin": B + "88b084d023faef3c2c5bccf27a7df1e2",
    "Rhino": B + "9cda3488c8033d3f0e595104a12fdd15", "Serpent": B + "b3e964d9fbf43ec8cdf2ded668d3d1be",
}
AVA = {
    "Delmira": B + "bb576b81dd1d952c541bffd0352114e1", "Rosh": B + "2a9a3446f14c383093a763b54ce05566",
    "Ilia": B + "6ae4bccf388ea28bbfbc13f790939d16", "Obelo": B + "428bb2876a193be109273d8e472b1ff9",
    "Fenlia": B + "df2b080dc92d8acf152789b11408d52d", "Haradek": B + "7b289adfe0ba4984739b4f7bd8bbf16f",
}
ART = {"Skim Race": B + "928c728906e8d6e52f4b6f334c58c749", "Regatta": B + "f80e5814d9109aa8b0c6fe15b0a6c6e8"}
SEA = B + "ff044b93110ad560f6cbc6c65fb5a63c"
OMNI = B + "7850440a6efe08dd09a6f63c7810dd29"
DOM = {"Jade": "#00D4FF", "Ruby": "#A600FF"}

# ------------------------------------------------------------------------------------------------ families and themes
# A family is how a title looks: its icon tile colour, its background motif, its text style, and the profile card theme
# it unlocks. The glows are the palette families' light steps (Docs/UI/froglet-tokens.json); a theme's colour is
# decoration here, not a meaning (noted on the Looks board and in the design feedback queue).
FAM = {
    "victory":   dict(name="Victory",   theme="Crown",      glow="#FFBC5D", tok="gold-84", text="Plate",    motif="rays"),
    "flight":    dict(name="Flight",    theme="Slipstream", glow="#15E8DC", tok="jade-84", text="Slant",    motif="streams"),
    "combat":    dict(name="Combat",    theme="Lance",      glow="#FE5645", tok="fire-68", text="Stamp",    motif="lances"),
    "builder":   dict(name="Builder",   theme="Lattice",    glow="#566DFE", tok="blue-60", text="Outline",  motif="lattice"),
    "collector": dict(name="Collector", theme="Facet",      glow="#B9C9FA", tok="blue-84", text="Spaced",   motif="facets"),
    "spirit":    dict(name="Spirit",    theme="Lantern",    glow="#C800C3", tok="ruby",    text="Soft",     motif="lanterns"),
}
RAR = ["Common", "Rare", "Epic", "Legendary"]

# ------------------------------------------------------------------------------------------------ the titles
# have: "yes" = the stat is counted today; "sync" = counted on the pilot's own machine but not sent to the host yet;
# "new" = not counted anywhere yet.
MATCH = [
    # id, name, family, how it is earned, the stat, have
    ("mvp", "MVP", "victory", "First place. In a team game, the best score on the winning team", "Final scores (the match end report)", "yes"),
    ("photo", "Photo Finish", "victory", "Second place, within 2% of the winner", "Final scores", "yes"),
    ("drifter", "Long Drifter", "flight", "The longest single drift of the match", "VesselTelemetry.MaxDriftTime", "sync"),
    ("burner", "Afterburner", "flight", "The longest unbroken boost", "VesselTelemetry.MaxBoostTime", "sync"),
    ("shave", "Close Shave", "flight", "The most skims past other vessels", "IRoundStats.SkimmerShipCollisions", "yes"),
    ("needle", "Needle Threader", "flight", "The most switches threaded", "IRoundStats.SwitchesThreaded", "yes"),
    ("clean", "Clean Line", "flight", "The longest run without a scrape", "SquirrelVesselTelemetry.MaxCleanStreak", "sync"),
    ("jouster", "Jouster", "combat", "The most jousts won", "IRoundStats.JoustCollisions", "yes"),
    ("sharp", "Sharpshooter", "combat", "The most shots and missiles that hit", "BulletHitsLanded + MissileHitsLanded", "yes"),
    ("petal", "Petal Taker", "combat", "The most petals taken from other pilots", "IRoundStats.PetalsTaken", "yes"),
    ("wrecker", "Wrecker", "combat", "The most rival prisms destroyed", "IRoundStats.HostilePrismsDestroyed", "yes"),
    ("hunter", "Lifeform Hunter", "combat", "The most lifeforms taken down", "IRoundStats.LifeformsKilled", "yes"),
    ("fuse", "Fuse Breaker", "combat", "The most fuses beaten", "IRoundStats.FusesBeaten", "yes"),
    ("architect", "Architect", "builder", "The most volume built", "IRoundStats.VolumeCreated", "yes"),
    ("thief", "Prism Thief", "builder", "The most prisms stolen", "IRoundStats.PrismStolen", "yes"),
    ("mender", "Mender", "builder", "The most volume restored", "IRoundStats.VolumeRestored", "yes"),
    ("goal", "Goal Getter", "builder", "The most goals scored", "IRoundStats.GoalsScored", "yes"),
    ("magpie", "Crystal Magpie", "collector", "The most crystals collected", "IRoundStats.CrystalsCollected", "yes"),
    ("omni", "Omni Seeker", "collector", "The most omni crystals collected", "IRoundStats.OmniCrystalsCollected", "yes"),
    ("keeper", "Element Keeper", "collector", "The most elemental crystals collected", "IRoundStats.ElementalCrystalsCollected", "yes"),
    ("scenic", "Scenic Route", "spirit", "Last place, and still finished", "Final scores", "yes"),
    ("neverquit", "Never Quit", "spirit", "Furthest behind at the half, and still flew to the end", "Score at the half (new)", "new"),
    ("wingman", "Wingman", "spirit", "On the winning team, with no other title", "Final scores", "yes"),
    ("busy", "Busy Hands", "spirit", "The most time with an ability held", "IRoundStats.*AbilityActiveTime", "yes"),
    ("first", "First Flight", "spirit", "Your first match of this game", "MODE_STATS (games played, per mode)", "yes"),
]
LIFE = [
    # ladder id, family, icon, what counts, where it is kept, have, [(name, threshold)] x 4 (Common..Legendary)
    ("joust", "combat", "jouster", "Jousts won in a Squirrel", "HANGAR_DATA Squirrel counter JoustsWon", "yes",
     [("Joust Squire", "50"), ("Skilled Jouster", "250"), ("Expert Jouster", "500"), ("Master Squirrel Jouster", "1,000")]),
    ("mvps", "victory", "mvp", "MVP titles earned", "TITLE_DATA (new): earned counts", "new",
     [("Contender", "10"), ("Champion", "50"), ("Captain of the Shore", "100"), ("Legend of the Shore", "500")]),
    ("drift", "flight", "drifter", "Long Drifter titles earned", "TITLE_DATA (new)", "new",
     [("Drifter", "10"), ("Slipstreamer", "50"), ("Drift Lord", "100"), ("Drift Sovereign", "250")]),
    ("hull", "flight", "hull", "Matches flown in one vessel (each vessel has its own ladder)", "HANGAR_DATA <vessel>.GamesPlayed", "yes",
     [("Manta Pilot", "25"), ("Manta Veteran", "100"), ("Manta Ace", "250"), ("Manta Master", "500")]),
    ("prisms", "combat", "wrecker", "Prisms damaged, every vessel", "HANGAR_DATA TotalPrismsDamaged (sum)", "yes",
     [("Prism Breaker", "1,000"), ("Shatterer", "10,000"), ("Glass Storm", "50,000"), ("Prism Reaper", "100,000")]),
    ("steal", "builder", "thief", "Prisms stolen in a Squirrel", "HANGAR_DATA Squirrel counter PrismsStolen", "yes",
     [("Pickpocket", "100"), ("Prism Bandit", "1,000"), ("Cat Burglar", "5,000"), ("Master Thief", "10,000")]),
    ("crystals", "collector", "magpie", "Crystals earned, lifetime", "PLAYER_PROFILE Economy.LifetimeCrystalsEarned", "yes",
     [("Collector", "500"), ("Hoarder", "5,000"), ("Crystal Baron", "25,000"), ("Crystal Sovereign", "100,000")]),
    ("hours", "spirit", "hours", "Hours flown, menu flight included", "PLAYER_PROFILE Lifecycle.TotalFlightTimeSeconds", "yes",
     [("Cadet", "10 hours"), ("Long Hauler", "50 hours"), ("Deep Sea Voyager", "200 hours"), ("Tide Elder", "500 hours")]),
]
LIFE_BY_NAME = {}
for lid, fam, ic, what, where, have, steps in LIFE:
    for r, (n, th) in enumerate(steps):
        LIFE_BY_NAME[n] = dict(fam=fam, icon=ic, rar=r, what=what, th=th)
MATCH_BY_ID = {m[0]: dict(name=m[1], fam=m[2], how=m[3], src=m[4], have=m[5]) for m in MATCH}
MATCH_BY_NAME = {m[1]: m[0] for m in MATCH}


def T(name, rar=None):
    """A title by name: (name, family, icon id, rarity)."""
    if name in LIFE_BY_NAME:
        L = LIFE_BY_NAME[name]
        return dict(name=name, fam=L["fam"], icon=L["icon"], rar=L["rar"] if rar is None else rar, kind="Lifetime")
    mid = MATCH_BY_NAME[name.replace("Unbroken ", "")]
    m = MATCH_BY_ID[mid]
    return dict(name=name, fam=m["fam"], icon=mid, rar=0 if rar is None else rar, kind="Match title")


# ------------------------------------------------------------------------------------------------ the cast
# Display: one banner title (it sets the card's theme unless the pilot picked another) and two badges.
CAST = {
    "Kestrel": dict(ava="Delmira", dom="Jade", fav="Squirrel", you=True, banner=T("Master Squirrel Jouster"),
                    badges=[T("Champion"), T("Long Drifter", 1)], theme="combat"),
    "Marlo": dict(ava="Rosh", dom="Ruby", fav="Rhino", banner=T("Drift Lord"), badges=[T("Long Hauler"), T("Afterburner", 1)], theme="flight"),
    "Vey": dict(ava="Ilia", dom="Jade", fav="Manta", banner=T("Crystal Baron"), badges=[T("Manta Ace"), T("Contender")], theme="collector"),
    "Orin": dict(ava="Obelo", dom="Ruby", fav="Serpent", banner=T("Tide Elder"), badges=[T("Scenic Route", 1), T("Pickpocket")], theme="spirit"),
    "Sable": dict(ava="Fenlia", dom="Jade", fav="Dolphin", banner=T("Prism Bandit"), badges=[T("Mender", 2), T("Collector")], theme="builder"),
    "Tamsin": dict(ava="Haradek", dom="Ruby", fav="Sparrow", banner=T("Captain of the Shore"), badges=[T("Shatterer"), T("Wrecker", 1)], theme="victory"),
}
TEAMS = [["Kestrel", "Vey", "Sable"], ["Marlo", "Orin", "Tamsin"]]
# The Skim Race of Rev 171 (four Squirrels), with the match titles it hands out.
SKIM = [
    dict(n="Kestrel", rank=1, score="2:41.07", sub="14 Crystals", gap="", title="MVP", why="First place"),
    dict(n="Marlo", rank=2, score="2:48.90", sub="11 Crystals", gap="+7.83", title="Long Drifter", why="Longest drift, 6.9 s"),
    dict(n="Vey", rank=3, score="2:55.13", sub="9 Crystals", gap="+14.06", title="Jouster", why="7 jousts won"),
    dict(n="Orin", rank=4, score="3:04.62", sub="6 Crystals", gap="+23.55", title="Scenic Route", why="Last, and finished"),
]
ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th"}


def esc(s):
    return html.escape(str(s), quote=True)


def rgba(hx, a):
    hx = hx.lstrip("#")
    return f"rgba({int(hx[0:2], 16)},{int(hx[2:4], 16)},{int(hx[4:6], 16)},{a})"


# ------------------------------------------------------------------------------------------------ icons (24 x 24 strokes)
ICON = {
    "mvp": '<polygon points="3,18 4.5,7 9,11.5 12,5 15,11.5 19.5,7 21,18"/><line x1="3" y1="21" x2="21" y2="21"/>',
    "photo": '<rect x="3" y="6" width="18" height="13"/><line x1="12" y1="3" x2="12" y2="22"/><polyline points="6,15 9,11 11,13"/>',
    "drifter": '<path d="M3 19 C 9 19, 9 6, 21 6"/><polyline points="17,3 21,6 17,9"/><line x1="3" y1="14" x2="6" y2="14"/>',
    "burner": '<polyline points="4,5 11,12 4,19"/><polyline points="12,5 19,12 12,19"/>',
    "shave": '<line x1="3" y1="9" x2="21" y2="9"/><path d="M3 15 Q 12 10 21 15"/><circle cx="12" cy="12" r="1.2"/>',
    "needle": '<line x1="4" y1="20" x2="17" y2="7"/><ellipse cx="18.5" cy="5.5" rx="2.4" ry="1.4" transform="rotate(-45 18.5 5.5)"/><path d="M3 9 Q 12 3 21 14"/>',
    "clean": '<line x1="3" y1="12" x2="21" y2="12"/><polyline points="6,9 3,12 6,15"/><polyline points="18,9 21,12 18,15"/>',
    "jouster": '<line x1="4" y1="20" x2="18" y2="6"/><line x1="20" y1="20" x2="6" y2="6"/><polyline points="15,4 20,4 20,9"/><polyline points="9,4 4,4 4,9"/>',
    "sharp": '<circle cx="12" cy="12" r="7"/><line x1="12" y1="2" x2="12" y2="7"/><line x1="12" y1="17" x2="12" y2="22"/><line x1="2" y1="12" x2="7" y2="12"/><line x1="17" y1="12" x2="22" y2="12"/>',
    "petal": '<path d="M12 3 C 18 8, 18 15, 12 21 C 6 15, 6 8, 12 3 Z"/><line x1="12" y1="7" x2="12" y2="17"/>',
    "wrecker": '<polygon points="12,3 20,7.5 20,16.5 12,21 4,16.5 4,7.5"/><polyline points="9,4.5 12,10 9,13 13,20"/>',
    "hunter": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><line x1="18" y1="6" x2="22" y2="2"/>',
    "fuse": '<polyline points="13,2 6,13 12,13 10,22 18,10 12,10 14,2"/>',
    "architect": '<polygon points="12,3 20,7.5 12,12 4,7.5"/><polyline points="4,7.5 4,16.5 12,21 20,16.5 20,7.5"/><line x1="12" y1="12" x2="12" y2="21"/>',
    "thief": '<polygon points="10,4 17,8 10,12 3,8"/><polyline points="13,15 21,15"/><polyline points="18,12 21,15 18,18"/><polyline points="3,8 3,15 10,19"/>',
    "mender": '<polygon points="12,3 20,7.5 20,16.5 12,21 4,16.5 4,7.5"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/>',
    "goal": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="1.6"/><line x1="2" y1="12" x2="8" y2="12"/>',
    "magpie": '<polygon points="12,2 20,10 12,22 4,10"/><line x1="4" y1="10" x2="20" y2="10"/><polyline points="8,2.8 12,10 16,2.8"/>',
    "omni": '<polygon points="12,2 20,10 12,22 4,10"/><polygon points="12,7 14,11 12,16 10,11"/>',
    "keeper": '<polygon points="7,3 10,7 7,11 4,7"/><polygon points="17,3 20,7 17,11 14,7"/><polygon points="7,13 10,17 7,21 4,17"/><polygon points="17,13 20,17 17,21 14,17"/>',
    "scenic": '<path d="M3 20 C 9 20, 6 12, 12 12 S 15 4, 21 4"/><line x1="18" y1="4" x2="18" y2="10"/><polygon points="18,4 22,5.5 18,7"/>',
    "neverquit": '<line x1="6" y1="3" x2="6" y2="21"/><polygon points="6,4 19,8 6,12"/>',
    "wingman": '<polyline points="2,16 8,9 12,13"/><polyline points="22,16 16,9 12,13"/><line x1="12" y1="13" x2="12" y2="21"/>',
    "busy": '<polygon points="8,4 12,6 12,10 8,12 4,10 4,6"/><polygon points="16,8 20,10 20,14 16,16 12,14 12,10"/><polygon points="8,12 12,14 12,18 8,20 4,18 4,14"/>',
    "first": '<polygon points="12,2 14,10 22,12 14,14 12,22 10,14 2,12 10,10"/>',
    "hull": '<polygon points="12,2 21,20 12,16 3,20"/><line x1="12" y1="6" x2="12" y2="16"/>',
    "hours": '<circle cx="12" cy="12" r="9"/><polyline points="12,6 12,12 16,14"/>',
    "unbroken": '<circle cx="12" cy="12" r="9" stroke-dasharray="3 2.65"/><polygon points="12,7 14,11 12,16 10,11"/>',
}


def icon(i, size=24, color="#E6E9FF", sw=1.8):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linejoin="miter" stroke-linecap="square" aria-hidden="true" style="display:block;flex:none">{ICON[i]}</svg>')


# ------------------------------------------------------------------------------------------------ theme backgrounds
def motif(kind, w, h, col, op=0.35, seed=0):
    """The background motif of a family: an svg the size of the box, strokes in the theme colour."""
    s = []
    if kind == "rays":
        cx, cy = w / 2, -h * 0.1
        for k in range(15):
            a = math.pi * (0.12 + 0.76 * k / 14)
            s.append(f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx + math.cos(a) * w * 2:.0f}" y2="{cy + math.sin(a) * w * 2:.0f}" stroke-width="{1 + (k % 3)}"/>')
    elif kind == "streams":
        for k in range(7):
            y0 = h * (0.15 + 0.12 * k)
            amp = h * 0.06 * (1 + k % 3)
            pts = " ".join(f"{x:.0f},{y0 + amp * math.sin(x / w * 5 + k + seed):.1f}" for x in range(0, int(w) + 20, 20))
            s.append(f'<polyline points="{pts}" stroke-width="{1.2 + (k % 2)}"/>')
    elif kind == "lances":
        step = max(w, h) / 7
        for k in range(-8, 16):
            x = k * step
            s.append(f'<line x1="{x:.0f}" y1="0" x2="{x + h:.0f}" y2="{h:.0f}" stroke-width="{1 if k % 3 else 2.5}"/>')
            if k % 2 == 0:
                s.append(f'<line x1="{x + h:.0f}" y1="0" x2="{x:.0f}" y2="{h:.0f}" stroke-width="1" stroke-opacity=".5"/>')
    elif kind == "lattice":
        st = max(36, w / 9)
        r = st * math.sqrt(3) / 2
        rows = int(h / r) + 2
        for j in range(rows):
            y = j * r
            s.append(f'<line x1="0" y1="{y:.0f}" x2="{w:.0f}" y2="{y:.0f}" stroke-width="1"/>')
        for k in range(-rows, int(w / st) + rows):
            x = k * st
            s.append(f'<line x1="{x:.0f}" y1="0" x2="{x + h / math.sqrt(3):.0f}" y2="{h:.0f}" stroke-width="1"/>')
            s.append(f'<line x1="{x:.0f}" y1="0" x2="{x - h / math.sqrt(3):.0f}" y2="{h:.0f}" stroke-width="1"/>')
    elif kind == "facets":
        pts = [(0.15, 0.2, 0.09), (0.7, 0.12, 0.14), (0.45, 0.45, 0.07), (0.85, 0.55, 0.1), (0.25, 0.7, 0.12),
               (0.6, 0.82, 0.06), (0.05, 0.5, 0.05), (0.92, 0.9, 0.08)]
        for fx, fy, fr in pts:
            x, y, r = fx * w, fy * h, fr * max(w, h)
            s.append(f'<polygon points="{x:.0f},{y - r:.0f} {x + r * .7:.0f},{y:.0f} {x:.0f},{y + r * 1.3:.0f} {x - r * .7:.0f},{y:.0f}" stroke-width="1.4"/>')
            s.append(f'<line x1="{x - r * .7:.0f}" y1="{y:.0f}" x2="{x + r * .7:.0f}" y2="{y:.0f}" stroke-width="1"/>')
    elif kind == "lanterns":
        pts = [(0.2, 0.25, 0.06), (0.75, 0.18, 0.09), (0.5, 0.5, 0.05), (0.88, 0.6, 0.07), (0.15, 0.72, 0.1),
               (0.6, 0.85, 0.05), (0.35, 0.1, 0.04), (0.95, 0.95, 0.06)]
        for fx, fy, fr in pts:
            r = fr * max(w, h)
            s.append(f'<circle cx="{fx * w:.0f}" cy="{fy * h:.0f}" r="{r:.0f}" stroke-width="1.2"/>')
            s.append(f'<circle cx="{fx * w:.0f}" cy="{fy * h:.0f}" r="{r * .45:.0f}" stroke-width="1" stroke-opacity=".6"/>')
    return (f'<svg width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" fill="none" stroke="{col}" '
            f'stroke-opacity="{op}" aria-hidden="true" style="position:absolute;left:0;top:0;display:block">{"".join(s)}</svg>')


def pips(r, size=9, gap=6):
    out = []
    for k in range(4):
        if k <= r:
            out.append(f'<span class="dia" style="width:{size}px;height:{size}px;background:#E6E9FF"></span>')
        else:
            out.append(f'<span class="dia" style="width:{size}px;height:{size}px;box-shadow:inset 0 0 0 1.5px #434C89"></span>')
    return f'<span style="display:inline-flex;gap:{gap}px;align-items:center">{"".join(out)}</span>'


FRAME = [  # the rarity frame: the reward cards' language (Rev 173), told without colour
    lambda: '<div class="abs sls" style="inset:0;background:#434C89"></div><div class="abs sls" style="inset:1px;background:#00041F"></div>',
    lambda: '<div class="abs sls" style="inset:0;background:#758FFB"></div><div class="abs sls" style="inset:1.5px;background:#00041F"></div>',
    lambda: ('<div class="abs sls" style="inset:0;background:#96ACFC"></div><div class="abs sls" style="inset:2px;background:#00041F"></div>'
             '<div class="abs sls" style="inset:5px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.55)"></div>'),
    lambda: ('<div class="abs sls" style="inset:-6px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.6)"></div>'
             '<div class="abs sls" style="inset:0;background:#E6E9FF"></div><div class="abs sls" style="inset:2px;background:#00041F"></div>'
             '<div class="abs sls" style="inset:6px;box-shadow:inset 0 0 0 1px #96ACFC"></div>'),
]


def tstyle(fam, size):
    """The title's text style (its family's)."""
    t = FAM[fam]["text"]
    base = f"font-size:{size}px;line-height:1.05;color:#E6E9FF;white-space:nowrap;"
    if t == "Plate":
        return base + "font-family:'Chakra Petch',sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:.2em"
    if t == "Slant":
        return base + "font-family:'Aldrich',sans-serif;display:inline-block;transform:skewX(-10deg);letter-spacing:.02em"
    if t == "Stamp":
        return base + f"font-family:'Chakra Petch',sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:.04em;font-size:{size * 1.08:.0f}px"
    if t == "Outline":
        return base + "font-family:'Chakra Petch',sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:.12em;color:transparent;-webkit-text-stroke:1px #E6E9FF"
    if t == "Spaced":
        return base + f"font-family:'Aldrich',sans-serif;text-transform:uppercase;letter-spacing:.28em;font-size:{size * .86:.0f}px"
    return base + "font-family:'Aldrich',sans-serif;letter-spacing:.01em"


def plate(t, w=420, h=86, kicker=True, sheen=False, extra=""):
    """A title plate: rarity frame, the family's motif washed in its glow, the icon tile, the name in its style."""
    f = FAM[t["fam"]]
    g = f["glow"]
    ic = max(30, h - 30)
    name_px = max(12, min(30, int(h * 0.3)))
    em = {"Plate": .9, "Slant": .66, "Stamp": .74, "Outline": .84, "Spaced": 1.0, "Soft": .64}[f["text"]]
    name_px = int(min(name_px, (w - h - 26) / (max(4, len(t["name"])) * em)))
    wash = (f'<div class="abs sls" style="inset:2px;overflow:hidden;background:linear-gradient(90deg,{rgba(g, .26)} 0,{rgba(g, .08)} 55%,rgba(0,4,31,0) 100%)">'
            f'{motif(f["motif"], w, h, g, .28)}</div>')
    tile = (f'<div class="abs" style="left:{(h - ic) / 2:.0f}px;top:{(h - ic) / 2:.0f}px;width:{ic}px;height:{ic}px;background:{rgba(g, .14)};'
            f'box-shadow:inset 0 0 0 1px {rgba(g, .7)};display:flex;align-items:center;justify-content:center">{icon(t["icon"], int(ic * .58), g)}</div>')
    kick = (f'<span class="lab" style="font-size:{max(10, int(h * .13))}px;display:flex;gap:10px;align-items:center">{pips(t["rar"], max(6, int(h * .09)), 4)}'
            f'{esc(t["kind"])}</span>') if kicker else ""
    sh = '<div class="abs sls" style="inset:2px;overflow:hidden;pointer-events:none"><div class="sheen"></div></div>' if (sheen or t["rar"] == 3) else ""
    return (f'<div class="plate" style="position:relative;width:{w}px;height:{h}px;flex:none;{extra}">{FRAME[t["rar"]]()}{wash}{sh}{tile}'
            f'<div class="abs" style="left:{h + 4}px;right:14px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;gap:{max(4, int(h * .07))}px;overflow:hidden">'
            f'{kick}<span style="{tstyle(t["fam"], name_px)}">{esc(t["name"])}</span></div></div>')


def badge(t, s=56):
    """A small square badge of a title: its icon in its frame."""
    g = FAM[t["fam"]]["glow"]
    return (f'<div style="position:relative;width:{s}px;height:{s}px;flex:none" title="{esc(t["name"])}">{FRAME[t["rar"]]()}'
            f'<div class="abs sls" style="inset:2px;background:{rgba(g, .16)}"></div>'
            f'<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center">{icon(t["icon"], int(s * .5), g)}</div></div>')


def card(name, w=300, h=520, fam=None, title=None, show_badges=True, dim=False, hull_big=False, extra="", glow=1.0, hull=None, you=True):
    """The banner card (Apex style): the theme's ground and glow, the pilot, the favourite vessel, the banner title,
    two badges. `title` swaps in a match title for the plate (scoreboard)."""
    p = CAST[name]
    fam = fam or p["theme"]
    f = FAM[fam]
    g = f["glow"]
    pl = title or p["banner"]
    notch = 22
    clip = f"clip-path:polygon(0 0,100% 0,100% calc(100% - {notch}px),50% 100%,0 calc(100% - {notch}px))"
    ph = int(h * 0.62)
    hull_w = int(w * (0.78 if hull_big else 0.5))
    pw = w - 28
    ph_ = max(56, int(w * 0.2))
    badges = "".join(badge(b, int(w * 0.15)) for b in p["badges"]) if show_badges else ""
    you = '<span class="you">You</span>' if (p.get("you") and you) else ""
    hull = hull or p["fav"]
    body = (
        f'<div style="position:absolute;inset:0;{clip};background:linear-gradient(180deg,{rgba(g, .30)} 0,#0B1036 42%,#00041F 100%)"></div>'
        f'<div style="position:absolute;inset:0;{clip};overflow:hidden">{motif(f["motif"], w, h, g, .30)}'
        f'<div class="abs" style="left:0;right:0;bottom:0;height:{int(h * .55)}px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.95) 70%)"></div></div>'
        f'<div style="position:absolute;inset:0;{clip};box-shadow:inset 0 0 0 1.5px {g}"></div>'
        f'<div class="abs" style="left:{w - hull_w - 8}px;top:{int(h * .16)}px;width:{hull_w}px"><img class="hull" src="{HULL[hull]}" alt="{hull}" style="--g:{rgba(g, .6)}"></div>'
        f'<div class="abs" style="left:0;right:0;top:{int(h * .12)}px;height:{ph}px;display:flex;justify-content:center;overflow:hidden">'
        f'<img src="{AVA[p["ava"]]}" alt="{p["ava"]}" style="height:100%;width:auto;display:block;filter:drop-shadow(0 10px 16px rgba(0,0,0,.6))"></div>'
        f'<div class="abs" style="left:16px;top:14px;right:16px"><div class="lab" style="font-size:{max(10, int(w * .038))}px;color:#E6E9FF;display:flex;align-items:center;gap:8px"><span class="dia" style="width:8px;height:8px;background:{DOM[p["dom"]]}"></span>{p["dom"]} &#160;&#183;&#160; {hull}</div>'
        f'<div style="font-size:{int(w * .095)}px;line-height:1.1;margin-top:4px;display:flex;align-items:center;gap:8px">{esc(name)}{you}</div></div>'
        f'<div class="abs" style="left:14px;bottom:{notch + int(w * .15) + 22}px">{plate(pl, pw, ph_)}</div>'
        f'<div class="abs" style="left:14px;right:14px;bottom:{notch + 10}px;display:flex;gap:8px;align-items:center">{badges}</div>'
    )
    filt = f"filter:drop-shadow(0 0 {int(16 * glow)}px {rgba(g, .55 * glow)})" if not dim else "filter:saturate(.4) brightness(.6)"
    return f'<div style="position:relative;width:{w}px;height:{h}px;flex:none;{filt};{extra}">{body}</div>'


# ------------------------------------------------------------------------------------------------ the page
CSS = """
body{margin:0;background:#00010A}
.abs{position:absolute}
.row{display:flex;align-items:center}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}
.lab.w{color:#E6E9FF}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.sls{clip-path:polygon(9px 0,100% 0,100% calc(100% - 9px),calc(100% - 9px) 100%,0 100%,0 9px)}
.dia{display:inline-block;box-sizing:border-box;transform:rotate(45deg);flex:none}
.kc{display:inline-flex;align-items:center;justify-content:center;min-width:26px;height:22px;padding:0 5px;box-sizing:border-box;border:1px solid currentColor;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px}
.btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;gap:12px;height:56px;padding:0 26px;white-space:nowrap;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:18px;letter-spacing:.14em;text-transform:uppercase;clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)}
.btn.sm{height:44px;padding:0 18px;font-size:14px}
.commit{background:#A600FF;color:#FFFFFF}
.cta{background:#99FF80;color:#00041F}
.def{background:rgba(0,4,31,.78);color:#E6E9FF;box-shadow:inset 0 0 0 1px #747BAD}
button:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.panel{background:rgba(0,4,31,.88);box-shadow:inset 0 0 0 1px #434C89}
.you{color:#E6E9FF;box-shadow:inset 0 0 0 1px #E6E9FF;padding:2px 6px;font-size:11px;font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.12em;text-transform:uppercase;line-height:1.3}
.hull{display:block;width:100%;height:auto;mix-blend-mode:screen;filter:brightness(1.7) drop-shadow(0 0 14px var(--g))}
.sel{box-shadow:inset 0 0 0 2px #00D4FF}
.tab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:15px;letter-spacing:.16em;text-transform:uppercase;color:#747BAD;padding:0 0 10px}
.tab.on{color:#E6E9FF;box-shadow:inset 0 -2px 0 #00D4FF}
.bd{font-size:17px;line-height:1.45;color:#B9C0EE}
.sm:not(.btn){font-size:14px;line-height:1.4;color:#8D95C8}
.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@keyframes sheen{0%,55%{transform:translateX(-160%) skewX(-18deg)}100%{transform:translateX(420%) skewX(-18deg)}}
.sheen{position:absolute;top:0;bottom:0;width:30%;background:linear-gradient(90deg,rgba(230,233,255,0),rgba(230,233,255,.22),rgba(230,233,255,0));animation:sheen 4.5s ease-in-out infinite}
@keyframes rise{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
.rise{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes slidein{from{opacity:0;transform:translateX(-80px)}to{opacity:1;transform:none}}
.slidein{animation:slidein .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes turn{0%,100%{transform:perspective(1100px) rotateY(-18deg) rotateX(8deg)}50%{transform:perspective(1100px) rotateY(18deg) rotateX(-4deg) translateY(-10px)}}
.turn{animation:turn 11s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
.ava{display:block;height:100%;width:auto;transform-origin:50% 100%;animation:breathe 5.5s ease-in-out infinite;filter:drop-shadow(0 12px 18px rgba(0,0,0,.65))}
@keyframes fill{from{transform:scale(.2);opacity:.2}to{transform:rotate(45deg) scale(1);opacity:1}}
.pipfill{animation:fill .4s cubic-bezier(.34,1.56,.64,1) both}
@keyframes flipin{from{transform:perspective(1200px) rotateY(90deg)}to{transform:perspective(1200px) rotateY(0)}}
.flipin{animation:flipin .7s cubic-bezier(.25,1,.5,1) both}
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>{css}</style>
</helmet>
<div style="width: {w}px; height: {h}px; box-sizing: border-box; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""


def sea(w=1920, h=1080, img=SEA, op=.5):
    lines = []
    for k, (y0, col) in enumerate([(h * .3, "#758FFB"), (h * .53, "#96ACFC"), (h * .75, "#B9C9FA")]):
        pts = " ".join(f"{x},{y0 + 18 * math.sin(x / 300 + k * 2):.1f}" for x in range(0, w + 32, 32))
        lines.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-opacity="0.14" stroke-width="1.5"></polyline>')
    pic = f'<img src="{img}" alt="" class="abs" style="left:0;top:0;width:{w}px;height:{h}px;object-fit:cover;opacity:{op}">' if img else ""
    return (pic + f'<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(0,4,31,.55) 0%,rgba(0,4,31,.8) 60%,rgba(0,1,10,.95) 100%)"></div>'
            f'<svg aria-hidden="true" width="{w}" height="{h}" style="position:absolute;left:0;top:0">{"".join(lines)}</svg>')


def nav(active=""):
    items = "".join(f'<span class="lab{" w" if n == active else ""}" style="font-size:17px;letter-spacing:.16em">{n}</span>'
                    for n in ["CODEX", "HANGAR", "HOME", "ARK", "PORT"])
    return f'<div class="abs row" style="left:0;top:0;width:1920px;height:84px;background:rgba(0,1,10,.7);justify-content:center;gap:64px">{items}</div>'


def write(name, title, body, w=1920, h=1080):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(HEAD.format(title=esc(title), css=CSS, w=w, h=h, body=body))


def at(x, y, inner, extra=""):
    return f'<div class="abs" style="left:{x}px;top:{y}px;{extra}">{inner}</div>'


def txt(x, y, s, size=17, color="#B9C0EE", w=None, extra=""):
    ww = f"width:{w}px;" if w else ""
    return f'<div class="abs" style="left:{x}px;top:{y}px;{ww}font-size:{size}px;line-height:1.45;color:{color};{extra}">{s}</div>'


def lab(x, y, s, color="#747BAD", size=13, extra=""):
    return f'<div class="abs lab" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};{extra}">{s}</div>'


def heading(kicker, title, sub=""):
    return (lab(72, 54, kicker) + f'<div class="abs" style="left:72px;top:78px;font-size:52px;line-height:1">{title}</div>'
            + (txt(72, 146, sub, 19, "#B9C0EE", 1700) if sub else ""))


def have_chip(h):
    word, col = {"yes": ("Counted today", "#B9C9FA"), "sync": ("Counted, not sent to the host", "#FFBC5D"),
                 "new": ("New: not counted yet", "#FE5645")}[h]
    return f'<span class="lab" style="font-size:11px;color:{col};display:inline-flex;gap:6px;align-items:center"><span class="dia" style="width:7px;height:7px;background:{col}"></span>{word}</span>'


def notes_board(name, title, cols, h=900):
    """A notes board: columns of (heading, [paragraphs])."""
    body = [heading("Notes", esc(title.split(" - ", 1)[-1][:1].upper() + title.split(" - ", 1)[-1][1:]))]
    x = 72
    cw = (1920 - 144 - 48 * (len(cols) - 1)) // len(cols)
    for head, paras in cols:
        inner = f'<div class="lab w" style="font-size:15px;margin-bottom:14px">{head}</div>' + "".join(
            f'<p class="bd" style="margin:0 0 12px;font-size:16px">{p}</p>' for p in paras)
        body.append(at(x, 170, inner, f"width:{cw}px"))
        x += cw + 48
    write(name, title, sea(1920, h, None) + "".join(body), 1920, h)


# ================================================================================================ Rev 174: the codex
def codex_match():
    body = [sea(1920, 2160, None), heading("The Title Codex &#160;&#183;&#160; 1 of 4", "Match titles",
            "Every pilot leaves every match with one title. The winner is MVP; everyone else gets the stat they led. "
            "A pilot who led nothing still gets one: the Spirit family is for them. The frame grows with how often you have earned it: "
            "1 time Common, 10 times Rare, 50 times Epic. Ten matches running with the same title makes it Legendary (Unbroken) and pays 5 omni crystals.")]
    fams = ["victory", "flight", "combat", "builder", "collector", "spirit"]
    y = 250
    for fam in fams:
        f = FAM[fam]
        rows = [m for m in MATCH if m[2] == fam]
        body.append(at(72, y, f'<div class="row" style="gap:16px"><span class="dia" style="width:12px;height:12px;background:{f["glow"]}"></span>'
                              f'<span class="lab w" style="font-size:16px">{f["name"]}</span><span class="lab">Theme: {f["theme"]} &#160;&#183;&#160; text: {f["text"]}</span></div>'))
        y += 36
        for i, (mid, nm, _, how, src, have) in enumerate(rows):
            cx = 72 + (i % 4) * 450
            cy = y + (i // 4) * 160
            t = dict(name=nm, fam=fam, icon=mid, rar=0, kind="Match title")
            inner = (plate(t, 420, 74) + f'<div class="bd" style="margin-top:10px;font-size:15px;width:420px;line-height:1.3">{esc(how)}</div>'
                     f'<div class="sm ell" style="font-size:12px;margin-top:4px;width:420px">{esc(src)}</div><div style="margin-top:4px">{have_chip(have)}</div>')
            body.append(at(cx, cy, inner))
        y += ((len(rows) + 3) // 4) * 160 + 30
    body.append(txt(72, 2096, "The pick, in order: MVP first; then each title goes to the pilot who led its stat by the widest margin over the match's average, one title per pilot; "
                    "a pilot left without one takes a Spirit title. AI pilots get titles on the screen and nothing on the server.", 16, "#8D95C8", 1776))
    write("R174Match.dc.html", "Rev 174 Match - Match titles", "".join(body), 1920, 2160)


def codex_life():
    body = [sea(1920, 2160, None), heading("The Title Codex &#160;&#183;&#160; 2 of 4", "Lifetime titles",
            "Earned on the server from what you have done over every match you have played, and kept for good. Each ladder has four steps, "
            "Common to Legendary; the top step is the one people chase (Master Squirrel Jouster: 1,000 jousts won in a Squirrel).")]
    y = 250
    for lid, fam, ic, what, where, have, steps in LIFE:
        f = FAM[fam]
        body.append(at(72, y, f'<div class="row" style="gap:16px;width:1776px"><span class="dia" style="width:12px;height:12px;background:{f["glow"]}"></span>'
                              f'<span class="lab w" style="font-size:16px">{esc(what)}</span><span class="lab" style="font-size:12px">{esc(where)}</span>'
                              f'<span style="margin-left:auto">{have_chip(have)}</span></div>'))
        for r, (n, th) in enumerate(steps):
            t = dict(name=n, fam=fam, icon=ic, rar=r, kind="Lifetime")
            inner = plate(t, 420, 84) + f'<div class="num" style="margin-top:10px;font-size:17px;color:#B9C0EE">{esc(th)}</div>'
            body.append(at(72 + r * 450, y + 40, inner))
        y += 196
    # the streak title
    t = dict(name="Unbroken Jouster", fam="combat", icon="jouster", rar=3, kind="Match title")
    body.append(at(72, y + 4, '<div class="row" style="gap:16px"><span class="dia" style="width:12px;height:12px;background:#E6E9FF"></span>'
                              '<span class="lab w" style="font-size:16px">The same match title ten matches in a row</span><span class="lab" style="font-size:12px">TITLE_DATA streak (new), paid by the server</span></div>'))
    body.append(at(72, y + 44, plate(t, 560, 96)))
    body.append(at(680, y + 44, f'<div class="row" style="gap:18px"><img src="{OMNI}" alt="Omni crystal" style="width:84px;height:84px;object-fit:contain">'
                                '<div><div style="font-size:28px">5 omni crystals</div><div class="bd" style="font-size:16px;margin-top:6px;width:900px">Any match title, ten finished matches running: the title becomes Unbroken &lt;title&gt; with the Legendary frame, '
                                'and 5 omni crystals arrive in the reward cards (Rev 173, Legendary reveal). The count starts again after it pays.</div></div></div>'))
    write("R174Life.dc.html", "Rev 174 Life - Lifetime titles", "".join(body), 1920, 2160)


def codex_looks():
    body = [sea(1920, 2160, None), heading("The Title Codex &#160;&#183;&#160; 3 of 4", "The look",
            "A title is four things: its icon, its background, its text style and its frame. Its family decides the first three and the profile card theme it unlocks; how often you earned it decides the frame.")]
    # anatomy
    t = T("Master Squirrel Jouster")
    body.append(at(72, 240, plate(t, 760, 130)))
    for i, (x, y, s) in enumerate([(100, 400, "1 Icon: the family's colour, a white-line glyph on a tinted tile"),
                                   (100, 434, "2 Background: the family's motif washed in its glow, fading to the window"),
                                   (100, 468, "3 Text: the family's style, Aldrich or Chakra Petch only"),
                                   (100, 502, "4 Frame and pips: rarity, told without colour (the reward cards' frames)")]):
        body.append(txt(x, y, s, 17, "#B9C0EE"))
    # rarity frames
    body.append(lab(900, 240, "The frame: how often, or how high on the ladder"))
    for r in range(4):
        tt = dict(name="Long Drifter" if r < 3 else "Unbroken Long Drifter", fam="flight", icon="drifter", rar=r, kind="Match title")
        cap = ["Common &#160;&#183;&#160; earned once", "Rare &#160;&#183;&#160; earned 10 times", "Epic &#160;&#183;&#160; earned 50 times",
               "Legendary &#160;&#183;&#160; 10 matches running"][r]
        body.append(at(900, 276 + r * 118, plate(tt, 520, 84) + f'<div class="lab" style="margin-top:8px;font-size:12px">{cap}</div>'))
    body.append(txt(1460, 290, "A Legendary frame adds an outer ring and a slow sheen, the only idle motion a title has.", 16, "#8D95C8", 380))
    # the six families: text style + theme card
    y = 780
    body.append(lab(72, y, "The six families: text style, background and the profile card theme each brings"))
    names = {"victory": "Kestrel", "flight": "Marlo", "combat": "Kestrel", "builder": "Sable", "collector": "Vey", "spirit": "Orin"}
    for i, fam in enumerate(["victory", "flight", "combat", "builder", "collector", "spirit"]):
        f = FAM[fam]
        x = 72 + i * 300
        sample = next(m for m in MATCH if m[2] == fam)
        tt = dict(name=sample[1], fam=fam, icon=sample[0], rar=1, kind="Match title")
        inner = (f'<div class="lab w" style="font-size:15px">{f["name"]}</div><div class="lab" style="font-size:12px;margin-top:4px">'
                 f'Text: {f["text"]} &#160;&#183;&#160; glow {f["tok"]}</div>'
                 f'<div style="margin-top:16px">{plate(tt, 270, 66, kicker=False)}</div>'
                 f'<div style="margin-top:22px">{card(names[fam], 270, 470, fam=fam, show_badges=True)}</div>'
                 f'<div class="lab w" style="margin-top:14px;font-size:14px">Theme: {f["theme"]}</div>'
                 f'<div class="sm" style="margin-top:4px;width:260px">{esc({"rays": "Rays from the crown", "streams": "Long wakes", "lances": "Crossed lances", "lattice": "A prism lattice", "facets": "Crystal facets", "lanterns": "Soft lanterns"}[f["motif"]])}, bg and border glow</div>')
        body.append(at(x, y + 40, inner))
    body.append(txt(72, 1560, "The banner card: the theme's ground and border glow, your favourite pilot, your favourite vessel (most hours flown, HANGAR_DATA.PreferredVessel, or the one you set), "
                    "the banner title on a plate and two badges. The same card is drawn in the Customize tab, the match intro, the scoreboard, your profile, Friends and your faction.", 17, "#B9C0EE", 1776))
    body.append(txt(72, 1660, "Colours: each theme's glow is a light step of one palette family. Here a colour is decoration, not its usual meaning (Fire is not danger on the Lance theme), "
                    "a departure from the style guide written in the design feedback queue for the owners to confirm or strike.", 16, "#8D95C8", 1776))
    # text style samples
    body.append(lab(72, 1760, "The six text styles, same size"))
    for i, fam in enumerate(["victory", "flight", "combat", "builder", "collector", "spirit"]):
        body.append(at(72 + (i % 3) * 600, 1800 + (i // 3) * 110,
                       f'<div class="lab" style="font-size:12px">{FAM[fam]["text"]}</div><div style="margin-top:8px"><span style="{tstyle(fam, 34)}">'
                       f'{esc(next(m for m in MATCH if m[2] == fam)[1])}</span></div>'))
    write("R174Looks.dc.html", "Rev 174 Looks - The look", "".join(body), 1920, 2160)


def codex_flow():
    body = [sea(1920, 2160, None), heading("The Title Codex &#160;&#183;&#160; 4 of 4", "How a title is earned",
            "From the last second of a match to your profile, and who is trusted with each step.")]
    steps = [
        ("1 The match ends", "The host already sends every score in the match end report (MatchReporter, Cloud Code match-report.js). "
         "It adds each pilot's stats for the titles. Drift, boost and clean-line records are counted on each pilot's own machine today and must reach the host first."),
        ("2 The pick", "On the host: MVP first, then each title to the pilot who led its stat by the widest margin, one per pilot; Spirit titles for the rest. "
         "Every player sees the same titles because the host picks once."),
        ("3 The server", "match-report.js adds the match titles to each human player's new TITLE_DATA record: earned counts, the last ten titles, the streak. "
         "It compares the players' reports as it does for scores, so a host that lies is flagged the same way."),
        ("4 Lifetime ladders", "The server checks the ladders after each match: the counts it keeps (MVPs, Long Drifters) and the ones the game already saves "
         "(HANGAR_DATA jousts won, prisms stolen, games per vessel; PLAYER_PROFILE crystals and hours). A new step is a new title."),
        ("5 Ten in a row", "If the last ten finished matches gave the same title, the server pays 5 omni crystals (economy.js) and marks the title Unbroken. "
         "The game shows it in the reward cards. Paid by the server, never by the game, because it is currency."),
        ("6 The profile", "Customize picks the banner title, two badges and the theme. The pick is saved in PLAYER_PROFILE (Identity), "
         "so Friends, your faction and the next match intro read it without asking you."),
    ]
    for i, (h, s) in enumerate(steps):
        x = 72 + (i % 3) * 600
        y = 250 + (i // 3) * 360
        inner = (f'<div class="panel sl" style="position:relative;width:560px;height:320px;box-sizing:border-box;padding:28px 30px">'
                 f'<div class="lab w" style="font-size:17px">{h}</div><p class="bd" style="margin:16px 0 0;font-size:17px">{s}</p></div>')
        body.append(at(x, y, inner))
        if i % 3 != 2:
            body.append(at(x + 566, y + 150, '<svg width="30" height="20" viewBox="0 0 30 20" fill="none" stroke="#747BAD" stroke-width="2"><polyline points="2,10 26,10"/><polyline points="20,4 26,10 20,16"/></svg>'))
    # the record
    rec = """{
  "SchemaVersion": 1,
  "Earned":  { "mvp": { "Count": 128, "FirstUtcMs": ..., "LastUtcMs": ... },
               "drifter": { "Count": 41, ... }, ... },
  "Recent":  [ "jouster", "jouster", "mvp", ... ],        <- the last 10 finished matches
  "Streak":  { "Title": "jouster", "Count": 9 },
  "Ladders": { "joust": 3, "mvps": 2, "hull.Manta": 2, ... },
  "Unbroken":[ "jouster" ]
}"""
    body.append(lab(72, 1010, "TITLE_DATA, a new Cloud Save record (Authority: SERVER, written only by Cloud Code)"))
    body.append(at(72, 1046, f'<pre style="margin:0;font-family:ui-monospace,Menlo,monospace;font-size:17px;line-height:1.5;color:#B9C9FA;white-space:pre">{esc(rec)}</pre>',
                   "width:900px"))
    disp = """PLAYER_PROFILE.Identity (client writes, as it does the name and avatar)
  "Display": { "Banner": "ladder.joust.3",
               "Badges": [ "ladder.mvps.1", "match.drifter" ],
               "Theme":  "combat",
               "Pilot":  "Delmira",   "Vessel": "Squirrel" }"""
    body.append(lab(1020, 1010, "What you display: three picks, a theme, a pilot and a vessel"))
    body.append(at(1020, 1046, f'<pre style="margin:0;font-family:ui-monospace,Menlo,monospace;font-size:17px;line-height:1.5;color:#B9C9FA;white-space:pre">{esc(disp)}</pre>'))
    qs = [
        "Do matches against AI only count toward the streak and the ladders? (Drawn: yes for the screen, yes for the ladders, yes for the streak if at least one other pilot flew; say if AI-only should not count.)",
        "Does a streak pay again at 20, or once per title for good? (Drawn: it pays at 10 and starts again, so 20 pays twice.)",
        "Training, Toy Box and Voyages give no titles? (Drawn: arcade and arena only.)",
        "May a pilot show a title they no longer hold, such as an Unbroken streak that ended? (Drawn: yes, once earned a title is yours.)",
    ]
    body.append(lab(72, 1420, "Open questions for Shombith"))
    for i, q in enumerate(qs):
        body.append(txt(72, 1456 + i * 62, f"{i + 1}. {esc(q)}", 18, "#E6E9FF", 1776))
    body.append(txt(72, 1740, "Nothing here is built. The stats marked New on the Match board are counted nowhere today; the three marked Counted, not sent to the host live in VesselTelemetry on each pilot's own machine. "
                    "Backend work goes through Shombith first (anything POSTED to the live backend).", 16, "#8D95C8", 1776))
    body.append(lab(72, 1840, "An example: Rev 171's Skim Race, every pilot leaves with a title"))
    for i, r in enumerate(SKIM):
        body.append(at(72 + i * 450, 1876, f'<div class="row" style="gap:12px"><span class="lab" style="color:{DOM[CAST[r["n"]]["dom"]]}">{ORD[r["rank"]]}</span>'
                                          f'<span style="font-size:20px">{r["n"]}</span></div><div style="margin-top:10px">{plate(T(r["title"]), 420, 78)}</div>'
                                          f'<div class="sm" style="margin-top:8px">{esc(r["why"])}</div>'))
    write("R174Flow.dc.html", "Rev 174 Flow - How a title is earned", "".join(body), 1920, 2160)


# ================================================================================================ Rev 175: Customize
def profile_tabs(active="Customize", x=72, y=170):
    tabs = "".join(f'<span class="tab{" on" if t == active else ""}">{t}</span>' for t in ["Record", "Colour sets", "Customize"])
    return at(x, y, f'<div class="row" style="gap:40px">{tabs}</div>')


def profile_head(active="Customize", back=True):
    return (nav() + lab(72, 112, "Profile") + f'<div class="abs" style="left:72px;top:126px;font-size:30px">Kestrel</div>'
            + profile_tabs(active, 300, 136)
            + (at(1700, 112, '<div class="row" style="gap:16px"><button class="btn def sm" type="button"><span class="kc">B</span>Back</button></div>') if back else ""))


OWNED = [T("Master Squirrel Jouster"), T("Expert Jouster"), T("Champion"), T("Contender"), T("Drifter"), T("Long Drifter", 1),
         T("MVP", 2), T("Jouster", 1), T("Crystal Magpie"), T("Prism Breaker"), T("Long Hauler"), T("First Flight")]


def slot_row(label, inner, sel=False, w=760, h=96):
    s = " sel" if sel else ""
    return (f'<div class="panel sls{s}" style="position:relative;width:{w}px;height:{h}px;box-sizing:border-box;display:flex;align-items:center;gap:22px;padding:0 22px">'
            f'<span class="lab" style="width:130px">{label}</span>{inner}<span class="lab" style="margin-left:auto">Change</span></div>')


def r175_a():
    b = [sea(), profile_head()]
    b.append(at(72, 230, card("Kestrel", 440, 760)))
    b.append(lab(72, 1010, "Seen by everyone: Friends, your faction, the match intro"))
    x = 600
    t = T("Master Squirrel Jouster")
    b.append(at(x, 230, slot_row("Banner title", plate(t, 420, 70, kicker=False), True)))
    b.append(at(x, 340, slot_row("Badge 1", badge(T("Champion"), 56) + '<span style="font-size:20px">Champion</span>')))
    b.append(at(x, 450, slot_row("Badge 2", badge(T("Long Drifter", 1), 56) + '<span style="font-size:20px">Long Drifter</span>')))
    sw = "".join(f'<span style="width:30px;height:30px;flex:none;background:{rgba(FAM[f]["glow"], .25)};box-shadow:inset 0 0 0 {"2px #E6E9FF" if f == "combat" else "1px " + FAM[f]["glow"]}"></span>'
                 for f in FAM)
    b.append(at(x, 560, slot_row("Theme", f'<span style="font-size:20px;width:120px">Lance</span><span class="row" style="gap:8px">{sw}</span>')))
    b.append(at(x, 670, slot_row("Pilot and vessel", f'<span style="font-size:20px">Delmira &#160;&#183;&#160; Squirrel</span><span class="sm">most hours flown</span>')))
    # the owned titles grid
    b.append(at(1400, 230, '<div class="lab w" style="font-size:15px">Your titles</div><div class="sm" style="margin-top:4px">12 of 58 earned &#160;&#183;&#160; press one to set it as the banner</div>'))
    for i, tt in enumerate(OWNED[:10]):
        b.append(at(1400, 290 + i * 74, plate(tt, 448, 62, kicker=False, extra="box-shadow:0 0 0 2px #00D4FF" if i == 0 else "")))
    b.append(at(600, 800, '<div class="bd" style="width:760px">The card on the left changes as you move through the slots. A theme is yours once you hold any title of its family; '
                          'the banner title sets it until you pick another.</div>'))
    b.append(at(600, 960, '<div class="row" style="gap:16px"><button class="btn def" type="button"><span class="kc">X</span>Reset</button>'
                          '<button class="btn cta" type="button" style="width:260px"><span class="kc">A</span>Save</button></div>'))
    write("R175A.dc.html", "Rev 175 A - Dressing room", "".join(b))


def r175_b():
    b = [sea(), profile_head()]
    b.append(at(740, 200, card("Kestrel", 440, 640)))
    b.append(lab(72, 230, "Banner title"))
    for i, tt in enumerate(OWNED[:7]):
        b.append(at(72, 266 + i * 80, plate(tt, 560, 66, kicker=False, extra="box-shadow:0 0 0 2px #00D4FF" if i == 0 else "")))
    b.append(lab(1290, 230, "Badges, two"))
    for i, tt in enumerate([T("Champion"), T("Long Drifter", 1), T("MVP", 2), T("Jouster", 1), T("Crystal Magpie"), T("Long Hauler")]):
        on = i < 2
        b.append(at(1290 + (i % 3) * 190, 266 + (i // 3) * 200,
                    f'<div style="width:170px;display:flex;flex-direction:column;align-items:center;gap:10px">{badge(tt, 110)}'
                    f'<div class="sm" style="text-align:center;color:{"#E6E9FF" if on else "#8D95C8"}">{esc(tt["name"])}</div>'
                    f'{"<div class=lab style=font-size:11px;color:#00D4FF>On the card</div>" if on else ""}</div>'))
    b.append(lab(72, 870, "Theme"))
    for i, fam in enumerate(FAM):
        f = FAM[fam]
        own = fam != "builder"
        selb = "box-shadow:0 0 0 2px #00D4FF;" if fam == "combat" else ""
        inner = (f'<div style="position:relative;width:250px;height:120px;overflow:hidden;{selb}background:linear-gradient(180deg,{rgba(f["glow"], .3)},#00041F);'
                 f'{"" if own else "filter:saturate(.2) brightness(.55);"}">{motif(f["motif"], 250, 120, f["glow"], .4)}'
                 f'<div class="abs" style="inset:0;box-shadow:inset 0 0 0 1.5px {f["glow"]}"></div>'
                 f'<div class="abs lab w" style="left:14px;bottom:12px;font-size:14px">{f["theme"]}</div>'
                 f'{"" if own else "<div class=\"abs sm\" style=\"right:12px;bottom:12px;font-size:12px\">Earn a Builder title</div>"}</div>')
        b.append(at(72 + i * 272, 906, inner))
    b.append(at(1660, 1010, '<button class="btn cta" type="button" style="width:200px"><span class="kc">A</span>Save</button>'))
    write("R175B.dc.html", "Rev 175 B - Theme rail", "".join(b))


def r175_c():
    b = [sea(), profile_head()]
    b.append(at(1470, 200, card("Kestrel", 380, 660)))
    b.append(at(1470, 890, '<div class="sm" style="width:380px">Press a plate to set it as the banner; hold to put it on a badge.</div>'))
    b.append(at(1470, 970, '<button class="btn cta" type="button" style="width:380px"><span class="kc">A</span>Save</button>'))
    owned = {"MVP", "Photo Finish", "Long Drifter", "Afterburner", "Jouster", "Wrecker", "Crystal Magpie", "Scenic Route", "First Flight", "Busy Hands"}
    y = 216
    for fam in ["victory", "flight", "combat", "builder", "collector", "spirit"]:
        f = FAM[fam]
        allr = [m for m in MATCH if m[2] == fam]
        rows = allr[:4]
        if len(allr) > 4:
            b.append(lab(420, y, f'and {len(allr) - 4} more in the full list', "#747BAD", 12))
        b.append(lab(72, y, f'{f["name"]} &#160;&#183;&#160; {f["theme"]} theme', f["glow"]))
        for i, m in enumerate(rows):
            t = dict(name=m[1], fam=fam, icon=m[0], rar=1 if m[1] in ("MVP", "Jouster") else 0, kind="Match title")
            have = m[1] in owned
            ex = "" if have else "filter:saturate(0) brightness(.45);"
            if m[1] == "Jouster":
                ex = "box-shadow:0 0 0 2px #00D4FF;"
            cell = plate(t, 320, 54, kicker=False, extra=ex)
            if not have:
                cell += f'<div class="sm ell" style="width:320px;font-size:12px;margin-top:4px">{esc(m[3])}</div>'
            b.append(at(72 + i * 340, y + 28, cell))
        y += 28 + 54 + 52
    write("R175C.dc.html", "Rev 175 C - Locker", "".join(b))


def r175_d():
    b = [sea(), profile_head(back=False)]
    b.append(at(110, 220, card("Kestrel", 420, 720)))
    b.append(lab(110, 960, "Front: what others see"))
    # back of the card
    f = FAM["combat"]
    back = (f'<div style="position:relative;width:420px;height:720px;filter:drop-shadow(0 0 16px {rgba(f["glow"], .5)})">'
            f'<div class="abs" style="inset:0;clip-path:polygon(0 0,100% 0,100% calc(100% - 22px),50% 100%,0 calc(100% - 22px));background:linear-gradient(180deg,#14183A,#00041F)"></div>'
            f'<div class="abs" style="inset:0;clip-path:polygon(0 0,100% 0,100% calc(100% - 22px),50% 100%,0 calc(100% - 22px));box-shadow:inset 0 0 0 1.5px {f["glow"]}"></div>'
            f'<div class="abs" style="left:26px;top:24px;right:26px">'
            f'<div class="lab">The back</div><div style="font-size:30px;margin-top:6px">Kestrel</div>'
            + "".join(f'<div class="row" style="justify-content:space-between;margin-top:18px;border-bottom:1px solid #262E66;padding-bottom:10px"><span class="sm">{k}</span><span class="num" style="font-size:22px">{v}</span></div>'
                      for k, v in [("Titles earned", "1,204"), ("MVP", "88 times"), ("Long Drifter", "41 times"), ("Best streak", "9, Jouster"), ("Jousts won, Squirrel", "1,032"), ("Hours flown", "86 h 12 m")])
            + '<div class="lab" style="margin-top:26px">Last ten matches</div><div class="row" style="gap:8px;margin-top:10px">'
            + "".join(badge(T(n), 30) for n in ["Jouster"] * 6 + ["MVP", "Jouster", "Jouster", "Long Drifter"]) + '</div></div></div>')
    b.append(at(600, 220, back))
    b.append(lab(600, 960, "Back: your record, others see it when they turn your card"))
    # drawer
    dr = ('<div class="abs panel" style="left:1120px;top:84px;width:800px;height:996px"></div>')
    b.append(dr)
    b.append(lab(1160, 120, "Edit", "#E6E9FF", 15))
    b.append(at(1160, 160, '<div class="row" style="gap:28px"><span class="tab on">Banner</span><span class="tab">Badges</span><span class="tab">Theme</span><span class="tab">Pilot</span><span class="tab">Vessel</span></div>'))
    for i, tt in enumerate(OWNED[:9]):
        b.append(at(1160, 220 + i * 84, plate(tt, 720, 70, extra="box-shadow:0 0 0 2px #00D4FF" if i == 0 else "")))
    b.append(at(1160, 990, '<div class="row" style="gap:16px"><button class="btn def sm" type="button"><span class="kc">B</span>Close</button><button class="btn def sm" type="button"><span class="kc">Y</span>Turn card</button>'
                           '<button class="btn cta sm" type="button" style="width:200px"><span class="kc">A</span>Save</button></div>'))
    write("R175D.dc.html", "Rev 175 D - Front and back", "".join(b))


# ================================================================================================ Rev 176: match intro
def intro_head(sub="Regatta &#160;&#183;&#160; Jade v Ruby &#160;&#183;&#160; 3 v 3"):
    return (lab(72, 54, sub) + '<div class="abs" style="left:72px;top:76px;font-size:44px;line-height:1">The pilots</div>'
            + at(1600, 60, '<div class="row" style="gap:14px"><span class="lab">Launching in</span><span class="num" style="font-size:40px">5</span></div>'))


def r176_a():
    b = [sea(img=ART["Regatta"], op=.45), intro_head()]
    x = 72
    for team, dom in [(TEAMS[0], "Jade"), (TEAMS[1], "Ruby")]:
        b.append(at(x, 190, f'<div class="lab" style="color:{DOM[dom]};font-size:15px">{dom}</div><div style="height:2px;width:{2 * 290 + 272}px;background:{DOM[dom]};margin-top:8px"></div>'))
        for i, n in enumerate(team):
            b.append(at(x + i * 290, 236, card(n, 272, 640), f"animation-delay:{0.15 * (i + (0 if dom == 'Jade' else 3)):.2f}s" ) .replace('class="abs"', 'class="abs rise"', 1))
        x += 3 * 290 + 40
    b.append(txt(72, 920, "Each card rises in turn, Jade first, one beat each; the whole line holds for the countdown. Your card has a thin outline (You).", 17, "#8D95C8", 1200))
    b.append(at(72, 960, '<div class="row" style="gap:16px"><span class="lab">Hold</span><span class="kc" style="color:#747BAD">A</span><span class="sm">to skip</span></div>'))
    write("R176A.dc.html", "Rev 176 A - Line-up", "".join(b))


def r176_b():
    b = [sea(img=ART["Regatta"], op=.45), intro_head()]
    b.append('<div class="abs" style="left:960px;top:150px;width:2px;height:800px;background:linear-gradient(180deg,rgba(230,233,255,0),rgba(230,233,255,.5),rgba(230,233,255,0))"></div>')
    b.append(at(910, 480, '<div style="width:100px;text-align:center;font-family:\'Chakra Petch\',sans-serif;font-weight:700;font-size:54px;letter-spacing:.08em">VS</div>'))
    for side, team in [(0, TEAMS[0]), (1, TEAMS[1])]:
        for i, n in enumerate(team):
            depth = [0, 1, 2][i]
            w = 300 - depth * 30
            h = int(w * 1.8)
            if side == 0:
                x = 100 + depth * 250
                rot = "rotateY(18deg)"
            else:
                x = 1820 - depth * 250 - w
                rot = "rotateY(-18deg)"
            y = 200 + depth * 40
            b.append(at(x, y, card(n, w, h), f"transform:perspective(1400px) {rot};z-index:{10 - depth}"))
    b.append(at(72, 190, '<div class="lab" style="color:#00D4FF;font-size:16px">Jade</div>'))
    b.append(at(1800, 190, '<div class="lab" style="color:#A600FF;font-size:16px">Ruby</div>'))
    b.append(txt(72, 990, "The captains (best lifetime title) stand nearest the line. Both sides slide in from their edge at once; the VS lands last.", 17, "#8D95C8", 1400))
    write("R176B.dc.html", "Rev 176 B - Face-off", "".join(b))


def r176_c():
    b = [sea(img=ART["Regatta"], op=.5), intro_head()]
    n = "Vey"
    p = CAST[n]
    b.append(at(140, 170, card(n, 460, 800, glow=1.4), ""))
    b.append(at(680, 220, f'<div class="lab" style="color:{DOM[p["dom"]]};font-size:16px">Jade &#160;&#183;&#160; 2 of 6</div>'
                          f'<div style="font-size:80px;line-height:1;margin-top:10px">{n}</div>'
                          f'<div style="margin-top:28px">{plate(p["banner"], 620, 110)}</div>'
                          f'<div class="row" style="gap:16px;margin-top:22px">{badge(p["badges"][0], 70)}<span style="font-size:22px">{esc(p["badges"][0]["name"])}</span></div>'
                          f'<div class="row" style="gap:16px;margin-top:14px">{badge(p["badges"][1], 70)}<span style="font-size:22px">{esc(p["badges"][1]["name"])}</span></div>'
                          f'<div class="lab" style="margin-top:34px">Favourite vessel</div><div style="font-size:30px;margin-top:6px">Manta &#160;&#183;&#160; 312 matches</div>', "width:700px"))
    b.append(at(1240, 260, f'<div class="turn"><img class="hull" src="{HULL["Manta"]}" alt="Manta" style="--g:{rgba(FAM["collector"]["glow"], .6)}"></div>', "width:600px"))
    # rail
    b.append(lab(680, 860, "Up next"))
    order = ["Kestrel", "Vey", "Sable", "Marlo", "Orin", "Tamsin"]
    for i, m in enumerate(order):
        dim = i < 1
        on = m == n
        ex = "box-shadow:0 0 0 2px #00D4FF;" if on else ""
        b.append(at(680 + i * 186, 892, card(m, 170, 150, show_badges=False, dim=False, extra=ex + ("opacity:.45;" if dim else "")) if False else
                    f'<div style="position:relative;width:170px;height:120px;overflow:hidden;background:linear-gradient(180deg,{rgba(FAM[CAST[m]["theme"]]["glow"], .3)},#00041F);'
                    f'box-shadow:inset 0 0 0 1.5px {FAM[CAST[m]["theme"]]["glow"]};{ex}{"opacity:.45;" if dim else ""}">'
                    f'<img src="{AVA[CAST[m]["ava"]]}" alt="" style="position:absolute;left:50%;top:6px;height:260px;transform:translateX(-50%)">'
                    f'<div class="abs" style="left:0;right:0;bottom:0;height:34px;background:rgba(0,4,31,.85)"></div>'
                    f'<div class="abs" style="left:10px;bottom:8px;font-size:15px">{m}</div></div>'))
    b.append(txt(72, 1030, "1.2 s a pilot, seven seconds for six. Your own card comes first and the rest follow by team; a skipped intro jumps to the full line.", 17, "#8D95C8", 1500))
    write("R176C.dc.html", "Rev 176 C - One by one", "".join(b))


def r176_d():
    b = [sea(img=ART["Regatta"], op=.5), intro_head()]
    b.append('<div class="abs" style="left:0;right:0;top:560px;height:240px;background:radial-gradient(ellipse 60% 50% at 50% 50%,rgba(117,143,251,.16),rgba(117,143,251,0) 70%)"></div>')
    order = TEAMS[0] + TEAMS[1]
    for i, n in enumerate(order):
        p = CAST[n]
        f = FAM[p["theme"]]
        x = 80 + i * 300 + (60 if i >= 3 else 0)
        b.append(at(x, 210, plate(p["banner"], 270, 84)))
        b.append(at(x + 10, 320, f'<div class="turn" style="animation-delay:-{i * 1.6:.1f}s"><img class="hull" src="{HULL[p["fav"]]}" alt="{p["fav"]}" style="--g:{rgba(f["glow"], .6)}"></div>', "width:250px"))
        b.append(at(x + 50, 590, f'<div style="width:170px;height:40px;border-radius:50%;background:radial-gradient(closest-side,{rgba(f["glow"], .5)},rgba(0,0,0,0))"></div>'))
        tag = (f'<div style="position:relative;width:270px;height:200px">'
               f'<div class="abs sl" style="inset:0;background:linear-gradient(180deg,{rgba(f["glow"], .22)},#00041F);box-shadow:inset 0 0 0 1.5px {f["glow"]}"></div>'
               f'<div class="abs" style="left:0;top:0;width:270px;height:200px;overflow:hidden">{motif(f["motif"], 270, 200, f["glow"], .22)}</div>'
               f'<div class="abs" style="left:14px;top:12px;width:72px;height:176px;overflow:hidden"><img src="{AVA[p["ava"]]}" alt="" style="height:300px;margin-left:-40px"></div>'
               f'<div class="abs" style="left:96px;top:22px"><div class="lab" style="color:{DOM[p["dom"]]}">{p["dom"]}</div><div style="font-size:26px;margin-top:6px">{n}</div>'
               f'<div class="sm" style="margin-top:6px">{p["fav"]}</div><div class="row" style="gap:8px;margin-top:14px">{badge(p["badges"][0], 40)}{badge(p["badges"][1], 40)}</div></div></div>')
        b.append(at(x, 680, tag))
    b.append(at(80, 180, '<div class="lab" style="color:#00D4FF;font-size:15px">Jade</div>'))
    b.append(at(80 + 3 * 300 + 60, 180, '<div class="lab" style="color:#A600FF;font-size:15px">Ruby</div>'))
    b.append(txt(72, 960, "The camera trucks along the row once, left to right; each hull turns on its own pool of its theme's glow. In Unity: the vessel prefabs on a stage, as Rev 171 A.", 17, "#8D95C8", 1500))
    write("R176D.dc.html", "Rev 176 D - Hangar row", "".join(b))


# ================================================================================================ Rev 177: scoreboard
def sb_head():
    return (lab(72, 54, "Arcade &#160;&#183;&#160; Skim Race") + '<div class="abs rise" style="left:72px;top:76px;font-size:56px;line-height:1;color:#00D4FF">Kestrel wins</div>')


def sb_buttons():
    return at(1290, 990, '<div class="row" style="gap:20px"><button class="btn def" type="button"><span class="kc">Y</span>Main menu</button>'
                         '<button class="btn commit" type="button" style="width:300px"><span class="kc">A</span>Play again</button></div>')


def mt(r):
    return T(r["title"])


def r177_a():
    b = [sea(img=ART["Skim Race"], op=.5), sb_head()]
    slots = {1: (760, 330, 400, 330), 2: (330, 400, 360, 300), 3: (1230, 430, 360, 280)}
    for r in SKIM[:3]:
        x, y, w, hh = slots[r["rank"]]
        p = CAST[r["n"]]
        f = FAM[mt(r)["fam"]]
        b.append(at(x + 40, y - 240, f'<img class="ava" src="{AVA[p["ava"]]}" alt="{p["ava"]}">', f"height:{hh}px"))
        b.append(at(x + w - 220, y - 100, f'<div class="turn"><img class="hull" src="{HULL["Squirrel"]}" alt="Squirrel" style="--g:{rgba(DOM[p["dom"]], .5)}"></div>', "width:200px"))
        ped = (f'<div style="position:relative;width:{w}px;height:{880 - y - 90}px">'
               f'<div class="abs" style="inset:0;clip-path:polygon(5% 0,95% 0,100% 100%,0 100%);background:linear-gradient(180deg,rgba(14,18,51,.96),rgba(0,4,31,.92))"></div>'
               f'<div class="abs" style="left:5%;right:5%;top:0;height:3px;background:{DOM[p["dom"]]}"></div>'
               f'<div class="abs" style="left:0;right:0;top:18px;text-align:center"><div class="lab" style="color:{DOM[p["dom"]]};font-size:15px">{ORD[r["rank"]]}</div>'
               f'<div style="font-size:26px;margin-top:6px">{r["n"]}{" <span class=you>You</span>" if p.get("you") else ""}</div>'
               f'<div class="num" style="font-size:{44 if r["rank"] == 1 else 34}px;margin-top:8px;line-height:1">{r["score"]}</div></div>'
               f'<div class="abs rise" style="left:{(w - (w - 40)) // 2}px;top:{150 if r["rank"] == 1 else 136}px;animation-delay:{1.2 + r["rank"] * .25:.2f}s">{plate(mt(r), w - 40, 78)}'
               f'<div class="sm" style="text-align:center;margin-top:8px">{esc(r["why"])}</div></div></div>')
        b.append(at(x, y + 90, ped))
    r = SKIM[3]
    p = CAST[r["n"]]
    row = (f'<div style="position:relative;width:1100px;height:84px"><div class="abs sl panel" style="inset:0"></div>'
           f'<div class="abs row" style="left:22px;right:22px;top:0;bottom:0;gap:20px"><span class="num" style="font-size:24px;color:#747BAD;width:24px">4</span>'
           f'<span style="font-size:22px;width:110px">{r["n"]}</span><span class="lab" style="color:{DOM[p["dom"]]};width:60px">{p["dom"]}</span>'
           f'{plate(mt(r), 380, 60, kicker=False)}<span class="sm" style="width:170px">{esc(r["why"])}</span><span class="num" style="font-size:24px;margin-left:auto">{r["score"]}</span></div></div>')
    b.append(at(72, 968, row))
    b.append(sb_buttons())
    write("R177A.dc.html", "Rev 177 A - Podium with titles", "".join(b))


def r177_b():
    b = [sea(img=ART["Skim Race"], op=.5), sb_head()]
    for i, r in enumerate(SKIM):
        p = CAST[r["n"]]
        x = 72 + i * 450
        c = card(r["n"], 400, 640, fam=mt(r)["fam"], title=dict(mt(r), rar=1 if i < 2 else 0), show_badges=False, glow=1.2 if i == 0 else .8, hull="Squirrel")
        b.append(at(x, 190, c, f"animation-delay:{.3 + i * .35:.2f}s").replace('class="abs"', 'class="abs flipin"', 1))
        b.append(at(x, 850, f'<div class="row" style="gap:16px;width:400px"><span class="lab" style="color:{DOM[p["dom"]]};font-size:16px">{ORD[r["rank"]]}</span>'
                            f'<span class="num" style="font-size:30px">{r["score"]}</span><span class="sm" style="margin-left:auto">{r["sub"]}</span></div>'
                            f'<div class="sm" style="margin-top:6px">{esc(r["why"])}</div>'))
    b.append(sb_buttons())
    write("R177B.dc.html", "Rev 177 B - Title reveal", "".join(b))


def r177_c():
    b = [sea(img=ART["Skim Race"], op=.5), sb_head()]
    b.append(at(72, 190, card("Kestrel", 400, 700, fam="victory", title=T("MVP", 2), glow=1.3, hull="Squirrel")))
    for i, r in enumerate(SKIM):
        p = CAST[r["n"]]
        y = 200 + i * 168
        row = (f'<div style="position:relative;width:1300px;height:148px"><div class="abs sl panel" style="inset:0{";box-shadow:inset 0 0 0 1.5px #E6E9FF" if i == 0 else ""}"></div>'
               f'<div class="abs row" style="left:28px;right:28px;top:0;bottom:0;gap:26px">'
               f'<span class="num" style="font-size:34px;color:{DOM[p["dom"]]};width:60px">{ORD[r["rank"]]}</span>'
               f'<div style="width:110px;height:120px;overflow:hidden"><img src="{AVA[p["ava"]]}" alt="" style="height:280px;margin-left:-30px"></div>'
               f'<div style="width:220px"><div style="font-size:28px">{r["n"]}{" <span class=you>You</span>" if p.get("you") else ""}</div><div class="sm" style="margin-top:4px">{r["sub"]}</div></div>'
               f'<div>{plate(mt(r), 470, 86)}<div class="sm" style="margin-top:6px">{esc(r["why"])}</div></div>'
               f'<div style="margin-left:auto;text-align:right"><div class="num" style="font-size:36px">{r["score"]}</div><div class="num sm">{r["gap"] or "&#160;"}</div></div></div></div>')
        b.append(at(540, y, row, f"animation-delay:{.2 + i * .15:.2f}s").replace('class="abs"', 'class="abs slidein"', 1))
    b.append(sb_buttons())
    write("R177C.dc.html", "Rev 177 C - Ranked rows", "".join(b))


def r177_d():
    b = [sea(img=ART["Skim Race"], op=.5), lab(72, 54, "Arcade &#160;&#183;&#160; Skim Race &#160;&#183;&#160; the awards")]
    # the current award, big
    r = SKIM[1]
    p = CAST[r["n"]]
    t = mt(r)
    f = FAM[t["fam"]]
    b.append(f'<div class="abs" style="left:0;top:120px;width:1920px;height:640px;background:radial-gradient(ellipse 45% 60% at 50% 55%,{rgba(f["glow"], .2)},rgba(0,0,0,0) 70%)"></div>')
    b.append(at(560, 140, f'<div style="text-align:center;width:800px"><div class="lab" style="font-size:16px">2 of 4 &#160;&#183;&#160; and the</div>'
                          f'<div style="margin:18px auto 0;width:640px">{plate(t, 640, 120)}</div>'
                          f'<div class="bd" style="margin-top:18px;font-size:20px">goes to</div></div>'))
    b.append(at(780, 470, f'<img class="ava" src="{AVA[p["ava"]]}" alt="{p["ava"]}">', "height:330px"))
    b.append(at(980, 560, f'<div class="turn"><img class="hull" src="{HULL["Squirrel"]}" alt="Squirrel" style="--g:{rgba(f["glow"], .6)}"></div>', "width:240px"))
    b.append(at(560, 800, f'<div style="text-align:center;width:800px"><div style="font-size:48px">{r["n"]}</div><div class="num bd" style="font-size:22px;margin-top:6px">{esc(r["why"])}</div></div>'))
    # strip
    for i, q in enumerate(SKIM):
        pq = CAST[q["n"]]
        on = i == 1
        done = i < 1
        cell = (f'<div style="position:relative;width:420px;height:76px;opacity:{1 if (on or done) else .45}"><div class="abs sl panel" style="inset:0{";box-shadow:inset 0 0 0 1.5px #E6E9FF" if on else ""}"></div>'
                f'<div class="abs row" style="left:16px;right:16px;top:0;bottom:0;gap:14px"><span class="lab" style="color:{DOM[pq["dom"]]}">{ORD[q["rank"]]}</span>'
                f'<span style="font-size:20px;width:84px">{q["n"]}</span>{badge(mt(q), 44) if (on or done) else "<span class=sm>still to come</span>"}'
                f'<span class="num" style="font-size:20px;margin-left:auto">{q["score"]}</span></div></div>')
        b.append(at(72 + i * 446, 912, cell))
    b.append(at(1500, 40, '<div class="row" style="gap:14px"><button class="btn def sm" type="button"><span class="kc">X</span>Skip to scores</button></div>'))
    b.append(txt(72, 1010, "One award a beat, MVP last. Play again and Main menu arrive with the last award.", 16, "#8D95C8", 1200))
    write("R177D.dc.html", "Rev 177 D - Awards", "".join(b))


# ================================================================================================ Rev 178: profile
def recent_strip(x, y, w=900, s=64):
    names = ["Jouster", "Jouster", "MVP", "Jouster", "Long Drifter", "Jouster", "Jouster", "Jouster", "Jouster", "Jouster"]
    cells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px">{badge(T(n), s)}<span class="sm" style="font-size:11px">{n if i in (0, 2, 4) else "&#160;"}</span></div>' for i, n in enumerate(names))
    return at(x, y, f'<div class="lab">Your last ten matches &#160;&#183;&#160; newest on the left</div><div class="row" style="gap:{(w - 10 * s) // 9}px;margin-top:12px">{cells}</div>'
                    f'<div class="row" style="gap:12px;margin-top:8px"><span class="sm">Jouster streak</span><span class="num" style="font-size:20px">2 of 10</span></div>')


REC = [("Matches", "1,846"), ("Wins", "612"), ("Hours flown", "86 h 12 m"), ("Titles earned", "1,204"), ("Best streak", "9, Jouster"), ("Favourite", "Squirrel")]


def stat_grid(x, y, cols=3, w=260):
    return at(x, y, "".join(f'<div style="display:inline-block;width:{w}px;margin:0 0 26px"><div class="lab">{k}</div><div class="num" style="font-size:34px;margin-top:6px">{v}</div></div>' for k, v in REC),
              f"width:{cols * w}px")


def r178_a():
    b = [sea(), profile_head("Record")]
    b.append(at(72, 230, card("Kestrel", 460, 780)))
    b.append(stat_grid(640, 240))
    b.append(lab(640, 470, "Displayed"))
    b.append(at(640, 500, '<div class="row" style="gap:14px">' + plate(T("Master Squirrel Jouster"), 520, 80) + badge(T("Champion"), 80) + badge(T("Long Drifter", 1), 80)
                + '<span class="lab" style="margin-left:12px">Customize</span></div>'))
    b.append(recent_strip(640, 640, 980))
    b.append(lab(640, 840, "Ladders closest to the next step"))
    for i, (n, cur, nxt, pc) in enumerate([("Champion", "88 MVPs", "Captain of the Shore at 100", .88), ("Drifter", "41", "Slipstreamer at 50", .82), ("Squirrel Veteran", "238 matches", "Squirrel Ace at 250", .95)]):
        tt = T(n) if n in LIFE_BY_NAME else T("Champion")
        b.append(at(640 + i * 400, 876, f'<div style="width:370px"><div class="row" style="gap:12px">{badge(tt, 40)}<span style="font-size:18px">{esc(nxt)}</span></div>'
                                       f'<div style="height:6px;background:#222645;margin-top:12px"><div style="height:6px;width:{pc * 100:.0f}%;background:#E6E9FF"></div></div>'
                                       f'<div class="sm num" style="margin-top:6px">{esc(cur)}</div></div>'))
    write("R178A.dc.html", "Rev 178 A - Banner", "".join(b))


def r178_b():
    b = [sea(), profile_head("Record")]
    b.append(at(72, 220, card("Kestrel", 340, 580)))
    b.append(stat_grid(72, 830, 2, 170).replace("font-size:34px", "font-size:22px"))
    b.append(lab(470, 220, "Lifetime titles &#160;&#183;&#160; 9 of 32"))
    life = ["Master Squirrel Jouster", "Champion", "Drifter", "Prism Breaker", "Pickpocket", "Collector", "Long Hauler", "Manta Pilot", "Expert Jouster"]
    for i, n in enumerate(life):
        b.append(at(470 + (i % 3) * 470, 254 + (i // 3) * 98, plate(T(n), 450, 82)))
    b.append(lab(470, 560, "Match titles &#160;&#183;&#160; times earned"))
    mts = [("MVP", 88, 2), ("Jouster", 402, 2), ("Long Drifter", 41, 1), ("Afterburner", 22, 1), ("Close Shave", 17, 1), ("Crystal Magpie", 9, 0), ("Wrecker", 6, 0), ("Scenic Route", 3, 0), ("First Flight", 14, 1)]
    for i, (n, c, r) in enumerate(mts):
        b.append(at(470 + (i % 3) * 470, 594 + (i // 3) * 98,
                    f'<div class="row" style="gap:14px">{plate(T(n, r), 360, 72, kicker=False)}<span class="num" style="font-size:26px">{c:,}</span></div>'))
    b.append(lab(470, 900, "Not yet: 46 more"))
    b.append(at(470, 930, '<div class="row" style="gap:12px">' + "".join(
        f'<div style="filter:saturate(0) brightness(.45)">{badge(dict(name=m[1], fam=m[2], icon=m[0], rar=0, kind=""), 56)}</div>' for m in MATCH[10:22]) + '</div>'))
    write("R178B.dc.html", "Rev 178 B - Trophy wall", "".join(b))


def r178_c():
    b = [sea(), profile_head("Record")]
    b.append(at(72, 220, card("Kestrel", 400, 690)))
    b.append(at(72, 940, '<div class="row" style="gap:20px">' + "".join(f'<div><div class="lab">{k}</div><div class="num" style="font-size:24px;margin-top:4px">{v}</div></div>' for k, v in REC[:3]) + '</div>'))
    hulls = [("Squirrel", "238", "52 h", "Master Squirrel Jouster", "1,032 jousts"), ("Sparrow", "71", "11 h", "Prism Breaker", "1,640 prisms"),
             ("Manta", "44", "8 h", "Manta Pilot", "44 matches"), ("Rhino", "19", "3 h", "", ""), ("Dolphin", "6", "1 h", "", "")]
    for i, (hname, m, hrs, tl, ct) in enumerate(hulls):
        x = 520 + i * 276
        col = (f'<div style="position:relative;width:256px;height:760px"><div class="abs sl panel" style="inset:0{";box-shadow:inset 0 0 0 1.5px #00D4FF" if i == 0 else ""}"></div>'
               f'<div class="abs" style="left:18px;right:18px;top:18px"><div class="lab w" style="font-size:15px">{hname}</div>'
               f'<div style="margin-top:10px"><img class="hull" src="{HULL[hname]}" alt="{hname}" style="--g:rgba(117,143,251,.4)"></div>'
               f'<div class="lab" style="margin-top:18px">Matches</div><div class="num" style="font-size:28px">{m}</div>'
               f'<div class="lab" style="margin-top:12px">Hours</div><div class="num" style="font-size:28px">{hrs}</div>'
               + (f'<div class="lab" style="margin-top:22px">Top title</div><div style="margin-top:8px">{plate(T(tl), 220, 60, kicker=False)}</div><div class="sm num" style="margin-top:6px">{ct}</div>' if tl else
                  '<div class="sm" style="margin-top:22px">No title in this vessel yet. 25 matches makes you its Pilot.</div>')
               + '</div></div>')
        b.append(at(x, 220, col))
    write("R178C.dc.html", "Rev 178 C - Dossier", "".join(b))


def r178_d():
    b = [sea(), profile_head("Record")]
    b.append('<div class="abs" style="left:560px;top:160px;width:800px;height:900px;background:radial-gradient(closest-side,rgba(254,86,69,.16),rgba(0,0,0,0))"></div>')
    b.append(at(740, 200, card("Kestrel", 440, 760, glow=1.3)))
    pos = [(170, 260), (170, 470), (170, 680), (1360, 260), (1360, 470), (1360, 680)]
    for (x, y), (k, v) in zip(pos, REC):
        al = "right" if x < 900 else "left"
        b.append(at(x, y, f'<div style="width:390px;text-align:{al}"><div class="lab">{k}</div><div class="num" style="font-size:44px;margin-top:6px">{v}</div></div>'))
    b.append(at(560, 990, f'<div class="row" style="gap:10px;justify-content:center;width:800px">' + "".join(badge(T(n), 46) for n in ["Jouster", "Jouster", "MVP", "Jouster", "Long Drifter", "Jouster", "Jouster", "Jouster", "Jouster", "Jouster"]) + '</div>'))
    write("R178D.dc.html", "Rev 178 D - Centre stage", "".join(b))


def r178_seen():
    b = [sea(), heading("How others see you", "Seen by others: Friends and your faction",
                        "The same card everywhere. In the Friends drawer (Rev 172 A, built) the profile card that opens from a row becomes your banner card; in a list a row carries your banner title.")]
    opts = [("A", "Banner card opens beside the row"), ("B", "Card with the trophy count"), ("C", "Card with your top vessel"), ("D", "Card with your numbers under it")]
    for i, (k, s) in enumerate(opts):
        x = 72 + i * 456
        b.append(at(x, 240, f'<div class="lab w" style="font-size:15px">{k} &#160;&#183;&#160; {s}</div>'))
        extra = {"A": "", "B": '<div class="row" style="gap:10px;margin-top:12px"><span class="lab">Lifetime titles</span><span class="num" style="font-size:22px">9</span><span class="lab" style="margin-left:14px">MVP</span><span class="num" style="font-size:22px">88</span></div>',
                 "C": f'<div class="row" style="gap:12px;margin-top:12px"><img class="hull" src="{HULL["Squirrel"]}" alt="" style="width:90px;--g:rgba(117,143,251,.4)"><span class="sm">238 matches in a Squirrel</span></div>',
                 "D": '<div class="row" style="gap:24px;margin-top:12px"><div><div class="lab">Wins</div><div class="num" style="font-size:22px">612</div></div><div><div class="lab">Hours</div><div class="num" style="font-size:22px">86 h</div></div></div>'}[k]
        b.append(at(x, 280, card("Kestrel", 270, 470, you=False) + f'<div style="height:44px">{extra}</div>' + '<div class="row" style="gap:12px;margin-top:22px"><button class="btn def sm" type="button" style="width:130px">Invite</button><button class="btn def sm" type="button">Turn card</button></div>'))
    # faction list rows
    b.append(lab(72, 930, "In your faction's list, and as a Friends row: the banner title rides under the name"))
    for i, n in enumerate(["Kestrel", "Marlo", "Vey"]):
        p = CAST[n]
        row = (f'<div style="position:relative;width:560px;height:96px"><div class="abs sl panel" style="inset:0"></div>'
               f'<div class="abs row" style="left:16px;right:16px;top:0;bottom:0;gap:14px">'
               f'<div style="width:64px;height:64px;border-radius:50%;overflow:hidden;box-shadow:inset 0 0 0 2px {DOM[p["dom"]]}"><img src="{AVA[p["ava"]]}" alt="" style="height:170px;margin-left:-20px"></div>'
               f'<div><div style="font-size:20px">{n}</div><div style="margin-top:6px">{plate(p["banner"], 300, 40, kicker=False)}</div></div>'
               f'<span class="lab" style="margin-left:auto">{["In the menu", "In Skim Race", "Online"][i]}</span></div></div>')
        b.append(at(72 + i * 600, 962, row))
    write("R178Seen.dc.html", "Rev 178 Seen - Seen by others", "".join(b))


# ================================================================================================ Rev 179: legendary streak
def legend_card(w=300, h=420, kind="omni", up=True, scale=1.0):
    """A Legendary reward card, face up, in the Rev 173 language."""
    if scale != 1.0:
        return (f'<div style="width:{w * scale:.0f}px;height:{h * scale:.0f}px;flex:none"><div style="transform:scale({scale});transform-origin:0 0">'
                f'{legend_card(w, h, kind, up)}</div></div>')
    if kind == "omni":
        img = f'<img src="{OMNI}" alt="Omni crystals" style="position:absolute;left:{(w - 210) // 2}px;top:60px;width:210px;height:210px;object-fit:contain">'
        k, n, s = "Omni crystal &#160;&#183;&#160; x 5", "Omni crystals", "Ten in a row"
    else:
        img = f'<div class="abs" style="left:{(w - 160) // 2}px;top:80px">{badge(T("Unbroken Jouster", 3), 160)}</div>'
        k, n, s = "Title", "Unbroken Jouster", "Jouster, ten matches running"
    return (f'<div style="position:relative;width:{w}px;height:{h}px;flex:none">'
            f'<div class="abs sl" style="inset:-9px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.6)"></div>'
            f'<div class="abs sl" style="inset:0;background:#E6E9FF"></div><div class="abs sl" style="inset:2px;background:linear-gradient(180deg,#14183A,#00041F)"></div>'
            f'<div class="abs sl" style="inset:7px;box-shadow:inset 0 0 0 1px #96ACFC"></div>'
            f'<div class="abs sl" style="inset:2px;overflow:hidden"><div class="sheen"></div></div>{img}'
            f'<div class="abs" style="left:26px;right:26px;bottom:24px;display:flex;flex-direction:column;gap:7px"><span class="lab" style="font-size:12px">{k}</span>'
            f'<span style="font-size:24px;line-height:1.1">{n}</span><span class="sm ell">{s}</span>'
            f'<span class="row" style="gap:12px">{pips(3)}<span class="lab" style="font-size:12px;color:#B9C9FA">Legendary</span></span></div></div>')


def tenpips(x, y, filled=10, s=26, gap=22, newest=None):
    out = []
    for k in range(10):
        on = k < filled
        cls = " pipfill" if (newest is not None and k == newest) else ""
        st = f"width:{s}px;height:{s}px;" + ("background:#E6E9FF;" if on else "box-shadow:inset 0 0 0 1.5px #434C89;")
        out.append(f'<span class="dia{cls}" style="{st}animation-delay:1.2s"></span>')
    return at(x, y, f'<div class="row" style="gap:{gap}px">{"".join(out)}</div>')


def reward_frame(header, sub, cards_html, w=1920):
    return (f'<div class="abs" style="inset:0;background:rgba(0,1,10,.72)"></div>'
            + at(0, 150, f'<div style="width:{w}px;text-align:center"><div class="lab" style="font-size:16px">{sub}</div><div style="font-size:52px;margin-top:10px">{header}</div></div>')
            + at(0, 330, f'<div class="row" style="justify-content:center;gap:48px;width:{w}px">{cards_html}</div>')
            + at(0, 870, f'<div class="row" style="justify-content:center;gap:20px;width:{w}px"><span class="sm">2 rewards added</span>'
                         '<button class="btn cta" type="button" style="width:300px"><span class="kc">A</span>Continue</button></div>'))


def r179_a():
    b = [sea(img=ART["Skim Race"], op=.4), lab(72, 54, "Arcade &#160;&#183;&#160; Joust &#160;&#183;&#160; the scoreboard, then the reward cards")]
    # left half: the scoreboard moment
    b.append(at(72, 140, '<div style="font-size:44px">Jouster, again</div><div class="bd" style="margin-top:8px">Your title this match, the tenth in a row</div>'))
    b.append(at(72, 270, plate(T("Jouster", 2), 620, 110)))
    b.append(tenpips(80, 430, 10, 30, 30, newest=9))
    b.append(at(72, 490, '<div class="row" style="gap:14px"><span class="num" style="font-size:30px">10 of 10</span><span class="sm">matches running</span></div>'))
    b.append(txt(72, 560, "The pips fill one a beat from the left; the tenth lands, the plate's frame turns Legendary, and the reward cards open over the scoreboard.", 17, "#8D95C8", 620))
    b.append('<div class="abs" style="left:780px;top:120px;width:1px;height:860px;background:#262E66"></div>')
    # right half: the reward cards (Rev 173 frame)
    b.append(at(840, 150, '<div class="lab" style="font-size:15px">Unbroken &#160;&#183;&#160; 10 in a row</div><div style="font-size:44px;margin-top:10px">Rewards</div>'))
    b.append(at(840, 290, f'<div class="row" style="gap:44px">{legend_card(320, 440, "title")}{legend_card(320, 440, "omni")}</div>'))
    b.append(at(840, 800, '<div class="row" style="gap:20px"><span class="sm">2 rewards added</span><button class="btn cta" type="button" style="width:300px"><span class="kc">A</span>Continue</button></div>'))
    write("R179A.dc.html", "Rev 179 A - Ten pips", "".join(b))


def r179_b():
    b = [sea(img=ART["Skim Race"], op=.4), lab(72, 54, "Arcade &#160;&#183;&#160; Joust &#160;&#183;&#160; three beats")]
    for i, (rar, cap, nm) in enumerate([(2, "1 The plate as it was: Epic, 9 in a row", "Jouster"), (3, "2 It cracks open and re-forms Legendary", "Unbroken Jouster"),
                                        (3, "3 It lifts into the reward cards", "Unbroken Jouster")]):
        x = 72 + i * 610
        b.append(lab(x, 150, cap, "#E6E9FF", 14))
        if i < 2:
            b.append(at(x, 200, plate(T(nm, rar), 560, 120, extra="transform:scale(1.0)" if i == 0 else "")))
            if i == 1:
                b.append(at(x, 200, '<svg width="560" height="120" viewBox="0 0 560 120" fill="none" stroke="#E6E9FF" stroke-width="1.5" stroke-opacity=".7">'
                                    '<polyline points="0,40 80,60 150,30 230,70 300,20"/><polyline points="300,100 380,60 460,90 560,50"/></svg>'))
        else:
            b.append(at(x + 120, 190, legend_card(300, 420, "title")))
    b.append('<div class="abs" style="left:0;right:0;top:640px;height:1px;background:#262E66"></div>')
    b.append(at(0, 680, '<div style="width:1920px;text-align:center"><div class="lab" style="font-size:15px">Unbroken Jouster &#160;&#183;&#160; 10 in a row</div></div>'))
    b.append(at(0, 730, f'<div class="row" style="justify-content:center;gap:40px;width:1920px">{legend_card(300, 420, "title", scale=.72)}'
                        f'{legend_card(300, 420, "omni", scale=.72)}</div>'))
    b.append(at(1560, 990, '<button class="btn cta" type="button" style="width:300px"><span class="kc">A</span>Continue</button>'))
    write("R179B.dc.html", "Rev 179 B - The plate ascends", "".join(b))


def r179_c():
    b = [sea(img=ART["Skim Race"], op=.35)]
    head = (f'<div class="row" style="gap:18px;justify-content:center">{badge(T("Unbroken Jouster", 3), 64)}<span>Unbroken Jouster</span></div>')
    b.append(reward_frame(head, "Ten matches running &#160;&#183;&#160; the same title", legend_card(320, 440, "title") + legend_card(320, 440, "omni")))
    b.append(tenpips(718, 800, 10, 18, 34))
    b.append(txt(72, 990, "The reward cards' one frame (Rev 173 C); only the header is the streak's: the title's badge, its name, ten pips under the cards.", 16, "#8D95C8", 1300))
    write("R179C.dc.html", "Rev 179 C - Streak header", "".join(b))


def r179_d():
    b = [sea(), profile_head("Record")]
    b.append(at(72, 230, card("Kestrel", 440, 760)))
    b.append(lab(600, 230, "Streak"))
    b.append(at(600, 266, plate(T("Jouster", 2), 620, 96)))
    b.append(tenpips(608, 400, 9, 30, 30))
    b.append(at(600, 452, '<div class="row" style="gap:14px"><span class="num" style="font-size:30px">9 of 10</span><span class="sm">one more Jouster pays 5 omni crystals</span></div>'))
    b.append(lab(600, 560, "Other streaks"))
    for i, (n, c) in enumerate([("MVP", 3), ("Long Drifter", 1)]):
        b.append(at(600, 596 + i * 90, f'<div class="row" style="gap:20px">{plate(T(n, 1), 420, 64, kicker=False)}<span class="num" style="font-size:22px">{c} of 10</span></div>'))
    # the toast arriving
    b.append(at(1260, 230, f'<div style="position:relative;width:600px"><div class="lab">When it pays: a toast on the menu, then the cards</div>'
                           f'<div style="position:relative;margin-top:14px;width:600px;height:110px"><div class="abs sl panel" style="inset:0;box-shadow:inset 0 0 0 1.5px #E6E9FF"></div>'
                           f'<div class="abs row" style="left:20px;right:20px;top:0;bottom:0;gap:18px">{badge(T("Unbroken Jouster", 3), 70)}'
                           f'<div><div style="font-size:22px">Unbroken Jouster</div><div class="sm">10 in a row &#160;&#183;&#160; 5 omni crystals waiting</div></div>'
                           f'<span class="kc" style="margin-left:auto;color:#E6E9FF">A</span></div></div></div>'))
    b.append(at(1290, 430, legend_card(300, 420, "omni", scale=.8)))
    b.append(txt(1260, 800, "The streak lives on the profile, so a pilot can see 9 of 10 before the match that could pay it.", 16, "#8D95C8", 560))
    write("R179D.dc.html", "Rev 179 D - On the profile", "".join(b))


# ================================================================================================ notes
def all_notes():
    notes_board("R175Notes.dc.html", "Rev 175 - notes: what each option changes, what is shared, what differs from the build", [
        ("Shared", ["A new Customize tab beside Record and Colour sets on the Profile. Five picks: the banner title, two badges, the theme, the pilot and vessel on the card.",
                    "A theme unlocks with any title of its family; the banner title sets it until you pick another. Save is Lime (a choice you can change again)."]),
        ("A Dressing room (recommended)", ["The card stays large and live while you move through five slots, like a loadout. One screen, nothing hidden, and the slots map to a pad's up and down.",
                                           "Why: the card is what others see, so it should be the biggest thing while you dress it."]),
        ("B, C, D", ["B shows every theme at once on a rail; best if themes multiply (per vessel, per season). C is the most complete: every title, locked ones say how to earn them, so it doubles as a to-do list. "
                     "D adds the card's back (your record) that others can turn; the edit drawer is the heaviest of the four."]),
        ("Against the build", ["ProfileScreen has no tabs for this; Record and Colour sets exist (ProfileRecordWindow, ProfileColorSetsPanel). Customize is new: a tab, a card view, and the Display picks in PLAYER_PROFILE. "
                               "Nothing in the game draws a title today."]),
    ])
    notes_board("R176Notes.dc.html", "Rev 176 - notes: what each option changes, what is shared, what differs from the build", [
        ("Shared", ["Every pilot's banner card: theme, favourite pilot and vessel, banner title, two badges. AI pilots get a card too (their own pilot art, a title from the AI pool).",
                    "Drawn for Regatta 3 v 3; Arcade is the same with four cards in one row. Plays during the existing launch countdown, never longer; Hold A skips."]),
        ("A Line-up (recommended)", ["All six cards readable at once, team by team: the simplest to build (a row of card views), works for 2 to 9 pilots by shrinking the cards."]),
        ("B, C, D", ["B is the most dramatic for team games, weaker for free-for-all arcade. C gives each pilot a moment (1.2 s each), but six pilots is seven seconds. D shows the vessels in 3D (Rev 171's stage), the card shrinks to a nameplate."]),
        ("Against the build", ["Today the match starts from the lobby's countdown with no pilot intro. The pre-game cards are new: a full-screen view the countdown opens, fed by each player's Display (sent with the lobby seat)."]),
    ])
    notes_board("R177Notes.dc.html", "Rev 177 - notes: what each option changes, what is shared, what differs from the build", [
        ("Shared", ["The Rev 171 match (Skim Race, four Squirrels) with match titles: Kestrel MVP, Marlo Long Drifter (6.9 s), Vey Jouster (7 jousts), Orin Scenic Route (last, and finished).",
                    "Every row says why the title was earned in one line. Scores in full. Play again Ruby on A, Main menu on Y, as Rev 171."]),
        ("A Podium with titles (recommended)", ["Rev 171 A (recommended there) kept whole; a title plate rises on every pedestal after the scores land. The least new work on top of Rev 171."]),
        ("B, C, D", ["B makes the title the headline and the score the footnote; each card is the pilot's banner card wearing the match title. C is the densest, best for 6 to 9 pilots. D is a ceremony, one award a beat, with Skip to scores."]),
        ("Against the build", ["The built scoreboard is the ladder table (Rev 159 After), and Rev 171 is unpicked. This round replaces Rev 171 as the scoreboard decision; Unity needs the match titles from the host's end report."]),
    ])
    notes_board("R178Notes.dc.html", "Rev 178 - notes: what each option changes, what is shared, what differs from the build", [
        ("Shared", ["Your profile leads with the same banner card others see. Record numbers in full. The last ten titles are your streak: the same strip on every option.",
                    "Others see the card when they open you from Friends (Rev 172 A's profile card) or your faction's list, and your banner title under your name in a row."]),
        ("A Banner (recommended)", ["Card, numbers, displayed titles, the streak strip and the three ladders nearest their next step: one screen that answers who you are and what to chase next."]),
        ("B, C, D", ["B is a trophy wall (every lifetime and match title with counts, locked ones greyed). C splits your record by vessel with each vessel's top title. D is the showiest: the card centred, the numbers around it."]),
        ("Against the build", ["ProfileScreen shows name, avatar, games, flight time and sessions, and the record window (favourites, fly time by vessel). FriendProfilePopup (PR 2648) gets the banner card in place of its header."]),
    ])
    notes_board("R179Notes.dc.html", "Rev 179 - notes: what each option changes, what is shared, what differs from the build", [
        ("Shared", ["Ten finished matches running with the same title: 5 omni crystals and the title's Unbroken form, both Legendary cards in the Rev 173 reward popup (C, approved; built in PR 2649) with its Legendary reveal.",
                    "The server pays (economy.js); the game only shows it. Granted on Continue, no Claim, as the reward rules say."]),
        ("A Ten pips (recommended)", ["The streak is told where it happens, on the scoreboard, then the cards open. The pips are the only new part; the cards are the built popup."]),
        ("B, C, D", ["B makes the plate itself the moment (it cracks and re-forms Legendary). C changes nothing but the popup's header, the cheapest. D moves the streak to the profile and pays with a toast, so the scoreboard stays quiet."]),
        ("Against the build", ["RewardCardsQueue.Enqueue (PR 2649) is the door the streak would use; no reward source is wired today. TITLE_DATA and the streak are new server work (Shombith first)."]),
    ])


def write_json(path):
    data = {
        "generated_by": "Docs/MenuRedesignB/rounds/r174_titles.py",
        "families": FAM,
        "rarity": {"match": {"Common": "earned once", "Rare": "earned 10 times", "Epic": "earned 50 times", "Legendary": "10 matches running (Unbroken)"},
                   "lifetime": "the ladder's step, Common to Legendary",
                   # Shombith, 2026-12-09: "Update the title codex properly with all common, epic etc classifications and
                   # how do I get them". One row per tier: the frame, and how each kind of title reaches it.
                   "tiers": [
                       dict(name="Common", frame="One thin line, the dimmest edge, one pip",
                            match="Earn the match title once: lead its stat in a finished arcade or arena match and reach its floor",
                            lifetime="Reach the ladder's first step (such as 50 jousts won in a Squirrel)",
                            streak=""),
                       dict(name="Rare", frame="A brighter, thicker line, two pips",
                            match="Earn the same match title 10 times, in any arcade or arena games",
                            lifetime="Reach the ladder's second step (such as 250 jousts)",
                            streak=""),
                       dict(name="Epic", frame="The bright line plus an inner line, three pips",
                            match="Earn the same match title 50 times",
                            lifetime="Reach the ladder's third step (such as 500 jousts)",
                            streak=""),
                       dict(name="Legendary", frame="White line, inner line, an outer ring and a slow sheen, four pips",
                            match="Earn the same match title in 10 finished matches running: it becomes Unbroken <title>",
                            lifetime="Reach the ladder's top step (such as 1,000 jousts: Master Squirrel Jouster)",
                            streak="Pays 5 omni crystals, once per title, in the reward cards"),
                   ]},
        "answers": [  # Shombith, 2026-12-09, to the codex's open questions
            "Matches against AI only count toward the ladders",
            "The ten-in-a-row reward pays once per title; ladders run in big steps (50, 500, 1,000 jousts)",
            "Titles come from arcade and arena games only for now",
            "A title once earned is kept for good",
        ],
        "match_titles": [dict(id=m[0], name=m[1], family=m[2], how=m[3], stat=m[4], counted=m[5]) for m in MATCH],
        "lifetime_ladders": [dict(id=l[0], family=l[1], icon=l[2], counts=l[3], kept_in=l[4], counted=l[5],
                                  steps=[dict(name=n, at=th, rarity=RAR[r]) for r, (n, th) in enumerate(l[6])]) for l in LIFE],
        # Shombith, 2026-12-12: "one reward that welcome to the game ... Welcome title" (Frogma Rev 190, section 268.15).
        # Given once by the game at a fixed rarity; never counted by the server.
        "gift_titles": [dict(id="welcome", name="Welcome Aboard", family="spirit", rarity="Common",
                             how="Given on your first time in Cosmic Shore")],
        "gift_word": "Gift",
        "streak": {"rule": "the same match title in ten finished matches running", "reward": "5 omni crystals", "title": "Unbroken <title>", "rarity": "Legendary",
                   "pays": "once per title", "paid_by": "Cloud Code (server), never the game"},
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    # The codex boards (codex_*) left Frogma for their own artifact on 2026-12-08 (Docs/Titles/build_codex.py).
    for fn in [r175_a, r175_b, r175_c, r175_d, r176_a, r176_b, r176_c, r176_d,
               r177_a, r177_b, r177_c, r177_d, r178_a, r178_b, r178_c, r178_d, r178_seen, r179_a, r179_b, r179_c, r179_d, all_notes]:
        fn()
    if JSON_OUT:
        write_json(JSON_OUT)
    print("wrote", len([f for f in os.listdir(OUT) if f.startswith(("R174", "R175", "R176", "R177", "R178", "R179"))]), "boards to", OUT)
