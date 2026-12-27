"""The Hydrochoerus: two capybaras, nose to nose.

THE REAL ANIMAL (Hydrochoerus hydrochaeris): the largest rodent there is, a guinea pig the weight of a grown person. It lives beside rivers in South America, sleeps in the mud, and can stay under for five minutes with its eyes, ears and nose all along the top of its head. Everything sits on it: birds, monkeys, turtles, other capybaras. It does not appear to mind. The Church once ruled that it was a fish, so that it could be eaten in Lent.
THE HYPERSEA'S: N = 2. Two great barrels facing, tall blunt square muzzles touching at the heart, tiny round ears far back on a long flat head, no neck to speak of, a round rump with no tail, and four thin short legs.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): sit. Chew. Sit.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, -0.4), P(14.0, 0.4), P(24.0, 2.6), P(33.0, 3.6), P(40.0, -2.0), P(48.0, -6.0), P(60.0, -6.0), P(74.0, -7.0), P(86.0, -13.0), P(94.0, -23.0), P(96.0, -34.0)], (2.4, 2.4), 4.8)          # the top of the nose, a long flat head, a barrel, a round rump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.6, -6.0), P(6.4, -18.0), P(10.0, -23.0), P(18.0, -23.0), P(27.0, -24.0), P(33.0, -29.0), P(39.0, -40.0), P(50.0, -47.0), P(64.0, -49.0), P(78.0, -47.0), P(90.0, -42.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a tall blunt muzzle, a jaw, a barrel of a belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.56, 0.66, 0.76, 0.86), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.42,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.235)[0]] + [P(24.0 - 1.5 * math.cos(q * 2 * math.pi / 6), -3.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.335)[0], V(32.0, 5.0 * up, 8.0), V(36.0, 6.6 * up, 9.0), V(38.0, 6.0 * up, 4.0), V(37.0, 5.0 * up, 1.0)], (2.4, 1.6), 3.2))          # a tiny round ear
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.47)[0], V(49.0, 10.0 * up, -15.0), V(58.0, 15.0 * up, -25.0), V(69.0, 16.5 * up, -29.0), V(81.0, 13.0 * up, -26.0), V(90.0, 8.0 * up, -21.0), K.along(top, 0.92)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 47.0), ("Stride", "ClawB", 0.77, 82.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 1.0, 8.0 * up, -57.0), V(r0 + 1.0 - s, 8.6 * up, -68.0)], (3.8, 2.4), 4.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -70.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (4.8, 3.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "sit.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "teeth that never stop growing.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "something is always sitting on it.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "only the top of the head shows.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Hydrochoerus",
    "premise": "Two capybaras, nose to nose, in no hurry at all.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Capybaras (Hydrochoerus hydrochaeris)", "kept": ["two great barrels facing, tall blunt square muzzles touching", "tiny round ears far back on a long flat head", "a round rump with no tail, four thin short legs"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 9.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Sit. Chew. Sit."},
}
