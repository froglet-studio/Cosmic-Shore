"""The Lantern Pike: a celestial ambusher: a long spotted shaft, a flat duckbill full of teeth, and every fin bunched at the back.

THE REAL ANIMAL (northern pike): a long straight body of one depth, a flat duckbill of a jaw, rows of pale bean spots, small paddles along the edge, and the two tall fins set opposite each other right
in front of a forked tail: the whole engine is at the back.
THE HYPERSEA'S: N = 2. The pike's tall fins already face each other, so its own side view is already the same both ways up. (Until 2026-12-24 it had three open jaws and read as a claw.)

PRISMS: 1 on each tall fin + 1 between them (3) + 1 on each flank + 1 between them (3) + 1 sting = 7, the count and sizes it always had.
MOTION: nothing at all, then everything.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, HZ = 2, 66.0, 0.5
SCULL = {"dir": [0, 1, 0], "amp": 3.6, "waves": 0.6, "pow": 1.8}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.6, 0.7), design="core", step=3.8, sway=SCULL)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 17.0]], girth=(0.6, 0.15), design="spar", section=2, step=3.0, sway=SCULL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.1, a=a: K.lifted(r, a, z, h * r)
    bill = K.grown(f"Bill{k}", None, [P(0.6, -3.0), P(6.0, -10.0), P(7.0, -5.0), P(5.6, 1.0), P(4.0, 6.0), P(4.4, 12.0), P(3.4, 16.4), P(0.3, 18.0)], girth=(1.1, 0.8), design="rib", section=2, step=2.0,
                    barbs={"count": 12, "length": [0.9, 1.3], "angle": 90.0, "sides": 1, "dir": [-c for c in K.polar(1.0, a, 0.0)], "flutter": 0.0})
    lamp = K.grown(f"Lamp{k}", f"Bill{k}", [K.along(bill, 0.50)[0]] + [P(3.6 + 1.3 * math.cos(th), 0.2 + 1.3 * math.sin(th)) for th in (2 * math.pi * i / 8 for i in range(9))], girth=(1.1, 1.1), design="rib", section=2, step=1.1)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -9.0), P(7.4, -11.0), P(8.0, -22.0), P(7.8, -40.0), P(6.4, -52.0), P(3.4, -62.0), P(2.8, -LONG)], girth=(1.0, 0.7), design="rib", section=2, step=3.2, sway=SCULL)
    limbs += [bill, lamp, side]
    for j in range(5):                                                                               # the pale spots
        z, r = -17.0 - 7.2 * j, 4.4 if j % 2 else 3.4
        ring = [P(r + 1.0 * math.cos(th), z + 2.0 * math.sin(th)) for th in (2 * math.pi * i / 6 for i in range(7))]
        limbs.append(K.grown(f"Spot{k}_{j}", "Core", [[0, 0, z], P(0.6 * r, z)] + ring, girth=(0.9, 0.9), design="rib", section=2, step=1.5, sway=SCULL))
    for tag, s, pts in (("Oar", 0.15, ((12.0, -18.0), (13.4, -22.4), (9.0, -22.0))), ("Rudder", 0.47, ((11.4, -40.0), (12.6, -44.4), (8.4, -43.6)))):   # the small paired paddles
        limbs.append(K.grown(f"{tag}{k}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in pts], girth=(0.9, 0.5), design="rib", section=2, step=2.0))
    fin = [K.grown(f"Sail{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(0.5 * (r + 6.0), z0), P(r, z)], girth=(0.9, 0.5), design="rib", section=2, step=2.4)
           for j, (s, z0, r, z) in enumerate(((0.70, -51.0, 14.0, -53.0), (0.77, -55.0, 17.0, -59.6), (0.85, -60.0, 14.6, -65.6)))]
    limbs += fin
    lobe = K.grown(f"Lobe{k}", "Core", [P(0.5, -LONG + 0.4), P(4.0, -LONG - 3.0), P(11.0, -LONG - 12.0), P(13.4, -LONG - 18.0)], girth=(1.0, 0.5), design="rib", section=2, step=2.4, sway=SCULL)
    notch = K.grown(f"Notch{k}", "Core", [P(0.3, -LONG + 0.2), P(1.6, -LONG - 5.0), P(4.4, -LONG - 10.0), P(13.4, -LONG - 18.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.4, sway=SCULL)
    limbs += [lobe, notch]
    membranes += [K.web(fin[0], fin[1], 2), K.web(fin[1], fin[2], 2), K.web(lobe, notch, 3)]
    prisms += K.plates(fin[0], (0.72,), (0.5, 1.8, 4.5)) + K.plates(side, (0.32,), (0.7, 0.7, 6.0))
membranes += [K.web("Bill0", "Bill1", 3), K.web("Side0", "Side1", 4), K.web("Notch0", "Notch1", 2)]
prisms.append({"name": "Mid", "spindle": "Core", "kind": "health", "at": [0, 0, -57.0], "size": [0.5, 1.8, 4.5], "axis": [0, 0, 1]})
prisms.append({"name": "Pale", "spindle": "Core", "kind": "health", "at": [0, 0, -26.0], "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -LONG - 20.0], "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})
SKIN = ["Side{k}", "Notch{k}", "Sail{k}_1", "Sail{k}_2"] + [f"Spot{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the bolt: it was there, and now it is here.", grow=[("stream", "Lobe{k}", 0.97, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the gaff.", grow=[("blade", "Sail{k}_0", 0.95, (0.8, 0.0, 0.5), 8.0)], thorns=["Lobe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the elder, older than its lake.", grow=[("prop", "Side{k}", 0.40, (1.0, 0.0, 0.2), 7.0)]),
    "Space": K.form(limbs, N, "a lamp a long way down.", grow=[("thread", "Sail{k}_1", 0.96, (1.0, 0.0, -0.4), 26.0)]),
}


SPEC = {
    "species": "Pike",
    "premise": "The Lantern Pike: a long spotted shaft grown back from its Etherion, a flat duckbill full of teeth "
               "and every fin bunched at the tail root. It is for dread: a still thing that is suddenly on you.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": HZ,
    "lead": 19.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Esox (pike)",
              "kept": ["the long bare body", "the beak", "fins bunched at the back", "the ambush lunge", "rows of pale spots"],
              "changed": ["both edges are the same: no up", "a sting between the lobes of the tail"],
              "vessel": "no hull is a pike; the Marlin keels its whole length, the Pike is bare between loaded ends"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "charge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "for": "duel", "charge": {"speed_scale": 4.5, "seconds": 0.5, "rest": 4.0},
                   "feel": "Slow and still until RT: one huge lunge along your aim, then 4 s spent. Wait for the shot."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
