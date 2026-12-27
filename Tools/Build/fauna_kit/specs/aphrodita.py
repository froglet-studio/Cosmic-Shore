"""The Aphrodita: the sea mouse, a worm in a fur coat that shines like oil on water.

THE REAL ANIMAL (Aphrodita aculeata): not a mouse. It is a broad scale worm that walks along the mud, and the long bristles down its sides glow green, gold and red.
THE HYPERSEA'S: N = 2, seen from above. An oval of overlapping scales, a thick fringe of long bristles swept back down both sides, two short feelers.

PRISMS: 5 down the side (10) + 1 sting = 11.
MOTION (science): the fringe runs in waves from tail to head, and the oval glides on top of it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 68.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -23.0], [0, 0, -46.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WAVE = {"dir": [1, 0, 0.8], "amp": 4.6, "waves": 1.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(3.6, 12.0), P(3.0, 16.0), P(0.3, 17.4)], (1.8, 1.5), 1.6)
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.55)[0], P(6.0, 20.0), P(8.4, 26.0)], (1.4, 0.6), 1.8)          # two short feelers
    side = rib(f"Side{k}", None, [P(1.8, 8.4), P(8.0, 7.0), P(14.4, 0.0), P(18.0, -12.0), P(18.0, -26.0), P(14.4, -40.0), P(8.0, -51.0), P(1.6, -57.0)], (2.1, 1.8), 1.9)
    limbs += [face, horn, side]
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (1.0, -7.0, -15.0, -23.0, -31.0, -39.0, -47.0)[j] - S, 0.62, (1.2, 1.2), 2.8))
    for j in range(8):          # the scales: broad round plates that lie one over the next
        z = 1.0 - 6.6 * j
        w = (6.4, 9.0, 10.8, 11.6, 11.4, 10.0, 7.8, 5.2)[j]
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.62, z - 0.4), P(w, z - 3.6), P(w * 0.80, z - 8.0), P(w * 0.30, z - 9.6)], (1.7, 1.5), 2.2))
    for j in range(17):          # the fringe
        q = K.along(side, 0.07 + 0.052 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        l = 8.0 + 8.0 * math.sin(math.pi * (j + 1.5) / 19)
        limbs.append(rib(f"Fringe{k}_{j}", f"Side{k}", [q, P(r0 + l * 0.62, z0 - l * 0.30), P(r0 + l * (0.92 - 0.02 * j), z0 - l * 0.95)], (1.3, 0.5), 2.6, sway=WAVE))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -5.0, -LONG + 1.0, step=3.2))
    prisms += K.plates(side, (0.26, 0.40, 0.54, 0.68, 0.82), (0.5, 1.8, 4.2))
membranes.append(K.web(f"Side0", f"Side1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
SKIN = ["Ridge{k}", "Horn{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Scale{{k}}_{j}" for j in range(8)] + [f"Fringe{{k}}_{j}" for j in range(17)]
FORMS = {
    "Time": K.form(limbs, N, "a flicker of green, and then the mud settling.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "every one of those hairs is a spine, if it likes.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Horn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has had the coat let out.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "you saw gold. It says that was yesterday.", grow=[("thread", "Side{k}", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Aphrodita",
    "premise": "It is a worm, and it is better dressed than you.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea mouse (Aphrodita aculeata)", "kept": ["an oval of overlapping scales", "a thick fringe of long bristles", "two short feelers"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull wears fur"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Glide on your own fringe."},
}
