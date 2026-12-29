"""The Marlin: a thrown spear. A bill half as long as its body, a tall sail, a crescent tail.

THE REAL ANIMAL (Makaira, Istiophorus): a round body thickest just behind the head, a bill like a rapier, a sail that starts at the neck and stands
taller than the fish is deep, two long thin side fins, a tail that is a pure crescent on a wrist as thin as a wire.
THE HYPERSEA'S: N = 2. No back and no belly: a sail on each face, in one plane with the crescent, so one picture holds bill, sail and tail.

PRISMS: 5 down the core + 2 on each sail (4) + 1 on each horn of the tail (2) + 1 on each side fin (2) + 1 sting = 14.
MOTION (science): a tuna's stroke, stiff to the wrist and all of it in the tail; the sails ripple from neck to wrist.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
STROKE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.35, "pow": 2.6}
RIPPLE = {"dir": [1, 0, 0], "amp": 2.2, "waves": 1.0, "pow": 1.2}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.6, 1.0)], girth=(1.8, 0.8), design="core", step=3.4, sway=STROKE)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0]], girth=(0.6, 0.15), design="spar", step=4.0)
bill = K.grown("Bill", None, [[0, 0, 1.6], [0, 0, 11.0], [0, 0, 21.0], [0, 0, 31.0]], girth=(2.6, 0.2), design="spar", step=2.4)
limbs, membranes, prisms = [bill], [], []
line = [(1.0, 2.6), (4.2, -1.0), (8.4, -10.0), (10.0, -24.0), (8.6, -50.0), (4.6, -80.0), (1.2, -LONG + 1.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    side = K.grown(f"Side{k}", None, [P(*q) for q in line], girth=(0.7, 0.4), design="rib", section=2, step=4.8, sway=STROKE)
    keel = K.grown(f"Keel{k}", None, [Q(r * 0.62 if i else r, z) for i, (r, z) in enumerate(line)], girth=(0.6, 0.3), design="rib", section=2, step=4.8, sway=STROKE)
    crest = K.grown(f"Crest{k}", f"Side{k}", [K.along(side, 0.17)[0], P(13.0, -21.0), P(20.0, -30.0), P(25.0, -40.0), P(16.6, -41.0), P(12.8, -50.0), P(10.4, -64.0), P(7.4, -76.0)], girth=(0.9, 0.3), design="spar", section=2, step=3.4, sway=RIPPLE)
    limbs += [side, keel, crest]
    for j, (t, r, z) in enumerate(((0.27, 19.4, -30.0), (0.36, 21.6, -40.0))):                    # the sail's rays
        limbs.append(K.grown(f"Ray{k}{j}", f"Side{k}", [K.along(side, t)[0], P((r + 9.6) / 2, z + 4.0), P(r, z)], girth=(0.6, 0.25), design="spar", section=2, step=4.0, sway=RIPPLE))
    horn = K.grown(f"Horn{k}", "Core", [P(0.6, -LONG + 2.0), P(12.0, -LONG - 1.0), P(23.0, -LONG - 9.0), P(31.0, -LONG - 24.0)], girth=(1.6, 0.2), design="spar", section=2, step=2.8)
    inner = K.grown(f"Tine{k}", "Core", [P(0.5, -LONG + 0.4), P(7.0, -LONG - 5.0), P(17.0, -LONG - 11.0), P(31.0, -LONG - 24.0)], girth=(0.6, 0.2), design="spar", section=2, step=3.6)
    vane = K.grown(f"Vane{k}", f"Keel{k}", [K.along(keel, 0.26)[0], Q(13.0, -34.0), Q(18.0, -46.0), Q(20.0, -58.0)], girth=(1.0, 0.15), design="spar", section=2, step=3.2, sway={"dir": "radial", "amp": 1.6, "waves": 0.3})
    rear = K.grown(f"Trim{k}", f"Keel{k}", [K.along(keel, 0.34)[0], Q(10.0, -42.0), Q(14.0, -50.0), Q(20.0, -58.0)], girth=(0.4, 0.15), design="spar", section=2, step=4.0, sway={"dir": "radial", "amp": 1.6, "waves": 0.3})
    limbs += [horn, inner, vane, rear]
    membranes += [K.web(side, crest, 4), K.web(horn, inner, 3), K.web(vane, rear, 3)]
    prisms += K.plates(crest, (0.26, 0.78), (0.6, 2.0, 5.0)) + K.plates(horn, (0.62,), (0.6, 1.8, 4.6)) + K.plates(vane, (0.6,), (0.6, 1.6, 4.4))
membranes += [K.web("Side0", "Keel0", 4), K.web("Keel0", "Side1", 3), K.web("Side1", "Keel1", 4), K.web("Keel1", "Side0", 3)]
prisms += K.plates(core, (0.22, 0.36, 0.50, 0.64, 0.78), (0.7, 3.6, 5.6))
prisms.append(K.sting(pith, -LONG - 23.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the spear in flight: a wake off each horn of the tail.", grow=[("stream", "Horn{k}", 0.97, (0.2, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "the strike: a blade beside the bill.", grow=[("blade", "Side{k}", 0.20, (0.9, 0.2, 0.8), 30.0)], thorns=["Crest{k}"], bare=["Trim{k}", "Tine{k}", "Ray{k}0", "Ray{k}1"]),
    "Mass": K.form(limbs, N, "the old giant: a sail braced like a ship's.", grow=[("prop", "Crest{k}", 0.34, (1.0, -0.4, 0.0), 14.0)], struts=[("Ray{k}0", 0.6, "Ray{k}1", 0.6)]),
    "Space": K.form(limbs, N, "the open water: threads to the horizon.", grow=[("thread", "Crest{k}", 0.48, (1.0, 0.0, 0.5), 42.0), ("thread", "Horn{k}", 0.97, (1.0, 0.0, -0.5), 40.0)]),
}
SPEC = {
    "species": "Marlin",
    "premise": "A bill like a rapier, a sail taller than the body is deep and a crescent for a tail: a spear that has to be thrown well.",
    "role": "predator", "symmetry": N, "lead": 31.0, "sway_hz": 1.2, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Istiophoridae (marlins and sailfish)", "kept": ["the long bill", "the tall sail", "a crescent tail on a thin wrist"],
              "changed": ["a sail on each face"], "vessel": "no hull carries a sail"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 48.0, "attack": "charge", "turn_rate": 3.2, "for": "sprint",
                   "charge": {"speed_scale": 3.0, "seconds": 0.6},
                   "feel": "Fastest host, widest turn. RT at a vessel is a charge along your aim: line it up."},
}
