"""Lurker (Sand Lurker): an ambusher that camps a food patch inside a ring of snapping arms.

THE REAL ANIMAL: an antlion in its pit / a trapdoor spider at its door - a squat body sunk in a cone, a ring of hooked
jaws open round the rim, perfectly still until something steps in, then a snap.
THE HYPERSEA'S: the pit is a shallow woven funnel opening forward round the crystal (eight rim ribs, a web between
each pair); from the rim six long arms stand OUT and hook forward and inward like jaws held open. The squat body
behind is short, with a stub tail carrying the sting. Six arms grow from one hub (the Pit), so it whips: the jaws snap.
A child draws: a cup, a crown of hooks round it, a stub.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
pit = K.grown("Pit", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0], [0, 0, -11.0]], girth=(1.6, 0.7), design="core")
tail = K.grown("Stub", "Pit", [[0, 0, -11.0], [0, 0, -15.0], [0, 0, -19.0], [0, 0, -23.0]], girth=(0.5, 0.12), design="whip",
               sway={"dir": "radial", "amp": 1.0, "waves": 0.8})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", None, [P(1.0, 1.0), P(6.0, 1.8), P(11.0, 1.2), P(15.0, -0.8), P(17.0, -3.0)],
                  girth=(0.35, 0.18), design="rib", section=2, sway={"dir": "radial", "amp": 0.6, "waves": 0.3})
    limbs.append(rim)
    membranes.append({"name": f"Funnel{k}", "a": f"Rim{k}", "b": f"Rim{(k + 1) % N}", "across": 5})
for k, a in enumerate(K.angles(N, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Jaw{k}", "Pit", [P(1.2, -5.0), P(14.0, -7.0), P(28.0, -12.0), P(38.0, -9.0), P(40.0, -2.0), P(34.0, 0.0)],
                  girth=(0.75, 0.15), design="spar",
                  barbs={"count": 8, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.2},
                  sway={"dir": "radial", "amp": 1.5, "waves": 0.5, "pow": 1.6})
    limbs.append(arm)
    at, axis = K.along(arm, 0.45)
    prisms.append({"name": f"Jaw{k}Plate", "spindle": f"Jaw{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Stub", "kind": "danger", "role": "stinger", "at": [0, 0, -26.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Lurker's own anatomy for each element, on the pit and jaws above ----
JAW = K.angles(N, phase=30.0)
jaws = [K.find(limbs, f"Jaw{k}") for k in range(N)]


def flicker():
    """TIME, the flicker: quick joy. From every jaw's outer bend a pennant streams out and back, so the crown spins
    out into a pinwheel of ribbons when it darts between patches."""
    add = []
    for k, a in enumerate(JAW):
        P = lambda r, z, a=a: K.polar(r, a, z)
        T = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        add.append(K.grown(f"Pennant{k}", f"Jaw{k}", [P(39.5, -6.0), T(45.0, 4.0, -9.0), T(51.0, 10.0, -12.5), T(57.0, 14.0, -16.0), T(62.0, 20.0, -20.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.1}))
    return {"feeling": "the flicker: quick joy. Its crown spins out a pinwheel of ribbons as it darts.", "add": add}


def gin():
    """CHARGE, the gin trap: dread made beautiful. From every jaw's elbow a great sickle fang hooks out and forward
    past the rim, and the jaws bristle outward. A ring of sickles, cocked."""
    add, change = [], {}
    for k, a in enumerate(JAW):
        P = lambda r, z, a=a: K.polar(r, a, z)
        T = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        add.append(K.grown(f"Sickle{k}", f"Jaw{k}", [P(38.0, -9.0), T(45.0, 3.0, -11.0), T(53.0, 8.0, -8.5), T(58.0, 12.0, -3.0), T(56.0, 15.0, 1.0)],
                           girth=(0.55, 0.04), design="spar", barbs=False, step=2.0))
        change[f"Jaw{k}"] = {"barbs": {"count": 8, "length": [2.8, 0.8], "angle": 62.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "flutter": 0.2}, "step": 2.0}
    return {"feeling": "the gin trap: dread made beautiful. A crown of cocked sickles; do not graze here.",
            "add": add, "change": change}


def keep():
    """MASS, the keep: old and patient. Struts lock every jaw to its neighbour at the knee, so the crown is one rigid
    cage, and a short broad fan of plates spreads behind the pit. It does not have to move; you come to it."""
    add, membranes, change = [], [], {}
    for k, a in enumerate(JAW):
        P = lambda r, z, a=a: K.polar(r, a, z)
        p = K.along(jaws[k], 0.5)[0]
        q = K.along(jaws[(k + 1) % N], 0.5)[0]
        mid = [(p[c] + q[c]) / 2 * 1.5 for c in range(2)] + [(p[2] + q[2]) / 2 - 2.0]
        bar = K.grown(f"Lock{k}", f"Jaw{k}", [p, mid, q], girth=(0.45, 0.45), design="rib", step=2.5)
        bar["to_limb"] = f"Jaw{(k + 1) % N}"
        add.append(bar)
        add.append(K.grown(f"Plate{k}", "Pit", [P(1.4, -9.0), P(6.0, -12.0), P(11.0, -15.0), P(14.0, -16.5)], girth=(0.5, 0.3), design="rib", step=2.0))
        membranes.append({"name": f"Scute{k}", "a": f"Plate{k}", "b": f"Plate{(k + 1) % N}", "across": 4})
        change[f"Rim{k}"] = {"step": 2.0}
    return {"feeling": "the keep: old and patient. A caged crown, braced and still; you come to it.",
            "add": add, "membranes": membranes, "change": change}


def snare():
    """SPACE, the snare: lonely and vast. From every jaw's tip and knee long lines fall away outward and drift, far
    apart, like the threads a trapdoor spider leaves round its door: it waits a long way off."""
    add = []
    for k, a in enumerate(JAW):
        T = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        for i, (t, drop, d) in enumerate(((0.62, 8.0, -38.0), (0.95, 19.0, 38.0))):
            r, z = K.rz(K.along(jaws[k], t)[0])
            add.append(K.grown(f"Line{k}{i}", f"Jaw{k}", [T(r, 0.0, z), T(r + 7.0, d * 0.35, z - drop * 0.35), T(r + 14.0, d * 0.7, z - drop * 0.7), T(r + 21.0, d, z - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.6 + 0.7 * i}))
    return {"feeling": "the snare: lonely. Threads drift out from its crown; it waits a long way off.", "add": add}


SPEC = {
    "species": "Lurker",
    "premise": "A Sand Lurker: it sinks a woven pit at a food patch and waits inside a crown of six hooked jaws, still "
               "until something grazes too close, then they snap shut. It is for dread: the patch you want is the trap.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "antlion larvae, trapdoor spiders", "kept": ["a pit or door it camps", "a ring of hooked jaws held open", "stillness, then a snap"],
              "changed": ["the pit is a woven funnel round the crystal", "six jaws round the axis (no up)", "the stub tail is the sting"],
              "vessel": "no hull is an antlion"},
    "spindles": [pit] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flicker(), "Charge": gin(), "Mass": keep(), "Space": snare()},
    "possession": {"top_speed": 19.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 21.0, "aim_cone": 120.0,
                   "feel": "It barely moves: camp a patch, let prey drift into the ring, and the six jaws snap on anything in a wide cone ahead."},
}
