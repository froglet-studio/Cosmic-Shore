"""The Siskin: a finch, small and round, with a sharp cone of a bill, short blunt wings crossed by two bars, and a short square tail with a small notch.

THE REAL ANIMAL (Spinus spinus): it bounds, a burst of beats and then a drop with the wings shut, and feeds in chattering flocks.
THE HYPERSEA'S: N = 2, seen from above. Redrawn 2026-12-25 from a four-fanned sketch, on the same thirteen prisms.

PRISMS: 2 on the wing's front, 2 on its bars, 1 on the flank and 1 on the tail a side, + 1 sting = 13.
MOTION (science): a burst of quick beats, then a rest.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 22.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FLAP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 3.4), P(1.8, 3.2), P(3.1, 1.2), P(3.3, -1.6), P(3.8, -5.8)], (1.2, 1.0), 1.4)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.50)[0], P(1.5, 4.8), P(0.8, 7.0), P(0.2, 8.6)], (1.3, 1.0), 0.9)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.64)[0]] + [P(*q) for q in loop(2.2, 0.9, 0.6, 0.7, 7)], (1.0, 1.0), 0.8)
    side = rib(f"Side{k}", "Core", [P(0.6, -4.8), P(5.0, -6.8), P(6.2, -11.0), P(5.2, -17.0), P(3.0, -LONG)], (1.1, 0.8), 1.8)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -6.4), U(7.0, -4.0), U(12.0, -2.4), U(17.4, -4.4), U(23.2, -9.0), U(27.0, -16.4)], (1.6, 0.7), 2.4, sway=FLAP)
    pts = [P(0.6, -14.0)]
    for r, z in ((8.6, -15.4), (12.4, -16.4), (16.0, -18.0), (19.6, -20.2), (23.2, -21.4), (26.4, -20.6)):          # each feather a round end
        pts += [U(r - 1.8, z + (0.8 if r < 15 else 2.8)), U(r, z)]
    hem = rib(f"Hem{k}", "Core", pts + [U(26.9, -17.0)], (1.0, 0.6), 1.9, sway=FLAP)
    limbs += [crown, bill, lamp, side, lead, hem]
    membranes.append(K.web(lead, hem, 6))
    bars = []
    for j, f in enumerate((0.36, 0.60)):          # the two bars
        row = []
        for s in (0.30, 0.42, 0.54, 0.66, 0.78):
            u = (s - 0.30) / 0.48
            p, q = K.along(lead, s)[0], U(9.0 + 16.0 * u, -15.0 - 4.0 * u)
            row.append([p[i] + (q[i] - p[i]) * f for i in range(3)])
        start = K.along(lead, 0.26)[0]
        bars.append(rib(f"Bar{k}_{j}", f"Lead{k}", [start] + row, (2.0, 1.6), 2.0, sway=FLAP))
    limbs += bars
    rods = []          # a short straight tail with a small notch
    for j, (r0, r1, L) in enumerate(((0.4, 0.8, 12.4), (1.5, 2.9, 13.6), (2.6, 5.0, 14.6))):
        rods.append(rib(f"Rod{k}_{j}", f"Side{k}" if j == 2 else "Core", [K.along(side, 1.0)[0] if j == 2 else P(r0, -LONG + 0.8), P((r0 + r1) / 2, -LONG - 0.5 * L), P(r1, -LONG - L)], (1.0, 1.0), 2.0, sway=SWING))
    limbs += rods
    membranes += [K.web(rods[j], rods[j + 1], 2) for j in range(2)]
    prisms += K.plates(lead, (0.52, 0.76), (0.5, 1.5, 3.0)) + K.plates(bars[0], (0.60,), (0.5, 1.4, 2.8)) + K.plates(bars[1], (0.60,), (0.5, 1.4, 2.8)) + K.plates(side, (0.46,), (0.5, 1.4, 3.0)) + K.plates(rods[2], (0.56,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 3), K.web("Crown0", "Crown1", 2), K.web("Rod0_0", "Rod1_0", 2)]
prisms.append(K.sting(tail, -LONG - 14.8, 4.6))
SKIN = ["Side{k}", "Crown{k}", "Bill{k}", "Lamp{k}", "Hem{k}"] + [f"Rod{{k}}_{j}" for j in range(3)] + ["Bar{k}_0", "Bar{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "up, up, up, and let go.", grow=[("stream", "Lead{k}", 0.97, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "fifty small voices, all about you.", grow=[("blade", "Hem{k}", 0.5, (1.0, 0.0, -0.3), 8.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a crop full of seed.", grow=[("prop", "Hem{k}", 0.3, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one call, from the top of the highest tree.", grow=[("thread", "Lead{k}", 0.97, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Siskin",
    "premise": "A small round finch with a sharp cone of a bill, short blunt wings crossed by two bars, and a short notched tail.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 2.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eurasian siskin (Spinus spinus)", "kept": ["the cone of a bill", "two bars across each wing", "the notched tail", "the bounding flight"],
              "changed": ["no up: two faces the same", "a sting out of the notch"], "vessel": "no hull bounds"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 1.4, "feel": "A burst of beats throws it up, then it folds and falls. You steer it in hops."},
}
