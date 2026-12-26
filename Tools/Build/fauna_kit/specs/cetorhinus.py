"""The Cetorhinus: the basking shark, a mouth wide enough to fly into, with a long quiet fish behind it.

THE REAL ANIMAL (Cetorhinus maximus): ten metres long, and it eats only what drifts in. The gill slits all but meet behind its head.
THE HYPERSEA'S: N = 2, seen from above. The mouth is a hoop held open; five long slits a side stand off the body behind it.

PRISMS: 5 down the flank a side (10) + 1 on each fin (2) + 1 sting = 13.
MOTION (science): slow and even. The tail does the work and the mouth never shuts.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -34.0], [0, 0, -70.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

FIN = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    snout = rib(f"Snout{k}", None, [P(1.8, 12.4), P(3.6, 18.0), P(4.2, 24.0), P(3.0, 30.0), P(0.3, 34.0)], (2.0, 1.7), 1.9)          # a pointed nose over the mouth
    jaw = rib(f"Jaw{k}", None, [P(1.8, 12.4), P(9.0, 10.0), P(15.6, 14.0), P(17.6, 21.0), P(14.6, 27.4), P(8.0, 31.0), P(4.4, 31.6)], (2.8, 2.4), 1.7)          # the rim, held open
    lamp = rib(f"Lamp{k}", f"Snout{k}", [K.along(snout, 0.55)[0]] + [P(*q) for q in loop(6.4, 25.0, 1.3, 1.3, 7)], (1.2, 1.2), 0.9)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(11.6, 9.4), P(14.4, 0.0), P(14.4, -16.0), P(12.4, -34.0), P(9.0, -54.0), P(5.0, -72.0), P(2.6, -86.0), P(1.4, -89.0)], (2.2, 1.9), 2.0)
    limbs += [snout, jaw, lamp, side]
    for j in range(3):          # the mouth is round, not a slot
        limbs.append(K.hoop(f"Gape{k}_{j}", jaw, a, (17.0, 21.0, 25.0)[j] - S, 0.95, (1.7, 1.7), 2.4))
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (6.0, -6.0, -18.0, -30.0, -43.0, -56.0, -70.0)[j] - S, 0.85, (1.3, 1.3), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -9.0, -LONG + 1.0, step=3.0))
    for j in range(5):          # five long slits, one behind the other, standing off the neck
        z = 4.0 - 4.2 * j
        limbs.append(rib(f"Slit{k}_{j}", "Core", [[0, 0, z - S], P(5.0, z + 1.6), P(11.0, z + 0.6), P(16.6, z - 3.0), P(18.4 - 0.5 * j, z - 7.4)], (2.0, 0.9), 2.1))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.30)[0], P(23.0, -24.0), P(31.0, -33.0), P(36.0, -44.0)], (2.4, 1.0), 1.9, sway=FIN)
    trail = rib(f"Trail{k}", f"Side{k}", [K.along(side, 0.42)[0], P(20.0, -35.0), P(28.0, -41.0), P(36.0, -44.0)], (1.6, 0.9), 2.1, sway=FIN)
    lobe = rib(f"Lobe{k}", "Core", [[0, 0, -LONG + 1.4], P(9.0, -97.0), P(19.0, -105.0), P(27.0, -116.0)], (2.4, 0.9), 1.9, sway=SWING)          # half a crescent
    lobe2 = rib(f"Notch{k}", "Core", [[0, 0, -LONG + 0.4], P(5.0, -103.6), P(14.0, -112.0), P(27.0, -116.0)], (1.4, 0.8), 2.2, sway=SWING)
    limbs += [fin, trail, lobe, lobe2]
    membranes += [K.web(f"Fin{k}", f"Trail{k}", 2), K.web(f"Lobe{k}", f"Notch{k}", 2)]
    prisms += K.plates(side, (0.36, 0.48, 0.60, 0.72, 0.84), (0.6, 2.0, 4.6)) + K.plates(fin, (0.62,), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.4))
SKIN = ["Ridge{k}", "Lamp{k}", "Trail{k}", "Notch{k}"] + [f"Gape{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Slit{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "still arriving. Its mouth got here an hour ago.", grow=[("stream", "Side{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a doorway that has decided to close.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Slit{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "wider. It was already mostly mouth.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the front is here. The rest is taken on trust.", grow=[("thread", "Lobe{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Cetorhinus",
    "premise": "It goes everywhere with its mouth open, and nobody has ever had to say so.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Basking shark (Cetorhinus maximus)", "kept": ["a mouth held open like a hoop", "five long gill slits a side", "a pointed nose over the mouth", "a crescent tail"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull opens like this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "You are the opening. Fly at what you want."},
}
