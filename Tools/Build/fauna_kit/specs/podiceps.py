"""The Podiceps: two grebes, up on the water, giving each other weed.

THE REAL ANIMAL (Podiceps cristatus, the great crested grebe): first they shake their heads at one another for a while. Then both of them dive and are gone a long time, and each comes up with a beard of wet weed. They swim straight at each other, fast, and just before they meet they stand up, breast to breast, right out of the water, treading it, and turn their heads from side to side so that the weed swings. Then they sit down again and look the other way.
THE HYPERSEA'S: N = 2. Two slender birds standing up face to face, bills touching, each with a small tuft laid back, a bent neck, folded wings, lobed feet set far back, and a beard of weed hanging where they meet.

PRISMS: 4 down each back (8) + 1 on each foot (2) + 1 sting = 11.
MOTION (science): they sway together. The weed swings a beat late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

FLAP = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.2, "pow": 1.4}
WEED = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.6, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    back = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 2.0), P(18.0, 7.6), P(26.0, 7.6), P(31.0, 0.0), P(31.0, -16.0), P(35.0, -30.0), P(47.0, -54.0), P(45.0, -80.0), P(39.0, -98.0), P(44.0, -110.0)], (2.6, 2.0), 4.4)          # a thin bill, a crown, a bent neck, a smooth back, a stub of a tail
    limbs.append(back)
    prisms += K.plates(back, (0.40, 0.52, 0.64, 0.76), (0.5, 1.9, 4.6))
    front = rib(f"Hind{k}", None, [P(1.8, -1.6), P(13.0, -1.8), P(21.0, -4.4), P(25.0, -10.0), P(23.0, -22.0), P(14.0, -42.0), P(9.0, -64.0), P(13.0, -86.0), P(24.0, -101.0), K.along(back, 0.95)[0]], (2.6, 2.0), 4.4)          # a throat, a long pale breast
    limbs.append(front)
    membranes.append(K.web(back, front, 2))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(back, 0.14)[0]] + [P(21.6 - 2.1 * math.cos(q * 2 * math.pi / 6), 1.0 + 2.1 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(back, 0.20)[0], P(34.0, 4.0), P(38.0, 3.0)], (2.4, 0.6), 4.0, normal=out))          # a small tuft, laid back
    limbs.append(rib(f"Gill{k}", f"Fore{k}", [K.along(back, 0.215)[0], P(28.0, -5.0), P(23.0, -13.0), K.along(front, 0.22)[0]], (3.0, 1.4), 3.6, normal=out))          # a ruff round the cheek
    for i, (r1, up, z1) in enumerate(((5.0, 6.0, -26.0), (3.0, -6.0, -34.0))):          # a beard of wet weed
        limbs.append(rib(f"Weed{k}_{i}", None, [P(1.8, -1.6), V(r1 + 2.0, up, 0.4 * z1), V(r1, 0.6 * up, z1)], (1.8, 0.8), 6.0, sway=WEED))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(back, 0.34)[0], V(28.0, 12.0 * up, -32.0), V(28.0, 16.0 * up, -58.0), V(28.0, 12.0 * up, -84.0), K.along(back, 0.95)[0]], (1.8, 1.8), 8.0))
        lead = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(back, 0.37)[0], V(33.0, 13.0 * up, -34.0), V(27.0, 17.0 * up, -52.0), V(34.0, 13.0 * up, -82.0)], (2.4, 1.2), 5.0, sway=FLAP)          # a folded wing
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(back, 0.42)[0], V(41.0, 13.0 * up, -44.0), V(42.0, 16.0 * up, -62.0), V(38.0, 12.0 * up, -86.0)], (1.8, 1.0), 6.0, sway=FLAP)
        limbs += [lead, hem]
        membranes.append(K.web(lead, hem, 2))
    foot = rib(f"Stride{k}", f"Hind{k}", [K.along(front, 0.88)[0], P(23.0, -109.0), P(9.0, -111.0)], (4.4, 2.2), 4.0)          # a short broad foot
    limbs.append(foot)
    prisms += K.plates(foot, (0.55,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Gill{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Hem", "Weed") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up, breast to breast, right out of the water.", grow=[("stream", "Crest{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "shake your head. Shake it again.", grow=[("blade", "Crest{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "I went down a long way for this.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sit down and look the other way.", grow=[("thread", "Sail{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Podiceps",
    "premise": "Two of them, up on the water, giving each other weed.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Great crested grebes, the weed dance (Podiceps cristatus)", "kept": ["two slender birds upright, breast to breast, bills touching", "a small tuft laid back on the crown", "lobed feet set far back", "a beard of weed where they meet"],
              "changed": ["the heart is where the bills touch", "a sting between their feet"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Sway together. The weed swings a beat late."},
}
