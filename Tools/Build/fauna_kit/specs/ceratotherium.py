"""The Ceratotherium: two white rhinos, horn to horn, seeing who minds more.

THE REAL ANIMAL (Ceratotherium simum, the white rhinoceros): it is not white. It weighs what a lorry weighs and eats nothing but grass, cropped short, with a wide square lip. It sees badly and hears very well. Two bulls that meet at the edge of a territory walk up, put horn against horn, and stare. Then they both back off and wipe their horns on the ground. Then they do it again. It can go on for an hour and nobody is hurt. The horn is the same stuff as your fingernails.
THE HYPERSEA'S: N = 2. Two great heavy animals facing, long front horns touching, a second short horn behind each, ears up like cups, a hump at the shoulder, a barrel of a body on four thick legs.

PRISMS: 4 along the back of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): forward a step. Stare. Back a step.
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.6, -8.0), P(11.0, -15.0), P(18.0, -20.0), P(27.0, -18.0), P(38.0, -10.0), P(50.0, -3.0), P(64.0, -9.0), P(80.0, -8.0), P(94.0, -13.0), P(101.0, -26.0)], (1.8, 2.4), 4.4)          # a long horn, a brow, a hump, a back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.2, -9.0), P(6.6, -18.0), P(12.0, -25.0), P(9.0, -33.0), P(9.0, -43.0), P(17.0, -46.0), P(27.0, -43.0), P(38.0, -45.0), P(54.0, -51.0), P(74.0, -52.0), P(90.0, -46.0), K.along(top, 0.985)[0]], (1.8, 2.4), 4.4)          # the front of the horn, a square lip, a jaw, a barrel
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.58, 0.68, 0.78, 0.88), (0.5, 2.0, 4.8))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(25.0 - 1.8 * math.cos(q * 2 * math.pi / 6), -26.0 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Horn{k}", f"Fore{k}", [K.along(top, 0.235)[0], P(19.0, -13.0), P(18.0, -5.0), P(24.0, -13.0), K.along(top, 0.285)[0]], (2.4, 2.4), 3.0, normal=out))          # a second, shorter horn
    limbs.append(rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(107.0, -30.0), P(107.0, -44.0)], (1.6, 2.2), 5.0, sway=WALK))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.31)[0], V(31.0, 6.0 * up, -7.0), V(36.0, 7.0 * up, -4.0), K.along(top, 0.36)[0]], (2.2, 2.2), 3.6))          # an ear like a cup
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.30)[0], V(38.0, 9.0 * up, -24.0), V(56.0, 16.0 * up, -28.0), V(78.0, 16.0 * up, -29.0), V(94.0, 8.0 * up, -28.0), K.along(top, 0.97)[0]], (2.0, 2.0), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.60)[0], V(50.0, 9.0 * up, -62.0), V(49.0 - 5.0 * up, 9.0 * up, -84.0)], (4.4, 5.0), 6.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.86)[0], V(90.0, 9.0 * up, -62.0), V(90.0 + 5.0 * up, 9.0 * up, -84.0)], (4.4, 5.0), 6.0, sway=WALK)
        limbs += [fore, hind]
        for w, leg in (("Claw", fore), ("ClawB", hind)):          # a broad round foot
            e = K.along(leg, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, [e[0] - 7.0 * math.cos(a), e[1] - 7.0 * math.sin(a), e[2] - 1.0]], (4.4, 3.0), 4.0, normal=out))
        if i == 0:
            prisms += K.plates(fore, (0.50,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.5, 3.7))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Barb{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "what a lorry weighs, and it can run.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "horn against horn.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "eat grass. Be enormous.", grow=[("prop", "Hind{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "back a step. Wipe the horn on the ground.", grow=[("thread", "Prop{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Ceratotherium",
    "premise": "Two white rhinos, horn to horn, seeing who minds more.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "White rhinoceroses, a stand-off (Ceratotherium simum)", "kept": ["two heavy animals facing, long horns touching", "a second short horn behind each", "ears like cups and a hump at the shoulder", "four thick legs"],
              "changed": ["the heart is where the horns touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Forward a step. Stare. Back a step."},
}
