"""The Equus: two horses, nose to nose, finding out who the other one is.

THE REAL ANIMAL (Equus caballus, the horse): two that meet put their noses together and breathe each other's breath. It takes a few seconds and it settles a great deal. Friends stand head to tail in summer and keep the flies off one another's faces. They scratch each other's necks at the place they cannot reach, and when they do the heart slows down. People have measured that.
THE HYPERSEA'S: N = 2. Two horses facing, noses touching, ears forward, necks arched, a mane falling down one side, four legs with the hooves planted, and a long full tail.

PRISMS: 4 along the underside of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): a breath out. A breath in. A stamp.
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

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
BLOW = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.5, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 4.0), P(15.0, 10.0), P(24.0, 17.0), P(31.0, 16.0), P(39.0, 5.0), P(48.0, -5.0), P(62.0, -8.0), P(76.0, -5.0), P(87.0, -12.0), P(90.0, -24.0)], (2.6, 2.0), 4.4)          # a long face, an arched neck, a back, a round croup
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -7.0), P(11.0, -5.6), P(19.0, -1.0), P(25.0, -2.0), P(28.0, -12.0), P(34.0, -25.0), P(50.0, -31.0), P(66.0, -29.0), P(79.0, -26.0), K.along(top, 0.985)[0]], (2.6, 2.0), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.36, 0.49, 0.62, 0.75), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.15)[0]] + [P(18.6 - 1.9 * math.cos(q * 2 * math.pi / 6), 7.4 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    mane = rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.235)[0], V(33.0, 6.0, 6.0), V(38.0, 8.0, -5.0), V(44.0, 7.0, -13.0), K.along(top, 0.44)[0]], (1.8, 1.4), 6.0, sway=BLOW)          # a mane falling down one side
    limbs.append(mane)
    plumes = [rib(f"Plume{k}_{i}", f"Fore{k}", [K.along(top, 0.90 + 0.05 * i)[0], P(*p1), P(*p2), P(*p3)], (2.4, 0.8), 5.0, sway=BLOW) for i, (p1, p2, p3) in enumerate((((99.0, -12.0), (106.0, -30.0), (103.0, -56.0)), ((96.0, -24.0), (98.0, -38.0), (97.0, -56.0))))]          # a long full tail
    limbs += plumes
    membranes += [K.web(plumes[0], plumes[1], 2)]
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.22)[0], V(24.0, 3.0 * up, 22.0), V(22.0, 4.0 * up, 26.0)], (2.8, 0.8), 3.6))          # an ear, pricked
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(44.0, 10.0 * up, -14.0), V(62.0, 12.0 * up, -18.0), V(80.0, 9.0 * up, -15.0), K.along(top, 0.97)[0]], (1.8, 1.8), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.52)[0], V(41.0, 6.0 * up, -46.0), V(41.0 - 4.0 * up, 6.0 * up, -66.0), V(36.0 - 4.0 * up, 6.0 * up, -71.0)], (3.8, 2.4), 5.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.97)[0], V(78.0, 6.0 * up, -39.0), V(87.0 + 3.0 * up, 6.0 * up, -52.0), V(83.0 + 3.0 * up, 6.0 * up, -67.0), V(78.0 + 3.0 * up, 6.0 * up, -71.0)], (4.2, 2.4), 5.0, sway=WALK)
        limbs += [fore, hind]
        if i == 0:
            prisms += K.plates(fore, (0.45,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (4.8, 3.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}"] + [f"{w}{{k}}_{i}" for w in ("Horn", "Flank") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a breath, and they are off.", grow=[("stream", "Plume{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "ears back. That was a warning.", grow=[("blade", "Stride{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "stamp.", grow=[("prop", "Stride{k}_0", 0.95, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "friends stand head to tail.", grow=[("thread", "Plume{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Equus",
    "premise": "Two horses, nose to nose, finding out who the other one is.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Horses, nose to nose (Equus caballus)", "kept": ["two horses facing, noses touching", "ears pricked, necks arched, a mane down one side", "four legs and a long full tail"],
              "changed": ["the heart is where the noses touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "A breath out. A breath in. A stamp."},
}
