"""The Thylacinus: the thylacine, a dog with a tiger's back and a kangaroo's tail, and it is none of the three.

THE REAL ANIMAL (Thylacinus cynocephalus): a pouched hunter from Tasmania. The last known one died in Hobart in 1936. Its jaw opened wider than it had any right to.
THE HYPERSEA'S: N = 2, seen from above. A wedge of a head with round ears, a lean body, dark bars that start behind the shoulder and close up toward a thick stiff tail.

PRISMS: 5 down the flank a side (10) + 1 sting = 11.
MOTION (science): a stiff unhurried trot; the tail does not wag.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

TROT = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(7.4, 9.0), P(9.0, 13.6), P(6.4, 20.0), P(4.0, 26.0), P(3.6, 31.0), P(0.3, 33.4)], (2.1, 1.7), 1.6)          # wide at the cheek, narrow at the muzzle
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(4.0, 18.6, 1.2, 1.5, 7)], (1.2, 1.2), 0.9)
    ear = rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.20)[0], P(9.6, 15.0), P(12.8, 14.4), P(13.4, 10.4), P(10.4, 8.0), P(7.6, 9.6)], (1.6, 1.4), 1.5)          # short and round
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(5.6, 5.0), P(6.4, -2.0), P(9.6, -10.0), P(9.4, -22.0), P(7.0, -34.0), P(8.6, -46.0), P(7.4, -54.0), P(4.0, -62.0), P(3.2, -80.0), P(2.2, -100.0), P(0.3, -110.0)], (2.2, 1.6), 1.9)          # and straight on into the tail
    limbs += [face, lamp, ear, side]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (1.0, -8.0, -15.0, -58.0, -70.0)[j] - S, 0.85, (1.2, 1.2), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -10.0, -LONG - 1.0, step=3.2))
    for j in range(8):          # the bars: broad on the back, a point at the side, each a filled stripe
        z = -18.0 - 5.6 * j
        w = (7.6, 7.2, 6.6, 6.6, 7.6, 7.8, 6.2, 4.0)[j]
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.55, z + 0.4), P(w, z + 1.0)], (0.8, 0.6), 2.6))
        limbs.append(rib(f"Edge{k}_{j}", "Core", [[0, 0, z - 2.8 - S], P(w * 0.55, z - 1.4), P(w, z + 0.6)], (0.8, 0.6), 2.6))
        membranes.append(K.web(f"Bar{k}_{j}", f"Edge{k}_{j}", 3))
    for j, (t, r1, z1, r2, z2) in enumerate(((0.22, 18.0, -4.0, 21.0, 5.0), (0.56, 18.4, -52.0, 19.0, -63.0))):
        q = K.along(side, t)[0]
        leg = rib(f"Reach{k}_{j}", f"Side{k}", [q, P(r1 - 2.0, (q[2] + S + z1) / 2 - 1.0), P(r1, z1), P(r2, z2)], (3.6, 1.9), 1.8, sway=TROT)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        for i, d in enumerate((-2.0, 0.2, 2.4)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Reach{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + d * 0.7, z2 + s * 2.6), P(r2 + d, z2 + s * 5.0)], (1.5, 0.6), 1.7, sway=TROT))
    prisms += K.plates(side, (0.20, 0.32, 0.44, 0.56, 0.68), (0.5, 1.9, 4.2))
membranes.append(K.web(f"Side0", f"Side1", 2, every=9.0))
membranes.append(K.web(f"Face0", f"Face1", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Bar{{k}}_{j}" for j in range(8)] + [f"Edge{{k}}_{j}" for j in range(8)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "still trotting. It has somewhere to be.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "the jaw opens. It keeps opening.", grow=[("blade", "Face{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Ear{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "there are more of them than there were.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "reported in 1936, and again just now.", grow=[("thread", "Reach{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Thylacinus",
    "premise": "Nobody has seen one since 1936. You are not going to be believed either.",
    "role": "predator",
    "symmetry": N,
    "lead": 21.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Thylacine (Thylacinus cynocephalus)", "kept": ["dark bars that close up toward the tail", "a thick stiff tail that the body runs straight into", "a wedge of a head with short round ears"],
              "changed": ["no up: two faces the same", "a sting at the end of the tail"], "vessel": "no hull is striped"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Trot. Do not hurry. Keep trotting."},
}
