"""The Neoclinus: get off my shell.

THE REAL ANIMAL (Neoclinus blanchardi): the sarcastic fringehead, a hand-long fish of the Californian coast that lives in empty
snail shells and bottles and defends them against everything, divers included. Its cheeks fold out like an umbrella: the mouth
opens four times as wide as the head, rimmed in yellow, lined in violet. Two of them settle an argument by pressing their open
mouths together, and the wider mouth keeps the house.

THE HYPERSEA'S: N = 2, one of them from in front, mouth open: the great folding gape with its ribs and needle teeth, two eyes
and the fringes above it, and the mouth of the shell it lives in below.

PRISMS: 4 round each cheek (8) + 2 round each side of the shell (4) + 1 sting = 13.
MOTION (science): it opens. It opens further.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)


GAPE = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.3, "pow": 1.5}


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
    brow = shape(f"Pad{k}", core, [P(0.4, 0.8), P(6.0, 0.8), P(12.0, -2.0), P(14.0, -7.0), P(10.0, -10.4), P(0.4, -9.0)], (2.0, 1.7), 2.2)
    limbs.append(brow)
    limbs.append(ring(f"Lamp{k}", brow, 8.4, -4.8, 2.0, a, (1.8, 1.8)))
    for j, pts in enumerate((((4.0, 0.8), (4.0, 7.0), (2.0, 12.0)), ((6.6, 0.4), (8.6, 7.6), (8.0, 14.0)), ((9.4, -0.6), (14.0, 5.0), (17.0, 11.0)))):          # the fringe
        q = [near(brow, P(*pts[0]))] + [P(*p) for p in pts[1:]]
        limbs.append(rib(f"Hair{k}_{j}", f"Pad{k}", q, (3.4, 2.0), 2.4))
    lip = rib(f"Side{k}", "Core", [near(core, P(0.0, -11.0)), P(8.0, -12.0), P(17.0, -10.0), P(29.0, -5.0), P(42.0, -3.0), P(52.0, -8.0), P(55.0, -18.0), P(50.0, -30.0), P(39.0, -39.0), P(26.0, -44.0), P(13.0, -48.0), P(0.5, -49.0)], (2.2, 1.8), 3.0, sway=GAPE)          # an umbrella, opening
    gum = rib(f"Fore{k}", "Core", [near(core, P(0.0, -15.4)), P(8.0, -16.4), P(17.0, -15.0), P(29.0, -10.4), P(41.0, -8.6), P(47.6, -12.0), P(49.0, -19.0), P(45.0, -27.0), P(36.0, -34.4), P(25.0, -39.0), P(13.0, -43.0), P(0.5, -44.0)], (1.8, 1.4), 3.0, sway=GAPE)
    limbs += [lip, gum]
    membranes.append(K.web(lip, gum, 2, every=3.0))
    throat = rib(f"Bib{k}", "Core", [near(core, P(0.0, -24.0)), P(3.0, -24.6), P(4.4, -28.0), P(3.0, -31.6), P(0.5, -32.4)], (1.8, 1.4), 2.0)
    limbs.append(throat)
    for j, (r, z) in enumerate(((29.0, -11.6), (41.0, -10.6), (45.6, -19.0), (35.0, -33.0), (24.0, -37.6))):          # the ribs of it
        limbs.append(rib(f"Band{k}_{j}", f"Bib{k}", [near(throat, P(4.4, -25.6 - 1.0 * j)), P((4.4 + r) / 2, (z - 27.0) / 2 - 0.6), P(r, z)], (3.4, 2.4), 3.2, sway=GAPE))
    for j, (r, z, dz) in enumerate(((3.0, -15.6, -6.0), (7.6, -16.2, -6.0), (12.4, -15.8, -5.0), (4.0, -43.6, 5.0), (9.0, -43.2, 5.0))):          # needles
        limbs.append(shape(f"Tooth{k}_{j}", gum, [near(gum, P(r - 1.4, z)), P(r, z + dz), near(gum, P(r + 1.4, z))], (2.2, 1.6), 1.8))
    shell = rib(f"Dome{k}", "Core", [near(core, P(0.0, -52.0)), P(12.0, -52.6), P(23.0, -57.0), P(29.0, -66.0), P(28.0, -76.0), P(20.0, -83.0), P(8.0, -86.0), P(0.5, -86.0)], (2.0, 1.6), 3.4)
    door = rib(f"Curl{k}", "Core", [near(core, P(0.0, -58.0)), P(9.0, -58.6), P(16.0, -62.0), P(20.0, -68.0), P(18.6, -74.0), P(13.0, -78.0), P(6.0, -79.6), P(0.5, -79.6)], (1.7, 1.4), 3.4)
    limbs += [shell, door]
    membranes.append(K.web(shell, door, 2, every=3.4))
    prisms += K.plates(lip, (0.42, 0.52, 0.62, 0.72), (0.6, 2.0, 4.2)) + K.plates(shell, (0.42, 0.62), (0.6, 2.0, 4.0))
for k in range(N):
    for part in [f"Pad{k}"] + [f"Tooth{k}_{j}" for j in range(5)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"] + [f"Tooth{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "it opens further.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "needles.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger shell.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "as wide as it goes.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Neoclinus",
    "premise": "A very small fish in a very small shell with a mouth that folds out like an umbrella. The widest mouth keeps the house. You may leave now.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Neoclinus blanchardi (sarcastic fringehead)", "kept": ["a mouth that folds out wide", "fringes over the eyes", "it lives in an empty shell"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.0, "feel": "Out, gape, back."},
}
