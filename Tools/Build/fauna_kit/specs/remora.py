"""The Remora: a slim quick fish with a big oval sucker on the top of its head, ridged across like the slats of a blind, a jaw that sticks out in front of it, and small neat fins.

THE REAL ANIMAL (Remora remora): the sucker is a back fin that moved. It rides on sharks and turtles and eats what they drop.
THE HYPERSEA'S: N = 2, seen from above, so the sucker faces you. The Paddlefish carries its oval in front; this one wears it.

PRISMS: 1 on the sucker, 2 on the flank and 1 on the tail a side, + 1 sting = 9.
MOTION (science): it swims with quick short sweeps of the tail and holds its head dead still, ready to stick.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -41.0], [0, 0, -LONG]], girth=(1.3, 0.9), design="core", step=2.8)

SCULL = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.6, "pow": 1.9}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(2.4, 5.0), P(5.2, 1.0), P(6.6, -7.0), P(7.0, -16.0), P(6.6, -26.0), P(5.8, -36.0), P(3.8, -47.0), P(1.8, -57.0)], (1.4, 1.0), 2.1)
    jaw = rib(f"Cap{k}", None, [P(2.4, 5.0), P(4.4, 7.0), P(3.4, 10.6), P(0.2, 13.0)], (1.5, 1.1), 1.5, sway=FORE)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.12)[0]] + [P(*q) for q in loop(5.6, -2.6, 0.9, 1.1, 8)], (1.5, 1.5), 0.8)
    limbs += [side, jaw, lamp]
    disc = rib(f"Disc{k}", "Core", [P(0.2, 3.6), P(3.0, 2.4), P(4.7, -1.6), P(5.3, -7.4), P(4.9, -13.4), P(3.2, -17.8), P(0.2, -19.4)], (2.1, 2.0), 1.7)          # the sucker, a thick oval rim
    limbs.append(disc)
    for j in range(7):          # its slats, each a little swept back
        z = 0.2 - 2.6 * j
        r = 5.0 * math.sqrt(max(0.05, 1 - ((z + 7.9) / 11.0) ** 2))
        limbs.append(rib(f"Slat{k}_{j}", "Core", [P(0.2, z + 0.5), P(0.5 * r, z), P(r, z - 0.9)], (1.5, 1.7), 2.4))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.33)[0], P(12.4, -17.6), P(17.0, -23.6), P(12.6, -24.6), K.along(side, 0.43)[0]], (1.2, 0.8), 2.0, sway=HIND)
    low = rib(f"Low{k}", f"Side{k}", [K.along(side, 0.56)[0], P(9.4, -36.0), P(9.6, -41.0), P(7.4, -46.0), P(4.4, -51.0), K.along(side, 0.84)[0]], (1.0, 0.7), 2.0, sway=HIND)          # the long low fin
    lobe = rib(f"Lobe{k}", f"Side{k}", [K.along(side, 0.94)[0], P(5.0, -58.6), P(10.0, -64.0), P(12.6, -70.0), P(6.4, -67.2), P(0.5, -66.0)], (1.4, 0.8), 2.0, sway=SCULL)
    limbs += [fin, low, lobe]
    for j, (s, r, z) in enumerate(((0.30, 3.6, -66.4), (0.46, 7.0, -67.4))):
        limbs.append(rib(f"Ray{k}_{j}", f"Lobe{k}", [K.along(lobe, s)[0], MID(K.along(lobe, s)[0], P(r, z)), P(r, z)], (0.8, 0.6), 1.8, sway=SCULL))
    limbs.append(rib(f"Stripe{k}", f"Side{k}", [K.along(side, 0.36)[0], P(4.0, -24.0), P(2.6, -36.0), P(1.6, -48.0)], (0.9, 0.8), 2.2))          # the pale stripe along the flank
    prisms += K.plates(disc, (0.52,), (0.5, 1.5, 3.0)) + K.plates(side, (0.50, 0.66), (0.5, 1.6, 3.6)) + K.plates(lobe, (0.36,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Stripe{k}"] + [f"Slat{{k}}_{j}" for j in range(7)] + [f"Ray{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "going your way, whichever way that is.", grow=[("stream", "Lobe{k}", 0.4, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "it has decided you are the big one.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody has to hold on.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a long lift from a stranger.", grow=[("thread", "Fin{k}", 0.5, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Remora",
    "premise": "It wears a sucker for a hat and it goes where the big ones go. It considers this an arrangement.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common remora (Remora remora)", "kept": ["the ridged sucker on its head", "a jaw that sticks out in front", "a small forked tail"],
              "changed": ["no up: two faces the same, so two suckers", "a sting between the tail lobes"], "vessel": "no hull sticks to another"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Quick and light behind, steady in front. Find something bigger and stay close to it."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
