"""The Coconut Crab: the largest thing that ever crawled out of the sea and stayed out, all claw and thick pointed limbs, with a round plated end like a fist.

THE REAL ANIMAL (Birgus latro): it climbs palms, it opens coconuts by hand, and it once was a hermit with a shell.
THE HYPERSEA'S: N = 2, seen from above. The Crab is a shield on stilts; this one is longer than it is wide, and carries its own barrel behind.

PRISMS: 1 on the arm, 3 on the walking limbs a side, + 1 sting = 9.
MOTION (science): it walks forward, slowly, three limbs a side in turn, and the claws open and close.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

STEP = {"dir": [0.2, 0, 1], "amp": 4.0, "waves": 0.1, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
PINCH = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.1, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 38.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 11.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.4, 9.8), P(2.6, 8.0), P(4.4, 5.6), P(5.2, 1.0), P(6.4, -4.0)], (1.8, 1.5), 1.5)          # a narrow pointed front
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.12)[0], P(3.4, 9.6)] + [P(*q) for q in loop(3.8, 11.0, 1.1, 1.3, 7)], (1.3, 1.5), 1.2)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.36)[0], P(7.0, 9.0), P(9.4, 17.0), P(9.0, 27.0)], (1.1, 0.4), 2.0, sway=FORE)
    side = rib(f"Side{k}", f"Cap{k}", [P(6.4, -4.0), P(9.4, -9.0), P(10.8, -15.0), P(8.6, -20.0), P(4.0, -22.0), P(0.3, -22.6)], (2.0, 1.7), 1.9)
    drum = rib(f"Drum{k}", f"Side{k}", [P(4.0, -22.0), P(6.6, -23.0), P(10.6, -27.0), P(11.6, -34.0), P(9.0, -41.0), P(4.6, -45.0), P(0.3, -46.4)], (1.9, 1.6), 1.9, sway=STILL)          # the round plated end
    limbs += [cap, lamp, feel, side, drum]
    for j in range(4):          # its plates
        z = -26.0 - 4.8 * j
        w = (9.4, 11.2, 10.6, 7.6)[j]
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P(w * 0.6, z - 0.4), P(w, z - 2.0)], (1.9, 1.6), 1.9, sway=STILL))
    seam = rib(f"Seam{k}", "Core", [[0, 0, -7.0 - S], P(3.0, -8.0), P(4.4, -13.0), P(3.4, -20.0)], (1.3, 1.1), 1.8)
    limbs.append(seam)
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.03)[0], P(12.0, -2.4), P(17.0, 3.6), P(16.4, 10.0)], (3.6, 3.0), 1.6, sway=PINCH)
    palm = rib(f"Palm{k}", f"Reach{k}", [P(16.4, 10.0), P(21.0, 12.6), P(22.0, 19.0), P(18.6, 26.0), P(13.0, 31.0), P(14.4, 25.0), P(14.0, 21.4), P(11.4, 17.6), P(12.6, 12.4), P(16.4, 10.0)], (2.2, 2.0), 1.7, sway=PINCH)          # the fixed half
    thumb = rib(f"Thumb{k}", f"Palm{k}", [P(11.4, 17.6), P(8.4, 21.0), P(8.6, 26.0), P(12.0, 30.6), P(11.8, 26.0), P(12.6, 22.4), P(14.0, 21.4)], (1.8, 1.6), 1.6, sway=PINCH)          # the half that moves
    limbs += [arm, palm, thumb]
    stilts = []
    for j in range(3):          # thick pointed walking limbs
        root = K.along(side, (0.18, 0.36, 0.52)[j])[0]
        knee = ((23.0, -3.0), (27.0, -13.0), (24.0, -24.0))[j]
        foot = ((34.0, 5.0), (39.0, -21.0), (32.0, -40.0))[j]
        limb = rib(f"Stilt{k}_{j}", f"Side{k}", [root, P((root[0] ** 2 + root[1] ** 2) ** 0.5 + 6.0, (root[2] + S + knee[1]) / 2 + 1.0), P(*knee), P((knee[0] * 0.45 + foot[0] * 0.55), (knee[1] * 0.45 + foot[1] * 0.55) + (1.6, 0.6, -0.4)[j]), P(*foot)], (3.8, 0.7), 1.6, sway=dict(STEP, phase=2.1 * j + math.pi * k))
        limbs.append(limb)
        stilts.append(limb)
    small = rib(f"Fold{k}", f"Side{k}", [K.along(side, 0.68)[0], P(12.6, -21.0), P(14.0, -26.0)], (1.4, 0.8), 1.6, sway=STILL)          # the tiny last pair
    limbs.append(small)
    prisms += K.plates(arm, (0.42,), (0.5, 1.9, 4.0))
    for limb in stilts:
        prisms += K.plates(limb, (0.52,), (0.5, 1.8, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Drum0", "Drum1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 37.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Seam{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "three steps, and it is up the tree.", grow=[("stream", "Stilt{k}_0", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it opens coconuts. You are softer than a coconut.", grow=[("blade", "Palm{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "as heavy as it looks, and it looks heavy.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one stride covers most of the room.", grow=[("thread", "Stilt{k}_1", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "CoconutCrab",
    "premise": "It has opened harder things than you, and it was not in a hurry then either.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Coconut crab (Birgus latro)", "kept": ["great claws held forward", "three pairs of thick pointed limbs", "a round plated end"],
              "changed": ["no up: two faces the same", "a sting past the drum"], "vessel": "no hull has hands like these"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Walk forward. Let the claws arrive first."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
