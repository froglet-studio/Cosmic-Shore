"""The Platybelodon: two shovel-jawed elephants, back to back.

THE REAL ANIMAL (Platybelodon grangeri): its lower jaw is as long as a door is wide and ends in two flat teeth set side by side like the blade of a spade. For fifty years every book had it dredging swamps. Then somebody looked at the wear on the teeth, and it is the wrong wear: it was stripping bark, and sawing through branches held down by its trunk. It was never a shovel. It was a scythe.
THE HYPERSEA'S: N = 2. Two heavy beasts standing with their tails to the heart, facing out, on four pillars each, a high domed head, a broad short trunk lying along the top of an enormous jaw, and the jaw running straight out to a wide flat blade.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): hold the branch. Saw.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 8.0), P(16.0, 18.0), P(32.0, 24.0), P(50.0, 24.0), P(63.0, 25.0), P(74.0, 31.0), P(86.0, 30.0), P(94.0, 21.0)], (3.0, 2.0), 5.0)          # a rump, a long back, a high domed head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -10.0), P(16.0, -17.0), P(32.0, -20.0), P(50.0, -19.0), P(64.0, -14.0), P(74.0, -6.0), P(84.0, 2.0), K.along(top, 0.985)[0]], (3.0, 2.0), 5.0)          # a round belly, a short throat
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.92)[0]] + [P(86.0 + 1.6 * math.cos(q * 2 * math.pi / 6), 18.0 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.2, normal=out))
    a = rib(f"Claw{k}", f"Hind{k}", [K.along(low, 0.92)[0], P(104.0, 4.0), P(122.0, -4.0), P(140.0, -10.0), P(150.0, -12.0)], (3.0, 1.8), 6.0, normal=out)          # the jaw, straight out
    b = rib(f"ClawIn{k}", f"Hind{k}", [K.along(low, 0.80)[0], P(96.0, -10.0), P(114.0, -17.0), P(134.0, -19.0), P(149.0, -14.0)], (3.0, 1.8), 6.0, normal=out)
    c = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(104.0, 20.0), P(117.0, 14.0), P(128.0, 6.0), P(133.0, -1.0)], (3.0, 1.8), 5.0, normal=out)          # a short broad trunk lying on it
    d = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(104.0, 11.0), P(114.0, 6.0), P(123.0, 0.0), P(131.0, -3.0)], (2.2, 1.6), 5.0, normal=out)
    limbs += [a, b, c, d]
    membranes += [K.web(a, b, 2), K.web(c, d, 2)]
    limbs.append(rib(f"Case{k}", f"Claw{k}", [K.along(a, 0.72)[0], V(136.0, 10.0, -11.0), V(150.0, 13.0, -13.0), V(152.0, 0.0, -13.0), V(150.0, -13.0, -13.0), V(136.0, -10.0, -11.0), K.along(a, 0.74)[0]], (2.8, 1.8), 5.0))          # the blade of the spade
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.80)[0], V(72.0, 9.0 * up, 24.0), V(62.0, 15.0 * up, 17.0), V(63.0, 14.0 * up, 5.0), V(72.0, 8.0 * up, 8.0), V(76.0, 4.0 * up, 16.0)], (2.8, 1.6), 5.0, sway=WALK))          # an ear
        for q, (t, r0) in enumerate(((0.19, 15.0), (0.70, 62.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 3.0 + 4.0 * up, 10.0 * up, -26.0), V(r0 + 4.0 * up, 11.0 * up, -42.0), V(r0 + 4.0 * up, 11.0 * up, -58.0), V(r0 + 7.0 + 4.0 * up, 11.0 * up, -60.0)], (8.0, 6.0), 7.0, sway=WALK))          # a pillar
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "saw.", grow=[("stream", "Case{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "not a shovel.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "bark, mostly.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hold the branch.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Platybelodon",
    "premise": "Two shovel-jawed elephants, back to back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 33.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Platybelodon (Platybelodon grangeri)", "kept": ["two heavy beasts standing on four pillars, tails to the heart, facing out", "a short broad trunk lying along an enormous lower jaw", "the jaw running straight out to a wide flat blade"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hold the branch. Saw."},
}
