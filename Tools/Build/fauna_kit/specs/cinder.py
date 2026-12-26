"""The Cinder: a frigatebird. Two huge thin wings bent like a drawn bow, a tail cut into a deep fork, a long hooked front and a swollen pouch under it.

THE REAL ANIMAL (Fregata): the largest wing for its weight of any bird, black, sharply bent at the wrist and pointed, a forked tail it scissors open and shut, a long bill hooked at the tip, a red pouch.
THE HYPERSEA'S: N = 2, seen from above. It was a three-sided sketch of a hawk; it keeps its thirteen prisms.

PRISMS: 3 on the front edge, 2 on the rear hem, 1 on the fork, a side (12) + 1 sting = 13.
MOTION (science): almost none: a deep slow beat, then a long hang; the fork does the steering.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
STROKE = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 1.8}


def loop(r, z, rr, rz, n=8):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.5, 0.8), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 34.0]], girth=(0.5, 0.15), design="spar", step=3.2, sway=SWING)
limbs, membranes, prisms = [tail], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.13, a=a: K.lifted(r, a, z - 5.6, h * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 4.6), P(2.0, 4.2), P(3.0, 1.4), P(2.6, -2.8), P(2.0, -6.0)], (1.1, 0.9), 1.5)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.42)[0], P(1.1, 7.0), P(0.9, 10.4), P(1.5, 12.4), P(0.9, 13.6), P(0.2, 12.6)], (0.9, 0.7), 1.2)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.58)[0]] + [P(*q) for q in loop(1.8, 1.8, 0.6, 0.7)], (0.9, 0.9), 0.7)
    pouch = rib(f"Pouch{k}", "Core", [P(0.5, -2.4), P(3.4, -3.6), P(4.6, -7.0), P(3.4, -10.6), P(0.5, -11.8)], (1.4, 1.3), 1.5)
    side = rib(f"Side{k}", "Core", [P(0.6, -10.8), P(3.6, -13.0), P(4.0, -18.0), P(3.0, -25.0), P(1.6, -LONG + 0.4)], (1.0, 0.7), 2.2)
    lead = rib(f"Pinion{k}", "Core", [P(0.6, -14.6), U(8.0, -7.6), U(18.0, -1.4), U(27.0, 1.8), U(33.0, 0.4), U(44.0, -9.0), U(56.0, -22.0), U(63.0, -31.0)], (1.5, 0.5), 3.0, sway=STROKE)
    hem = [P(0.6, -23.0)]
    for r, z in ((6.0, -16.6), (12.0, -12.6), (18.0, -9.0), (24.0, -7.0), (30.0, -7.4), (36.0, -11.0), (42.0, -15.6), (48.0, -21.0), (54.0, -26.4)):
        hem += [U(r, z - 2.2), U(r + 3.0, z - 0.8)]
    rear = rib(f"Strake{k}", "Core", hem + [U(62.4, -31.6)], (0.9, 0.5), 3.0, sway=STROKE)
    limbs += [crown, bill, lamp, pouch, side, lead, rear]
    membranes.append(K.web(lead, rear, 4))
    outer = rib(f"Fork{k}", "Core", [P(0.6, -LONG + 4.0), P(3.6, -LONG - 1.0), P(6.4, -LONG - 12.0), P(9.6, -LONG - 24.0), P(12.0, -LONG - 33.0)], (1.1, 0.5), 2.4, sway=SWING)
    inner = rib(f"Prong{k}", "Core", [P(0.4, -LONG + 0.6), P(1.2, -LONG - 7.0), P(4.6, -LONG - 15.0), P(8.4, -LONG - 25.0), P(12.0, -LONG - 33.0)], (0.9, 0.5), 2.4, sway=SWING)
    limbs += [outer, inner]
    membranes.append(K.web(outer, inner, 3))
    prisms += K.plates(lead, (0.24, 0.48, 0.74), (0.5, 1.7, 4.0)) + K.plates(rear, (0.34, 0.66), (0.5, 1.6, 3.6)) + K.plates(outer, (0.52,), (0.5, 1.6, 3.6))
membranes += [K.web("Pouch0", "Pouch1", 2), K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Crown{k}", "Bill{k}", "Lamp{k}", "Pouch{k}", "Prong{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a week in the air without coming down.", grow=[("stream", "Fork{k}", 0.97, (0.3, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "it has seen somebody else's supper.", grow=[("blade", "Strake{k}", 0.45, (0.1, 0.0, -1.0), 9.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the pouch is full, and so is the sky.", grow=[("prop", "Strake{k}", 0.30, (0.1, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "so high that the storm is below it.", grow=[("thread", "Pinion{k}", 0.97, (0.5, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Cinder",
    "premise": "Two huge thin wings bent like a drawn bow and a deep fork behind. It is for never coming down: it takes what it needs from others, in the air.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fregata magnificens (magnificent frigatebird)", "kept": ["wings bent like a bow", "the deep fork", "the long hooked bill", "the pouch"],
              "changed": ["the pouch is on both faces", "a sting between the prongs"], "vessel": "no hull is a frigatebird"},
    "possession": {"top_speed": 40.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "It hangs. Then the fork opens and it comes round far faster than its size."},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
}
