"""The Snakefly: four clear netted wings on an ordinary body, and in front a neck as long as the body, lifted like a cobra's, with a long flat shining head.

THE REAL ANIMAL (Raphidia): the neck is one joint of the body, stretched. It strikes with it.
THE HYPERSEA'S: N = 2, seen from above. The Lacewing has the wings; nothing that flies has this neck.

PRISMS: 2 on the front wing, 1 on the back wing and 1 on the body a side, + 1 sting = 9.
MOTION (science): weak fluttering wings, and a neck that aims first.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 45.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 2.2), P(3.6, 5.0), P(5.0, 9.0), P(5.2, 13.0), P(4.4, 16.4), P(2.0, 18.6), P(0.3, 19.0)], (1.5, 1.3), 1.6)          # a flat head, widest near the front
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.62)[0]] + [P(*q) for q in loop(4.6, 13.6, 1.4, 1.7, 9)], (1.6, 1.5), 1.0)
    jaw = rib(f"Fang{k}", f"Cap{k}", [K.along(cap, 0.90)[0], P(2.4, 20.4), P(0.6, 20.9)], (0.9, 0.5), 1.3)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.80)[0], P(7.0, 19.0), P(11.6, 20.4), P(16.4, 20.0)], (0.8, 0.5), 1.8, sway=FORE)
    neck = rib(f"Neck{k}", None, [P(1.8, 2.2), P(2.3, -3.0), P(2.6, -9.0), P(3.2, -14.0)], (1.6, 1.5), 1.8)          # the long neck
    side = rib(f"Side{k}", f"Neck{k}", [P(3.2, -14.0), P(6.0, -16.4), P(6.0, -22.0), P(4.4, -27.0), P(4.8, -34.0), P(3.6, -42.0), P(0.6, -47.0)], (1.7, 1.2), 1.9)
    limbs += [cap, lamp, jaw, feel, neck, side]
    for n, s0, s1, top, low in (("Fore", 0.12, 0.26, ((14.0, -12.4), (24.0, -11.4), (34.0, -14.0), (39.0, -19.0)), ((14.0, -22.4), (24.0, -25.0), (33.0, -24.0), (39.0, -19.0))),
                                ("Rear", 0.32, 0.46, ((13.0, -27.0), (22.0, -30.4), (30.0, -36.0), (33.0, -42.0)), ((11.0, -34.6), (18.0, -41.6), (26.0, -45.6), (33.0, -42.0)))):
        lead = rib(f"{n}Sail{k}", f"Side{k}", [K.along(side, s0)[0]] + [P(*q) for q in top], (1.4, 0.9), 2.4, sway=WING)
        hem = rib(f"{n}Hem{k}", f"Side{k}", [K.along(side, s1)[0]] + [P(*q) for q in low], (0.9, 0.7), 2.4, sway=WING)
        limbs += [lead, hem]
        pts = []
        for j in range(9):          # one vein that zigzags from edge to edge: the net
            pts.append(K.along(lead if j % 2 else hem, 0.14 + 0.095 * j)[0])
        limbs.append(rib(f"{n}Net{k}", f"{n}Hem{k}", pts, (0.7, 0.6), 2.4, sway=STILL))
        q, w = K.rz(K.along(lead, 0.80)[0]), K.rz(K.along(hem, 0.80)[0])
        limbs.append(rib(f"{n}Mark{k}", f"{n}Sail{k}", [K.along(lead, 0.70)[0], P(0.7 * q[0] + 0.3 * w[0], 0.7 * q[1] + 0.3 * w[1] + S), K.along(lead, 0.90)[0]], (1.6, 1.5), 1.5, sway=STILL))          # the dark mark near the tip
        prisms += K.plates(lead, (0.46, 0.66) if n == "Fore" else (0.56,), (0.5, 1.5, 3.6))
    for j, (s, pts, sw) in enumerate(((0.74, ((6.4, -7.0), (9.0, -2.6), (11.4, -2.0)), FORE), )):
        limbs.append(rib(f"Stilt{k}_{j}", f"Neck{k}", [K.along(neck, s)[0]] + [P(*q) for q in pts], (1.0, 0.5), 1.8, sway=sw))
    for j in range(4):          # pale bands on the body
        z = -29.0 - 3.8 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((4.4, 4.6, 4.2, 3.6)[j], z - 0.5)], (1.1, 1.0), 1.7))
    prisms += K.plates(side, (0.60,), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2), K.web("Neck0", "Neck1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"ForeSail{k}", f"ForeHem{k}", 3, every=2.6))
    membranes.append(K.web(f"RearSail{k}", f"RearHem{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "ForeNet{k}", "RearNet{k}", "ForeMark{k}", "RearMark{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the head gets there. Then the neck. Then the rest.", grow=[("stream", "Feeler{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it lifts its chin, and everything small moves back.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly neck, and all of it on purpose.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "four windows and a long look round.", grow=[("thread", "ForeSail{k}", 0.7, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Snakefly",
    "premise": "Somebody gave a fly the front of a cobra. It has never once apologised.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.2,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Snakefly (Raphidia)", "kept": ["a neck as long as its body", "a long flat head", "four netted wings"],
              "changed": ["no up: two faces the same", "a long sting"], "vessel": "no hull has a neck to aim"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Point the neck, then follow it. The wings are only for getting there."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
