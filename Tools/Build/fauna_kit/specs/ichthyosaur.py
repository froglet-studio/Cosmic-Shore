"""The Ichthyosaur: a long thin toothed beak, eyes as big as plates set just behind it, a smooth body like a drop, two broad paddles in front and two small ones behind, and a tall crescent of a tail.

THE REAL ANIMAL (Ichthyosaurus and Ophthalmosaurus): a lizard that turned itself into a fish, with the biggest eyes anything has had.
THE HYPERSEA'S: N = 2, seen from above, with the crescent laid flat. The Plesiosaur is all neck; this has none.

PRISMS: 3 on the flank and 1 on the paddle a side, + 1 sting = 9.
MOTION (science): the front half is stiff; the wave is all in the tail, and the paddles steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.6, "pow": 2.2}
S = 7.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 13.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    beak = rib(f"Beak{k}", None, [P(2.6, 5.6), P(2.3, 9.0), P(1.7, 15.0), P(1.2, 20.6), P(0.2, 24.0)], (1.2, 0.8), 1.6,
               barbs={"count": 7, "length": [1.7, 1.2], "angle": 80.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.12, "to": 0.92, "flutter": 0.0})
    side = rib(f"Side{k}", None, [P(2.6, 5.6), P(3.8, 3.4), P(6.4, -1.6), P(9.4, -9.0), P(10.6, -20.0), P(8.4, -31.0), P(5.0, -42.0), P(2.8, -52.0), P(1.6, -60.0)], (1.5, 0.9), 2.4, sway=WAVE)
    eye = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.10)[0]] + [P(*q) for q in loop(6.4, 0.8, 2.7, 2.9, 11)], (1.6, 1.6), 1.5)
    iris = rib(f"Iris{k}", f"Lamp{k}", [K.along(eye, 0.30)[0]] + [P(*q) for q in loop(6.5, 0.8, 1.0, 1.1, 8)], (1.0, 1.0), 0.9)
    limbs += [beak, side, eye, iris]
    for tag, s, pts, back, wide, sway in (("Fore", 0.26, ((16.0, -13.0), (22.0, -18.6), (25.6, -26.0)), ((14.4, -20.4), (18.6, -25.6), (25.0, -27.2)), 2.0, "FORE"), ("Hind", 0.62, ((12.0, -38.0), (15.6, -42.0), (17.4, -46.6)), ((9.4, -40.6), (12.4, -45.0), (17.0, -47.4)), 1.5, "HIND")):
        g = FORE if sway == "FORE" else HIND
        lead = rib(f"{tag}{k}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in pts], (wide, 0.7), 2.0, sway=g)
        rear = rib(f"{tag}Hem{k}", f"Side{k}", [K.along(side, s + 0.11)[0]] + [P(*q) for q in back], (0.9, 0.6), 2.0, sway=g)
        limbs += [lead, rear]
        membranes.append(K.web(lead, rear, 3))
        if tag == "Fore":
            prisms += K.plates(lead, (0.40,), (0.5, 1.7, 3.6))
    horn = rib(f"Moon{k}", f"Side{k}", [K.along(side, 1.0)[0], P(6.0, -63.0), P(12.6, -69.0), P(18.0, -78.0)], (2.0, 0.4), 2.0, sway=WAVE)
    inner = rib(f"Crescent{k}", f"Side{k}", [K.along(side, 1.0)[0], P(0.6, -66.0), P(6.4, -68.6), P(12.6, -73.0), P(17.8, -78.4)], (0.9, 0.5), 2.0, sway=WAVE)
    limbs += [horn, inner]
    membranes.append(K.web(horn, inner, 3))
    prisms += K.plates(side, (0.36, 0.52, 0.72), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 4)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Iris{k}", "HindHem{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the fish that was a lizard, going past.", grow=[("stream", "Fore{k}", 0.9, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "two hundred teeth in a straight line.", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "smooth, heavy and full of eyes.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "seeing in the place where there is nothing to see by.", grow=[("thread", "Fore{k}", 0.95, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Ichthyosaur",
    "premise": "A long toothed beak, eyes like dinner plates and a crescent for a tail. It used to walk. It thought better of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ichthyosaurus and Ophthalmosaurus", "kept": ["the long toothed beak", "enormous eyes", "four paddles, the front pair bigger", "a crescent tail"],
              "changed": ["the crescent laid flat", "a sting past it"], "vessel": "no hull has eyes like this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Quick, smooth and stiff in front. The tail does everything."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
