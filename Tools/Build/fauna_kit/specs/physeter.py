"""The Physeter: a sperm whale, one third forehead.

THE REAL ANIMAL (Physeter macrocephalus): its head is a third of it, square at the front and full of oil, and with it the whale makes the loudest click there is. The jaw below is a thin rod with teeth down one side. It sleeps standing on its tail.
THE HYPERSEA'S: N = 2, seen from above. A long square block of a head, a narrow toothed jaw drawn down the middle of it, a wrinkled body, two small round paddles, a row of knuckles down to a broad triangular fluke.

PRISMS: 5 down the flank (10) + 1 on each half of the fluke (2) + 1 sting = 13.
MOTION (science): the fluke beats slowly and does all the work; the head does not move at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -46.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.35, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 24.4), P(14.0, 24.0), P(16.6, 30.0), P(17.0, 44.0), P(16.4, 56.0), P(13.6, 62.4), P(6.0, 64.4), P(0.3, 64.6)], (2.8, 2.4), 1.9)          # the block: square at the front
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(14.6, 22.6), P(18.4, 12.0), P(18.6, -8.0), P(16.0, -34.0), P(11.4, -60.0), P(7.0, -84.0), P(3.6, -104.0), P(2.6, -110.0)], (2.6, 2.0), 2.0)
    jaw = rib(f"Reach{k}", f"Face{k}", [K.along(face, 0.04)[0], P(3.6, 30.0), P(3.0, 44.0), P(2.0, 55.0), P(0.3, 57.6)], (1.4, 1.0), 1.8)          # the thin rod of a jaw
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.25)[0]] + [P(*q) for q in loop(13.4, 29.0, 1.0, 1.2, 7)], (1.1, 1.1), 0.8)          # a very small eye, very far back
    limbs += [face, side, jaw, lamp]
    for j in range(5):          # teeth
        z = 33.0 + 4.6 * j
        r = (3.5, 3.3, 3.1, 2.8, 2.3)[j]
        limbs.append(rib(f"Tooth{k}_{j}", f"Reach{k}", [P(r, z), P(r + 1.4, z + 0.2), P(r + 2.6, z + 0.9)], (1.0, 0.4), 1.2))
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (10.0, -12.0, -36.0, -62.0, -88.0)[j] - S, 0.92, (1.4, 1.4), 3.0))
    paddle = rib(f"Fin{k}_0", f"Side{k}", [K.along(side, 0.19)[0], P(26.0, 4.0), P(33.0, -6.0), P(34.0, -14.0), P(30.0, -18.0)], (1.8, 1.2), 2.2)          # small and round
    under = rib(f"Fin{k}_1", f"Side{k}", [K.along(side, 0.27)[0], P(22.0, -8.0), P(26.0, -14.0), P(30.0, -18.0)], (1.4, 1.2), 2.2)
    limbs += [paddle, under]
    membranes.append(K.web(f"Fin{k}_0", f"Fin{k}_1", 2))
    for j in range(5):          # knuckles down to the fluke
        z = -44.0 - 12.0 * j
        w = (5.0, 4.4, 3.8, 3.0, 2.2)[j]
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z + 5.0 - S], P(w, z), P(0.4, z - 5.0)], (1.3, 1.1), 2.2))
    hip = K.along(side, 0.985)[0]
    lead_edge = rib(f"Fluke{k}_0", f"Side{k}", [hip, P(12.0, -113.0), P(27.0, -122.0), P(41.0, -135.0)], (2.4, 0.8), 2.4, sway=BEAT)          # a broad straight-backed triangle
    back = rib(f"Fluke{k}_1", f"Side{k}", [hip, P(2.4, -120.0), P(3.0, -129.0), P(20.0, -132.6), P(41.0, -135.0)], (1.6, 0.8), 2.4, sway=BEAT)
    limbs += [lead_edge, back]
    membranes.append(K.web(f"Fluke{k}_0", f"Fluke{k}_1", 3))
    prisms += K.plates(side, (0.16, 0.33, 0.49, 0.65, 0.80), (0.5, 2.1, 4.8)) + K.plates(lead_edge, (0.50,), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Reach{k}", "Fin{k}_1", "Fluke{k}_1"] + [f"Tooth{{k}}_{j}" for j in range(5)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Scale{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "it went down an hour ago.", grow=[("stream", "Fluke{k}_0", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "one click. You felt that one in your ribs.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 12.0)], thorns=["Fin{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a third of it is forehead.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "it is asleep, standing up, and there are six more behind it.", grow=[("thread", "Fluke{k}_0", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Physeter",
    "premise": "It is one third forehead, and all of the forehead is for shouting.",
    "role": "predator",
    "symmetry": N,
    "lead": 39.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sperm whale (Physeter macrocephalus)", "kept": ["a square block of a head a third as long as the animal", "a thin toothed jaw", "a broad triangular fluke with knuckles before it"],
              "changed": ["no up: two faces the same", "a sting behind the fluke"], "vessel": "no hull is square at the front"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 1.4, "speed_ease": 1.4, "feel": "Breathe. Fluke up. Down and down."},
}
