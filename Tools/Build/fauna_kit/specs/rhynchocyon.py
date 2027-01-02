"""The Rhynchocyon: two elephant shrews, back to back.

THE REAL ANIMAL (Rhynchocyon cirnei): it is no shrew. Its nearest relations are the elephant, the sea cow and the aardvark, and whoever named it for its nose was right by accident. It keeps a set of trails through the leaves, and sweeps them clean each morning with its front feet, every twig, because when something comes it means to run, at a speed that makes it hard to see. It pairs for life. The two are hardly ever together.
THE HYPERSEA'S: N = 2. Two small hunched beasts standing with their tails to the heart, facing out, a high rump on long folded hind legs, a big eye, a round ear, a nose like a bent straw as long as the head again, and a thin tail trailing on the ground.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): sweep. Sniff. Not there any more.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 9.0), P(15.0, 20.0), P(28.0, 22.0), P(42.0, 19.0), P(55.0, 13.0), P(66.0, 14.0), P(77.0, 16.0), P(88.0, 11.0), P(98.0, 3.0)], (2.8, 1.8), 5.0)          # a high rump, a back running down to the shoulder, a long brow
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -9.0), P(17.0, -15.0), P(31.0, -17.0), P(46.0, -16.0), P(59.0, -13.0), P(70.0, -7.0), P(82.0, -5.0), P(92.0, -4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a belly, a throat, a chin
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(83.0 + 3.6 * math.cos(q * 2 * math.pi / 7), 5.6 + 3.6 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.4, normal=out))
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(108.0, -3.0), P(119.0, -8.0), P(130.0, -15.0), P(140.0, -24.0)], (2.4, 0.9), 5.0, normal=out)          # a nose like a bent straw
    b = rib(f"CrestIn{k}", f"Hind{k}", [K.along(low, 0.92)[0], P(106.0, -7.4), P(117.0, -12.0), P(128.4, -17.6), P(139.4, -24.6)], (2.0, 0.9), 5.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 2))
    limbs.append(rib(f"Wisp{k}", f"Hind{k}", [K.along(low, 0.10)[0], P(4.0, -22.0), P(4.0, -40.0), P(8.0, -56.0), P(20.0, -64.0), P(44.0, -66.0), P(66.0, -62.0)], (2.4, 0.7), 6.0, normal=out, sway=WAG))          # a thin tail, trailing
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.74)[0], V(63.0, 4.0 * up, 20.0), V(62.0, 6.0 * up, 26.0), V(67.0, 7.0 * up, 28.0), V(73.0, 6.0 * up, 26.0), V(75.0, 4.0 * up, 20.0), K.along(top, 0.80)[0]], (2.8, 1.8), 4.0, sway=WALK))          # a round ear
        limbs.append(rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.22)[0], V(33.0 + 3.0 * up, 9.0 * up, -9.0), V(39.0 + 3.0 * up, 10.0 * up, -22.0), V(24.0 + 3.0 * up, 10.0 * up, -34.0), V(27.0 + 3.0 * up, 10.0 * up, -45.0), V(40.0 + 3.0 * up, 11.0 * up, -46.0)], (4.4, 1.6), 5.0, sway=WALK))          # a long folded hind leg
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.62)[0], V(62.0 + 4.0 * up, 6.0 * up, -26.0), V(60.0 + 4.0 * up, 7.0 * up, -44.0), V(68.0 + 4.0 * up, 8.0 * up, -46.0)], (3.4, 1.4), 5.0, sway=WALK))          # a thin front leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]

K.stout_all(["Stride#_#", "Prop#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "not there any more.", grow=[("stream", "Prop{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "sweep.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "no shrew.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a cousin of the elephant.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Rhynchocyon",
    "premise": "Two elephant shrews, back to back.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 33.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant elephant shrews (Rhynchocyon cirnei)", "kept": ["two small hunched beasts standing, tails to the heart, facing out", "a high rump on long folded hind legs, a round ear, a big eye", "a nose like a bent straw as long as the head again"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sweep. Sniff. Not there any more."},
}
