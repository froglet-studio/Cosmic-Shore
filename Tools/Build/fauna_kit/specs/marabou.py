"""The Marabou: two marabou storks, bill to bill.

THE REAL ANIMAL (Leptoptilos crumenifer): people who meet it call it the undertaker, for the black cloak, the bald head and the way it stands about with its hands behind its back near things that have died. It cools itself by a method best not described. The pink pouch at its throat is not a crop and holds no food: it is an air bag, and it is for looking magnificent. Its down was once on every fashionable hat, which is why there are laws.
THE HYPERSEA'S: N = 2. Two tall hunched birds facing, huge wedge-shaped bills pointing down and touching at the heart, small bald heads drawn into high shoulders, a long pouch hanging at each throat, a folded cloak of wings, and long bare legs.

PRISMS: 4 down the cloak of each (8) + 1 under the breast of each (2) + 1 sting = 11.
MOTION (science): stand. Stand. Wait.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 5.0), P(20.0, 12.4), P(29.0, 19.0), P(37.0, 22.0), P(43.0, 18.0), P(47.0, 12.0), P(54.0, 13.0), P(62.0, 9.0), P(70.0, -2.0), P(77.0, -17.0), P(83.0, -34.0), P(87.0, -52.0), P(88.0, -66.0)], (2.6, 1.8), 5.0)          # a wedge of a bill, a small bald head, a neck drawn in, a hunched back falling to the tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, 1.0), P(23.0, 4.4), P(32.0, 7.0), P(38.0, 4.0), P(41.0, -5.0), P(44.0, -17.0), P(48.0, -31.0), P(55.0, -43.0), P(64.0, -50.0), P(74.0, -55.0), P(82.0, -61.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # an under-bill, a chin, a breast
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.68, 0.76, 0.84, 0.92), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.48,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.22)[0]] + [P(34.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 15.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Fringe{k}", f"Hind{k}", [K.along(low, 0.30)[0], P(32.0, -4.0), P(29.0, -15.0), P(29.0, -27.0), P(33.0, -33.0), P(37.0, -27.0), P(38.6, -14.0), K.along(low, 0.385)[0]], (3.6, 3.6), 4.4, normal=out))          # the pouch, a long air bag
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.47)[0], V(56.0, 11.0 * up, -2.0), V(57.0, 16.0 * up, -20.0), V(66.0, 13.0 * up, -40.0), V(79.0, 6.0 * up, -58.0), V(86.0, 2.4 * up, -72.0), V(82.0, 7.0 * up, -48.0), V(74.0, 11.0 * up, -24.0), K.along(top, 0.62)[0]], (2.0, 2.0), 7.0))          # a folded cloak
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.66, ((63.0, -68.0), (68.0, -88.0), (63.0, -116.0)), 9.0),):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (3.4, 1.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (4.2, 2.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "legs for standing about.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "an air bag, for looks.", grow=[("blade", "Fringe{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the undertaker.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "down, down the bill.", grow=[("thread", "Fore{k}", 0.2, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Marabou",
    "premise": "Two marabou storks, bill to bill, hunched in their cloaks.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Marabou storks (Leptoptilos crumenifer)", "kept": ["two tall hunched birds facing, huge wedge-shaped bills touching", "small bald heads drawn into high shoulders, a long pouch at each throat", "a folded cloak of wings and long bare legs"],
              "changed": ["the heart is between their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stand. Stand. Wait."},
}
