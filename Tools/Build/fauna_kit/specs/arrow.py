"""The Arrow: a glass needle with hooks round its mouth, two pairs of clear vanes and a tail like a paddle.

THE REAL ANIMAL (Chaetognatha, the arrow worms): a body as clear and stiff as glass, two dark lamps, a fan of grasping hooks each side of the mouth, two pairs of side vanes and one
flat tail vane. It hangs dead still in the water and then is on its prey faster than you can follow.
THE HYPERSEA'S: N = 2, as the real one is from above.
(Until 2026-12-24 it was three bows round a stick.)

PRISMS: 1 on each of the two side vanes, 1 on the tail vane = 3 a side, + 1 sting = 7, the count it always had.
MOTION (science): still, still, one flick of the tail; the body bends side to side and the vanes only steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
BEND = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.7, "pow": 1.8}
GRASP = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.5, 0.7), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.5, 0.15), design="spar", step=3.0, sway=BEND)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hood = K.grown(f"Hood{k}", None, [P(0.4, -1.8), P(0.4, 7.6), P(2.6, 6.8), P(4.8, 3.0), P(5.0, -1.6), P(3.4, -6.0), P(2.6, -8.6)], girth=(1.1, 0.8), design="rib", section=2, step=1.7)
    lamp = K.grown(f"Lamp{k}", f"Hood{k}", [K.along(hood, 0.02)[0]] + [P(*q) for q in loop(2.3, -1.0, 0.9, 0.9, 7)], girth=(1.0, 1.0), design="rib", section=2, step=0.8)
    limbs += [hood, lamp]
    for j in range(6):                                                             # the grasping hooks, a fan of sickles
        base = K.along(hood, 0.46 + 0.052 * j)[0]
        out, front = 8.6 + 0.9 * j, 9.2 - 2.5 * j
        limbs.append(K.grown(f"Hook{k}_{j}", f"Hood{k}", [base, P(out, front - 1.6), P(out + 0.8, front + 2.0), P(out - 2.6 - 0.2 * j, front + 4.6 - 0.3 * j)], girth=(0.8, 0.1), design="spar", section=2, step=1.8, sway=GRASP))
    side = K.grown(f"Side{k}", "Core", [P(0.6, -7.6), P(3.4, -11.0), P(4.0, -24.0), P(3.6, -40.0), P(2.4, -54.0), P(0.5, -LONG - 0.4)], girth=(0.9, 0.6), design="rib", section=2, step=3.0)
    limbs.append(side)
    for name, z0, z1, w in (("Vane", -20.0, -34.0, 11.4), ("Oar", -38.0, -54.0, 13.0)):
        m = z0 + 0.62 * (z1 - z0)
        t0 = min((s / 100 for s in range(101)), key=lambda s: abs(K.along(side, s)[0][2] - z0))
        t1 = min((s / 100 for s in range(101)), key=lambda s: abs(K.along(side, s)[0][2] - z1))
        vane = K.grown(f"{name}{k}", f"Side{k}", [K.along(side, t0)[0], P(w * 0.62, z0 - 3.6), P(w, m), P(w * 0.80, z1 - 0.6), K.along(side, t1)[0]], girth=(0.9, 0.6), design="rib", section=2, step=2.0)
        inner = K.grown(f"{name}Root{k}", f"Side{k}", [K.along(side, t0 + (t1 - t0) * i / 4)[0] for i in range(5)], girth=(0.4, 0.4), design="rib", section=2, step=3.0)
        limbs += [vane, inner]
        membranes.append(K.web(vane, inner, 2))
        for j in range(5):                                                         # the rays of the vane
            q = K.along(inner, 0.14 + 0.18 * j)[0]
            e = K.along(vane, 0.26 + 0.14 * j)[0]
            limbs.append(K.grown(f"{name}Ray{k}_{j}", f"{name}Root{k}", [q, K.lerp(q, e, 0.5), e], girth=(0.3, 0.2), design="vein", section=2, step=4.0))
        prisms += K.plates(vane, (0.56,), (0.5, 1.5, 3.4))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -55.0), P(4.6, -59.4), P(9.6, -67.0), P(10.4, -73.0), P(5.4, -74.6), P(0.4, -73.6)], girth=(0.9, 0.6), design="rib", section=2, step=2.0, sway=BEND)
    limbs.append(fan)
    prisms += K.plates(fan, (0.42,), (0.5, 1.5, 3.4))
membranes += [K.web("Fan0", "Fan1", 5), K.web("Hood0", "Hood1", 2)]
prisms.append(K.sting(tail, -LONG - 14.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "hung in the light: ribbons off the vanes.", grow=[("stream", "Oar{k}", 0.60, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the strike: hooks behind the hooks.", grow=[("blade", "Vane{k}", 0.60, (0.9, 0.0, -0.7), 10.0)], thorns=["Vane{k}", "Oar{k}"], bare=["Side{k}", "Hood{k}", "Fan{k}", "Lamp{k}", "VaneRoot{k}", "OarRoot{k}"] + [f"Hook{{k}}_{j}" for j in range(6)] + [f"{n}Ray{{k}}_{j}" for n in ("Vane", "Oar") for j in range(5)]),
    "Mass": K.form(limbs, N, "the still one: braced vane to vane.", grow=[("prop", "Oar{k}", 0.56, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "glass in dark water: threads trail from its tail.", grow=[("thread", "Fan{k}", 0.62, (0.3, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Arrow",
    "premise": "A glass needle with hooks round its mouth and two pairs of clear vanes. It is for the moment before the strike, which is all you will see of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chaetognatha (arrow worms)", "kept": ["the stiff clear needle of a body", "the fan of grasping hooks", "two pairs of side vanes and a tail vane"],
              "changed": ["a sting past the tail vane"], "vessel": "no hull is an arrow worm"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 30.0, 'mouth_reach': 40.0, 'attack': 'whip', 'turn_rate': 5.0, 'speed_ease': 4.5, 'feel': 'Hangs dead still, then strikes: quick to full speed, heavy in the turn. RT whips the vanes.'},
}


K.solid(SPEC)          # drawn flat, then given its thickness
