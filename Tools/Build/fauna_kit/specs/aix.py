"""The Aix: two mandarin ducks, painted, on a pond with nobody about.

THE REAL ANIMAL (Aix galericulata, the mandarin duck): it nests in a hole in a tree, high up. The day after they hatch, the mother stands at the bottom and calls, and one after another the ducklings, who cannot fly, walk to the edge and jump. They bounce. In China and Japan a pair of them is given at weddings, because they stay together; they do, mostly for the season.
THE HYPERSEA'S: N = 2. Two small round ducks bill to bill, a long crest swept back from each brow, a ruff of whiskers on the cheeks, a pair of sails standing up out of each back, and the tail cocked.

PRISMS: 4 along the keel of each (8) + 1 at each tail (2) + 1 sting = 11.
MOTION (science): bob. Dip the bill. Bob. The sails stand up.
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

BOB = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 2.0), P(16.0, 10.0), P(26.0, 12.0), P(33.0, 4.0), P(34.0, -8.0), P(42.0, -15.0), P(58.0, -17.0), P(74.0, -16.0), P(88.0, -11.0), P(98.0, -6.0)], (2.6, 1.8), 4.4, sway=BOB)          # a bill, a round crown, a neck, a back, a cocked tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -2.0), P(17.0, -4.0), P(19.0, -13.0), P(16.0, -26.0), P(22.0, -39.0), P(38.0, -46.0), P(58.0, -44.0), P(76.0, -33.0), P(90.0, -18.0), K.along(top, 0.985)[0]], (2.6, 1.8), 4.4, sway=BOB)          # a breast, a keel on the water
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.38, 0.50, 0.62, 0.74), (0.5, 1.9, 4.6))
    prisms += K.plates(top, (0.88,), (0.5, 1.7, 4.2))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.15)[0]] + [P(21.0 - 2.2 * math.cos(q * 2 * math.pi / 6), 4.6 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    crest = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.21)[0], P(36.0, 10.0), P(44.0, 2.0), P(47.0, -7.0)], (2.4, 1.0), 4.6)          # a long crest swept back
    limbs.append(crest)
    nape = rib(f"Tuft{k}", f"Fore{k}", [K.along(top, 0.29)[0], P(39.0, 0.0), P(43.0, -4.0), P(46.0, -8.0)], (1.6, 1.0), 4.6)
    limbs.append(nape)
    membranes.append(K.web(crest, nape, 2))
    for i, up in enumerate((1.0, -1.0)):
        one = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.54)[0], V(58.0, 9.0 * up, -6.0), V(60.0, 11.0 * up, 6.0), V(68.0, 11.0 * up, 17.0)], (2.4, 1.4), 4.6)          # a sail standing up out of the back
        two = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.68)[0], V(75.0, 9.0 * up, -7.0), V(75.0, 11.0 * up, 6.0), V(69.0, 11.0 * up, 17.0)], (2.0, 1.2), 4.6)
        limbs += [one, two]
        membranes.append(K.web(one, two, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.36)[0], V(38.0, 11.0 * up, -26.0), V(56.0, 14.0 * up, -31.0), V(76.0, 8.0 * up, -24.0), K.along(top, 0.95)[0]], (1.8, 1.8), 7.0, sway=BOB))
        limbs.append(rib(f"Fringe{k}_{i}", f"Hind{k}", [K.along(low, 0.13)[0], V(27.0, 7.0 * up, -7.0), V(33.0, 8.0 * up, -17.0)], (3.2, 0.8), 4.6))          # a ruff of whiskers
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Tuft{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Flank", "Fringe") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "jump. They bounce.", grow=[("stream", "Sail{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "both sails up.", grow=[("blade", "Sail{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hole in a tree, high up.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "they stay together, mostly for the season.", grow=[("thread", "Crest{k}", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Aix",
    "premise": "Two mandarin ducks, painted, on a pond with nobody about.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mandarin ducks (Aix galericulata)", "kept": ["two small round ducks bill to bill", "a long crest swept back", "a pair of sails standing up out of each back"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Bob. Dip the bill. Bob. The sails stand up."},
}
