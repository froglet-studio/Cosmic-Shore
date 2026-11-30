#!/usr/bin/env python3
"""Rev 149 boards (Frogma v2, tab "Voyages"): Rev 148 B, "Cards and detail", redrawn with Shombith's words.

Shombith, 2026-11-29: "I like the 3 vessel line up UI that we have right now but after clicking that we can do B but do
not use leads with this that use the word primary and secondary and tertiary. Use the new frogma v2 board."

So Your Ark's three-seat line-up stays as built (Rev 146 A), and pressing a seat opens Rev 148 B's Vessels, Pilots and
Archetypes screens. Every "leads with", "first", "second" and "third" becomes primary, secondary and tertiary.

Rev 148 was drawn on the archive canvas, whose image ids do not resolve on Frogma v2: `r149_blob_map.json` maps each
archive id to its copy on v2 (the copies Frogma v2 was made with, plus the 15 this round copied over).

    python3 Docs/MenuRedesignB/rounds/r149_voyage_picks_b.py <scratch root> [rev]
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_root, _rev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "149"
_spec = importlib.util.spec_from_file_location("r148", HERE / "r148_voyage_picks.py")
r148 = importlib.util.module_from_spec(_spec)
sys.argv = [sys.argv[0], _root, _rev]
_spec.loader.exec_module(r148)

REV = int(_rev)
ROOT = r148.ROOT
BLOBS = json.loads((HERE / "r149_blob_map.json").read_text())
ASK = r148.ASK
RANK = ["primary", "secondary", "tertiary"]


def fit_words(v):
    aa = r148.ARCH[v]
    if ASK not in aa:
        return f"No {ASK}: does not meet the ask"
    i = aa.index(ASK)
    return f"{ASK} is its {RANK[i]}: " + ("meets the ask" if i == 0 else "half the ask")


r148.fit_words = fit_words

WORDS = [  # Rev 148's words -> Shombith's
    ('>first</span>', '>primary</span>'), ('>second</span>', '>secondary</span>'), ('>third</span>', '>tertiary</span>'),
    ('Leads with it', 'Primary'), ('Has it second or third', 'Secondary or tertiary'),
    ('No vessel leads with it yet', 'No vessel has it as primary yet'),
    ('Each vessel has a first archetype, a second, sometimes a third', 'Each vessel has a primary archetype, a secondary, sometimes a tertiary'),
]


def v2(html):
    for a, b in WORDS:
        html = html.replace(a, b)
    for word in ("lead", "first", "second", "third"):
        hit = re.search(rf"\b{word}s? with\b|>\s*{word}\s*<", html)
        assert not hit, html[hit.start() - 120:hit.end() + 40] if hit else ""
    missing = set()

    def swap(m):
        if m.group(1) not in BLOBS:
            missing.add(m.group(1))
        return "/_blob/" + BLOBS.get(m.group(1), m.group(1))

    html = re.sub(r"/_blob/([0-9a-f]{32})", swap, html)
    assert not missing, f"no Frogma v2 copy of {sorted(missing)}"
    return html.replace(f"Rev {REV} B ", f"Rev {REV} ")


def card_arch(a, x, y, w=320, h=196):
    """Rev 148 B's archetype card, the vessels under it named as primary."""
    html = _card_arch(a, x, y, w, h)
    n, s = len(r148.primary(a)), len(r148.also(a))
    return html.replace('</button>', f'<span class="abs" style="left:16px;top:96px;font-size:13px;color:{r148.SOFT}">'
                                       f'{n} primary  ·  {s} secondary or tertiary</span></button>')


_card_arch, r148.card_arch = r148.card_arch, card_arch


def notes():
    rows = [
        ("Asked", "Shombith, 29 Nov: keep the three-vessel line-up we have now; after pressing a seat, use B, and name archetypes "
                  "only as primary, secondary and tertiary. Draw it on Frogma v2."),
        ("The flow", "Your Ark, the three seats as built (Rev 146 A). Press a seat's vessel: Vessels. Press its pilot: Pilots. "
                     "Archetypes opens from Vessels (Y) and from the archetype tabs."),
        ("Words", "Every vessel line names its archetypes as primary, secondary and tertiary. A seat's ask is met fully by a "
                  "vessel whose primary is that archetype, half by one whose secondary or tertiary is."),
        ("Kept from Rev 148 B", "The card grid on the left (owned first, locked ones dimmed with a lock and \"Not in your hangar "
                                 "yet\"), the focused card in full on the right in the same place on all three screens, the game's text "
                                 "sizes, one layout for every device."),
        ("Next", "On a pick this is built into the game's Vessels and Pilots pages, then checked in Amoebius against these boards."),
    ]
    html = r148.r133.notes_page("notes: B with primary, secondary and tertiary", rows)
    return html.replace("height: 1080px", "height: 900px").replace('"height":1080', '"height":900')


BOARDS = {"Vessels": r148.b_vessels, "Pilots": r148.b_pilots, "Archetypes": r148.b_archetypes, "Notes": notes}

if __name__ == "__main__":
    for key, fn in BOARDS.items():
        (ROOT / f"R{REV}{key}.dc.html").write_text(v2(fn()), encoding="utf-8")
    print("wrote", len(BOARDS), "boards to", ROOT)
