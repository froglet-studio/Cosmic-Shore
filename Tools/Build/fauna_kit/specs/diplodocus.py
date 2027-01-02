"""The Diplodocus: two of the longest animals there have ever been, being gentle.

THE REAL ANIMAL (Diplodocus, late Jurassic of North America): longer than two buses, and more than half of it neck and tail. The teeth were pegs at the front of the mouth, for combing leaves off a branch, and it grew a new set every month or so. The tail thinned down to a lash; people have worked out that the tip may have gone faster than sound. It walked with the tail off the ground. In all the thousands of footprints nobody has found the mark of a tail.
THE HYPERSEA'S: N = 2. Two long-necked giants with their small heads together, a barrel of a body each on four pillars, and a tail that goes on and on and ends in a whip.

PRISMS: 4 along the underside of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): the ground first, then the rest of it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 132.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -102.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
LASH = {"dir": [0, 1, 0], "amp": 16.0, "waves": 0.9, "pow": 2.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 3.6), P(13.0, 3.0), P(22.0, -7.0), P(36.0, -22.0), P(50.0, -31.0), P(66.0, -31.0), P(82.0, -35.0), P(98.0, -42.0), P(118.0, -44.0), P(140.0, -36.0)], (2.4, 1.0), 4.6, sway=LASH)          # a small head, a neck, a back, a tail that goes on and on
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -4.4), P(11.0, -5.0), P(18.0, -14.0), P(30.0, -31.0), P(41.0, -45.0), P(54.0, -55.0), P(70.0, -56.0), P(84.0, -51.0), P(100.0, -48.0), P(118.0, -47.0), K.along(top, 0.985)[0]], (2.4, 1.0), 4.6, sway=LASH)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.22, 0.33, 0.44, 0.60), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.05)[0]] + [P(9.0 - 1.6 * math.cos(q * 2 * math.pi / 6), -0.4 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.30)[0], V(48.0, 12.0 * up, -42.0), V(62.0, 16.0 * up, -44.0), V(78.0, 12.0 * up, -44.0), K.along(top, 0.68)[0]], (1.8, 1.8), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(47.0, 10.0 * up, -66.0), V(46.0 - 4.0 * up, 10.0 * up, -90.0)], (4.6, 4.6), 5.4, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.60)[0], V(80.0, 10.0 * up, -66.0), V(80.0 + 4.0 * up, 10.0 * up, -90.0)], (4.6, 4.6), 5.4, sway=WALK)
        limbs += [fore, hind]
        for w, leg in (("Claw", fore), ("ClawB", hind)):          # a round flat foot
            e = K.along(leg, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, [e[0] - 7.0 * math.cos(a), e[1] - 7.0 * math.sin(a), e[2] - 1.0]], (4.4, 2.6), 4.0, normal=out))
        if i == 0:
            prisms += K.plates(fore, (0.50,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.8, 3.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the tip of the tail, faster than sound.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "the lash.", grow=[("blade", "Fore{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the ground first, then the rest of it.", grow=[("prop", "Hind{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a branch, combed clean.", grow=[("thread", "Prop{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Diplodocus",
    "premise": "Two of the longest animals there have ever been, being gentle.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Diplodocus, a pair (late Jurassic)", "kept": ["two long-necked dinosaurs, small heads together", "a barrel of a body on four pillars", "a tail that ends in a whip"],
              "changed": ["the heart is where the heads touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 9.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "The ground first, then the rest of it."},
}
