"""The Japonensis: two cranes, dancing, for no reason that anybody has been able to give.

THE REAL ANIMAL (Grus japonensis, the red-crowned crane): in the snow of Hokkaido they bow to each other, leap with the wings half open, throw a twig in the air and catch it, and bow again. The young do it before they have anybody to do it for. Old pairs that have been together twenty years still do it. If one starts, the whole field starts.
THE HYPERSEA'S: N = 2. Two cranes face to face with their long bills touching, necks bent like hooks, wings thrown up behind them with the feathers spread, a drooping bustle, and long thin legs, one of them lifted.

PRISMS: 2 on each neck (4) + 2 under each body (4) + 1 on each long leg (2) + 1 sting = 11.
MOTION (science): bow, leap, bow. The wings open at the top of it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

LIFT = {"dir": [0, 0, 1], "amp": 12.0, "waves": 0.2, "pow": 1.4}
STEP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    neck = rib(f"Fore{k}", None, [P(1.8, -1.6), P(18.0, 1.0), P(22.0, 5.4), P(28.0, 5.6), P(32.0, 0.0), P(32.0, -14.0), P(27.0, -28.0), P(27.0, -36.0), P(36.0, -42.0), P(52.0, -44.0), P(68.0, -50.0), P(78.0, -58.0)], (2.4, 1.8), 4.4)          # a long bill, a crown, a hook of a neck, a back
    limbs.append(neck)
    prisms += K.plates(neck, (0.36, 0.47), (0.5, 1.8, 4.4))
    keel = rib(f"Hind{k}", None, [P(1.8, -1.6), P(18.0, -1.8), P(24.0, -3.6), P(27.4, -7.0), P(27.0, -15.0), P(22.0, -28.0), P(19.0, -40.0), P(23.0, -54.0), P(36.0, -65.0), P(54.0, -68.0), P(70.0, -64.0), K.along(neck, 0.985)[0]], (2.4, 1.8), 4.4)
    limbs.append(keel)
    membranes.append(K.web(neck, keel, 2))
    prisms += K.plates(keel, (0.62, 0.76), (0.5, 1.8, 4.4))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(neck, 0.13)[0]] + [P(25.0 - 2.1 * math.cos(q * 2 * math.pi / 6), 1.6 + 2.1 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    plumes = [rib(f"Plume{k}_{i}", f"Fore{k}", [K.along(neck, 0.97 - 0.09 * i)[0], P(*p1), P(*p2)], (2.2, 0.8), 8.0) for i, (p1, p2) in enumerate((((87.0, -64.0), (92.0, -82.0)), ((76.0, -70.0), (76.0, -88.0))))]          # a drooping bustle
    limbs += plumes
    membranes += [K.web(plumes[0], plumes[1], 2)]
    for i, (r1, up, z1) in enumerate(((30.0, 4.0, -118.0), (44.0, -4.0, -92.0))):          # long thin legs, one lifted
        w = f"{'Stride' if i == 0 else 'Prop'}{k}"
        pts = [K.along(keel, 0.80 if i == 0 else 0.86)[0], V(44.0, up, -92.0), V(38.0, up, -128.0)] if i == 0 else [K.along(keel, 0.86)[0], V(30.0, up, -86.0), V(44.0, up, -106.0)]
        leg = rib(w, f"Hind{k}", pts, (3.0, 2.0), 7.0, sway=STEP)
        limbs.append(leg)
        if i == 0:
            prisms += K.plates(leg, (0.55,), (0.5, 1.7, 4.2))
        e = K.along(leg, 0.98)[0]
        for j, (dr, dz) in enumerate(((-11.0, -3.0), (8.0, -4.0))[:2 - i]):
            limbs.append(rib(f"{'Claw' if i == 0 else 'Barb'}{k}_{j}", w, [e, [e[0] + dr * math.cos(a), e[1] + dr * math.sin(a), e[2] + dz]], (2.0, 1.0), 5.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):          # wings thrown up, the feathers spread
        e = K.along(neck, 0.72)[0]
        arm = rib(f"Sail{k}_{i}", f"Fore{k}", [e, V(44.0, 12.0 * up, -26.0), V(60.0, 17.0 * up, -10.0), V(80.0, 19.0 * up, 2.0)], (2.8, 1.4), 7.0, sway=LIFT)
        limbs.append(arm)
        quills = [arm]
        for j, (t, r1, z1) in enumerate(((0.66, 92.0, -10.0), (0.38, 92.0, -28.0), (0.10, 78.0, -44.0))):
            quills.append(rib(f"Hem{k}_{i}_{j}", f"Sail{k}_{i}", [K.along(arm, t)[0], V(r1, (17.0 - 2.6 * j) * up, z1)], (1.7, 0.8), 11.0, sway=LIFT))
        limbs += quills[1:]
        membranes += [K.web(quills[j], quills[j + 1], 2) for j in range(1, 3)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Plume{{k}}_{i}" for i in range(2)] + [f"Hem{{k}}_{i}_{j}" for i in range(2) for j in range(3)] + ["Claw{k}_0", "Claw{k}_1", "Barb{k}_0"]
FORMS = {
    "Time": K.form(limbs, N, "one of them starts, and the whole field starts.", grow=[("stream", "Sail{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "leap, with both wings open.", grow=[("blade", "Sail{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "bow.", grow=[("prop", "Hind{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "twenty years, and they still do it.", grow=[("thread", "Sail{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Japonensis",
    "premise": "Two cranes dancing, for no reason anybody has been able to give.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red-crowned cranes, dancing (Grus japonensis)", "kept": ["two long-legged birds face to face, bills touching", "necks bent like hooks", "wings thrown up with the feathers spread"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Bow, leap, bow. The wings open at the top of it."},
}
