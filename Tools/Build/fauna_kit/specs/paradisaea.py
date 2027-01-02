"""The Paradisaea: two birds of paradise in full display, bill to bill.

THE REAL ANIMAL (Paradisaea apoda, the greater bird of paradise): apoda means without feet. The first skins to reach Europe had been trimmed for trade and had none, so people reasoned that the bird never landed, but floated all its life on its plumes toward the sun, drinking dew, and Linnaeus kept the name. In truth it has excellent feet, and with them it clears the leaves from a branch, so that the light will fall on it, and bows, and throws a fountain of gold over its own back, and holds quite still.
THE HYPERSEA'S: N = 2. Two crow-sized birds bowing to each other, stout bills touching at the heart, a small round head, wings held half open over the back, a fountain of long loose plumes rising from the sides and falling far behind, two bare wires for a tail, and strong feet.

PRISMS: 4 along the plumes of each (8) + 1 on the breast of each (2) + 1 sting = 11.
MOTION (science): bow. Shiver. Hold.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

SHIVER = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.5, "pow": 1.5}
BEAT = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 3.0), P(15.0, 9.0), P(24.0, 12.0), P(33.0, 8.0), P(38.0, 0.0), P(45.0, -6.0), P(53.0, -14.0), P(58.0, -25.0)], (2.2, 2.2), 4.4)          # a stout bill, a small round head, a back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, -4.4), P(17.0, -7.0), P(23.0, -13.0), P(27.0, -24.0), P(35.0, -34.0), P(45.0, -36.0), P(53.0, -32.0), K.along(top, 0.985)[0]], (2.2, 2.2), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.60,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.19)[0]] + [P(20.0 - 2.0 * math.cos(q * 2 * math.pi / 6), 4.0 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    for q, (m1, m2, m3) in enumerate((((57.0, 6.0), (86.0, 21.0), (122.0, -2.0)), ((62.0, -3.0), (90.0, 3.0), (118.0, -28.0)), ((64.0, -14.0), (86.0, -16.0), (108.0, -58.0)))):          # a fountain of plumes, up from the sides and over
        d = (3.0, -3.0, 3.0)[q]          # leaned out of the plane by turns, so that it has depth
        pl = rib(f"Plume{k}_{q}", f"Fore{k}", [K.along(top, 0.70 + 0.05 * q)[0], V(m1[0], d, m1[1]), V(m2[0], 1.6 * d, m2[1]), V(m3[0], 1.8 * d, m3[1])], (2.0, 0.8), 9.0, sway=SHIVER)
        limbs.append(pl)
        if q:          # joined, so that it reads as a soft spray and not as strands
            membranes.append(K.web(last, pl, 2))
        last = pl
        if q in (1, 2):
            prisms += K.plates(pl, (0.66, 0.84), (0.5, 1.7, 4.4))
    for i, up in enumerate((1.0, -1.0)):
        wing = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(44.0, 14.0 * up, 3.0), V(50.0, 26.0 * up, 6.0), V(66.0, 38.0 * up, 0.0)], (3.0, 1.2), 5.0, sway=BEAT)          # a wing held half open
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.74)[0], V(58.0, 14.0 * up, -13.0), V(66.0, 26.0 * up, -14.0), V(72.0, 36.0 * up, -8.0)], (2.0, 1.0), 6.0, sway=BEAT)
        limbs += [wing, hem]
        membranes.append(K.web(wing, hem, 2))
        limbs.append(rib(f"Wake{k}_{i}", f"Hind{k}", [K.along(low, 0.94)[0], V(66.0, 4.0 * up, -52.0), V(80.0, 7.0 * up, -78.0), V(90.0, 9.0 * up, -106.0)], (1.6, 0.8), 6.0, sway=SHIVER))          # a bare curling wire
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.74)[0], V(42.0, 5.0 * up, -44.0), V(36.0, 5.0 * up, -56.0)], (3.4, 2.2), 4.4)
        limbs.append(leg)
        for w, dr in (("Claw", -9.0), ("ClawB", 6.0)):          # excellent feet
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(36.0 + dr, 5.0 * up, -59.0)], (2.2, 1.0), 3.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Plume{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Hem", "Wake", "Claw", "ClawB") for i in range(2)]

K.stout_all(["Wake#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "bow, shiver, hold.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "clears its own stage.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "floated all its life, they said.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a fountain of gold.", grow=[("thread", "Sail{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Paradisaea",
    "premise": "Two birds of paradise in full display, bill to bill.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greater birds of paradise (Paradisaea apoda)", "kept": ["two birds bowing to each other, stout bills touching", "a fountain of long loose plumes rising from the sides and falling behind", "two bare wires for a tail, wings held half open"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Bow. Shiver. Hold."},
}
