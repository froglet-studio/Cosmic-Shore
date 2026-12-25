"""The VelvetWorm: one long soft body in fine rings, a pair of stump feet with two hooks under every fold, and two thick ringed feelers.

THE REAL ANIMAL (a velvet worm, Euperipatoides rowelli): it walks by stretching and shrinking, silent as cloth, and shoots two threads of glue from beside its mouth.
THE HYPERSEA'S: N = 2, seen from above, nose to tail.

PRISMS: 4 on the folds = 4 a side, + 1 sting = 9.
MOTION (science): a slow wave from the back to the front, one fold at a time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 56.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


CRAWL = {"dir": [0, 0, 1], "amp": 2.2, "waves": 1.4, "pow": 0.6}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 6.0]], girth=(1.3, 0.4), design="spar", step=1.6, sway=SWING)
limbs, membranes, prisms = [], [], []
ROUNDS = 10
WIDE = (4.4,) + (4.6, 5.0, 5.3, 5.4, 5.4, 5.3, 5.0, 4.4, 3.4)          # a blunt face, then nine folds
CENTRES = [(1.0, 4.4)] + [(-6.6 - 5.8 * j, 3.0) for j in range(9)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    for j, r in enumerate(WIDE):
        c, h = CENTRES[j]
        ring = rib(f"Round{k}_{j}", "Core", [P(0.4, c + h), P(0.60 * r, c + 0.97 * h), P(0.97 * r, c + 0.80 * h), P(r, c), P(0.97 * r, c - 0.80 * h), P(0.60 * r, c - 0.97 * h), P(0.4, c - h)], (1.1, 1.0), 2.4, sway=dict(CRAWL, phase=0.6 * j)) if j else             rib(f"Round{k}_0", None, [P(0.4, -1.8), P(0.4, c + h), P(0.55 * r, c + 0.90 * h), P(0.90 * r, c + 0.50 * h), P(r, c), P(0.90 * r, c - 0.55 * h), P(0.55 * r, c - 0.92 * h)], (1.4, 1.1), 1.5)
        limbs.append(ring)
        if j % 2:          # a crease on every other fold
            limbs.append(rib(f"Crease{k}_{j}", f"Round{k}_{j}", [K.along(ring, 0.50)[0], P(0.5 * r, c + 0.16 * h), P(0.4, c)], (0.7, 0.6), 2.4, sway=dict(CRAWL, phase=0.6 * j)))
        if j:          # and a stump foot on every one
            limbs.append(rib(f"Stub{k}_{j}", f"Round{k}_{j}", [K.along(ring, 0.42)[0], P(r + 2.6, c + 1.0), P(r + 3.4, c + 0.1), P(r + 2.6, c - 0.7), P(r, c - 1.3)], (1.0, 1.0), 1.4, sway=dict(CRAWL, phase=0.6 * j)))
    for j in range(1, ROUNDS):          # two hooks to a foot
        stub = K.find(limbs, f"Stub{k}_{j}")
        q = K.along(stub, 0.52)[0]
        y = CENTRES[j][0] + 0.1
        limbs.append(rib(f"Hook{k}_{j}", f"Stub{k}_{j}", [q, P(WIDE[j] + 5.2, y + 1.2), P(WIDE[j] + 3.8, y), P(WIDE[j] + 5.2, y - 1.2)], (0.7, 0.3), 2.4, sway=dict(CRAWL, phase=0.6 * j)))
    face = K.find(limbs, f"Round{k}_0")
    lamp = rib(f"Lamp{k}", f"Round{k}_0", [K.along(face, 0.62)[0]] + [P(*q) for q in loop(3.0, 1.6, 1.0, 1.0, 9)], (1.3, 1.3), 0.9)
    horn = rib(f"Horn{k}", f"Round{k}_0", [K.along(face, 0.42)[0], P(4.4, 8.0), P(7.6, 11.6), P(8.4, 11.2), P(5.8, 7.0), P(3.6, 4.2)], (1.0, 0.8), 1.6)
    limbs += [rib(f"Band{k}_{j}", f"Horn{k}", [K.along(horn, 0.14 + 0.12 * j)[0], K.along(horn, 0.88 - 0.12 * j)[0]], (1.0, 1.0), 1.2) for j in range(3)]
    jet = rib(f"Jet{k}", f"Round{k}_0", [K.along(face, 0.32)[0], P(1.8, 6.8), P(2.2, 6.6), P(2.4, 5.0)], (1.0, 0.9), 0.9)
    limbs += [lamp, horn, jet]
    for j in (2, 4, 6, 8):
        prisms += K.plates(K.find(limbs, f"Round{k}_{j}"), (0.50,), (0.6, 1.6, 3.0))
membranes += [K.web(f"Round0_{j}", f"Round1_{j}", 3) for j in range(ROUNDS)]
prisms.append(K.sting(tail, -LONG - 6.4, 5.0))
SKIN = [f"Round{{k}}_{j}" for j in range(ROUNDS)] + [f"{n}{{k}}_{j}" for n in ("Stub", "Hook") for j in range(1, ROUNDS)] + [f"Crease{{k}}_{j}" for j in range(1, ROUNDS, 2)] + ["Lamp{k}", "Horn{k}", "Jet{k}"] + [f"Band{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it only looks slow because you cannot hear it.", grow=[("stream", "Round{k}_9", 0.60, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "two white threads across the dark, and you are stuck to the floor.", grow=[("blade", "Round{k}_5", 0.50, (1.0, 0.0, -0.3), 8.0)], thorns=["Stub{k}_5"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heap of them under one log, the biggest on top.", grow=[("prop", "Round{k}_5", 0.50, (1.0, 0.0, 0.0), 5.0)]),
    "Space": K.form(limbs, N, "a feeler round the corner, and nothing after it for a long time.", grow=[("thread", "Horn{k}", 0.40, (1.0, 0.0, 0.0), 20.0)]),
}


SPEC = {
    "species": "VelvetWorm",
    "premise": "One long soft body in fine rings, a pair of hooked stump feet under every fold, and two thick ringed feelers.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Velvet worm (Euperipatoides rowelli)", "kept": ["the soft ringed body", "stump feet with two hooks", "thick ringed feelers"],
              "changed": ["no up: two faces the same", "a sting behind, as well as the glue in front"], "vessel": "no hull crawls"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Slow and steady: it goes where it goes, one round at a time, and it does not stop."},
}
