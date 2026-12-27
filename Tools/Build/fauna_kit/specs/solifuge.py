"""The Solifuge: a camel spider. Two jaws bigger than its head, each a fat upright pincer, in front of a long soft ringed body, on long hairy limbs.

THE REAL ANIMAL (Galeodes): it runs at night faster than anything its size and saws with its jaws, one and then the other.
THE HYPERSEA'S: N = 2, seen from above. The Trapdoor is round and still; this is long and never stops.

PRISMS: 1 on the jaw, 1 on the cap and 2 on the body a side, + 1 sting = 9.
MOTION (science): a flat sprint, the front pair held up and feeling acap, the jaws sawing by turns.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 49.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -33.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

SAW = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.1, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - 5.0)          # the body hangs behind the light
    B = lambda *line: [(r, z - 5.0) for r, z in line]
    saw = dict(SAW, phase=3.14 * k)
    jaw = rib(f"Jaw{k}", None, [P(0.8, 3.2), P(0.5, 3.6), P(1.0, 4.4), P(2.4, 6.6), P(1.4, 9.2), P(0.5, 12.0), P(2.4, 12.8), P(5.0, 10.8), P(6.8, 6.4), P(7.0, 1.6), P(5.6, -2.4), P(3.2, -4.0), P(1.2, -2.0)], (1.7, 1.3), 1.7, sway=saw)
    bite = rib(f"Bite{k}", f"Jaw{k}", [K.along(jaw, 0.20)[0], P(2.9, 7.6), P(3.4, 6.0), P(4.0, 8.0), P(3.0, 10.4), P(1.7, 11.6)], (1.2, 0.9), 1.3, sway=saw)
    cap = rib(f"Cap{k}", "Core", [P(0.4, -4.2), P(4.6, -4.4), P(7.6, -6.0), P(7.8, -9.6), P(5.6, -13.4), P(2.0, -14.8), P(0.4, -14.8)], (1.4, 1.1), 1.7)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.10)[0]] + [P(*q) for q in loop(1.6, -5.6, 0.7, 0.7, 6)], (1.2, 1.2), 0.8)
    side = rib(f"Side{k}", "Core", [P(0.4, -15.4), P(4.4, -16.4), P(6.8, -22.0), P(7.6, -30.0), P(6.4, -38.0), P(3.4, -44.0), P(0.6, -46.0)], (1.4, 1.1), 2.0)
    limbs += [jaw, bite, cap, lamp, side]
    for j in range(6):          # the rings of the soft body
        s = 0.22 + 0.105 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Ring{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] * 0.5, q[1] - 0.9 + 5.0), P(0.3, q[1] - 1.2 + 5.0)], (1.3, 1.0), 1.8))
    limbs += K.leg(f"Palp{k}", cap, 0.26, B((12.6, 0.0), (17.6, 8.0), (18.4, 15.0)), a, wide=1.5, hook=0.8, sway=FORE)
    for j, (share, line, wide) in enumerate(((0.36, [(15.4, -5.0), (22.6, 1.0), (28.2, 6.0)], 0.7), (0.46, [(17.0, -11.4), (26.0, -11.0), (33.0, -5.6)], 1.2),
                                       (0.56, [(15.6, -18.0), (24.6, -23.4), (32.0, -30.0)], 1.3), (0.68, [(12.6, -22.0), (19.4, -34.0), (27.6, -49.0)], 1.5))):
        limbs += K.leg(f"Step{k}_{j}", cap, share, B(*line), a, wide=wide, hook=1.7, sway=dict(FORE if j % 2 else HIND, phase=1.4 * j))
    prisms += K.plates(jaw, (0.80,), (0.5, 1.6, 3.4)) + K.plates(cap, (0.42,), (0.5, 1.5, 3.0)) + K.plates(side, (0.34, 0.62), (0.5, 1.6, 3.6))
membranes += [K.web("Cap0", "Cap1", 3), K.web("Side0", "Side1", 4), K.web("Jaw0", "Bite0", 2), K.web("Jaw1", "Bite1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Palp{k}", f"Step{k}_0", f"Step{k}_1", f"Step{k}_2", f"Step{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Bite{k}", "Lamp{k}", "Side{k}"] + [f"Ring{{k}}_{j}" for j in range(6)] + [f"Step{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "it was there. now it is here.", grow=[("stream", "Step{k}_3", 0.45, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "one jaw, then the other, then the first again.", grow=[("blade", "Bite{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Jaw{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it eats until it can not walk, and then it digs.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it runs in your shadow because the shadow is cool.", grow=[("thread", "Step{k}_1", 0.45, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Solifuge",
    "premise": "Two jaws bigger than its head in front of a long soft ringed body, on long hooked limbs that never stop.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Camel spider (Galeodes)", "kept": ["two sawing jaws bigger than the head", "the long ringed body", "the front pair held up like feelers"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull has jaws in front of its face"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Flat out from the first moment. It turns in its own length and is already running."},
}
