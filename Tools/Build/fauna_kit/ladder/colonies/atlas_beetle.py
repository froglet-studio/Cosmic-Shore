"""Atlas beetle (Big: 3 to 10 crystals): three long horns reaching ahead of a broad shield, and a domed shell split down
the middle over six hooked legs. The heavy grazer of the honeycomb cell, the one the bees sting.

THE REAL ANIMAL: Chalcosoma atlas, a rhinoceros beetle of South-East Asia. Males carry one horn on the head and two on the
shield and use them as a pincer to lift rivals; large males have long horns, small ones stubs (from memory, not looked up).
A child draws: three spikes in front, a round hump, an oval with a line down it, six bent legs.
THE HYPERSEA'S: the horns are pushed to nearly half the animal's length (a real big male's are about a third, from
memory), all three in the plane of the shell so the whole icon reads from above; the two shell cases stand apart so the
split is a real gap; the lances face the way it travels and only the middle one stings.

WHAT WITHERS (ORDER): the legs, then the shoulder horns from their points down, then the shell cases. So a hurt one is a
one-horned beetle with its whole shell at 4, as a small male is; at 2 the shield and its lance; at 1 the shield alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

SHIELD, BROW, HORN, POINT, CASE, LEGS, HIND = 4.6, 4.0, 4.2, 3.9, 4.4, 4.2, 4.4      # each member's scale (chosen)
SHOULDER = (15.0, 1.0)              # a horn's root in the shield's units: (out from the axis, along z)
OUT_DEG, IN_DEG = 11.0, 0.0       # the horn's two lengths: turned out, then in, from straight ahead (chosen)
SEAM = 17.6                         # a case's crystal from the axis, in its own units: 16 closes the split, more opens it
SPLAY = -11.0                       # degrees each case is turned out from straight back (under 0: the two close on one point, one oval)
ORDER = ["hind", "legs", "point2", "point1", "horn2", "horn1", "case2", "case1", "brow"]      # withers first to last; "shield" never

# How it moves (chosen; the mechanism is real). Before flight a beetle swings its cases open on their shoulder hinges.
# Here it breathes them open and shut a few degrees, slowly, as it cruises; the shoulder horns close on the middle one half
# a beat later (the wrestling pincer), and the legs row. The horn's point rides its root: its shift is the root's swing.
MOTION = {"kind": "open", "frequency_hz": 0.4, "squeeze_share": 0.5, "case_open_deg": 4.0, "horn_pinch_deg": 3.0, "leg_row_deg": 5.0,
          "formula": "case: tilt about y, mirrored; horn: tilt about y, mirrored, half a beat late; point: a = the root's swing at its end, "
                     "a quarter beat ahead so it lands on it; legs: tilt about y",
          "source": "elytra opening on their hinges before flight, and the horns' pincer grip: from memory, not looked up; every number chosen"}

COLONY = {"name": "Atlas beetle", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "small fauna (a shield alone)",
          "premise": "A living siege engine: three long lances ahead of a broad shield, a split domed shell behind, six hooks to hold on with.",
          "science": "Chalcosoma atlas: one head horn against two shield horns, a pincer for lifting rivals; horn length grows steeply with body size.",
          "motion": MOTION}


def _ahead(deg, sx):
    a = math.radians(deg)
    return (sx * math.sin(a), 0.0, math.cos(a))


def layout(c):
    gone = set(ORDER[:max(0, 10 - c)])
    out = [{"id": "shield", "part": "atlas_beetle_shield", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0],
            "s": SHIELD, "chain": "spine", "u": 0.0}]

    def put(mid, part, role, p, back, s, chain):
        out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in p],
                    "q": CO.quat_facing([-v for v in back]), "s": s, "chain": chain, "u": 0.0})

    front = CO.load_part("atlas_beetle_shield")["front"] * SHIELD
    rear = CO.load_part("atlas_beetle_shield")["rear"] * SHIELD
    case = CO.load_part("atlas_beetle_elytron")
    if "brow" not in gone:
        put("brow", "atlas_beetle_brow", "head", (0.0, 0.0, front + 4.0), (0.0, 0.0, 1.0), BROW, "brow")
    for k, sx in ((1, 1.0), (2, -1.0)):
        if f"horn{k}" not in gone:
            items = [(f"horn{k}", "atlas_beetle_horn", "horn", HORN)] + ([(f"point{k}", "atlas_beetle_point", "horn", POINT)] if f"point{k}" not in gone else [])
            out.extend(CO.chain(items, start=(sx * SHOULDER[0] * SHIELD, 0.0, SHOULDER[1] * SHIELD),
                                back=lambda i, sx=sx: _ahead((OUT_DEG, IN_DEG)[i], sx), name=f"horn{k}"))
        if f"case{k}" not in gone:
            put(f"case{k}", "atlas_beetle_elytron", "body", (sx * SEAM * CASE, 0.0, -rear - case["front"] * CASE * 0.75),
                (sx * math.sin(math.radians(SPLAY)), 0.0, -math.cos(math.radians(SPLAY))), CASE, f"case{k}")
    if "legs" not in gone:
        put("legs", "atlas_beetle_legs", "leg", (0.0, 0.0, -rear - 8.0), (0.0, 0.0, -1.0), LEGS, "legs")
    if "hind" not in gone:
        put("hind", "atlas_beetle_hind", "leg", (0.0, 0.0, -rear - 135.0), (0.0, 0.0, -1.0), HIND, "legs")
    return out


def motion(c, sts):
    """The shell breathing open, the horns closing on the lance, the legs rowing (see MOTION)."""
    out = {}
    pinch = math.radians(MOTION["horn_pinch_deg"])
    for st in sts:
        i, sx = st["id"], (1.0 if st["p"][0] >= 0 else -1.0)
        if i.startswith("case"):
            out[i] = {"a": (0.0, 0.0, 0.0), "lag": 0.0, "tilt": -sx * math.radians(MOTION["case_open_deg"]), "hinge": (0.0, 1.0, 0.0)}
        elif i.startswith("horn"):
            out[i] = {"a": (0.0, 0.0, 0.0), "lag": 0.5, "tilt": sx * pinch, "hinge": (0.0, 1.0, 0.0)}
        elif i.startswith("point"):
            d, reach = _ahead(OUT_DEG, sx), 44.0 * HORN * pinch * sx
            out[i] = {"a": (d[2] * reach, 0.0, -d[0] * reach), "lag": 0.25, "tilt": 0.0}
        elif i in ("legs", "hind"):
            out[i] = {"a": (0.0, 0.0, 0.0), "lag": 0.0 if i == "legs" else 0.5, "tilt": math.radians(MOTION["leg_row_deg"]), "hinge": (0.0, 1.0, 0.0)}
    return out


# What each crystal is made of (first match wins; ladder/recipes.py).
EXPRESSES = ("Charge", "Jade")
RECIPE = [
    ({"part": "atlas_beetle_brow"}, "Charge", "Ruby"),       # the lance that stings
    ({"part": "atlas_beetle_horn"}, "Charge", "Jade"),       # the pincer
    ({"part": "atlas_beetle_point"}, "Charge", "Gold"),      # its bright points
    ({"part": "atlas_beetle_shield"}, "Mass", "Jade"),       # the block behind the horns
    ({"part": "atlas_beetle_elytron"}, "Mass", "Jade"),      # the lacquered shell
    ({"part": "atlas_beetle_legs"}, "Time", "Blue"),         # the steps
    ({"part": "atlas_beetle_hind"}, "Space", "Blue"),        # the long reach behind
]
