"""Abyss Plesiosaur (Giant: 20 to 30 crystals): a small skull agape with needle teeth on a long swan neck, a broad
teardrop body, four huge wing-like flippers that fly in pairs, and a short tail ending in a diamond fin.

THE REAL ANIMAL (an elasmosaurid plesiosaur): a child draws a long, long neck with a little toothy head on the end, a
fat oval body, four big paddles and a short pointed tail. Elasmosaurs had necks longer than body and tail together;
all four flippers were long pointed hydrofoils and they flew underwater on them (from memory, not looked up).
THE HYPERSEA'S: the whole icon lies in ONE plane: the neck's swan S, the jaws, the teardrop and the four flippers are
all drawn in the flippers' plane, so the view from above is the museum plan of a plesiosaur. The neck is smooth tapered
tubes nested deep in each other, never ringed plates; the skull is drawn larger than life so it reads first; the
flippers are exaggerated, each longer than the body is wide. The body hangs from the chest: the neck is laid FORWARD
from it reach by reach and the body and tail backward, so the skull does not lurch when the body loses a member.

WHAT WITHERS (ORDER, reversed): the thin neck reaches by the skull first (n14 to n9, which move only the skull when
they go), then the tail stock, the flipper tips, the second belly and the flipper paddles, the first belly; the neck's
thick base (n1 to n3) never goes before the body. At 10 crystals it is skull, six neck reaches tapering (n1, n2, n3,
n5, n8, n11), chest and hips with the rounded inner reaches of all four flippers, and the tail tip with its diamond
fin: still a long-necked flipper reptile. At 4: skull, chest, hips, tail. At 1 the skull alone.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

NECK_N = 14
NECK = [round(2.5 * (1.32 / 2.5) ** (i / (NECK_N - 1)), 3) for i in range(NECK_N)]     # n1 (base) .. n14 (by the skull), by place
SCALE = {"skull": 2.6, "chest": 2.95, "belly1": 3.05, "belly2": 2.88, "hips": 2.72, "tail1": 2.6, "tail2": 1.95, "tip": 2.0}
# the neck's swan S, in the icon plane: each reach's heading (degrees from straight ahead, + toward +x) by its PLACE
NECK_S = (32.0, 0.82, 0.1)            # amplitude, waves along the neck, phase (cycles)
SKULL_TURN = 0.0                       # the skull's own heading over the last reach's (degrees)
# flippers: (tag, part with the inner reach, side, sweep at the first outer reach, more sweep by the tip) in degrees
FLIPS = [("fr", "chest", 1, 18.0, 13.0), ("fl", "chest", -1, 18.0, 13.0), ("hr", "hips", 1, 26.0, 13.0), ("hl", "hips", -1, 26.0, 13.0)]

# the c-th id joins at c crystals; the reverse is the wither order
ORDER = ["skull", "chest", "hips", "tip",
         "n1", "n2", "n3", "n5", "n8", "n11",                                            # 10: a six-reach neck, tapering
         "belly1", "fr1", "fl1", "hr1", "hl1", "belly2", "n4", "tail1", "fr2", "fl2",
         "n6", "hr2", "hl2", "n7", "tail2", "n9", "n10", "n12", "n13", "n14"]

# How it swims (science where cited; numbers chosen where marked). Plesiosaurs flew on four flippers: a
# robot-flipper study found the hind pair raised thrust and efficiency by beating a set phase behind the fore pair
# (Muscutt et al. 2017, Proc. R. Soc. B 284:20170951; from memory, not looked up). Chosen: 0.35 Hz, the hind pair
# 0.3 of a cycle behind the fore, each flipper's outer reaches turning 18 degrees about the shoulder line with the
# tip bending a further share (solved joint by joint, as the world turtle's flippers), and the body bobbing a little
# with each downstroke. The neck and body are stiff (the plesiosaur's trunk was a rigid box); they ride the bob.
MOTION = {"kind": "flight", "squeeze_share": 0.3, "frequency_hz": 0.35, "plane": "flippers beat across the icon plane (y)",
          "front": {"lag": 0.0, "root_turn": 0.32, "joint_lag": 0.12}, "hind": {"lag": 0.3, "root_turn": 0.28, "joint_lag": 0.12},
          "bob": 0.012,
          "formula": "flipper reach i: heave a_i sin(2 pi (f t - lag_i)), turn tau_i about the shoulder line, solved joint by joint; body: a rigid bob",
          "source": "Muscutt et al. 2017, Proc. R. Soc. B 284:20170951 (four-flipper phase; from memory); frequency, turn and bob chosen"}

COLONY = {"name": "Abyss Plesiosaur", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "A plesiosaur of the abyss: a small toothy skull on a long swan neck, a broad teardrop body and four great flippers it flies on in pairs.",
          "science": "Four-flipper underwater flight, the hind pair a set phase behind the fore (Muscutt et al. 2017); a stiff trunk; an elasmosaur's neck longer than body and tail.",
          "motion": MOTION}


def _part(key):
    """A part's module (for its SOCKET: where a flipper's next reach joins)."""
    return CO._module(os.path.join(CO.PARTS, key + ".py"), "plesiosaur_sock_" + key)


SOCKETS = {k: _part("plesiosaur_" + k).SOCKET for k in ("chest", "hips")}


def _heading(place):
    """A neck reach's direction by its place (0 = the base by the chest, 1 = by the skull): the swan S."""
    amp, waves, ph = NECK_S
    a = math.radians(amp * math.sin(2 * math.pi * (waves * place + ph)))
    return (math.sin(a), 0.0, math.cos(a))


def _xf(st, local):
    m = CO.quat_matrix(st["q"])
    return [st["p"][i] + st["s"] * sum(m[i][j] * local[j] for j in range(3)) for i in range(3)]


def layout(c):
    have = set(ORDER[:c])
    # the body and tail, backward from the chest (the chest's crystal is the colony's origin)
    body = [(k, "plesiosaur_" + ("belly" if k.startswith("belly") else "tail" if k.startswith("tail") else "tailtip" if k == "tip" else k),
             "tail" if k.startswith("tail") or k == "tip" else "body", SCALE[k])
            for k in ("chest", "belly1", "belly2", "hips", "tail1", "tail2", "tip") if k in have]
    out = CO.chain(body, name="body") if body else []
    # the neck and the skull, forward from the chest, each reach facing its own way by its place
    neck = [i for i in range(1, NECK_N + 1) if f"n{i}" in have]
    prev = next((s for s in out if s["id"] == "chest"), None)
    at = list(prev["p"]) if prev else [0.0, 0.0, 0.0]
    d_prev = (0.0, 0.0, 1.0)
    items = [(f"n{i}", "plesiosaur_neck", "body", NECK[i - 1], _heading((i - 1) / (NECK_N - 1))) for i in neck]
    last = _heading(1.0)
    items.append(("skull", "plesiosaur_skull", "head", SCALE["skull"], last))
    behind = ("chest", SCALE["chest"]) if prev else None
    for mid, part, role, s, d in items:
        p = CO.load_part(part)
        if behind is not None:
            bp = CO.load_part("plesiosaur_" + behind[0] if behind[0] == "chest" else "plesiosaur_neck")
            at = [at[k] + d_prev[k] * (bp["front"] - bp["nest"]) * behind[1] + d[k] * p["rear"] * s for k in range(3)]
        out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in at], "q": CO.quat_facing(list(d), (1.0, 0.0, 0.0)),
                    "s": round(s, 4), "chain": "neck", "u": 0.0})
        behind, d_prev = (mid, s), d
    # the flippers: two outer reaches hung on each inner reach's end
    for tag, host, side, sweep, more in FLIPS:
        hst = next((s for s in out if s["id"] == host), None)
        ids = [k for k in (f"{tag}1", f"{tag}2") if k in have]
        if hst is None or not ids:
            continue
        sock = SOCKETS[host]
        start = _xf(hst, [side * sock["r"], 0.0, sock["z"]])
        wide = sock["chord"] * hst["s"] / 24.0           # the paddle's root chord (2 x 12) takes up the socket's
        items = [(k, "plesiosaur_paddle" if k.endswith("1") else "plesiosaur_fliptip", "limb", round(wide, 4)) for k in ids]

        def back(i, ids=ids, side=side, sweep=sweep, more=more):
            u = 0.0 if ids[i].endswith("1") else 1.0
            a = math.radians(sweep + more * u)
            return (side * math.cos(a), 0.0, -math.sin(a))
        out += CO.chain(items, start=start, back=back, side=(0.0, 0.0, 1.0), name=f"flip_{tag}", first_at_start=False)
    for i, st in enumerate(out):
        st["u"] = round(i / max(1, len(out) - 1), 4)
    return out


def motion(c, sts):
    """Each station's share of the stroke (colony.MOTION_FORMULA). Every member rides one rigid bob; each flipper's
    outer reaches are SOLVED JOINT BY JOINT (as the world turtle's): the paddle only turns about its crystal (which
    sits on the inner reach's end), the tip lags it a quarter cycle with heave root_turn x the paddle's length, and
    bends by the share its own next joint would take."""
    body = [s for s in sts if s["chain"] in ("body", "neck")]
    zs = [s["p"][2] for s in body]
    L = max(1.0, max(zs) - min(zs))
    bob = MOTION["bob"] * L
    out = {}
    for st in sts:
        if not st["chain"].startswith("flip_"):
            out[st["id"]] = {"a": (0.0, bob, 0.0), "lag": 0.0}
    chains = {}
    for st in sts:
        if st["chain"].startswith("flip_"):
            chains.setdefault(st["chain"], []).append(st)
    for name, ch in chains.items():
        mo = MOTION["front"] if name in ("flip_fr", "flip_fl") else MOTION["hind"]
        d = 2 * math.pi * mo["joint_lag"]
        lengths = [CO.load_part(st["part"])["rear"] * st["s"] for st in ch]
        for i, st in enumerate(ch):
            m = CO.quat_matrix(st["q"])
            out_dir = (-m[0][2], -m[1][2], -m[2][2])
            hinge = CO._unit(CO._cross(out_dir, (0.0, 1.0, 0.0)))      # a positive tilt turns the reach's outward way toward +y
            if i == 0 and st["id"].endswith("1"):
                # the paddle: rides the bob at its crystal (one sine: the bob is small beside the stroke, see the report)
                out[st["id"]] = {"a": (0.0, bob, 0.0), "lag": 0.0, "tilt": -mo["root_turn"], "tilt_lag": mo["lag"], "hinge": hinge}
            else:
                a1 = mo["root_turn"] * lengths[0] if len(ch) > 1 else 0.0
                tau = -(a1 / math.cos(d)) * math.sin(d) / lengths[i]
                # its crystal rides the paddle's end: the paddle's turn (a1, a quarter cycle after the turn's own lag) plus
                # the body's bob (lag 0); two sines of one frequency sum to ONE sine: add them as phasors
                ph = cmath.exp(-2j * math.pi * (mo["lag"] + 0.25)) * a1 + bob
                amp, lag = abs(ph), (-cmath.phase(ph) / (2 * math.pi)) % 1.0
                out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": -mo["root_turn"] + tau, "tilt_lag": mo["lag"], "hinge": hinge}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Blue")
RECIPE = [
    ({"part": "plesiosaur_skull"}, "Charge", "Gold"),          # the needle-toothed bite
    ({"part": "plesiosaur_tailtip"}, "Charge", "Ruby"),        # the sting
    ({"part": "plesiosaur_tail"}, "Time", "Jade"),             # the tail trims the stroke
    ({"part": "plesiosaur_fliptip"}, "Time", "Blue"),          # the flipper tips are the beat: Time, the quick one
    ({"part": "plesiosaur_paddle"}, "Space", "Jade"),          # the great blades: the wide reaching surfaces
    ({"id": r"n(9|1[0-4])"}, "Space", "Blue"),                 # the far neck reaches out: Space
    ({"chain": "neck"}, "Mass", "Blue"),                       # the neck's root: the heavy column
    ({"chain": "body"}, "Mass", "Blue"),                       # the broad stiff body: bulk is Mass, the abyss is Blue
]
