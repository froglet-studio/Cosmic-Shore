"""The Helostoma: two fish, lip to lip, neither of them giving way.

THE REAL ANIMAL (Helostoma temminckii, the kissing gourami): it is not a kiss. The lips are thick and turn outward and are lined with little teeth for scraping algae off stones. Two of them that cannot agree put lip to lip and push, and push, until one is tired and swims away. People have kept them in pairs for a hundred years for the sweetness of it.
THE HYPERSEA'S: N = 2. Two deep flat fish, nose to nose, with thick lips, a long low fin above and another below, a fan of a tail each, and the heart exactly where they touch.

PRISMS: 4 along the lower edge of each (8) + 1 on each tail (2) + 1 sting = 11.
MOTION (science): one pushes, the other pushes back. The tails do the work.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -98.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

PUSH = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.5, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(2.4, 5.4), P(6.6, 6.4), P(9.0, 3.6), P(18.0, 11.0), P(36.0, 18.0), P(54.0, 17.0), P(70.0, 8.0), P(80.0, 3.0), P(86.0, 2.0)], (2.6, 2.2), 4.4, sway=PUSH)          # a thick lip, a brow, a deep back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(2.4, -8.6), P(6.6, -9.6), P(9.0, -7.0), P(18.0, -15.0), P(36.0, -23.0), P(54.0, -21.0), P(70.0, -12.0), P(80.0, -6.6), P(86.0, -5.6)], (2.6, 2.2), 4.4, sway=PUSH)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.45, 0.60, 0.75), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.24)[0]] + [P(18.5 - 3.8 * math.cos(q * 2 * math.pi / 7), 2.0 + 3.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.8, 2.8), 2.4, normal=out))
    limbs.append(rib(f"Gill{k}", f"Fore{k}", [K.along(top, 0.38)[0], P(33.0, 6.0), P(33.0, -9.0), K.along(low, 0.38)[0]], (1.6, 1.6), 5.0, normal=out))
    for w, base, s, h0, h1 in (("Sail", top, 1.0, 6.0, 11.0), ("Keel", low, -1.0, 6.0, 11.0)):          # a long low fin above, and one below
        e0, e1 = K.along(base, 0.36)[0], K.along(base, 0.88)[0]
        fin = rib(f"{w}{k}", f"{'Fore' if s > 0 else 'Hind'}{k}", [e0, P(40.0, -2.4 + s * (20.4 + h0)), P(56.0, -2.4 + s * (19.4 + h0 + 1.0)), P(70.0, -2.4 + s * (11.0 + h1)), P(79.0, -2.4 + s * (6.0 + h0)), e1], (1.8, 1.4), 5.0, sway=PUSH)
        limbs.append(fin)
        membranes.append(K.web(fin, base, 2))
    for i, up in enumerate((8.0, -8.0)):          # full in the body, both sides
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.10)[0], V(22.0, up * 0.7, -2.0), V(42.0, up, -3.0), V(62.0, up * 0.7, -2.4), K.along(top, 0.985)[0]], (1.8, 1.8), 7.0, sway=PUSH))
    fan = []
    for i, (r1, z1) in enumerate(((104.0, 16.0), (103.0, 5.0), (103.0, -9.0), (104.0, -20.0))):          # a fan of a tail
        host, w = (top, "Fore") if i < 2 else (low, "Hind")
        fan.append(rib(f"Fluke{k}_{i}", f"{w}{k}", [K.along(host, 0.975)[0], P(94.0, 0.5 * (z1 - 1.8)), P(r1, z1)], (2.0, 1.2), 4.4, sway=PUSH))
    limbs += fan
    membranes += [K.web(fan[i], fan[i + 1], 2) for i in range(3)]
    prisms += K.plates(fan[3], (0.5,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Gill{k}", "Sail{k}", "Keel{k}"] + [f"Flank{{k}}_{i}" for i in range(2)] + [f"Fluke{{k}}_{i}" for i in (1, 2)]
FORMS = {
    "Time": K.form(limbs, N, "push.", grow=[("stream", "Fluke{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "push back. There are teeth in it.", grow=[("blade", "Fluke{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Fluke{k}_3"], bare=SKIN),
    "Mass": K.form(limbs, N, "lean in and do not give way.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one of them is tired and swims away.", grow=[("thread", "Fluke{k}_3", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Helostoma",
    "premise": "Two fish, lip to lip, and it is not a kiss.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Kissing gourami (Helostoma temminckii)", "kept": ["two deep flat fish nose to nose", "thick lips", "a long low fin above and below"],
              "changed": ["the heart is where they touch", "a sting trails between them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "One pushes, the other pushes back."},
}
