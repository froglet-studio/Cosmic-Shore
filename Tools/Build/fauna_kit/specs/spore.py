"""The Spore Drifter: a sluggish puffball cloud, a cluster of soft fuzzy balls drifting round its crystal.

THE REAL ANIMAL (a puffball fungus / a drifting dandelion head, given life): a child draws a bunch of round fluffy
clouds stuck together, and a few wisps of spore trailing off. It barely moves: it drifts, and the puffs swell and sag.
THE HYPERSEA'S: the signature is the CLUSTER OF PUFFS. Each puff is a short curled stalk so thick with soft radial
fibres that it reads as a ball, not a line. Five big puffs ring the crystal wide and flat and five smaller ones sit in the gaps,
further back, so from any side it is a lumpy cloud. Wisps of spore drift behind from the small puffs, and one straight
wisp on the axis carries the sting. No up: a cloud has none, and the repeat round the axis is the cloud.
1. Child draws: round clouds in a bunch, wisps.  2. Moves: drifts; the puffs swell and sag.
3. Vessel: no hull is a cloud.  4. No up: nothing to lose; the puffs repeat round the axis.

For a rider: very slow, soft and forgiving; it grazes what drifts into it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.4, 0.8), design="core")
wisp = K.grown("Wisp", "Core", [[0, 0, -9.0], [0, 0, -20.0], [0, 0, -30.0], [0, 0, -38.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.8})
fuzz_big = {"count": 22, "length": [4.5, 3.5], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6}
fuzz_small = {"count": 16, "length": [3.2, 2.4], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6}
swell = {"dir": "radial", "amp": 1.8, "waves": 0.3, "pow": 1.1}
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    puff = K.grown(f"Puff{k}", "Core", [P(1.0, -3.0), P(11.7, -2.4), P(22.1, -2.7), P(26.0, -5.4), P(22.1, -7.8)],
                   girth=(0.9, 0.3), design="tendril", barbs=fuzz_big, sway=dict(swell, phase=0.7 * k))
    limbs.append(puff)
    at, axis = K.along(puff, 0.75)
    prisms.append({"name": f"Cap{k}", "spindle": f"Puff{k}", "kind": "health", "at": at, "size": [0.6, 1.8, 2.6], "axis": axis})
for k, a in enumerate(K.angles(N, phase=90.0 + 36.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    bud = K.grown(f"Bud{k}", "Core", [P(1.0, -7.0), P(5.0, -11.0), P(9.0, -17.0), P(10.0, -22.0), P(8.0, -25.0)],
                  girth=(0.7, 0.25), design="tendril", barbs=fuzz_small, sway=dict(swell, phase=0.7 * k + 1.2))
    trail = K.grown(f"Drift{k}", f"Bud{k}", [P(8.0, -25.0), P(10.0, -29.0), P(8.5, -33.0), P(10.5, -36.0)],
                    girth=(0.18, 0.05), design="vein", sway={"dir": "tangent", "amp": 2.5, "waves": 1.2, "phase": 0.9 * k})
    limbs += [bud, trail]
    at, axis = K.along(bud, 0.7)
    prisms.append({"name": f"BudCap{k}", "spindle": f"Bud{k}", "kind": "health", "at": at, "size": [0.6, 1.4, 2.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wisp", "kind": "danger", "role": "stinger", "at": [0, 0, -41.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Spore Drifter's own anatomy for each element ----
# Nothing hangs from the Wisp (the sting) or ends behind z -37 (the sting's front is at -38).
D = math.radians                                    # K.polar takes radians; the offsets below are in degrees
puffs = [(k, a, K.find(limbs, f"Puff{k}")) for k, a in enumerate(K.angles(N))]
buds = [(k, a, K.find(limbs, f"Bud{k}")) for k, a in enumerate(K.angles(N, phase=90.0 + 36.0))]


def scatter():
    """TIME, the scatter: joy. A streamer of spore is flung out from every big puff and trails behind it."""
    add = []
    for k, a, puff in puffs:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Stream{k}", puff["name"], [P(22.1, -7.8), K.polar(28.0, a + D(3.0), -10.0), K.polar(34.0, a + D(5.0), -12.5), K.polar(40.0, a + D(6.0), -15.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": "tangent", "amp": 3.5, "waves": 2.0, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the scatter: joy. Streams of spore fling off its puffs.", "add": add}


def thistle():
    """CHARGE, the thistle: beautiful and dangerous. A long spine (about 24 u) grows out of every big puff and hooks
    round and forward, thorned outward; the puffs' fuzz thins and stiffens to bristle. (Straight out, five spines
    made a star and read as the QuadFish.)"""
    add, change = [], {}
    for k, a, puff in puffs:
        out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
        add.append(K.grown(f"Spine{k}", puff["name"], [K.polar(22.1, a, -7.8), K.polar(28.0, a + D(10.0), -7.0), K.polar(33.0, a + D(20.0), -5.0),
                                                     K.polar(36.0, a + D(30.0), -2.0), K.polar(35.0, a + D(38.0), -0.5)],
                           girth=(0.5, 0.05), design="spar",
                           barbs={"count": 5, "length": [1.6, 0.5], "angle": 60.0, "sides": 1, "dir": out, "flutter": 0.9}))
        change[puff["name"]] = {"barbs": dict(fuzz_big, count=14, length=[3.5, 2.5], angle=75.0, flutter=0.3)}
    return {"feeling": "the thistle: lovely and sharp. A hooked spine grows out of every puff.",
            "add": add, "change": change}


def boulder():
    """MASS, the boulder: calm and old. A strut ties every big puff, near its root, to the small puff behind it, and
    a short broad fan spreads from the middle of each big puff; the fuzz is fewer, stiller tufts."""
    add, webs, change = [], [], {}
    for (k, a, puff), (_k, _b, bud) in zip(puffs, buds):
        p, q = K.along(puff, 0.3)[0], K.along(bud, 0.4)[0]
        strut = K.grown(f"Strut{k}", puff["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        strut["to_limb"] = bud["name"]
        add.append(strut)
        at = K.along(puff, 0.5)[0]
        r, z = K.rz(at)
        for side, d in (("A", -14.0), ("B", 14.0)):
            add.append(K.grown(f"Fan{k}{side}", puff["name"], [at, K.polar(r + 3.0, a + D(d * 0.5), z), K.polar(r + 6.0, a + D(d), z)],
                               girth=(0.45, 0.2), design="spar", step=2.0))
        webs.append({"name": f"FanWeb{k}", "a": f"Fan{k}A", "b": f"Fan{k}B", "across": 3})
        change[puff["name"]] = {"barbs": dict(fuzz_big, count=14, flutter=0.3)}
        change[bud["name"]] = {"barbs": dict(fuzz_small, count=10, flutter=0.3)}
    return {"feeling": "the boulder: calm and old. Tied puffs and broad fans; it hardly moves.",
            "add": add, "membranes": webs, "change": change}


def seed():
    """SPACE, the seed: lonely. From every big puff one long thread drifts off round the body, away from it."""
    add = []
    for k, a, puff in puffs:
        side = [-math.sin(a), math.cos(a), 0.0]
        r, z = K.rz(K.along(puff, 1.0)[0])
        pts = [K.polar(r, a, z)]
        for f in (0.35, 0.7, 1.0):
            at = K.polar(r + 4.0 * f, a, z - 4.0 * f)
            pts.append([round(at[c] + side[c] * 12.0 * f, 6) for c in range(3)])
        add.append(K.grown(f"Thread{k}", puff["name"], pts, girth=(0.1, 0.02), design="vein",
                           sway={"dir": "tangent", "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.9}))
    return {"feeling": "the seed: lonely. A thread drifts off every puff, away from it.", "add": add}


SPEC = {
    "species": "Spore",
    "premise": "A sluggish drifting cloud of soft puffballs grown round its crystal: five big fuzzy puffs, five small "
               "ones in the gaps, wisps of spore trailing. It is for calm: the slow, harmless thing you drift beside.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lycoperdon (puffballs), dandelion seed heads", "kept": ["round fuzzy puffs in a cluster", "spore wisps drifting off"],
              "changed": ["the puffs ring one axis: no up", "a wisp on the axis carries the sting"],
              "vessel": "no hull is a cloud"},
    "spindles": [core] + limbs + [wisp],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": scatter(), "Charge": thistle(), "Mass": boulder(), "Space": seed()},
    "possession": {"top_speed": 18.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "Very slow and soft: it drifts more than it swims, and grazes what floats in front of it; its puffs flick at a vessel that crowds it."},
}
