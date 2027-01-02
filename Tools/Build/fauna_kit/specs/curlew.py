"""The Curlew: two curlews, bill tip to bill tip.

THE REAL ANIMAL (Numenius arquata, the Eurasian curlew): the largest wader in Europe, brown all over so that nobody will look, with a bill as long as its body and bent like a sickle. The bill can open at the very tip while the rest stays shut, deep in the mud, and there are nerves in the end of it that feel a worm move. In spring it climbs, hangs, and comes down pouring out one long bubbling note, and people who hear it stop walking.
THE HYPERSEA'S: N = 2. Two slender waders facing, bills as long as their bodies curving down like sickles and touching at the heart by the tips, small round heads, thin necks, streamlined bodies with folded wings, a short tail and two long legs.

PRISMS: 4 along the back of each (8) + 1 under the breast of each (2) + 1 sting = 11.
MOTION (science): probe. Probe. One long note.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 7.0), P(11.0, 14.0), P(20.0, 19.0), P(31.0, 21.4), P(41.0, 21.6), P(46.0, 26.6), P(53.0, 27.0), P(58.0, 21.0), P(59.0, 13.0), P(60.0, 5.0), P(66.0, -5.0), P(77.0, -10.0), P(91.0, -16.0), P(105.0, -23.0), P(120.0, -29.0)], (2.4, 1.6), 5.0)          # a sickle of a bill, a small round head, a thin neck, a long back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, 5.4), P(13.0, 11.4), P(21.0, 15.6), P(31.0, 17.8), P(41.0, 17.8), P(46.0, 13.6), P(51.0, 12.0), P(53.4, 7.0), P(53.0, -3.0), P(57.0, -17.0), P(66.0, -29.0), P(79.0, -36.0), P(92.0, -37.0), P(105.0, -34.0), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # the under-bill, a chin, a breast, the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.70, 0.78, 0.86, 0.94), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.62,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.36)[0]] + [P(51.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 19.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.60)[0], V(70.0, 9.0 * up, -15.0), V(79.0, 12.0 * up, -24.0), V(93.0, 9.0 * up, -28.0), V(107.0, 4.0 * up, -29.0), V(121.0, 1.8 * up, -32.0), V(106.0, 5.0 * up, -23.0), V(90.0, 8.0 * up, -17.0), K.along(top, 0.72)[0]], (2.0, 2.0), 7.0))          # a folded wing
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.76, ((82.0, -52.0), (89.0, -72.0), (82.0, -100.0)), 9.0),):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (3.0, 1.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (3.8, 2.5))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "mud to the knee.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "it opens only at the tip.", grow=[("blade", "Fore{k}", 0.2, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "nobody looks twice.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one long bubbling note.", grow=[("thread", "Fore{k}", 0.2, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Curlew",
    "premise": "Two curlews, bill tip to bill tip.",
    "role": "predator",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eurasian curlews (Numenius arquata)", "kept": ["two slender waders facing, bills as long as their bodies curving down like sickles", "small round heads on thin necks", "streamlined bodies with folded wings, two long legs"],
              "changed": ["the heart is between the tips of their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Probe. Probe. One long note."},
}
