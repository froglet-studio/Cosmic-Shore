"""The Cephalaspis: a head shaped like a horseshoe, its two points swept back, two small eyes set close together on top, a paddle behind each point, and a thin tapering body ringed with narrow plates.

THE REAL ANIMAL (Cephalaspis lyelli): a fish from before jaws, four hundred million years ago, mostly helmet.
THE HYPERSEA'S: N = 2, seen from above, the tail fin laid flat. The Horseshoe Crab is a dome with a spike; this is a crescent with a fish behind it.

PRISMS: 2 on the shield's rim, 1 on the paddle and 1 on the flank a side, + 1 sting = 9.
MOTION (science): the shield cannot bend, so the whole back half swings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.6, "pow": 1.8}
S = 5.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 19.0], [0, 0, -LONG - 38.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    rim = rib(f"Helm{k}", None, [P(0.3, 2.6), P(0.2, 14.4), P(5.6, 13.6), P(12.0, 9.0), P(16.4, 2.0), P(18.6, -7.0), P(19.2, -16.0), P(18.0, -25.0)], (1.8, 0.9), 1.9)
    brim = rib(f"Brim{k}", "Core", [P(0.6, -9.0), P(4.6, -8.6), P(9.0, -8.4), P(12.0, -9.6), P(14.2, -14.0), P(15.6, -19.0), P(17.7, -24.6)], (1.3, 0.9), 1.9)
    back = rib(f"Dome{k}", "Core", [P(0.6, 4.4), P(4.4, 3.6), P(8.0, 0.0), P(9.4, -4.4), P(9.0, -8.2)], (0.9, 0.8), 1.8)
    lamp = rib(f"Lamp{k}", "Core", [P(0.6, 0.4)] + [P(*q) for q in loop(2.9, 0.0, 1.2, 1.4, 8)], (1.4, 1.4), 0.8)
    limbs += [rim, brim, back, lamp]
    side = rib(f"Side{k}", "Core", [P(0.6, -9.0), P(6.0, -10.0), P(6.0, -15.0), P(5.0, -24.0), P(3.4, -34.0), P(2.0, -44.0), P(1.0, -52.0)], (1.4, 0.9), 2.2, sway=WAVE)
    limbs.append(side)
    for j in range(7):          # narrow plates, hoop behind hoop
        s = 0.24 + 0.095 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Hoop{k}_{j}", f"Side{k}", [K.along(side, s)[0], K.polar(0.55 * q[0], a, q[1] + 1.8), K.polar(0.25, a, q[1] + 2.4)], (0.9, 0.9), 1.6, sway=WAVE))
    fin = rib(f"Paddle{k}", f"Side{k}", [K.along(side, 0.13)[0], P(10.4, -13.0), P(13.6, -18.0), P(13.4, -26.0)], (1.4, 0.6), 1.8, sway=FORE)
    vein = rib(f"Ray{k}", f"Side{k}", [K.along(side, 0.21)[0], P(8.4, -17.4), P(10.4, -22.0), P(13.0, -26.6)], (0.9, 0.5), 1.8, sway=FORE)
    membranes.append(K.web(fin, vein, 3))
    fork = rib(f"Fork{k}", f"Side{k}", [K.along(side, 0.88)[0], P(3.0, -50.0), P(4.6, -56.0), P(3.6, -63.0), P(0.4, -69.0)], (1.4, 0.5), 2.0, sway=WAVE)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 1.0)[0], P(0.8, -56.0), P(0.7, -62.0), P(0.3, -68.4)], (0.8, 0.5), 2.0, sway=WAVE)
    limbs += [fin, vein, fork, hem]
    membranes += [K.web(rim, brim, 4), K.web(fork, hem, 3)]
    prisms += K.plates(rim, (0.60, 0.80), (0.5, 1.7, 3.6)) + K.plates(side, (0.40,), (0.5, 1.5, 3.2)) + K.plates(fin, (0.46,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 4)]
prisms.append(K.sting(tail, -LONG - 37.6, 5.0))
SKIN = ["Lamp{k}", "Ray{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "a hat going somewhere.", grow=[("stream", "Helm{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "two points and no apology.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Helm{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the oldest helmet there is.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the first face, and how surprised it was.", grow=[("thread", "Paddle{k}", 0.45, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Cephalaspis",
    "premise": "A horseshoe with a fish behind it. It was here before jaws were invented and still thinks they are a fad.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cephalaspis lyelli", "kept": ["the horseshoe of a head shield", "two eyes close together on top", "a paddle behind each point", "narrow plates in rings"],
              "changed": ["the tail fin laid flat", "a sting past it"], "vessel": "no hull wears a crescent"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "The front never bends and the back never stops. Lean the crescent and the rest follows."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
