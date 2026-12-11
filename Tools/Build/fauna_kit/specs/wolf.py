"""Wolf: the Pack Wolf, a celestial persistence hunter. A fanged snout ahead, pricked ears, a great brush trailing.

THE REAL ANIMAL: a child draws a long pointed snout with teeth, two pricked triangle ears, and a big bushy tail. It
moves at a steady lope it can hold all day, and it hunts in a pack of five, running prey down until the prey tires.
THE HYPERSEA'S:
1. A child would draw: a fanged snout, pointed ears, a bushy tail.
2. It moves: a steady, tireless lope (no burst, no glide).
3. The vessels take hulls and wings; no hull is a snout-and-brush.
4. No up: the SNOUT goes on the axis ahead (three jaw spars closing to a point, fangs turned inward: a jaw from every
   side), the BRUSH on the axis behind (a feathered tail, the sting in its tip). The ears cannot go on the axis, so
   they are three pricked tufts round the crystal, a crown of ears; three loping limbs swing between them. It keeps
   snout, ears and brush; it loses the four legs as a quadruped (three lopers instead).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -18.0]], girth=(1.4, 0.6),
               design="core")
brush = K.grown("Brush", "Core", [[0, 0, -18.0], [0, 0, -24.0], [0, 0, -31.0], [0, 0, -37.0]], girth=(0.6, 0.15),
                design="rachis",
                barbs={"count": 22, "length": [3.0, 7.0], "angle": 35.0, "sides": 2, "dir": "tangent", "flutter": 0.4},
                sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.8})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 1.0471975511965976, z)   # between the jaws: ears and lopers
    jaw = K.grown(f"Jaw{k}", None, [P(1.9, 0.0), P(3.6, 2.5), P(3.0, 5.5), P(1.0, 8.5)], girth=(0.7, 0.2), design="spar",
                  barbs={"count": 6, "length": [1.8, 0.8], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05})
    ear = K.grown(f"Ear{k}", None, [Q(2.0, -1.5), Q(4.5, -2.0), Q(8.5, -4.0), Q(11.0, -8.5)], girth=(0.6, 0.12),
                  design="spar",
                  barbs={"count": 8, "length": [2.6, 0.4], "angle": 30.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.1})
    loper = K.grown(f"Loper{k}", f"Ear{k}", [Q(5.5, -2.6), Q(9.0, -9.0), Q(15.0, -14.0), Q(18.0, -21.0), Q(22.0, -26.0)],
                    girth=(0.7, 0.15), design="spar", sway={"dir": [0, 0, 1], "amp": 2.5, "waves": 0.5})
    limbs += [jaw, ear, loper]
    for limb, t, nm, sz in ((loper, 0.75, "LoperPlate", [0.6, 1.6, 4.0]), (ear, 0.8, "EarPlate", [0.5, 1.2, 2.5])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Brush", "kind": "danger", "role": "stinger", "at": [0, 0, -39.0],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Wolf's own anatomy for each element (/fauna-maker step 6.5) ----
# A lunge body (law L11): no limb may end with three children. Ears carry one (the loper), lopers none.
Q60 = lambda r, z, a, da=0.0: K.polar(r, a + 1.0471975511965976 + da, z)    # between the jaws: ears and lopers


def chase():
    """TIME, the chase: the joy of the run. A long streamer flies from each loper's foot, flung out and back, so the
    pack leaves three bright tracks behind every wolf."""
    add = []
    for k, a in enumerate(K.angles(N)):
        add.append(K.grown(f"Stream{k}", f"Loper{k}", [Q60(22.0, -26.0, a), Q60(28.0, -28.5, a, 0.04), Q60(35.0, -31.0, a, 0.08), Q60(42.0, -33.0, a, 0.12), Q60(48.0, -34.5, a, 0.16)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.8 * k}))
    return {"feeling": "the chase: the joy of the run. Each foot leaves a bright track behind.", "add": add}


def fang():
    """CHARGE, the fang: terror. Each loper's foot hooks forward into a great dewclaw, the outline becomes three
    reaping hooks, and hackles of thorns stand out along the lopers."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        add.append(K.grown(f"Claw{k}", f"Loper{k}", [Q60(22.0, -26.0, a), Q60(27.5, -22.5, a), Q60(30.5, -15.5, a), Q60(30.0, -8.5, a), Q60(27.0, -3.5, a)],
                           girth=(0.55, 0.06), design="spar", barbs=False))
        change[f"Loper{k}"] = {"barbs": {"count": 7, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": [round(v, 6) for v in Q60(1.0, 0.0, a)], "flutter": 0.1, "from": 0.15, "to": 0.9}}
    return {"feeling": "the fang: terror. Three reaping dewclaws, hackles raised.", "add": add, "change": change}


def elder():
    """MASS, the elder: calm, scarred, unhurried. A collar of bone braces ear to ear round the neck, and each foot
    spreads into a broad short paw. It does not need to run."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        here, there = K.find(limbs, f"Ear{k}"), K.find(limbs, f"Ear{(k + 1) % N}")
        p, q = K.along(here, 0.85)[0], K.along(there, 0.85)[0]
        mid = [(p[c] + q[c]) / 2 * 1.08 for c in range(3)]
        collar = K.grown(f"Collar{k}", here["name"], [p, mid, q], girth=(0.55, 0.45), design="rib", step=2.0)
        collar["to_limb"] = there["name"]
        add.append(collar)
        add.append(K.grown(f"PawA{k}", f"Loper{k}", [Q60(22.0, -26.0, a), Q60(27.0, -28.0, a, -0.12), Q60(31.0, -29.5, a, -0.2)], girth=(0.6, 0.35), design="spar", step=2.0))
        add.append(K.grown(f"PawB{k}", f"Loper{k}", [Q60(22.0, -26.0, a), Q60(27.0, -28.0, a, 0.12), Q60(31.0, -29.5, a, 0.2)], girth=(0.6, 0.35), design="spar", step=2.0))
        webs.append({"name": f"Paw{k}", "a": f"PawA{k}", "b": f"PawB{k}", "across": 4})
    return {"feeling": "the elder: calm, scarred, unhurried. Collared in bone, broad of paw.", "add": add, "membranes": webs}


def phantom():
    """SPACE, the phantom: the lone wolf. Threads hang from each ear tip and twice along each loper and drift back and
    out, apart, like breath on a cold night; the body is the law's thinned spindle."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for i, (limb, t, drop, out) in enumerate(((f"Ear{k}", 1.0, 18.0, 9.0), (f"Loper{k}", 0.45, 18.0, 10.0), (f"Loper{k}", 0.85, 11.0, 12.0))):
            at = K.along(K.find(limbs, limb), t)[0]
            r, z = K.rz(at)
            b = __import__("math").atan2(at[1], at[0])
            Q = lambda rr, zz, da, b=b: K.polar(rr, b + da, zz)
            add.append(K.grown(f"Breath{k}{i}", limb, [at, Q(r + out * 0.35, z - drop * 0.35, 0.04), Q(r + out * 0.7, z - drop * 0.7, 0.08), Q(r + out, z - drop, 0.12)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.6 * i + 0.5 * k}))
    return {"feeling": "the phantom: the lone wolf. Its breath drifts behind it, apart, into the cold.", "add": add}


SPEC = {
    "species": "Wolf",
    "premise": "The Pack Wolf: a persistence hunter grown round its Etherion, a fanged snout ahead, a crown of ears, a "
               "great brush behind. It runs in fives and never stops: it wins by outlasting.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.6,
    "lead": 9.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "grey wolf (Canis lupus), African wild dog", "kept": ["fanged snout", "pricked ears", "bushy tail", "tireless lope"],
              "changed": ["snout as three closing jaws", "ears and lopers three-fold round the axis"],
              "vessel": "no hull is a snout and brush"},
    "spindles": [core] + limbs + [brush],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": chase(), "Charge": fang(), "Mass": elder(), "Space": phantom()},
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "lunge", "turn_rate": 6.0, "speed_ease": 2.5,
                   "feel": "Tireless lope: never the fastest burst, never slows. Run the gazelle down, then lunge."},
}
