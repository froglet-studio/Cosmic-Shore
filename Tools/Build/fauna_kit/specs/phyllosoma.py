"""The Phyllosoma: the child of a spiny lobster, a leaf of clear glass on ten long hairs, with its lamps held out on poles.

THE REAL ANIMAL (Palinurus, first year): thin as paper and wide as a hand, it drifts for most of a year, often riding on a jellyfish and eating the horse.
THE HYPERSEA'S: N = 2, seen from above. The SpinyLobster is what it becomes; nobody ever guesses.

PRISMS: 2 on the edge of the leaf and 1 on each of four legs a side (12) + 1 sting = 13.
MOTION (science): the feathers on its legs beat in a wave and the leaf slides along level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.0, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.4, "pow": 1.5}
POLE = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    leaf = rib(f"Leaf{k}", "Core", [[0, 0, -2.0], P(3.0, 11.4), P(10.0, 10.0), P(17.0, 4.0), P(20.0, -5.0), P(17.0, -14.0), P(9.0, -20.0), P(1.0, -21.6)], (2.0, 2.0), 1.9)          # the head: a clear leaf
    disc = rib(f"Disc{k}", "Core", [[0, 0, -30.0], P(6.0, -19.0), P(11.0, -23.0), P(12.4, -28.0), P(9.6, -33.0), P(4.0, -36.0), P(0.6, -36.4)], (2.0, 2.0), 1.8)          # the chest: a smaller one
    limbs += [leaf, disc]
    for j in range(3):          # branches of the liver, showing through
        limbs.append(rib(f"Twig{k}_{j}", "Core", [[0, 0, -9.0 - 6.0 * j], P(6.0, 5.6 - 6.4 * j), P(11.0 - 0.8 * j, 6.4 - 7.4 * j)], (0.8, 0.5), 2.2))
    pole = rib(f"Pole{k}", f"Leaf{k}", [K.along(leaf, 0.10)[0], P(6.4, 17.0), P(12.0, 24.0)], (1.3, 1.0), 1.7, sway=POLE)
    lamp = rib(f"Lamp{k}", f"Pole{k}", [P(12.0, 24.0)] + [P(*q) for q in loop(13.8, 26.4, 2.8, 2.8, 8)][1:], (2.2, 2.2), 1.3, sway=POLE)
    limbs += [pole, lamp]
    limbs.append(rib(f"Feeler{k}", f"Leaf{k}", [K.along(leaf, 0.05)[0], P(2.8, 18.0), P(3.4, 25.0)], (0.8, 0.4), 1.8, sway=POLE))
    for j in range(5):          # the long legs, each with a feather halfway
        u = 0.62 - 0.42 * j
        root = K.along(disc, 0.26 + 0.12 * j)[0]
        r0, z0 = math.hypot(root[0], root[1]), root[2] + S
        L = 58.0 - 3.0 * abs(j - 1)
        D = lambda s, w, u=u, r0=r0, z0=z0: P(r0 + s * math.cos(u + w), z0 + s * math.sin(u + w))
        beat = dict(ROW, phase=0.9 * j)
        stilt = rib(f"Stilt{k}_{j}", f"Disc{k}", [root, D(0.22 * L, 0.10), D(0.44 * L, 0.10), D(0.75 * L, -0.02), D(L, -0.14)], (1.3, 0.4), 2.2, sway=beat)
        knee = K.along(stilt, 0.44)[0]
        r1, z1 = math.hypot(knee[0], knee[1]), knee[2] + S
        plume = rib(f"Feather{k}_{j}", f"Stilt{k}_{j}", [knee, P(r1 + 6.0 * math.cos(u - 0.75), z1 + 6.0 * math.sin(u - 0.75)), P(r1 + 14.0 * math.cos(u - 0.85), z1 + 14.0 * math.sin(u - 0.85))], (0.9, 1.6), 1.7, sway=beat)
        limbs += [stilt, plume]
        if j < 4:
            prisms += K.plates(stilt, (0.34,), (0.5, 1.6, 3.6))
    limbs.append(rib(f"Fan{k}", "Core", [[0, 0, -LONG], P(2.6, -40.0), P(4.4, -46.0), P(1.0, -48.0)], (1.1, 1.1), 1.7))
    prisms += K.plates(leaf, (0.40, 0.64), (0.5, 1.8, 3.8))
membranes += [K.web("Leaf0", "Leaf1", 3), K.web("Disc0", "Disc1", 3)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.7, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Fan{k}"] + [f"Twig{{k}}_{j}" for j in range(3)] + [f"Feather{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "ten feathers, one after another.", grow=[("stream", "Stilt{k}_1", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "thin as paper, and paper cuts.", grow=[("blade", "Leaf{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Tail"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pane of thick glass.", grow=[("prop", "Leaf{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "legs you could post a letter with.", grow=[("thread", "Stilt{k}_0", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Phyllosoma",
    "premise": "It will be a lobster one day. It has not been told.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.5,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spiny lobster larva, the phyllosoma (Palinurus)", "kept": ["a clear leaf in front and a smaller one behind", "lamps out on poles", "long hair legs with a feather on each"],
              "changed": ["no up: two faces the same", "a sting behind a very small tail"], "vessel": "no hull is a sheet of glass on legs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Slide level. You are nearly invisible until you turn."},
}
