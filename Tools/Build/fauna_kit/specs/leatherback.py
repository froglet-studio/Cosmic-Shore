"""The Leatherback: a teardrop with seven ridges down it and front flippers as wide as the whole animal is long.

THE REAL ANIMAL (Dermochelys coriacea): the largest of the turtles and the only one with no hard shell. It crosses oceans for jellyfish.
THE HYPERSEA'S: N = 2, seen from above. The Turtle is a shield with paddles; this one is a drop of water with wings.

PRISMS: 3 on the flipper, 1 on the rim a side, + 1 sting = 9.
MOTION (science): both flippers beat together, slow and deep; the hind pair only steers.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -43.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.3, 1, 0], "amp": 10.0, "waves": 0.2, "pow": 1.5}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
RUDDER = {"dir": [0, 1, 0], "amp": 2.5, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 4.4), P(5.6, 0.6), P(6.4, 4.0), P(4.8, 9.0), P(2.0, 12.6), P(0.3, 14.0)], (1.9, 1.6), 1.6)          # a big blunt head
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.48)[0]] + [P(*q) for q in loop(5.4, 6.0, 1.1, 1.4, 7)], (1.4, 1.4), 1.0)
    rim = rib(f"Rim{k}", None, [P(2.2, 4.4), P(4.6, -2.0), P(11.6, -7.0), P(16.4, -15.0), P(17.0, -26.0), P(14.0, -40.0), P(8.4, -54.0), P(0.4, -67.0)], (2.1, 1.6), 2.2)          # the drop
    limbs += [cap, lamp, rim]
    for j, w in enumerate((0.34, 0.68)):          # the ridges, all meeting at the point
        limbs.append(rib(f"Keel{k}_{j}", "Core", [[0, 0, -6.0 - S], P(11.0 * w, -8.6), P(16.4 * w, -16.0), P(16.8 * w, -27.0), P(13.8 * w, -41.0), P(8.0 * w, -54.0), P(0.6, -64.0)], (1.5, 1.8), 2.4))
    keels = limbs[-2:]
    for keel in keels:
        for j in range(6):          # knobs along each ridge
            p = K.along(keel, 0.22 + 0.12 * j)[0]
            limbs.append(rib(f"Knob{keel['name'][4:]}_{j}", keel["name"], [p, [p[0], p[1], p[2] - 1.8]], (1.7, 1.3), 1.0))
    oar = rib(f"Sail{k}", f"Rim{k}", [K.along(rim, 0.17)[0], P(19.0, -5.4), P(29.0, -4.6), P(39.0, -10.0), P(47.0, -20.0), P(52.0, -33.0)], (3.0, 1.0), 2.0, sway=BEAT)          # no claws, and it never seems to end
    hem = rib(f"Hem{k}", f"Rim{k}", [K.along(rim, 0.29)[0], P(22.0, -17.6), P(31.0, -18.0), P(40.0, -24.0), P(47.0, -30.0), P(52.0, -33.0)], (1.4, 0.9), 2.0, sway=BEAT)
    limbs += [oar, hem]
    membranes.append(K.web(oar, hem, 3))
    aft = rib(f"Aft{k}", f"Rim{k}", [K.along(rim, 0.68)[0], P(16.0, -51.0), P(20.6, -58.0), P(20.0, -66.0), P(15.6, -68.0), P(12.0, -61.0), K.along(rim, 0.80)[0]], (1.7, 1.2), 1.9, sway=RUDDER)
    limbs.append(aft)
    prisms += K.plates(oar, (0.34, 0.54, 0.74), (0.5, 1.9, 4.0)) + K.plates(rim, (0.50,), (0.5, 1.9, 4.0))
membranes += [K.web("Rim0", "Rim1", 3), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Keel{k}_0", "Keel{k}_1"] + [f"Knob{{k}}_{i}_{j}" for i in range(2) for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "two strokes, and there goes another ocean.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "seven ridges, and every one is a blunt knife.", grow=[("blade", "Rim{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "nine hundred kilos of drop of water.", grow=[("prop", "Rim{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one flipper is here. The other is over there.", grow=[("thread", "Sail{k}", 0.9, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Leatherback",
    "premise": "It has crossed an ocean to get here, and it was not looking for you.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leatherback turtle (Dermochelys coriacea)", "kept": ["a ridged teardrop of a back", "enormous front flippers without claws", "ridges that meet at a point"],
              "changed": ["no up: two faces the same", "the point runs on into the sting"], "vessel": "no hull is a drop with wings"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "One deep beat of both flippers, then a very long glide."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
