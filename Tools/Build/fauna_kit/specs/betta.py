"""The Betta: a fighting fish, two inches of temper wearing an evening gown.

THE REAL ANIMAL (Betta splendens): the wild one is small, plain and brown and lives in rice fields in Thailand. People have bred it for hundreds of years, first to fight and then to be looked at. The fins are now several times the size of the fish, and when it sees another male, or a mirror, it spreads every one of them and stands its gill covers out like a collar. It breathes air at the surface. It builds a nest of bubbles, and he minds the eggs.
THE HYPERSEA'S: N = 2. In one plane, a small plain body, a flared collar, and three enormous veils: one above, one below and a tail that is most of a circle, every one on long rays. In the other, two small fins and two long feelers.

PRISMS: 1 on each side of the body (2) + 3 on each veil (6) + 2 in each half of the tail (4) + 1 sting = 13.
MOTION (science): it stops. It opens everything. It waits for the mirror to back down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

SILK = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.7, "pow": 1.5}
FAN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane
    side = rib(f"Side{k}", None, [P(1.8, 28.4), P(8.0, 36.0), P(7.0, 47.0), P(2.6, 56.0), P(1.6, 50.0), P(5.6, 40.0), P(11.0, 26.0), P(12.0, 10.0), P(10.0, -10.0), P(6.4, -28.0)], (2.8, 2.0), 3.2)          # a small plain body
    limbs.append(side)
    prisms += K.plates(side, (0.78,), (0.5, 2.0, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.13)[0]] + [P(*q) for q in loop(5.4, 45.0, 1.8, 1.8, 8)], (1.6, 1.6), 1.3))
    ruff = rib(f"Ruff{k}", f"Side{k}", [K.along(side, 0.52)[0], P(18.0, 36.0), P(20.0, 26.0), P(14.0, 18.0)], (2.4, 1.4), 3.4, sway=FAN)          # the collar, stood out
    limbs.append(ruff)
    veil = []
    for j, (t, r1, z1, r2, z2) in enumerate(((0.70, 32.0, 6.0, 54.0, -2.0), (0.80, 34.0, -12.0, 66.0, -26.0), (0.90, 27.0, -30.0, 60.0, -56.0))):          # a veil on long rays
        ray = rib(f"Ray{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r1, z1), P(r2, z2)], (2.0, 0.6), 4.0, sway=dict(SILK, phase=0.5 * j))
        limbs.append(ray); veil.append(ray)
        if j < 3:
            prisms += K.plates(ray, (0.52,), (0.5, 1.8, 4.6))
    for j in range(2):
        membranes.append(K.web(veil[j], veil[j + 1], 2))
    train = []
    for j, (r1, z1, r2, z2) in enumerate(((21.0, -54.0, 42.0, -84.0), (11.0, -65.0, 25.0, -109.0), (1.8, -70.0, 1.8, -118.0))):          # and a tail that is most of a circle
        ray = rib(f"Train{k}_{j}", f"Side{k}", [K.along(side, 0.985)[0], P(r1, z1), P(r2, z2)], (2.0, 0.6), 4.4, sway=dict(SILK, phase=2.0 + 0.5 * j))
        limbs.append(ray); train.append(ray)
        if j in (0, 1):
            prisms += K.plates(ray, (0.55,), (0.5, 1.8, 4.6))
    for j in range(2):
        membranes.append(K.web(train[j], train[j + 1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 28.4), Q(7.0, 20.0), Q(7.4, 2.0), Q(1.6, -28.0)], (1.8, 1.4), 5.0)
    limbs.append(flank)
    palm = [rib(f"Palm{k}_{j}", f"Case{k}", [K.along(flank, 0.30)[0], Q(r, z)], (1.6, 0.6), 4.0, sway=FAN) for j, (r, z) in enumerate(((22.0, 16.0), (22.0, 2.0)))]
    limbs += palm
    membranes.append(K.web(palm[0], palm[1], 2))
    limbs.append(rib(f"Droop{k}", f"Case{k}", [K.along(flank, 0.44)[0], Q(20.0, -14.0), Q(26.0, -40.0)], (1.4, 0.3), 5.0, sway=SILK))          # a long feeler
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Palm{k}_0", "Palm{k}_1", "Droop{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it opened everything at once.", grow=[("stream", "Train{k}_1", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it has seen a mirror.", grow=[("blade", "Ray{k}_1", 0.95, (1.0, 0.0, -0.3), 9.0)], thorns=["Ray{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "two inches of temper.", grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "most of it is gown.", grow=[("thread", "Train{k}_1", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Betta",
    "premise": "Two inches of temper, wearing an evening gown.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Siamese fighting fish (Betta splendens)", "kept": ["a small plain body", "enormous veils above and below, and a tail that is most of a circle", "gill covers stood out like a collar"],
              "changed": ["the veil above and the veil below are alike", "a sting where the gown ends"], "vessel": "no hull wears a gown"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stop. Open everything. Wait."},
}
