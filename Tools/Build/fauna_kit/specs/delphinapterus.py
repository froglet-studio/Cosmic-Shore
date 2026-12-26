"""The Delphinapterus: two white whales, blowing rings at each other.

THE REAL ANIMAL (Delphinapterus leucas, the beluga): the sailors called it the sea canary, because you can hear it through the hull: whistles, clicks, bells, creaking doors. The soft bump on its brow changes shape as it sings. Unlike nearly every other whale it can turn its head and nod. It has no fin on its back, so that it can swim along right under the ice. One in California learned to make a noise so like people talking that a diver came up and asked who had told him to get out of the water.
THE HYPERSEA'S: N = 2. Two stout smooth whales nose to nose, each with a great round bulb of a brow over a short beak, a smiling mouth, a neck, a back with a low ridge and no fin, short paddle flippers turned up at the tips, and broad flukes with curved edges.

PRISMS: 4 along the underside of each (8) + 1 on one flipper of each (2) + 1 sting = 11.
MOTION (science): nod. Nod. Sing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 130.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

SWIM = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 0.6), P(6.6, 7.0), P(10.0, 13.0), P(17.0, 15.6), P(24.0, 12.0), P(29.0, 7.6), P(38.0, 11.0), P(52.0, 13.0), P(68.0, 9.0), P(84.0, -1.0), P(98.0, -10.0), P(106.0, -13.0)], (2.8, 1.8), 4.4, sway=SWIM)          # a short beak, a round bulb of a brow, a neck, a smooth back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -5.4), P(18.0, -8.0), P(27.0, -10.0), P(36.0, -19.0), P(50.0, -27.0), P(66.0, -27.0), P(82.0, -21.0), P(97.0, -16.0), K.along(top, 0.985)[0]], (2.8, 1.8), 4.4, sway=SWIM)          # a chin, a throat, a stout belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.34, 0.46, 0.58, 0.70), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.20)[0]] + [P(20.6 - 1.4 * math.cos(q * 2 * math.pi / 6), 1.6 + 1.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Jaw{k}", f"Fore{k}", [K.along(top, 0.05)[0], P(9.0, -1.6), P(14.0, -2.4), P(18.0, -0.6)], (2.0, 1.4), 3.6, normal=out))          # a smile
    limbs.append(rib(f"Band{k}", f"Fore{k}", [K.along(top, 0.08)[0], P(12.0, 1.6), P(20.0, 5.6), K.along(top, 0.27)[0]], (1.8, 1.8), 4.0, normal=out))          # where the bulb sits on the beak
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.55)[0], P(62.0, 13.6), P(74.0, 8.6), K.along(top, 0.78)[0]], (1.8, 1.4), 5.0))          # a low ridge where a fin would be
    for i, up in enumerate((1.0, -1.0)):
        for j, zz in enumerate((3.0, -12.0)):
            limbs.append(rib(f"{('Flank', 'FlankB')[j]}{k}_{i}", f"Fore{k}", [K.along(top, 0.16)[0], V(20.0, 8.0 * up, zz * 0.4 + 2.0), V(40.0, 13.0 * up, zz), V(62.0, 13.0 * up, zz - 1.0), V(84.0, 6.0 * up, -9.0), K.along(top, 0.97)[0]], (1.8, 1.8), 7.0))
        fin = rib(f"Sail{k}_{i}", f"Hind{k}", [K.along(low, 0.34)[0], V(39.0, 15.0 * up, -26.0), V(46.0, 23.0 * up, -34.0), V(54.0, 27.0 * up, -34.0)], (2.8, 1.6), 4.4, sway=SWIM)
        hem = rib(f"Hem{k}_{i}", f"Hind{k}", [K.along(low, 0.42)[0], V(48.0, 14.0 * up, -26.0), V(54.0, 21.0 * up, -31.0), V(54.6, 26.6 * up, -33.6)], (1.8, 1.4), 5.0, sway=SWIM)          # a short paddle
        limbs += [fin, hem]
        membranes.append(K.web(fin, hem, 2))
        one = rib(f"Fluke{k}_{i}", f"Fore{k}", [K.along(top, 0.96)[0], V(108.0, 10.0 * up, -13.0), V(116.0, 20.0 * up, -14.0), V(126.0, 25.0 * up, -15.0)], (2.6, 1.2), 4.4, sway=SWIM)
        two = rib(f"Wake{k}_{i}", f"Fore{k}", [K.along(top, 0.985)[0], V(117.0, 4.0 * up, -13.0), V(126.0, 13.0 * up, -14.0), V(126.4, 24.6 * up, -15.0)], (1.8, 1.2), 5.0, sway=SWIM)          # a rounded trailing edge
        limbs += [one, two]
        membranes.append(K.web(one, two, 2))
        if i == 0:
            prisms += K.plates(fin, (0.55,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Jaw{k}", "Band{k}", "Crest{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "FlankB", "Hem", "Wake") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "right along under the ice.", grow=[("stream", "Sail{k}_0", 0.8, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "you can hear it through the hull.", grow=[("blade", "Sail{k}_0", 0.8, (1.0, 0.0, -0.3), 6.0)], thorns=["Fluke{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "fat, white, and warm.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a ring of breath, and another.", grow=[("thread", "Fluke{k}_0", 0.8, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Delphinapterus",
    "premise": "Two white whales, blowing rings at each other.",
    "role": "predator",
    "symmetry": N,
    "lead": 32.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Belugas (Delphinapterus leucas)", "kept": ["two stout smooth whales nose to nose, a round bulb of a brow on each", "a low ridge and no fin on the back", "short paddles and broad curved flukes"],
              "changed": ["the heart is where the beaks touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Nod. Nod. Sing."},
}
