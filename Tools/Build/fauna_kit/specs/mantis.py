"""The Reef Mantis: a celestial ambusher. A long ringed trunk, three jackknifed strike arms folded at its front,
and a spread tail fan with a sting at its centre.

THE REAL ANIMAL (a mantis shrimp, Stomatopoda): a child draws a long ringed body, two folded clubs at the front like
a praying mantis, and a fan of a tail. It sits nearly still at its burrow, then the folded arm snaps open faster than
anything in the sea.
THE HYPERSEA'S, the four questions:
1. Child's drawing: a ringed bar, folded hooks at the front, a fan at the back.
2. Motion: stillness, then one snap: the folded arms flick open and close (sway on the arms only, the trunk barely moves).
3. The vessel: no hull is a mantis shrimp; the Marlin's keels are swept back from the spine, so these arms go the
   other way: OUT and FORWARD to an elbow beside the crystal, then folded hard back (a hairpin), which no body has.
4. No up: the folded raptorial pair becomes THREE folded arms round the trunk, a triskelion of jackknives - from any
   side two hooks frame the front as the animal's pair does. The ringed trunk and the sting go on the axis; the tail
   fan is three uropod blades round the sting. Plan: "jackknife arms on a ringed trunk, a fanned tail".
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

trunk = K.grown("Trunk", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -28.0]], girth=(1.5, 0.7),
                design="shell", ties=2)
telson = K.grown("Telson", "Trunk", [[0, 0, -27.0], [0, 0, -31.0], [0, 0, -35.0]], girth=(0.5, 0.15), design="whip")
limbs, membranes, prisms = [], [], []
snap = {"dir": "radial", "amp": 2.2, "waves": 0.4, "pow": 2.0}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the strike arm: out and forward to an elbow beside the crystal, then folded hard back (a jackknife)
    arm = K.grown(f"Strike{k}", "Trunk", [P(1.4, -5.0), P(7.0, -2.5), P(13.0, -0.6), P(15.5, -4.5), P(12.5, -13.0), P(8.0, -19.0)],
                  girth=(0.8, 0.25), design="spar", sway=snap,
                  barbs={"count": 6, "length": [0.6, 2.4], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.1})
    # the tail fan: a blade swept out beside the sting, webbed to a short inner rib
    blade = K.grown(f"Blade{k}", "Trunk", [P(1.0, -24.0), P(4.0, -26.5), P(8.0, -29.5), P(10.5, -32.0)], girth=(0.5, 0.15),
                    design="vein", sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
    rib = K.grown(f"FanRib{k}", "Trunk", [P(0.8, -26.0), P(2.5, -29.0), P(4.5, -32.5), P(5.5, -34.0)], girth=(0.35, 0.1),
                  design="vein")
    limbs += [arm, blade, rib]
    membranes.append({"name": f"FanWeb{k}", "a": f"Blade{k}", "b": f"FanRib{k}", "across": 4})
    at, axis = K.along(arm, 0.72)
    prisms.append({"name": f"Club{k}", "spindle": f"Strike{k}", "kind": "health", "at": at, "size": [0.8, 1.6, 3.4], "axis": axis})
    at, axis = K.along(blade, 0.75)
    prisms.append({"name": f"Fan{k}", "spindle": f"Blade{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 2.6], "axis": axis})
    at, axis = K.along(trunk, 0.55)
    off = K.polar(1.8, a + 0.5, 0)
    prisms.append({"name": f"Ring{k}", "spindle": "Trunk", "kind": "health", "at": [off[0], off[1], at[2]],
                   "size": [0.5, 1.8, 3.6], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Telson", "kind": "danger", "role": "stinger", "at": [0, 0, -37.0],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Mantis",
    "premise": "A reef ambusher grown round its Etherion: a ringed trunk, three folded strike arms, a fanned tail. It is "
               "for the held breath before the snap: nothing moves, then everything does.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "mantis shrimp (Stomatopoda)", "kept": ["the folded raptorial arms", "the ringed trunk", "the tail fan"],
              "changed": ["the folded pair is three jackknives round the axis"],
              "vessel": "no hull is a mantis shrimp; the arms fold forward, not swept back like the Marlin's keels"},
    "spindles": [trunk] + limbs + [telson],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 4.0,
                   "aim_cone": 70.0,
                   "feel": "Near-still, then a lightning strike: RT snaps the three folded arms open at whatever is in front."},
}
