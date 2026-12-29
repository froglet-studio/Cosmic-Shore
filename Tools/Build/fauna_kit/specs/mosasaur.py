"""The Mosasaur: a long wedge of a jaw full of cone teeth, a barrel of a body, four long pointed paddles, and a long snaking tail that is all one fin.

THE REAL ANIMAL (Mosasaurus hoffmannii): a monitor lizard that went to sea and grew as long as a bus.
THE HYPERSEA'S: N = 2, seen from above, with the tail fin laid out flat on both sides. The Ichthyosaur is a drop with a beak; this is a serpent with paddles.

PRISMS: 3 on the flank and 1 on the paddle a side, + 1 sting = 9.
MOTION (science): the front rides steady and the long tail does the swimming; the paddles only steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.8, "pow": 1.9}
S = 7.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    jaw = rib(f"Prow{k}", None, [P(2.6, 5.4), P(5.0, 5.0), P(4.6, 11.0), P(3.5, 17.0), P(2.1, 23.0), P(0.2, 26.6)], (1.6, 1.0), 1.5,
              barbs={"count": 11, "length": [1.6, 1.1], "angle": 78.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.22, "to": 0.94, "flutter": 0.0})
    side = rib(f"Side{k}", None, [P(2.6, 5.4), P(5.6, 1.6), P(6.2, -3.0), P(6.4, -8.0), P(8.4, -15.0), P(10.4, -24.0), P(8.2, -36.0), P(4.8, -47.0), P(3.0, -60.0), P(2.0, -74.0), P(1.0, -86.0)], (1.6, 0.9), 2.6, sway=WAVE)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.05)[0]] + [P(*q) for q in loop(3.0, 2.6, 0.9, 1.2, 8)], (1.3, 1.3), 0.9)
    limbs += [jaw, side, lamp]
    for tag, s, front, rear, g in (("Fore", 0.18, ((14.6, -13.4), (19.6, -18.6), (22.0, -27.0)), ((12.6, -20.6), (17.0, -25.6), (21.6, -27.8)), FORE), ("Hind", 0.44, ((12.0, -44.0), (15.6, -49.4), (17.0, -57.0)), ((9.4, -49.6), (13.0, -55.0), (16.6, -57.8)), HIND)):
        lead = rib(f"{tag}{k}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in front], (1.8, 0.6), 2.0, sway=g)
        back = rib(f"{tag}Hem{k}", f"Side{k}", [K.along(side, s + 0.07)[0]] + [P(*q) for q in rear], (0.9, 0.5), 2.0, sway=g)
        limbs += [lead, back]
        membranes.append(K.web(lead, back, 3))
        if tag == "Fore":
            prisms += K.plates(lead, (0.42,), (0.5, 1.6, 3.4))
    sail = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.66)[0], P(4.0, -62.0), P(5.4, -70.0), P(5.7, -78.0), P(4.0, -86.0), P(0.4, -93.0)], (1.4, 0.6), 2.2, sway=WAVE)
    limbs.append(sail)
    for j in range(5):          # rays across the one long fin
        q = K.along(sail, 0.24 + 0.14 * j)[0]
        c = K.rz(q)
        limbs.append(rib(f"Ray{k}_{j}", f"Fluke{k}", [q, K.polar(0.5 * c[0], a, c[1] + 2.6), K.polar(0.3, a, c[1] + 4.4)], (0.7, 0.5), 2.2, sway=WAVE))
    prisms += K.plates(side, (0.24, 0.36, 0.52), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 4), K.web("Prow0", "Prow1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "HindHem{k}"] + [f"Ray{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the wave behind the wave.", grow=[("stream", "Fore{k}", 0.9, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a mouth with a sea behind it.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the reason other things stay small.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "a shape a long way down, turning.", grow=[("thread", "Hind{k}", 0.9, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Mosasaur",
    "premise": "A lizard the size of a street, with paddles. It has not noticed you. It has not noticed the street.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mosasaurus hoffmannii", "kept": ["the wedge of a jaw with cone teeth", "four pointed paddles", "a long swimming tail with a fin"],
              "changed": ["the tail fin laid flat on both sides", "a sting past it"], "vessel": "no hull is a lizard"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Slow to start and very hard to stop. The tail does the work; hold on behind the jaw."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
