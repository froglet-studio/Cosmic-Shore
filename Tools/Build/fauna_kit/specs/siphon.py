"""Siphon: a colonial drifting hunter. A float, three swept stems, and from each a curtain of fishing lines.

THE REAL ANIMAL (Physalia, Apolemia, Praya): not one animal but a colony: a gas float, a stem of swimming bells, and
long curtains of fishing tentacles that hang and sweep. A child draws a balloon with a fringe of strings.
THE HYPERSEA'S: no bell (that is the Nettle and the Medusa). A short float-hub, then three stems swept out sideways
to radius 40, each dropping four fishing lines straight back with a woven curtain between stem and hem: end-on a
three-bladed fan, from the side wide curtains. It drifts slowly and eats on every side.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Float", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(1.7, 0.6), design="core")
tail = K.grown("Trail", "Float", [[0, 0, -16.0], [0, 0, -26.0], [0, 0, -36.0], [0, 0, -46.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.0})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    stem = K.grown(f"Stem{k}", "Float", [P(1.2, -4.0), P(12.0, -6.0, 0.08), P(26.0, -12.0, 0.14), P(40.0, -20.0, 0.10)],
                   girth=(0.8, 0.25), design="spar", sway={"dir": "radial", "amp": 2.0, "waves": 0.5})
    hem = K.grown(f"Hem{k}", f"Stem{k}", [P(12.0, -6.0, 0.08), P(15.0, -18.0, 0.14), P(26.0, -28.0, 0.18), P(38.0, -34.0, 0.12)],
                  girth=(0.4, 0.12), design="spar", sway={"dir": "radial", "amp": 3.0, "waves": 0.7})
    limbs += [stem, hem]
    webs.append({"name": f"Curtain{k}", "a": f"Stem{k}", "b": f"Hem{k}", "across": 6})
    for j, t in enumerate((0.35, 0.6, 0.85)):
        root, _ax = K.along(stem, t)
        r, z = K.rz(root)
        line = K.grown(f"Line{k}_{j}", f"Stem{k}", [root, P(r + 1.0, z - 6.0, 0.16 - 0.02 * j), P(r + 2.5, z - 13.0, 0.2 - 0.03 * j),
                                                   P(r + 2.0, z - 20.0, 0.2 - 0.03 * j)],
                       girth=(0.25, 0.07), design="whip", sway={"dir": "radial", "amp": 3.0, "waves": 1.2})
        limbs.append(line)
        at, axis = K.along(line, 0.55)
        prisms.append({"name": f"Lure{k}_{j}", "spindle": f"Line{k}_{j}", "kind": "health", "at": at, "size": [0.5, 1.2, 3.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Trail", "kind": "danger", "role": "stinger", "at": [0, 0, -49.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


def _at(name, t):
    return K.rz(K.along(K.find(limbs, name), t)[0])


def squall():
    """TIME, the squall: mischief. A long streamer flies off the end of every stem, flung out and back, so the slow
    wall suddenly has a quick bright fringe."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Stem{k}", 1.0)
        add.append(K.grown(f"Pennant{k}", f"Stem{k}", [P(r, z, 0.10), P(r + 8.0, z - 3.0, 0.16), P(r + 15.0, z - 8.0, 0.24),
                                                      P(r + 20.0, z - 15.0, 0.32), P(r + 23.0, z - 22.0, 0.40)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.5 * k}))
    return {"feeling": "the squall: mischief. A quick bright fringe on a slow wall.", "add": add}


def trident():
    """CHARGE, the trident: a beautiful danger. Every stem ends in one great barbed tine swept forward, thorned on
    its outer edge, so the drifting fan becomes three raised spears."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Stem{k}", 1.0)
        add.append(K.grown(f"Tine{k}", f"Stem{k}", [P(r, z, 0.10), P(r + 6.0, z + 4.0, 0.08), P(r + 11.0, z + 9.0, 0.04),
                                                   P(r + 14.0, z + 14.0, -0.02), P(r + 14.5, z + 18.0, -0.08)],
                           girth=(0.45, 0.04), design="spar", step=2.0,
                           barbs={"count": 3, "length": [2.2, 0.8], "angle": 55.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.1}))
        change[f"Hem{k}"] = {"step": 2.0}
    return {"feeling": "the trident: beautiful and dangerous. Three raised spears.", "add": add, "change": change}


def citadel():
    """MASS, the citadel: age. The three stems are braced to one another by heavy arches, and a short broad fan
    spreads behind the float like a keel."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        nxt = (k + 1) % N
        p, q = K.along(K.find(limbs, f"Stem{k}"), 0.7)[0], K.along(K.find(limbs, f"Stem{nxt}"), 0.7)[0]
        r, z = K.rz(p)
        arch = K.grown(f"Arch{k}", f"Stem{k}", [p, P(r * 0.6, z + 2.0, 1.0471975511965976 + 0.1), q], girth=(0.5, 0.4), design="rib", step=2.0)
        arch["to_limb"] = f"Stem{nxt}"
        add.append(arch)
        add.append(K.grown(f"FanA{k}", "Float", [[0, 0, -15.0], P(6.0, -19.0, 0.7), P(11.0, -21.0, 0.74)], girth=(0.45, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", "Float", [[0, 0, -15.0], P(6.0, -19.0, 1.4), P(11.0, -21.0, 1.36)], girth=(0.45, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
    return {"feeling": "the citadel: age. Arched and braced, it waits.", "add": add, "membranes": webs}


def abyss():
    """SPACE, the abyss: loneliness. From the outer end of every stem and hem a thread drifts away outward, a wide
    gap between each, as if the colony were coming apart into the dark."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        for i, (limb, d0, out, drop) in enumerate(((f"Stem{k}", 0.10, 14.0, 22.0), (f"Hem{k}", 0.12, 12.0, 9.0))):
            r, z = _at(limb, 1.0)
            add.append(K.grown(f"Drift{k}{i}", limb, [P(r, z, d0), P(r + out * 0.4, z - drop * 0.35, d0 - 0.06), P(r + out * 0.75, z - drop * 0.7, d0 - 0.12),
                                                      P(r + out, z - drop, d0 - 0.18)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.7 * k + i}))
    return {"feeling": "the abyss: loneliness. A colony coming apart into the dark.", "add": add}


SPEC = {
    "species": "Siphon",
    "premise": "A colonial drifter: a float, three stems swept wide, and curtains of fishing lines that sweep the "
               "water on every side. It is for dread: a slow wall of strings you notice too late.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Siphonophorae (Physalia, Apolemia, Praya)", "kept": ["a float", "a stem", "curtains of fishing lines", "slow drift"],
              "changed": ["three stems round the axis: no up", "no swimming bells, so it is not a jelly"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": squall(), "Charge": trident(), "Mass": citadel(), "Space": abyss()},
    "possession": {"top_speed": 19.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "suction": {"shape": "all"}, "body_radius": 22.0, "aim_cone": 180.0,
                   "feel": "It drifts: slow to turn, slow to stop. Hold RT and the curtains eat on every side, far out."},
}
