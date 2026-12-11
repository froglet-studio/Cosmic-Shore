"""Glass Starling: a small, nimble murmuration flocker of the HyperSea; one of thousands that turn as one.

THE REAL ANIMAL (Sturnus vulgaris): 1. a child draws a small dot of a body, two sharp swept-back wings (a crescent)
and a notched tail. 2. It moves by DARTING: quick flicks of the wings and sudden turns, always with the flock.
3. No vessel is a starling (the Sparrow hull is a hard delta; this is feathered and open, with gaps).
4. With no up, the one pair of crescent wings becomes THREE swept feathered crescents round a tiny glass body, a
pinwheel of blades seen from ahead; the notched tail becomes a three-pronged fork behind. The signature shapes, the
swept pointed wing and the forked tail, both survive repetition, so from the side it still reads as a darting bird.
THE HYPERSEA'S: body plan "swept feathered crescents and a fork": each wing is a `rachis` (a feather shaft with barbs),
no membrane, sharply swept back to a point; three tail prongs splay outward; a short axial sting sits in the fork.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
D = math.radians                                    # K.polar takes radians; the offsets below are in degrees
# The wing is flung wide and its crescent curls round the axis as it sweeps back, so the three blades read as a
# pinwheel from ahead (silhouette, 2026-12-06: the short straight-swept blade sat 0.37 from the Hopper).
TIP_R, TIP_Z, CURL = 44.0, -18.0, 30.0


def tip(a, dr=0.0, turn=0.0, z=TIP_Z):
    """A point at the wingtip (or beyond it, dr out and turn degrees further round the curl)."""
    return K.polar(TIP_R + dr, a + D(CURL + turn), z)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.0, 0.35), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -13.0], [0, 0, -19.0], [0, 0, -25.0]], girth=(0.25, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flick = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.6, "pow": 1.4}
    wing = K.grown(f"Vane{k}", "Core", [P(1.0, -2.6), K.polar(12.7, a + D(CURL * 0.2), -2.2), K.polar(25.4, a + D(CURL * 0.5), -5.2),
                                             K.polar(37.2, a + D(CURL * 0.8), -11.0), tip(a)],
                   girth=(0.6, 0.1), design="rachis", sway=flick,
                   barbs={"count": 14, "length": [4.5, 1.0], "angle": 62.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.6})
    prong = K.grown(f"Prong{k}", "Core", [P(0.6, -11.5), P(2.6, -16.0), P(5.4, -20.5), P(8.6, -24.0)],
                    girth=(0.4, 0.1), design="vein", sway=dict(flick, amp=1.8, phase=0.8))
    limbs += [wing, prong]
    for tag, limb, t in (("a", wing, 0.62), ("b", wing, 0.9), ("c", prong, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -28.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Starling's own anatomy for each element ----
vanes = [(k, a, K.find(limbs, f"Vane{k}"), K.find(limbs, f"Prong{k}")) for k, a in enumerate(K.angles(N))]


def flicker():
    """TIME, the flicker: joy. A long streamer is flung out from every wingtip and snaps behind the turn."""
    add = []
    for k, a, vane, _prong in vanes:
        add.append(K.grown(f"Stream{k}", vane["name"], [tip(a), tip(a, 2.0, 6.0, -23.0), tip(a, 3.0, 12.0, -28.0), tip(a, 3.5, 17.0, -33.0)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the flicker: joy. Streamers snap off every wingtip as it turns.", "add": add}


def spark():
    """CHARGE, the spark: beautiful and dangerous. Each wingtip runs on into a long hooked spur curling forward, the
    spur thorned outward, and the prongs bristle back."""
    add, change = [], {}
    for k, a, vane, prong in vanes:
        out = [round(v, 6) for v in K.polar(1.0, a + D(CURL), 0.0)]
        add.append(K.grown(f"Spur{k}", vane["name"], [tip(a), tip(a, 1.5, -6.0, -14.5), tip(a, 1.0, -11.0, -10.0), tip(a, -1.0, -14.0, -5.5)],
                           girth=(0.45, 0.06), design="spar",
                           barbs={"count": 6, "length": [2.0, 0.6], "angle": 65.0, "sides": 1, "dir": out, "flutter": 0.9}))
        change[prong["name"]] = {"barbs": {"count": 8, "length": [1.6, 0.5], "angle": 70.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the spark: lovely and sharp. Every wingtip hooks forward into a thorned spur.",
            "add": add, "change": change}


def keel():
    """MASS, the keel: calm and old. Each wing is braced to its tail prong by a strut, and a short broad fan spreads
    between the prongs behind the body."""
    add, webs = [], []
    for k, a, vane, prong in vanes:
        p, q = K.along(vane, 0.72)[0], K.along(prong, 0.95)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(3)]
        strut = K.grown(f"Strut{k}", vane["name"], [p, mid, q], girth=(0.4, 0.3), design="rib", step=2.0)
        strut["to_limb"] = prong["name"]
        add.append(strut)
    for k, a in enumerate(K.angles(N, phase=150.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for side, d in (("L", -20.0), ("R", 20.0)):
            add.append(K.grown(f"Fan{k}{side}", "Core", [P(0.8, -9.0), K.polar(5.0, a + D(d * 0.4), -13.5), K.polar(10.0, a + D(d), -18.0)],
                               girth=(0.5, 0.2), design="spar", step=2.0))
        webs.append({"name": f"FanWeb{k}", "a": f"Fan{k}L", "b": f"Fan{k}R", "across": 4})
    return {"feeling": "the keel: calm and old. Braced wings, a broad fan, unhurried.",
            "add": add, "membranes": webs}


def drift():
    """SPACE, the drift: lonely. Two short thin threads hang from the outer part of each wing and drift behind it,
    with a gap between them (longer or more threads read as the Clawfish or the Shark)."""
    add = []
    for k, a, vane, _prong in vanes:
        for i, (t, reach) in enumerate(((0.65, 4.0), (1.0, 6.0))):
            at = K.along(vane, t)[0]
            r, z = K.rz(at)
            ang = math.atan2(at[1], at[0])          # the wing curls, so each thread hangs at its own point's angle
            add.append(K.grown(f"Thread{k}{i}", vane["name"], [at, K.polar(r + reach * 0.35, ang, z - 3.0), K.polar(r + reach * 0.7, ang, z - 6.0), K.polar(r + reach, ang, z - 9.0)],
                               girth=(0.1, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 3.5, "waves": 1.3, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the drift: lonely. Threads hang off its wings and drift apart.", "add": add}


SPEC = {
    "species": "Starling",
    "premise": "A Glass Starling: a small feathered dart grown round its Etherion, three swept crescent vanes and a "
               "forked tail. Alone it is a flicker; in a murmuration it is weather. It is for the joy of the flock.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sturnus vulgaris (the common starling) and its murmurations",
              "kept": ["swept pointed crescent wings", "the forked tail", "quick darting flicks"],
              "changed": ["three wings round the axis: no up", "feathers are rachis barbs, open and see-through",
                          "the fork hides a short sting"],
              "vessel": "the Sparrow hull is a solid delta; this is open feathered blades with gaps"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flicker(), "Charge": spark(), "Mass": keel(), "Space": drift()},
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 3.5,
                   "feel": "Small and twitchy: it snaps into turns and away again. Fly with the flock, not alone."},
}
