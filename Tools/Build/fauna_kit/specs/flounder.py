"""The Flounder: a fish that lies down. A broad flat oval edged all the way round by one frill of fine rays, two lamps close together by the mouth, rings of spots, and a short round fan of a tail.

THE REAL ANIMAL (Paralichthys): it lies on the sand and takes the sand's pattern, and one of its eyes has walked round to join the other.
THE HYPERSEA'S: N = 2, seen from above. The Ray is wings and a whip; this is an oval with a frill.

PRISMS: 2 on the frill, 1 on the flank and 1 on the fan a side, + 1 sting = 9.
MOTION (science): a wave runs down the frill from front to back and the body slides without moving.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 45.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

RIPPLE = {"dir": [1, 0, 0], "amp": 3.4, "waves": 1.6, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", "Core", [P(0.5, -1.8), P(2.6, -0.6), P(6.4, -4.6), P(11.6, -11.0), P(14.6, -19.0), P(13.6, -28.0), P(9.0, -36.0), P(4.2, -41.6), P(2.8, -LONG)], (1.6, 1.2), 2.0)
    gill = rib(f"Gill{k}", f"Side{k}", [K.along(side, 0.26)[0], P(8.0, -12.6), P(5.6, -14.4), P(2.4, -13.4), P(0.4, -12.6)], (1.4, 1.0), 1.6)
    jaw = rib(f"Jaw{k}", f"Side{k}", [K.along(side, 0.05)[0], P(1.6, 1.4), P(3.8, 0.6), P(4.6, -2.0), K.along(side, 0.12)[0]], (1.2, 1.0), 1.2)
    lamp = rib(f"Lamp{k}", f"Gill{k}", [K.along(gill, 0.72)[0]] + [P(*q) for q in loop(2.8, -7.6, 1.6, 1.8, 9)], (1.5, 1.4), 1.0)
    limbs += [side, gill, jaw, lamp]
    outer = [K.along(side, 0.14)[0]]
    rays = []
    for j in range(11):          # the frill, widest at the middle
        s = 0.17 + 0.063 * j
        q = K.rz(K.along(side, s)[0])
        w = 1.6 + 5.2 * math.sin(math.pi * (j + 0.7) / 11.6)
        outer.append(P(q[0] + w * 0.92, q[1] - w * 0.42))
        rays.append((s, outer[-1]))
    frill = rib(f"Frill{k}", f"Side{k}", outer + [K.along(side, 0.86)[0]], (0.9, 0.7), 2.2, sway=RIPPLE)
    limbs.append(frill)
    for j, (s, tip) in enumerate(rays):
        limbs.append(rib(f"Ray{k}_{j}", f"Side{k}", [K.along(side, s)[0], tip], (0.8, 0.5), 3.0, sway=RIPPLE))
    for j, (r, z, w) in enumerate(((7.4, -20.6, 1.9), (3.6, -27.0, 1.5), (7.0, -31.2, 1.4))):          # rings of spots
        start = K.along(side, (0.46, 0.60, 0.68)[j])[0] if j != 1 else [0, 0, z]
        limbs.append(rib(f"Spot{k}_{j}", f"Side{k}" if j != 1 else "Core", [start] + [P(*q) for q in loop(r, z, w, w, 8)], (1.0, 1.0), 1.1))
    fan = []
    for j, (r, z) in enumerate(((1.4, -58.6), (5.0, -57.8), (8.0, -55.0))):
        fan.append(rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 1.0)[0] if j == 2 else P(2.6 - 0.9 * (1 - j), -LONG + 0.4), P((r + 2.4) / 2 + 0.5, (z - LONG) / 2), P(r, z)], (1.1, 0.8), 2.2, sway=SWING))
    limbs += fan
    membranes += [K.web(fan[0], fan[1], 2), K.web(fan[1], fan[2], 2)]
    prisms += K.plates(frill, (0.40, 0.66), (0.5, 1.5, 3.4)) + K.plates(side, (0.50,), (0.5, 1.6, 3.6)) + K.plates(fan[2], (0.55,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 5), K.web("Fan0_0", "Fan1_0", 2)]
prisms.append(K.sting(tail, -LONG - 13.8, 5.0))
SKIN = ["Gill{k}", "Jaw{k}", "Lamp{k}"] + [f"Ray{{k}}_{j}" for j in range(11)] + [f"Spot{{k}}_{j}" for j in range(3)] + ["Fan{k}_0", "Fan{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the whole floor slid a little to the left.", grow=[("stream", "Frill{k}", 0.55, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the sand opened, and shut.", grow=[("blade", "Jaw{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fan{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat, and patient, and there all along.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a frill as wide as the water lets it.", grow=[("thread", "Frill{k}", 0.5, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "thin": True,
    "species": "Flounder",
    "premise": "A broad flat oval edged all round by one frill of fine rays, two lamps close together by the mouth, and a short round fan of a tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 4.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Flounder (Paralichthys)", "kept": ["the flat oval", "one frill all round", "two lamps close together", "rings of spots"],
              "changed": ["no up: both faces have the lamps", "a sting past the fan"], "vessel": "no hull lies down"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "A long still glide on a rippling edge. Lift off, slide, settle, vanish."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
