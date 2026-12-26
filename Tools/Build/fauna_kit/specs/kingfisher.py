"""The Kingfisher: a dagger of a bill nearly as long as the body, a big crested head, and hardly any tail.

THE REAL ANIMAL (Alcedo atthis): a straight heavy bill, a head too large for it, short round wings, a stub of a tail. It drops into the water bill first.
THE HYPERSEA'S: N = 2, seen from above, wings half shut in the dive.

PRISMS: 2 on the front edge of the wing, 2 on its hem, 1 on the flank = 5 a side, + 1 sting = 11.
MOTION (science): a fast whirr, then a held dive.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 29.0
FORE = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -19.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FLAP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    Q = lambda r, z, a=a: K.polar(r, a, z)          # by the heart, which sits in the bill
    P = lambda r, z, a=a: K.polar(r, a, z - 10.0)
    U = lambda r, z, a=a: K.lifted(r, a, z - 10.0, 0.12 * r)
    bill = rib(f"Bill{k}", None, [Q(0.3, -1.8), Q(0.2, 9.5), Q(0.9, 5.4), Q(1.9, -0.6), Q(2.9, -5.4)], (0.7, 1.0), 1.6)
    crown = rib(f"Crown{k}", f"Bill{k}", [K.along(bill, 0.98)[0], P(5.4, 2.0), P(6.4, -2.0), P(5.4, -6.0), P(3.0, -9.6)], (1.1, 0.9), 1.6)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.16)[0]] + [P(*q) for q in loop(3.6, 0.2, 0.9, 0.9, 8)], (1.2, 1.2), 0.8)
    limbs += [bill, crown, lamp]
    for j, (r, z) in enumerate(((8.6, -10.4), (6.4, -13.2), (3.4, -14.6))):          # the crest, blown back
        limbs.append(rib(f"Crest{k}_{j}", f"Crown{k}", [K.along(crown, 0.86 + 0.06 * j)[0], P(0.5 * (r + 4.8), 0.5 * (z - 5.0) + 0.8), P(r, z)], (0.8, 0.2), 1.6))
    side = rib(f"Side{k}", "Core", [P(0.6, -7.0), P(4.6, -8.6), P(6.4, -13.0), P(4.4, -17.4), P(0.6, -LONG + 10.0)], (1.1, 0.8), 1.8)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -8.4), U(8.0, -7.6), U(15.0, -5.0), U(22.0, -6.6), U(28.0, -13.0), U(31.0, -22.0)], (1.4, 0.7), 2.4, sway=FLAP)
    hem = [P(0.6, -15.6)]
    for r, z in ((9.0, -19.0), (13.0, -23.0), (17.4, -26.4), (21.8, -28.6), (26.0, -28.4)):
        hem += [U(r - 1.6, z + 2.6), U(r, z)]
    hind = rib(f"Hind{k}", "Core", hem + [U(30.6, -22.6)], (0.9, 0.5), 2.0, sway=FLAP)
    limbs += [side, lead, hind]
    membranes.append(K.web(lead, hind, 5))
    fan = rib(f"Fan{k}", "Core", [P(0.5, -LONG + 11.0), P(1.8, -LONG + 9.0), P(3.0, -LONG + 4.0), P(3.0, -LONG + 0.6), P(0.3, -LONG)], (1.0, 0.6), 1.8, sway=SWING)
    limbs.append(fan)
    prisms += K.plates(lead, (0.42, 0.72), (0.5, 1.5, 3.2)) + K.plates(hind, (0.40, 0.72), (0.5, 1.4, 3.0)) + K.plates(side, (0.55,), (0.5, 1.5, 3.2))
membranes += [K.web("Bill0", "Bill1", 4), K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3), K.web("Crown0", "Crown1", 4)]
prisms.append(K.sting(tail, -LONG - 14.6, 4.6))
SKIN = ["Side{k}", "Crown{k}", "Lamp{k}", "Fan{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the blue line down the river, already gone.", grow=[("stream", "Lead{k}", 0.97, (0.4, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the dive: every feather an edge.", grow=[("blade", "Hind{k}", 0.50, (0.3, 0.0, -1.0), 8.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "on its post, waiting, as if carved there.", grow=[("prop", "Lead{k}", 0.50, (0.3, 0.0, 1.0), 6.0)]),
    "Space": K.form(limbs, N, "a flash seen from the far bank.", grow=[("thread", "Lead{k}", 0.97, (1.0, 0.0, -0.5), 24.0)]),
}


SPEC = {
    "species": "Kingfisher",
    "premise": "A dagger of a bill nearly as long as its body, a big crested head, short wings half shut, and hardly any tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common kingfisher (Alcedo atthis)", "kept": ["the dagger bill", "the oversized crested head", "short round wings", "the stub of a tail"],
              "changed": ["no up: two faces the same", "a sting behind the stub"], "vessel": "no hull is mostly bill"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "A dart: it goes where the bill points, very fast, and stops dead."},
}
