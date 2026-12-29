"""The Stooper: a falcon folded for the drop, wings swept back like the barbs of an anchor, a dark mark under each lamp.

THE REAL ANIMAL (Falco peregrinus): wings that come to one hard point, closed to a teardrop when it falls, a dark hood that runs down below the lamp, a barred
breast and a short tail.
THE HYPERSEA'S: N = 2, seen from above, halfway into the fold.
(Until 2026-12-24 it was a tangle of six crossing blades.)

PRISMS: 2 down the front edge, 1 on the hem, 1 on the flank = 4 a side, + 1 on the line of the body + 1 sting = 10, the count it always had.
MOTION (science): short stiff strokes, then the wings close and nothing moves at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
STROKE = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.25, "pow": 1.5}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -25.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.6, 0.15), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.20, a=a: K.lifted(r, a, z, h * r)
    crown = K.grown(f"Crown{k}", None, [P(0.4, -1.8), P(0.3, 8.0), P(2.8, 7.2), P(4.9, 3.4), P(5.2, -1.6), P(4.4, -7.0)], girth=(1.3, 0.9), design="rib", section=2, step=1.7)
    bill = K.grown(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.49)[0], P(1.8, 9.0), P(0.9, 11.4), P(0.2, 10.2)], girth=(1.0, 0.5), design="rib", section=2, step=1.0)
    lamp = K.grown(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.03)[0]] + [P(*q) for q in loop(2.9, 2.2, 1.2, 1.2, 9)], girth=(1.0, 1.0), design="rib", section=2, step=0.8)
    smear = K.grown(f"Smear{k}", f"Crown{k}", [K.along(crown, 0.70)[0], P(3.4, 0.4), P(2.4, -3.0), P(2.2, -6.4), P(3.4, -6.8), P(4.2, -2.6), K.along(crown, 0.78)[0]], girth=(0.8, 0.8), design="rib", section=2, step=1.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -7.6), P(5.6, -9.4), P(7.0, -15.0), P(5.6, -25.0), P(3.2, -33.0), P(2.6, -LONG)], girth=(1.2, 0.7), design="rib", section=2, step=2.2)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -7.8), U(8.0, -5.8), U(15.0, -6.4), U(21.4, -12.0), U(26.0, -22.0), U(28.6, -34.0), U(29.6, -46.0)], girth=(1.6, 0.3), design="rib", section=2, step=2.4, sway=STROKE)
    hem = [P(0.6, -21.0), U(7.6, -20.4)]
    for j in range(5):                                                             # flight feathers, each a shallow step
        r, z = 11.6 + 3.6 * j, -20.6 - 4.6 * j
        hem += [U(r, z - 1.2), U(r + 1.4, z + 0.2)]
    hem.append(U(29.4, -45.6))
    rear = K.grown(f"Strake{k}", "Core", hem, girth=(0.8, 0.3), design="rib", section=2, step=2.2, sway=STROKE)
    fan = K.grown(f"Fan{k}", f"Side{k}", [K.along(side, 0.90)[0], P(3.8, -40.0), P(4.8, -48.0), P(3.6, -52.0), P(0.3, -52.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    limbs += [crown, bill, lamp, smear, side, lead, rear, fan]
    membranes += [K.web(lead, rear, 5)]
    for j, (z, w) in enumerate(((-13.0, 6.2), (-17.0, 6.2), (-21.0, 5.6), (-25.0, 4.8), (-42.0, 3.6), (-46.4, 4.0))):       # bars
        limbs.append(K.grown(f"Bar{k}_{j}", "Core" if z > -LONG else f"Fan{k}", [P(0.6, z + 0.6), P(w * 0.5, z - 0.6), P(w * 0.92, z)] if z > -LONG else [P(w * 1.02, z), P(w * 0.5, z - 0.8), P(0.3, z)], girth=(0.6, 0.5), design="rib", section=2, step=1.8))
    prisms += K.plates(lead, (0.36, 0.62), (0.5, 1.7, 3.8)) + K.plates(rear, (0.44,), (0.5, 1.6, 3.4)) + K.plates(side, (0.46,), (0.5, 1.6, 3.4))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3), K.web("Smear0", "Crown0", 2), K.web("Smear1", "Crown1", 2)]
prisms += K.plates(core, (0.62,), (1.0, 1.0, 4.0))
prisms.append(K.sting(tail, -LONG - 18.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long fall: ribbons off both points.", grow=[("stream", "Pinion{k}", 0.97, (0.2, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the hit: hooked wings and barbed edges.", grow=[("blade", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 10.0)], thorns=["Pinion{k}"], bare=["Strake{k}", "Side{k}", "Fan{k}", "Crown{k}"]),
    "Mass": K.form(limbs, N, "the old one on the ledge: braced and closed.", grow=[("prop", "Side{k}", 0.56, (0.7, 0.0, -0.8), 8.0)]),
    "Space": K.form(limbs, N, "a dot at the top of the sky: threads trail from its points.", grow=[("thread", "Strake{k}", 0.70, (0.0, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Stooper",
    "premise": "A falcon folded for the drop, wings swept back like the barbs of an anchor. It is for the long climb and the very short way down.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Falco peregrinus (peregrine falcon)", "kept": ["wings that come to one hard point", "the dark mark under the lamp", "bars across the breast and tail", "the fold before the drop"],
              "changed": ["the drop goes any way at all", "a sting past the tail"], "vessel": "no hull is a falcon"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 30.0, 'mouth_reach': 42.0, 'attack': 'charge', 'turn_rate': 3.5, 'speed_ease': 1.4, 'aim_cone': 25.0, 'charge': {'speed_scale': 5.0, 'seconds': 0.6, 'rest': 5.0}, 'feel': 'Sluggish while it climbs; RT folds it into a blistering stoop along your aim, then 5 s spent.'},
}
