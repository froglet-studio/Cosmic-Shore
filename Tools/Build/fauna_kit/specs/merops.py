"""The Merops: two bee-eaters on a wire, passing a present.

THE REAL ANIMAL (Merops apiaster, the European bee-eater): it catches a bee in the air, carries it back to the branch, and wipes the bee's tail along the wood until the sting is out. It eats about two hundred and fifty a day. A male who hopes for something brings the bee to her instead, and keeps bringing them. They nest at the end of a tunnel in a sand bank as long as a man, dug with that thin curved beak, and the young who fail at nesting come home and help their parents.
THE HYPERSEA'S: N = 2. Two slim upright birds with long thin down-curved bills meeting at the tips, a dark mask through the eye, a sleek breast, folded pointed wings, and two long feathers standing out past the end of the tail.

PRISMS: 4 down the breast of each (8) + 1 on one wing of each (2) + 1 sting = 11.
MOTION (science): offer. Offer again.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

PREEN = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 7.0), P(24.0, 11.0), P(31.0, 17.0), P(40.0, 18.0), P(48.0, 11.0), P(53.0, -2.0), P(61.0, -20.0), P(69.0, -42.0), P(76.0, -66.0), P(81.0, -90.0)], (2.0, 2.0), 4.4)          # a long down-curved bill, a round crown, a straight back, a tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, 4.4), P(25.0, 6.6), P(31.0, 2.0), P(33.0, -10.0), P(37.0, -26.0), P(46.0, -42.0), P(58.0, -54.0), P(67.0, -68.0), P(73.0, -90.0)], (2.0, 2.0), 4.4)          # a throat, a sleek breast, the other side of the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.44, 0.54, 0.64, 0.76), (0.5, 1.8, 4.4))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.22)[0]] + [P(35.0 - 1.8 * math.cos(q * 2 * math.pi / 6), 10.0 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    for j, w in enumerate(("Band", "BandB")):          # a dark mask through the eye
        limbs.append(rib(f"{w}{k}", f"Hind{k}", [K.along(low, 0.19)[0], P(33.0, (13.0, 6.6)[j]), P(40.0, (12.0, 6.4)[j]), P(47.0, 5.0)], (1.8, 1.4), 4.0, normal=out))
    limbs.append(rib(f"Fringe{k}", f"Hind{k}", [K.along(low, 0.32)[0], P(39.0, -5.0), K.along(top, 0.52)[0]], (1.8, 1.8), 5.0, normal=out))          # the edge of a yellow throat
    for i, up in enumerate((1.0, -1.0)):
        wing = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(47.0, 8.0 * up, -14.0), V(52.0, 9.0 * up, -34.0), V(63.0, 6.0 * up, -56.0), V(74.0, 3.0 * up, -76.0)], (2.4, 1.2), 5.0, sway=PREEN)          # a folded pointed wing
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.56)[0], V(59.0, 8.0 * up, -20.0), V(66.0, 7.0 * up, -44.0), V(73.6, 3.4 * up, -73.0)], (1.8, 1.2), 6.0, sway=PREEN)
        limbs += [wing, hem]
        membranes.append(K.web(wing, hem, 2))
        limbs.append(rib(f"Plume{k}_{i}", f"Fore{k}", [K.along(top, 0.97)[0], V(81.0, 1.2 * up, -102.0), V(84.0, 2.0 * up, -122.0)], (2.4, 0.6), 6.0, sway=PREEN))          # two long feathers past the tail
        foot = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.66)[0], V(44.0, 4.0 * up, -54.0), V(36.0, 5.0 * up, -58.0), V(33.0, 5.0 * up, -63.0)], (2.4, 1.6), 4.0)          # small feet round nothing
        limbs.append(foot)
        if i == 0:
            prisms += K.plates(wing, (0.50,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Band{k}", "BandB{k}", "Fringe{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Prop", "Plume") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "caught on the wing.", grow=[("stream", "Sail{k}_0", 0.8, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "wipe the sting off first.", grow=[("blade", "Sail{k}_0", 0.8, (1.0, 0.0, -0.3), 6.0)], thorns=["Plume{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "two hundred and fifty bees a day.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a tunnel as long as a man.", grow=[("thread", "Fore{k}", 0.8, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Merops",
    "premise": "Two bee-eaters on a wire, passing a present.",
    "role": "predator",
    "symmetry": N,
    "lead": 32.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "European bee-eaters (Merops apiaster)", "kept": ["two slim upright birds, long down-curved bills meeting at the tips", "a dark mask through the eye", "two long feathers past the end of the tail"],
              "changed": ["the heart is the present between the bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Offer. Offer again."},
}
