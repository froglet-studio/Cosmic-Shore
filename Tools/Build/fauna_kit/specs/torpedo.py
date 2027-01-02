"""The Torpedo: an electric ray, round as a pancake, and it is switched on.

THE REAL ANIMAL (Torpedo marmorata): two kidneys of clear jelly lie either side of its head, each a stack of five hundred little plates, and every plate is a very small battery. It lies in the sand. When a fish comes over it, it rises up and folds itself round the fish like a hand, and that is that. Roman doctors stood people on one for a headache. It worked, or they stopped saying they had a headache.
THE HYPERSEA'S: N = 2. A thick round disc with a blunt front, a honeycomb kidney on each side of it, two small eyes, a pair of small round fins behind, and a stout tail with two sails on it and a broad fan at the end.

PRISMS: 4 round each side of the disc (8) + 1 on each half of the fan (2) + 1 sting = 11.
MOTION (science): the disc does not move at all. It swims with its tail, like a fish that has swallowed a plate.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

SWIM = {"dir": [0, 1, 0], "amp": 12.0, "waves": 0.5, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 38.4), P(14.0, 38.4), P(29.0, 31.0), P(39.0, 15.0), P(42.0, -4.0), P(36.0, -22.0), P(24.0, -34.0), P(11.0, -38.0), P(9.0, -50.0), P(7.0, -64.0), P(5.0, -76.0)], (3.4, 2.4), 4.6)          # a pancake, and a stout tail
    limbs.append(body)
    prisms += K.plates(body, (0.17, 0.27, 0.37, 0.47), (0.5, 2.1, 5.0))
    ring = [P(23.0 + 7.6 * math.cos(q * 2 * math.pi / 12) + 2.6 * math.cos(q * 4 * math.pi / 12), 4.0 + 18.0 * math.sin(q * 2 * math.pi / 12)) for q in range(13)]
    cell = rib(f"Cell{k}", f"Side{k}", [K.along(body, 0.33)[0]] + ring, (2.4, 2.4), 4.4, normal=out)          # a kidney full of little batteries
    limbs.append(cell)
    for i, z in enumerate((14.0, 7.0, 0.0, -7.0)):
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [K.along(body, 0.23 + 0.065 * i)[0], P(28.0, z), P(16.0, z + 1.0)], (4.4, 4.4), 4.0, normal=out))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(body, 0.05)[0]] + [P(8.0 + 2.8 * math.cos(q * 2 * math.pi / 7), 29.0 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.0, 2.0), 3.0, normal=out))
    hip = rib(f"Hind{k}", f"Side{k}", [K.along(body, 0.555)[0], P(27.0, -40.0), P(26.0, -51.0), P(17.0, -58.0), K.along(body, 0.80)[0]], (2.4, 2.0), 4.6)          # a small round fin behind the big one
    hem = rib(f"HindHem{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.56, 0.62, 0.68, 0.74, 0.79)], (1.2, 1.2), 9.0)
    limbs += [hip, hem]
    membranes.append(K.web(hip, hem, 2))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(body, 0.96)[0], P(13.0, -82.0), P(19.0, -92.0)], (2.8, 1.6), 5.0, sway=SWIM)
    fhem = rib(f"FanHem{k}", f"Side{k}", [K.along(body, 0.985)[0], P(4.0, -88.0), P(1.0, -96.0)], (1.4, 1.4), 7.0, sway=SWIM)
    limbs += [fan, fhem]
    membranes.append(K.web(fan, fhem, 2))
    prisms += K.plates(fan, (0.55,), (0.5, 1.8, 4.6))
    keel = rib(f"Keel{k}", None, [Q(1.8, 38.4), Q(9.0, 24.0), Q(11.0, 0.0), Q(8.0, -30.0), Q(5.0, -50.0), Q(3.4, -72.0)], (2.4, 2.0), 9.0)          # thick
    limbs.append(keel)
    for i, (x, y, r1, z1) in enumerate(((0.74, 0.84, 17.0, -56.0), (0.88, 0.97, 14.0, -72.0))):          # two sails on the tail
        one = rib(f"Sail{k}_{i}", f"Keel{k}", [K.along(keel, x)[0], Q(r1, z1)], (2.2, 1.2), 5.0)
        limbs += [one, rib(f"SailHem{k}_{i}", f"Keel{k}", [K.along(keel, y)[0], Q(r1, z1 - 1.0)], (1.6, 1.2), 6.0)]
        membranes.append(K.web(one, f"SailHem{k}_{i}", 2))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Cell{k}", "Lamp{k}", "HindHem{k}", "FanHem{k}", "SailHem{k}_0", "SailHem{k}_1"] + [f"Band{{k}}_{i}" for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "a thousand little batteries, and all of them full.", grow=[("stream", "Side{k}", 0.33, (0.5, 0.0, -1.0), 7.0)]),
    "Charge": K.form(limbs, N, "switched on.", grow=[("blade", "Side{k}", 0.3, (1.0, 0.0, -0.3), 8.0)], thorns=["Hind{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it folds round them like a hand.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "good for headaches.", grow=[("thread", "Fan{k}", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "thin": True,
    "species": "Torpedo",
    "premise": "Round as a pancake, and it is switched on.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Marbled electric ray (Torpedo marmorata)", "kept": ["a thick round disc with a blunt front", "a honeycomb kidney either side of the head", "two sails on a stout tail"],
              "changed": ["the kidneys show on both faces, because there is no back", "a sting beyond the fan"], "vessel": "no hull is a battery"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hold the disc still. Swim with the tail."},
}
