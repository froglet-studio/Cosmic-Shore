"""The Platymeris: two assassin bugs, tail to tail.

THE REAL ANIMAL (Platymeris biguttatus): black, with two white spots on its back like a pair of eyes, and red bands on its knees, so that nobody can say they were not told. It walks up to a cockroach, holds it still with two padded front legs, and puts its beak in. What it injects turns the cockroach to soup in about fifteen seconds. If you bother it, it spits the same thing at you, up to thirty centimetres, and it aims for the eyes.

THE HYPERSEA'S: N = 2. Two long flat bugs seen from above, tails to the heart, facing out: folded wings crossed like an X over the back with one round solid spot on each, a waisted shield, a narrow head on a neck, a curved beak, long elbowed feelers and six long legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): walk up. Hold still. Soup.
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

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 18.0, 11.0, droop=0.45, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 10.0), P(12.0, c + 17.0), P(26.0, c + 21.0), P(42.0, c + 18.0), P(54.0, c + 13.0), P(60.0, c + 16.0), P(68.0, c + 11.0), P(73.0, c + 9.0), P(78.0, c + 3.6), P(82.0, c + 4.0), P(85.0, c + 8.6), P(90.0, c + 8.0), P(92.0, c + 4.0), P(95.0, c)], (2.8, 1.8), 5.0)          # one edge: a flat belly, a shield with a waist, a neck, a narrow head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 10.0), P(12.0, c - 17.0), P(26.0, c - 21.0), P(42.0, c - 18.0), P(54.0, c - 13.0), P(60.0, c - 16.0), P(68.0, c - 11.0), P(73.0, c - 9.0), P(78.0, c - 3.6), P(82.0, c - 4.0), P(85.0, c - 8.6), P(90.0, c - 8.0), P(92.0, c - 4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(17.5, -7.5, c), V(38.5, -10.0, c), V(59.5, -6.0, c), P(70.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5)), V(38.5, -10.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    limbs.append(rib(f"Horn{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(100.0, c + 1.0), V(103.0, -9.0, c), V(95.0, -13.0, c)], (3.4, 1.0), 4.0, normal=out, sway=WAG))          # the beak, curved under
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        limbs.append(rib(f"Crest{k}_{i}", f"{name}{k}", [near(side, 55.0), P(46.0, c + s * 5.0), P(38.0, c + s * 0.8)] , (1.8, 1.4), 7.0, normal=out))          # one arm of the X of the folded wings
        x = rib(f"Bar{k}_{i}", f"{name}{k}", [near(side, 25.0), P(24.0, c + s * 12.0), P(21.0, c + s * 7.0), P(25.0, c + s * 3.4), P(30.0, c + s * 3.4)], (1.3, 1.3), 5.0, normal=out)          # a round white spot
        y = rib(f"BarIn{k}_{i}", f"{name}{k}", [near(side, 27.0), P(29.0, c + s * 12.0), P(33.0, c + s * 9.0), P(33.0, c + s * 5.0), P(30.6, c + s * 3.4)], (1.3, 1.3), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 91.0), P(104.0, c + s * 9.0), P(122.0, c + s * 16.0)], (1.4, 0.6), 6.0, normal=out, sway=WAG))          # a feeler, elbowed
        for q, (r0, r1, z1, r2, z2) in enumerate(((44.0, 38.0, 32.0, 14.0, 42.0), (57.0, 58.0, 35.0, 42.0, 42.4), (69.0, 80.0, 28.0, 104.0, 22.0))):          # a long leg, and a band at its knee
            leg = rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P((r0 + r1) / 2, c + s * (z1 + 13.0) / 2), P(r1, c + s * z1), P(r2, c + s * z2)], (4.4, 1.0), 5.0, normal=out, sway=WALK)
            limbs.append(leg)
            if q == 2:          # the front arm is thick and padded, for holding
                w = rib(f"Edge{k}_{i}", f"Stride{k}_{i}_2", [K.along(leg, 0.12)[0], P(87.0, c + s * 19.0), K.along(leg, 0.72)[0]], (1.4, 1.4), 6.0, normal=out, sway=WALK)
                e = rib(f"EdgeIn{k}_{i}", f"Stride{k}_{i}_2", [K.along(leg, m)[0] for m in (0.13, 0.40, 0.70)], (1.2, 1.2), 6.0, normal=out, sway=WALK)
                limbs += [w, e]
                membranes.append(K.web(w, e, 3))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{i}" for w in ("Crest", "Bar", "BarIn", "Edge", "EdgeIn") for i in range(2)]

K.stout_all(["Horn#", "Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "walks up.", grow=[("stream", "Horn{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "holds still.", grow=[("blade", "Stride{k}_0_2", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "soup.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "you were told.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Platymeris",
    "premise": "Two assassin bugs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Two-spotted assassin bugs (Platymeris biguttatus)", "kept": ["two long flat bugs from above, tails to the heart, facing out", "folded wings crossed like an X with one round solid spot on each", "a narrow head on a neck, a curved beak, six long legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk up. Hold still. Soup."},
}
