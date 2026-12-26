"""The ViolinBeetle: a paper-thin beetle in the outline of a violin: a long narrow neck for a scroll, a slim waist, and wide leaf-thin edges spreading far out round a small body.

THE REAL ANIMAL (Mormolyce phyllodes): flat enough to live between the shelves of a bracket fungus.
THE HYPERSEA'S: N = 2, seen from above. Other beetles are domes; this one is an outline.

PRISMS: 3 on the rim and 1 on the neck shield a side, + 1 sting = 9.
MOTION (science): the wide edges ripple very slowly; the long feelers sweep.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

RIM = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.7, 4.6), P(2.0, 8.0), P(2.7, 12.0), P(2.5, 15.6), P(1.6, 18.0), P(0.3, 18.8)], (1.4, 1.1), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.52)[0]] + [P(*q) for q in loop(3.4, 12.8, 0.8, 1.0, 7)], (1.4, 1.4), 0.8)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.70)[0], P(8.0, 17.6), P(16.0, 14.0), P(24.0, 5.0), P(29.6, -7.0), P(32.0, -20.0)], (0.9, 0.5), 2.4, sway=FORE)
    neck = rib(f"Shield{k}", None, [P(1.7, 4.6), P(4.4, 3.0), P(7.2, -1.0), P(7.6, -6.0), P(5.4, -10.6), P(2.4, -13.0), P(0.3, -13.4)], (1.4, 1.0), 1.5)
    limbs += [cap, lamp, feel, neck]
    body = rib(f"Side{k}", "Core", [P(0.3, -14.0), P(3.2, -15.0), P(5.6, -20.0), P(6.4, -28.0), P(5.6, -37.0), P(3.0, -44.0), P(0.3, -46.4)], (1.4, 1.1), 1.9)
    rim = rib(f"Rim{k}", f"Side{k}", [K.along(body, 0.10)[0], P(6.0, -13.0), P(10.6, -13.4), P(15.4, -17.6), P(18.4, -25.0), P(19.0, -34.0), P(16.6, -43.0), P(11.4, -50.6), P(6.0, -54.6), P(3.0, -55.0), P(2.4, -50.0), K.along(body, 0.92)[0]], (1.5, 1.0), 2.1, sway=RIM)          # the leaf edge
    limbs += [body, rim]
    for j, (s, sb, m) in enumerate(((0.24, 0.24, 0.0), (0.36, 0.36, 0.6), (0.47, 0.50, 0.2), (0.59, 0.64, -0.6), (0.70, 0.78, -1.0))):          # veins from the body to the rim
        p, q = K.along(rim, s)[0], K.along(body, sb)[0]
        c = MID(p, q)
        limbs.append(rib(f"Vein{k}_{j}", f"Side{k}", [q, [c[0], c[1], c[2] + m], p], (0.7, 0.6), 2.0, sway=RIM))
    line = rib(f"Groove{k}", f"Side{k}", [K.along(body, 0.16)[0], P(2.6, -24.0), P(2.8, -34.0), P(1.4, -42.0)], (0.8, 0.8), 2.2)
    limbs.append(line)
    for j, (par, s, pts) in enumerate(((neck, 0.26, ((12.6, 4.4), (17.0, 9.6), (19.4, 8.6))), (neck, 0.70, ((12.4, -9.6), (21.4, -8.6), (26.0, -13.6))), (body, 0.62, ((13.4, -46.0), (22.0, -54.0), (24.6, -61.0))))):          # long thin stilts
        limbs.append(rib(f"Stilt{k}_{j}", par["name"], [K.along(par, s)[0]] + [P(*q) for q in pts], (1.0, 0.6), 2.0, sway=FORE if j < 2 else HIND))
    prisms += K.plates(rim, (0.32, 0.46, 0.60), (0.5, 1.6, 3.6)) + K.plates(neck, (0.52,), (0.5, 1.4, 3.0))
membranes += [K.web(f"Rim{k}", f"Side{k}", 3) for k in range(N)]
membranes += [K.web("Side0", "Side1", 2), K.web("Shield0", "Shield1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Lamp{k}", "Groove{k}"] + [f"Vein{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "one slow note, held.", grow=[("stream", "Rim{k}", 0.55, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the edges are sharper than the tune.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Rim{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the case is heavier than the violin.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "thin enough to slip between two thoughts.", grow=[("thread", "Rim{k}", 0.5, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "ViolinBeetle",
    "premise": "A violin that got up and walked off between the shelves of a fungus. It has not been tuned.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Violin beetle (Mormolyce phyllodes)", "kept": ["the outline of a violin", "a long narrow neck", "wide leaf-thin edges", "long feelers"],
              "changed": ["no up: two faces the same", "a sting where the end pin goes"], "vessel": "no hull is this thin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Flat, slow and quiet. It goes sideways through gaps that you would call a crack."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
