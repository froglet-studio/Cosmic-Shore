"""The Quetzalcoatlus: two giants of the air standing on the ground, bill to bill.

THE REAL ANIMAL (Quetzalcoatlus northropi): the largest thing that ever flew, ten metres or more from tip to tip, and on the ground as tall as a giraffe. It walked on the knuckles of its folded wings, the long fourth finger laid back along its sides like a furled umbrella, stalking the plains of Texas and picking up small dinosaurs as a stork picks up frogs. To take off it seems to have vaulted, like a pole jumper, off its arms.
THE HYPERSEA'S: N = 2. Two gaunt walkers facing, huge pointed toothless bills touching at the heart, a crest at the back of the skull, a very long stiff neck, a small furry body slung high between the shoulders, tall forelimbs with the wing finger folded up and back, and long thin hind legs.

PRISMS: 4 along the neck and back of each (8) + 1 on one wing of each (2) + 1 sting = 11.
MOTION (science): stalk. Stoop. Swallow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -98.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
FURL = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.3, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(14.0, 7.0), P(28.0, 17.0), P(38.0, 24.0), P(47.0, 25.0), P(52.0, 16.0), P(56.0, 0.0), P(61.0, -18.0), P(69.0, -28.0), P(82.0, -35.0), P(93.0, -46.0)], (2.4, 2.2), 4.6)          # a huge straight bill, a skull, a long stiff neck, a short back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(15.0, 2.4), P(29.0, 9.0), P(39.0, 13.0), P(44.0, 11.0), P(47.0, -2.0), P(51.0, -20.0), P(57.0, -36.0), P(68.0, -48.0), P(82.0, -52.0), K.along(top, 0.985)[0]], (2.4, 2.2), 4.6)          # the lower bill, a throat, a small deep body
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.60, 0.69, 0.80, 0.90), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.33)[0]] + [P(39.0 - 1.6 * math.cos(q * 2 * math.pi / 6), 19.0 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.28)[0], P(42.0, 28.5), P(54.0, 29.0), P(60.0, 24.0), K.along(top, 0.43)[0]], (2.6, 1.8), 4.0, normal=out))          # the crest
    for i, up in enumerate((1.0, -1.0)):
        s = 7.0 * up
        arm = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.70)[0], V(66.0, 12.0 * up, -36.0), V(69.0 - s * 0.5, 15.0 * up, -56.0), V(60.0 - s, 13.0 * up, -92.0)], (4.4, 3.0), 5.4, sway=WALK)          # a tall forelimb, down to the knuckles
        limbs.append(arm)
        w = K.along(arm, 0.95)[0]
        finger = rib(f"Sail{k}_{i}", arm["name"], [w, V(72.0 - s * 0.5, 17.0 * up, -66.0), V(88.0, 17.0 * up, -34.0), V(103.0, 12.0 * up, -10.0)], (3.6, 1.0), 6.0, sway=FURL)          # the wing finger, folded up and back
        hem = rib(f"Hem{k}_{i}", arm["name"], [w, V(80.0 - s * 0.5, 14.0 * up, -66.0), V(95.0, 14.0 * up, -40.0), V(103.0, 11.6 * up, -14.0)], (2.0, 0.8), 7.0, sway=FURL)
        limbs += [finger, hem]
        membranes.append(K.web(finger, hem, 2))
        limbs.append(rib(f"Claw{k}_{i}", arm["name"], [K.along(arm, 0.985)[0], V(51.0 - s, 13.0 * up, -94.0)], (2.4, 1.2), 4.0))
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.90)[0], V(90.0 + s * 0.6, 7.0 * up, -62.0), V(84.0 + s, 7.0 * up, -92.0)], (3.0, 1.8), 5.4, sway=WALK)          # a long thin hind leg
        limbs.append(leg)
        limbs.append(rib(f"ClawB{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(74.0 + s, 7.0 * up, -94.0)], (2.4, 1.2), 4.0))
        if i == 0:
            prisms += K.plates(finger, (0.60,), (0.5, 1.7, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Claw", "ClawB") for i in range(2)]

K.stout_all(["Stride#_#", "Prop#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "vault, like a pole jumper.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "stoop.", grow=[("blade", "Prop{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as tall as a giraffe.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "ten metres, unfurled.", grow=[("thread", "Sail{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Quetzalcoatlus",
    "premise": "Two giant pterosaurs standing on their folded wings, bill to bill.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Quetzalcoatlus (Quetzalcoatlus northropi)", "kept": ["two gaunt walkers facing, huge pointed bills touching", "a crest, a very long stiff neck, a small body slung high", "tall forelimbs with the wing finger folded up and back"],
              "changed": ["the heart is where the bill tips touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stalk. Stoop. Swallow."},
}
