"""The Pseudobiceros: a tiger flatworm, a striped ribbon-edged leaf that swims by being a flag.

THE REAL ANIMAL (Pseudobiceros and Prostheceraeus): thin as a petal, no gills, no heart, one opening for everything. Its front edge is folded up into two ears. When two of them meet they fence.
THE HYPERSEA'S: N = 2, seen from above. A long oval with a deep ruffle all round the rim, bold stripes running its whole length, and two folded ears at the front.

PRISMS: 6 along the rim a side (12) + 1 sting = 13.
MOTION (science): a wave runs down each edge, from the front to the back, and the whole animal goes where the wave went.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 120.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -40.0], [0, 0, -80.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

FLAG = {"dir": [0, 1, 0], "amp": 9.0, "waves": 1.4, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    wide = lambda u: 27.0 * math.sin(math.pi * min(1.0, 0.10 + 0.90 * u)) ** 0.62 + 1.0
    at = lambda u: 14.4 - 116.0 * u
    side = rib(f"Side{k}", None, [P(1.8, 14.4)] + [P(wide(u), at(u)) for u in (0.03, 0.12, 0.24, 0.38, 0.52, 0.66, 0.80, 0.92)] + [P(0.6, -103.0)], (1.8, 1.3), 2.4, sway=FLAG)
    ruffle = [P(1.4, 17.0)]
    for j in range(21):          # the ruffled rim, in and out
        u = 0.01 + 0.0486 * j
        out = 5.0 + (3.4 if j % 2 else -1.6)
        ruffle.append(P(wide(u) + out * (1.0 - 0.5 * u), at(u) + 1.0))
    hem = rib(f"Hem{k}", None, ruffle + [P(0.6, -106.0)], (1.6, 1.2), 2.2, sway=FLAG)
    limbs += [side, hem]
    membranes.append(K.web(f"Side{k}", f"Hem{k}", 2))
    for j, f in enumerate((0.22, 0.42, 0.66, 0.84)):          # stripes the whole length, in filled pairs
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, 9.0 - 1.4 * j - S], P(wide(0.06) * f * 0.8, 6.6 - 1.0 * j)] + [P(wide(u) * f, at(u)) for u in (0.16, 0.32, 0.50, 0.68, 0.84)] + [P(0.8 + 1.2 * f, -92.0 - 2.0 * j)], (1.6, 1.0), 4.4, sway=FLAG))
    membranes += [K.web(f"Bar{k}_0", f"Bar{k}_1", 2), K.web(f"Bar{k}_2", f"Bar{k}_3", 2)]
    for i, e in enumerate((1, -1)):          # an ear: the front edge folded up
        limbs.append(rib(f"Ear{k}_{i}", f"Hem{k}", [K.along(hem, 0.045)[0], P(9.0 + 2.6 * e, 24.0 - 1.4 * e), P(11.6 + 2.0 * e, 30.0 - 1.0 * e), P(13.0, 34.6)], (1.8, 1.0), 1.9))
    membranes.append(K.web(f"Ear{k}_0", f"Ear{k}_1", 2))
    prisms += K.plates(side, (0.22, 0.34, 0.46, 0.58, 0.70, 0.82), (0.5, 1.8, 4.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Hem{k}", "Ear{k}_1"] + [f"Bar{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the edge of it is still going past.", grow=[("stream", "Side{k}", 0.9, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "they fence. This one is good.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 8.0)], thorns=["Ear{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "one opening for everything, and it has been busy.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a flag for a country nobody has found.", grow=[("thread", "Side{k}", 0.9, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "thin": True,
    "species": "Pseudobiceros",
    "premise": "It has no heart of its own. It is carrying yours.",
    "role": "predator",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tiger flatworm (Pseudobiceros)", "kept": ["a ruffle all round the rim", "bold stripes from end to end", "two ears folded out of the front edge"],
              "changed": ["no up: two faces the same", "a sting at the back"], "vessel": "no hull is a flag"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Ripple. Ripple. Fence."},
}
