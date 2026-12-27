"""The Numida: two helmeted guineafowl, beak to beak.

THE REAL ANIMAL (Numida meleagris): a round grey bird with exactly one idea about everything, which is to run from it shouting. A bony helmet stands on a small bare head, blue and red, far too small for what follows it. The feathers are spotted all over in white, neatly, as if by hand. A flock runs in single file, and farmers keep them because nothing whatever can cross a yard without being reported.
THE HYPERSEA'S: N = 2. Two round hunched birds facing, small beaks touching at the heart, a tiny head with a helmet curved back on it and wattles hanging under the chin, a neck like a stalk, a body like a cushion with the back humped high and the tail turned down, and two short strong legs.

PRISMS: 4 over the hump of each (8) + 1 under the breast of each (2) + 1 sting = 11.
MOTION (science): run. Run. Report it.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 1.6), P(10.0, 5.0), P(17.0, 6.0), P(22.0, 2.0), P(24.0, -8.0), P(27.0, -19.0), P(34.0, -22.0), P(45.0, -14.0), P(59.0, -10.0), P(73.0, -14.0), P(85.0, -26.0), P(93.0, -43.0), P(97.0, -62.0)], (2.6, 1.8), 5.0)          # a small beak, a tiny head, a stalk of a neck, a great hump, a tail turned down
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -3.0), P(11.0, -5.0), P(15.0, -9.0), P(17.0, -20.0), P(19.0, -34.0), P(26.0, -49.0), P(39.0, -61.0), P(55.0, -66.0), P(71.0, -66.0), P(85.0, -64.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a chin, a breast like a cushion
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.63, 0.74, 0.85), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.46,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(14.6 - 1.2 * math.cos(q * 2 * math.pi / 6), 1.0 + 1.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    crest = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.055)[0], P(13.0, 12.0), P(19.0, 18.0), P(27.0, 19.0)], (2.4, 1.6), 3.6, normal=out)          # the helmet
    under = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.115)[0], P(21.0, 9.6), P(23.4, 14.0), P(27.0, 18.0)], (2.4, 1.6), 3.6, normal=out)
    limbs += [crest, under]
    membranes.append(K.web(crest, under, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(44.0, 17.0 * up, -25.0), V(54.0, 25.0 * up, -39.0), V(70.0, 22.0 * up, -45.0), V(84.0, 12.0 * up, -51.0), V(95.0, 4.0 * up, -60.0), V(86.0, 11.0 * up, -40.0), V(72.0, 17.0 * up, -26.0), K.along(top, 0.62)[0]], (2.0, 2.0), 7.0))          # a folded wing on a very round side
        limbs.append(rib(f"Fringe{k}_{i}", f"Hind{k}", [K.along(low, 0.05)[0], V(6.0, 2.6 * up, -9.0), V(7.0, 3.6 * up, -14.0), V(10.0, 3.0 * up, -13.0), V(11.6, 1.8 * up, -7.4)], (1.8, 1.8), 3.0))          # a wattle
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.70, ((61.0, -74.0), (66.0, -85.0), (59.0, -100.0)), 10.0),):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (4.0, 1.4), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (5.0, 3.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Fringe", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "in single file.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "a helmet, of bone.", grow=[("blade", "Crest{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Case{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a cushion, running.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it will be reported.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Numida",
    "premise": "Two helmeted guineafowl, beak to beak.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 23.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Helmeted guineafowl (Numida meleagris)", "kept": ["two round hunched birds facing, small beaks touching", "a tiny head with a helmet curved back and wattles under the chin", "a neck like a stalk, a humped cushion of a body, a tail turned down, two short legs"],
              "changed": ["the heart is between their beaks", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Run. Run. Report it."},
}
