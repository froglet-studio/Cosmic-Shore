"""The Pygoscelis: two penguins and the best pebble on the beach.

THE REAL ANIMAL (Pygoscelis adeliae): the Adelie penguin. It nests on bare ground in a country with nothing to build from
but stones, so stones are everything. A male walks a long way, chooses one, and lays it at her feet. If she keeps it, that
is that. His neighbours steal the rest while he is away, and he knows, because he does it too.

THE HYPERSEA'S: N = 2, a bird to each side, side on and upright, both bowing over the heart as if it were the pebble: a
round dark head, a bright front, flippers held back, and between their feet a ring of stones already carried.

PRISMS: 4 down each back (8) + 1 on each flipper (2) + 1 sting = 11.
MOTION (science): a bow, a wave of the flippers, a bow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
BOW = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.3, "pow": 1.2}
FLAP = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    back = rib(f"Upper{k}", None, [P(0.3, -1.8), P(6.0, 0.0), P(12.0, 4.6), P(19.0, 6.6), P(26.0, 4.0), P(30.0, -3.0), P(33.0, -13.0), P(40.0, -26.0), P(44.0, -42.0), P(43.6, -57.0), P(47.0, -68.0), P(54.0, -77.0)], (2.0, 1.5), 3.0)
    front = rib(f"Lower{k}", f"Upper{k}", [near(back, P(0.4, -1.8)), P(6.0, -3.6), P(11.0, -5.4), P(14.6, -10.0), P(14.0, -19.0), P(11.6, -32.0), P(11.4, -46.0), P(15.0, -60.0), P(22.0, -69.0), P(34.0, -73.0), P(54.0, -77.0)], (1.8, 1.4), 3.0)
    limbs += [back, front]
    membranes.append(K.web(back, front, 3, every=2.6))
    limbs.append(shape(f"Bib{k}", front, [P(14.4, -10.0), P(14.0, -19.0), P(11.6, -32.0), P(11.4, -46.0), P(15.0, -60.0), P(22.0, -69.0), P(29.0, -66.0), P(32.0, -52.0), P(30.0, -36.0), P(25.0, -20.0), P(20.0, -12.0)], (1.3, 1.1), 3.4))          # the white front
    ring = [P(18.6 + 1.9 * math.cos(t * math.pi / 3), 0.6 + 1.9 * math.sin(t * math.pi / 3)) for t in range(7)]
    lamp = rib(f"Lamp{k}", f"Upper{k}", [near(back, ring[1])] + ring[1:] + ring[1:2], (1.2, 1.2), 1.4)          # the white ring round its lamp
    limbs.append(lamp)
    for j, name in enumerate(("Blade", "BladeFar")):          # a flipper to each side
        limbs.append(shape(f"{name}{k}", back, [P(34.0, -15.0), P(44.0, -21.0), P(56.0, -34.0), P(65.0, -50.0), P(60.0, -50.4), P(50.0, -42.0), P(40.0, -30.0)], (1.7, 1.3), 2.8, sway=FLAP))
        K.splay(limbs[-1], a, 20.0 - 40.0 * j, 0.7)
    for j, (r, tip) in enumerate(((20.0, 11.0), (31.0, 22.0))):
        limbs.append(shape(f"Stride{k}_{j}", front, [P(r, -69.0), P(r - 4.0, -75.0), P(tip, -78.0), P(tip + 1.0, -81.0), P(r + 3.0, -80.6), P(r + 6.0, -72.0)], (1.4, 1.2), 2.6))
        K.splay(limbs[-1], a, 8.0 - 16.0 * j)
    for j, (r, z, s) in enumerate(((5.6, -84.4, 4.2), (15.4, -87.0, 4.4), (25.6, -87.4, 4.2), (35.6, -86.4, 4.6), (45.6, -85.6, 3.8), (10.6, -94.4, 4.0), (20.8, -95.4, 4.2))):          # the stones
        ring = [P(r + s * (1.0 + 0.12 * math.sin(2.7 * t + j)) * math.cos(t * math.pi / 3 + 0.4 * j), z + 0.86 * s * math.sin(t * math.pi / 3 + 0.4 * j)) for t in range(6)]
        host = core if j == 0 else K.find(limbs, f"Stone{k}_0") if j == 5 else limbs[-1]
        limbs.append(shape(f"Stone{k}_{j}", host, [near(host, ring[3])] + ring[3:] + ring[:3], (1.4, 1.4), 3.4))
    prisms += K.plates(back, (0.46, 0.60, 0.73, 0.86), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Blade{k}"), (0.28,), (0.6, 1.8, 3.8))
for k in range(N):
    for part in [f"Bib{k}", f"Blade{k}", f"BladeFar{k}", f"Stride{k}_0", f"Stride{k}_1"] + [f"Stone{k}_{j}" for j in range(7)]:
        K.fill(part, limbs, membranes, prisms, every=3.4)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.75)
    K.round_out(membranes, [f"WebBib{k}Bib{k}In"], 1.1)
    K.round_out(membranes, [f"WebStone{k}_{j}Stone{k}_{j}In" for j in range(5)], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bib{k}"] + [f"Stone{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "a long walk, for one stone.", grow=[("stream", "Upper{k}", 0.80, (0.8, 0.0, -0.6), 20.0)]),
    "Charge": K.form(limbs, N, "somebody has moved my stones.", grow=[("blade", "Upper{k}", 0.40, (0.6, 0.3, 0.8), 11.0)], thorns=["Blade{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more stones.", grow=[("prop", "Lower{k}", 0.60, (-0.3, 0.0, -1.0), 6.0)]),
    "Space": K.form(limbs, N, "ice, as far as there is.", grow=[("thread", "Blade{k}", 0.40, (1.0, 0.0, 0.2), 28.0)]),
}


SPEC = {
    "species": "Pygoscelis",
    "premise": "Two upright birds bowing over one good stone, with the stones they already have about their feet. It is for being chosen.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pygoscelis adeliae (Adelie penguin)", "kept": ["upright, with a bright front", "flippers held back", "a ring of stones"],
              "changed": ["the heart is the pebble"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.2, "feel": "On land a waddle. The moment it dives, a bullet."},
}
