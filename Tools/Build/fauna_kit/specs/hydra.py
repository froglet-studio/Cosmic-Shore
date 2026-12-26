"""The Hydra: a slim cup on a stalk, a crown of five long arms thrown open round its mouth, and small ones budding from its side.

THE REAL ANIMAL (Hydra): a tube two cells thick with a sticky foot, a ring of long beaded arms round the mouth, buds that are whole small hydras, and nothing else at all.
THE HYPERSEA'S: N = 5, mouth first. The arms rise from the rim, arch out and trail; the buds sit in a ring half way down the stalk.
(Until 2026-12-24 the arms lay flat in one disc in front and the cup was a bare stick.)

PRISMS: 1 on each arm, 1 on each bud = 10, + 1 sting = 11, the count it always had.
MOTION (science): the arms open slowly one after another, and shut all at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 5, 52.0
REACH = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.5, "pow": 1.5}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(1.0, 0.7), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.0]], girth=(0.6, 0.15), design="spar", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stave = K.grown(f"Stave{k}", None, [P(0.8, 3.0), P(3.6, 1.6), P(6.0, -3.6), P(6.4, -10.0), P(5.0, -19.0), P(3.4, -29.0), P(2.6, -40.0), P(2.8, -48.0), P(5.4, -LONG)], girth=(0.8, 0.6), design="rib", section=2, step=2.8)
    arm = K.grown(f"Arm{k}", f"Stave{k}", [K.along(stave, 0.10)[0], P(11.0, 7.4), P(20.0, 9.6), P(29.0, 5.6), P(35.0, -4.0), P(38.0, -16.0), P(42.6, -26.0), P(48.0, -31.0)], girth=(1.9, 0.3), design="spar", section=3, step=2.8, sway=REACH)
    limbs += [stave, arm]
    bud = K.grown(f"Bud{k}", f"Stave{k}", [K.along(stave, 0.56)[0], P(7.0, -30.6), P(11.0, -29.0), P(14.0, -26.0)], girth=(1.6, 1.8), design="spar", section=3, step=1.8)
    limbs.append(bud)
    for j, (r, z) in enumerate(((13.4, -18.6), (18.4, -20.0), (21.4, -25.0))):       # each bud opens arms of its own
        limbs.append(K.grown(f"Sprig{k}_{j}", f"Bud{k}", [K.along(bud, 0.99)[0], P(0.5 * (14.0 + r) - (0.8 if j == 0 else 0.0), 0.5 * (-26.0 + z) + 1.0), P(r, z)], girth=(0.7, 0.1), design="spar", section=2, step=2.2, sway=REACH))
    prisms += K.plates(arm, (0.58,), (0.5, 1.4, 3.4)) + K.plates(bud, (0.60,), (0.5, 1.3, 2.6))
membranes += [K.web(f"Stave{k}", f"Stave{(k + 1) % N}", 5) for k in range(N)]
prisms.append(K.sting(tail, -LONG - 9.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the slow opening: ribbons off the ends of the arms.", grow=[("stream", "Arm{k}", 0.97, (0.4, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the snap: hooks along every arm.", grow=[("blade", "Arm{k}", 0.62, (1.0, 0.0, -0.4), 10.0)], thorns=["Arm{k}"], bare=["Stave{k}"]),
    "Mass": K.form(limbs, N, "the old stalk: braced round its foot.", grow=[("prop", "Stave{k}", 0.80, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "cast wide in still water: threads run on from the arms.", grow=[("thread", "Arm{k}", 0.97, (0.2, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Hydra",
    "premise": "A slim cup on a stalk, with a crown of five long arms thrown open and small ones budding from its side. It is for patience: it waits, and it is never only one.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hydra (freshwater polyp)", "kept": ["the slim cup on a stalk", "the crown of long arms", "buds that are small hydras"],
              "changed": ["it drifts mouth first", "five of everything", "a sting under the foot"], "vessel": "no hull is a polyp"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 18.0, 'mouth_reach': 46.0, 'attack': 'whip', 'turn_rate': 4.0, 'speed_ease': 1.2, 'suction': {'shape': 'all'}, 'body_radius': 22.0, 'aim_cone': 160.0, 'feel': 'Barely moves: drift into place and let the five long arms sting whatever comes near, on any side.'},
}
