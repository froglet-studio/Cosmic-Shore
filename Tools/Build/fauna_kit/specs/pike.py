"""The Lantern Pike: a celestial ambusher. A long still shaft, fins bunched at the rear, three lit jaws reaching ahead.

THE REAL ANIMAL (northern pike, with an anglerfish's lure): a child draws a LONG STICK with a DUCKBILL at the front
and the FINS ALL AT THE BACK. It hangs motionless, then the bunched rear fins fire it forward in one huge lunge, and
afterwards it drifts, spent, for a long while.
THE HYPERSEA'S:
1. What a child draws: a long arrow shaft, a gaping beak, a bunch of fins at the tail end.
2. How it moves: stillness, one explosive lunge, then a long slow rest.
3. The vessel: no hull is a pike; the Marlin is a dart with keels along its whole length, so the Pike keeps its
   length BARE and puts everything at its two ends.
4. With no up: the beak's two jaws become THREE, opening round the crystal like a claw ahead of it (the "lead"), each
   tipped with a lantern lure; the rear fins (dorsal and anal, set far back in the real fish) become three swept
   fans bunched at the tail root. The long bare shaft stays on the axis, so from the side it is still the pike.
Plan: a BARE SHAFT WITH LOADED ENDS: forward-reaching jaws in the lead, a rear cluster of fanned fins, nothing between.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
HZ = 0.25                  # it barely moves: the ambusher's held breath

core = K.grown("Shaft", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -34.0]], girth=(1.2, 0.5), design="core")
tail = K.grown("Tail", "Shaft", [[0, 0, -34.0], [0, 0, -38.0], [0, 0, -42.0], [0, 0, -44.0]], girth=(0.35, 0.1),
               design="whip", sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
jaws, fins, prisms, membranes = [], [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # a jaw: out from beside the crystal, opening wide, its tip hooking back in ahead of the mouth: the lantern lure
    jaw = K.grown(f"Jaw{k}", None, [P(1.8, -1.2), P(6.5, 1.5), P(10.0, 5.5), P(10.5, 9.0), P(7.5, 10.8)],
                  girth=(0.6, 0.18), design="spar", glow={"bright": [0.8, 1.6], "waves": 0.5}, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
    # the lantern lure: a lit stalk flung on from the jaw's crest, forward and out, a bright bead hanging off it
    lure = K.grown(f"Lure{k}", f"Jaw{k}", [P(10.5, 9.0), P(17.0, 10.5), P(25.0, 9.0), P(33.0, 5.0)],
                   girth=(0.3, 0.08), design="tendril", glow={"bright": [1.0, 2.2], "waves": 0.8},
                   sway={"dir": "radial", "amp": 1.2, "waves": 0.6})
    jaws += [jaw, lure]
    # a rear fan: two edges from the tail root, swept back and out, a lit sheet between them
    lead = K.grown(f"FinLead{k}", "Shaft", [P(1.0, -22.0), P(5.0, -25.0), P(10.0, -30.0), P(14.0, -37.0)],
                   girth=(0.6, 0.15), design="spar", sway={"dir": "tangent", "amp": 1.4, "waves": 0.6})
    trail = K.grown(f"FinTrail{k}", "Shaft", [P(0.9, -31.0), P(3.5, -34.0), P(7.5, -37.5), P(11.0, -40.0)],
                    girth=(0.45, 0.12), design="vein", sway={"dir": "tangent", "amp": 1.4, "waves": 0.6})
    fins += [lead, trail]
    membranes.append({"name": f"Fan{k}", "a": f"FinLead{k}", "b": f"FinTrail{k}", "across": 6})
    at, axis = K.along(lead, 0.7)
    prisms.append({"name": f"FinPlate{k}", "spindle": f"FinLead{k}", "kind": "health", "at": at, "size": [0.5, 1.8, 4.5], "axis": axis})
    prisms.append({"name": f"Flank{k}", "spindle": "Shaft", "kind": "health", "at": P(1.4, -12.0),
                   "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -47.5],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Pike",
    "premise": "The Lantern Pike: a long bare shaft grown back from its Etherion, three lit jaws opening round the mouth "
               "and three fanned fins bunched at the tail root. It is for dread: a still thing that is suddenly on you.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": HZ,
    "lead": 11.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Esox (pike), with an anglerfish's lure",
              "kept": ["the long bare body", "the beak", "fins bunched at the back", "the ambush lunge", "a lure"],
              "changed": ["three jaws round the mouth, not two: no up", "three rear fans", "the lure is each jaw's tip"],
              "vessel": "no hull is a pike; the Marlin keels its whole length, the Pike is bare between loaded ends"},
    "spindles": [core] + jaws + fins + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "charge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "for": "duel", "charge": {"speed_scale": 4.5, "seconds": 0.5, "rest": 4.0},
                   "feel": "Slow and still until RT: one huge lunge along your aim, then 4 s spent. Wait for the shot."},
}
