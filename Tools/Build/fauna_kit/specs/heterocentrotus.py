"""The Heterocentrotus: the slate pencil urchin, a ball with clubs where the needles should be.

THE REAL ANIMAL (Heterocentrotus mamillatus): its spines are as thick as fingers and wedge it into the reef by day. People once wrote on slates with them.
THE HYPERSEA'S: N = 8, seen face on or from the side. A studded ball, eight great three-sided clubs round its middle, eight shorter ones ahead and eight behind, small flat pegs packed between. The Diadem is all needles; this is all clubs.

PRISMS: 1 on each middle club (8) + 1 on each club behind (8) + 1 sting = 17.
MOTION (science): each club leans a little and leans back, as if finding a grip.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 40.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 36.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
R, zc = 15.0, -16.6
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    b = a + 0.5 * TAU / N
    lean = {"dir": [math.cos(a + 1.57), math.sin(a + 1.57), 0], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 1.9 * k}
    ray = rib(f"Ray{k}", None, [P(1.6, -1.9)] + [P(R * math.sin(math.pi * u / 8), zc + R * math.cos(math.pi * u / 8)) for u in range(1, 8)], (1.3, 1.3), 2.6)          # the ball
    limbs.append(ray)
    club = K.grown(f"Club{k}_1", f"Ray{k}", [K.along(ray, 0.50)[0], P(R + 5.0, zc), P(R + 15.0, zc - 0.6), P(R + 27.0, zc - 1.4), P(R + 36.0, zc - 2.0), P(R + 38.0, zc - 2.1)], girth=(1.9, 3.4), design="shell", strands=4, section=2, ties=1, step=4.6, sway=lean)          # a club, thickest at the end
    limbs.append(club)
    prisms += K.plates(club, (0.55,), (0.7, 2.4, 5.0))
    for j, (th, L) in enumerate(((0.95, 19.0), (2.20, 27.0))):          # shorter ones ahead, longer ones behind, set between
        c, s = math.sin(th), math.cos(th)
        q = K.polar(R * c, b, zc + R * s)
        root = K.along(ray, th / math.pi)[0]
        at = lambda u, b=b, c=c, s=s, L=L: K.polar((R + L * u) * c, b, zc + (R + L * u) * s)
        shaft = K.grown(f"Club{k}_{2 * j}", f"Ray{k}", [root, q, at(0.35), at(0.75), at(1.0)], girth=(1.6, 2.8), design="shell", strands=4, section=2, ties=1, step=4.6, sway=dict(lean, phase=1.9 * k + 2.0 + j))
        limbs.append(shaft)
        if j:
            prisms += K.plates(shaft, (0.66,), (0.7, 2.2, 4.6))
    for j, th in enumerate((1.25, 1.88)):          # flat pegs, close to the ball
        root = K.along(ray, th / math.pi)[0]
        limbs.append(rib(f"Peg{k}_{j}", f"Ray{k}", [root, K.polar((R + 5.6) * math.sin(th), a + 0.10, zc + (R + 5.6) * math.cos(th))], (1.7, 2.2), 2.8))
for k in range(N):
    membranes.append(K.web(f"Ray{k}", f"Ray{(k + 1) % N}", 2))
prisms.append(K.sting(tail, -LONG - 35.6, 5.0))
SKIN = ["Ray{k}"] + [f"Peg{{k}}_{j}" for j in range(2)] + ["Club{k}_0"]
FORMS = {
    "Time": K.form(limbs, N, "it wedges itself into places and stays there on principle.", grow=[("stream", "Ray{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a blunt instrument. Twenty-four of them.", grow=[("blade", "Ray{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Peg{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "no hole is too small to be stuck in.", grow=[("prop", "Ray{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the clubs get there first.", grow=[("thread", "Club{k}_2", 0.8, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Heterocentrotus",
    "premise": "Every other urchin brought needles. This one brought furniture.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.5,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Slate pencil urchin (Heterocentrotus mamillatus)", "kept": ["thick clubs in place of needles", "flat pegs packed between them", "a round studded ball"],
              "changed": ["it rolls crown first, so there is no up", "one sting behind"], "vessel": "no hull is a mace"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Roll. Wedge. Stay."},
}
