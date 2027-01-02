"""The Panorpa: the scorpionfly, a banded fly with a long face and a scorpion's tail it has never explained.

THE REAL ANIMAL (Panorpa communis): the red bulb on the end of the male's tail is not a sting at all. He brings the female a present of spit and hopes she does not look too closely at the rest.
THE HYPERSEA'S: N = 2, seen from above. A long downturned beak laid ahead, two long feelers, four long narrow wings with dark bands, a thin jointed tail that swells to a bulb. Here it is a sting.

PRISMS: 3 on the fore wing and 2 on the hind wing a side (10) + 1 sting = 11.
MOTION (science): a loose untidy flutter; the tail holds itself up out of the way.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -21.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 18.4), P(4.4, 17.4), P(4.8, 21.0), P(2.6, 24.4), P(1.7, 30.0), P(1.5, 37.0), P(0.3, 40.4)], (1.4, 0.9), 1.6)          # nearly all beak
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.26)[0]] + [P(*q) for q in loop(5.6, 20.6, 1.9, 2.1, 8)], (1.3, 1.3), 0.9)
    feeler = rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.34)[0], P(8.0, 28.0), P(17.0, 34.0), P(29.0, 35.0)], (0.9, 0.4), 2.6)
    side = rib(f"Side{k}", None, [P(1.6, 18.4), P(4.8, 12.0), P(5.8, 2.0), P(4.6, -5.0), P(3.8, -12.0), P(3.6, -22.0), P(2.6, -32.0), P(1.0, -41.0)], (1.5, 1.1), 1.7)
    limbs += [face, lamp, feeler, side]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (4.0, -8.0, -17.0, -25.0, -33.0)[j] - S, 0.95, (0.9, 0.9), 2.4))
    bulb = rib(f"Bulb{k}", "Core", [[0, 0, -LONG + 4.0], P(2.6, -40.6), P(5.6, -46.0), P(5.4, -52.0), P(2.4, -56.4), P(0.3, -57.0)], (1.8, 1.4), 1.6)          # the bulb of the tail
    limbs.append(bulb)
    limbs.append(K.hoop(f"Hoop{k}_5", bulb, a, -49.0 - S, 0.95, (1.0, 1.0), 2.2))
    for w, (r0, z0, ang, L, B) in enumerate(((5.4, 6.0, 0.06, 58.0, 6.4), (5.0, -3.0, -0.46, 52.0, 6.0))):          # two pairs of narrow round-ended wings
        c, s = math.cos(ang), math.sin(ang)
        shape = lambda u: B * (0.20 + 0.80 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * u)) ** 0.7) if u < 0.98 else 0.0
        E = lambda u, e: P(r0 + L * u * c - e * shape(u) * s, z0 + L * u * s + e * shape(u) * c)
        q = K.along(side, (0.22, 0.36)[w])[0]
        fore = rib(f"Vane{k}_{w}", f"Side{k}", [q] + [E(u, 0.8) for u in (0.12, 0.34, 0.58, 0.80, 0.93)] + [E(1.0, 0.0)], (1.4, 0.7), 2.2, sway=BEAT)
        hind = rib(f"Hem{k}_{w}", f"Side{k}", [q] + [E(u, -1.0) for u in (0.12, 0.34, 0.58, 0.80, 0.93)] + [E(1.0, 0.0)], (1.1, 0.7), 2.2, sway=BEAT)
        limbs += [fore, hind]
        for j, (u, d) in enumerate(((0.36, 0.05), (0.62, 0.06), (0.90, 0.05))):          # dark bands across: two lines and a pane between
            pair = []
            for i, v in enumerate((u - d, u + d)):
                pair.append(rib(f"Band{k}_{w}_{j}_{i}", f"Vane{k}_{w}", [K.along(fore, v)[0], E(v, -0.1), K.along(hind, v)[0]], (0.8, 0.8), 2.6, sway=BEAT))
            limbs += pair
            membranes.append(K.web(pair[0]["name"], pair[1]["name"], 2))
        prisms += K.plates(fore, (0.24, 0.50, 0.77)[:3 - w], (0.5, 1.7, 4.2))
    for j, (t, pts) in enumerate(((0.30, ((13.0, 14.0), (20.0, 19.0), (26.0, 20.0))), (0.56, ((12.0, -15.0), (18.0, -26.0), (20.0, -38.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, t)[0], *(P(*p) for p in pts)], (1.0, 0.5), 2.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Bulb0", "Bulb1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Feeler{k}", "Bulb{k}"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Band{{k}}_{w}_{j}_{i}" for w in range(2) for j in range(3) for i in range(2)] + [f"Stride{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it brought you something. It would rather you did not ask what.", grow=[("stream", "Vane{k}_0", 0.9, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it was only ever for show. It has been thinking about that.", grow=[("blade", "Vane{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Hem{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a long face, and nothing to be sad about.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 3.0)]),
    "Space": K.form(limbs, N, "the tail arrived pointing the other way.", grow=[("thread", "Hem{k}_1", 0.9, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Panorpa",
    "premise": "Its real cousin only pretends to have a sting. This one took the idea seriously.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Scorpionfly (Panorpa communis)", "kept": ["a scorpion's bulb on a jointed tail", "a long beak of a face", "four narrow banded wings"],
              "changed": ["no up: two faces the same", "the bulb is a real sting"], "vessel": "no hull flies with its tail up"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Flutter, settle, point."},
}
