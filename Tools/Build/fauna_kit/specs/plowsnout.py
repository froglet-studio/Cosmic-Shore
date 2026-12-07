"""The Plowsnout: a celestial swarm grazer, GROWN. A broad plough blade sweeps ahead of the Etherion, a short beam
runs behind it, and a harrow of tines rakes out on either side.

THE REAL ANIMAL (a tapir, a boar rooting, a plough team): a wide flat snout that shoves through soil, a low body, and
behind it the furrow it leaves; a pack of them roots across a field as one front.
THE HYPERSEA'S: the snout is the PLOUGH, the shape a child draws: one wide blade, here two mirrored shares (two-fold)
woven between a leading edge and a trailing edge, swept ahead of the heart (a stated lead). Behind it the furrow is
drawn by the HARROW: a beam on the axis with three tines raking out from it on each side, so the body reads as
plough-and-rake from above. The outer tines carry the stings.
From the burrowing-grazer lab (Tools/Build/fauna_kit/grazer_lab): the Plowsnout swarm, held-out 0.711, a moving
grazing front.

For a rider: quick and low; it shoves a lane through a meadow and whips the harrow at what follows.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LEAD = 6.0
beam = K.grown("Beam", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -20.0]], girth=(1.3, 0.7), design="core",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", None, [P(1.8, 0.5), P(7.0, 4.5), P(14.0, 5.8), P(21.0, 4.0), P(25.0, 0.5)],
                   girth=(0.6, 0.25), design="spar", sway={"dir": [0, 0, 1], "amp": 1.0, "waves": 0.4, "phase": 3.1416 * k})
    share = K.grown(f"Share{k}", None, [P(2.0, -1.4), P(7.0, -3.5), P(14.0, -4.0), P(20.5, -3.0), P(25.0, -0.8)],
                    girth=(0.6, 0.25), design="spar", sway={"dir": [0, 0, 1], "amp": 1.0, "waves": 0.4, "phase": 3.1416 * k})
    limbs += [edge, share]
    membranes.append({"name": f"Blade{k}", "a": f"Edge{k}", "b": f"Share{k}", "across": 6})
    for tag, t in (("a", 0.45), ("b", 0.62)):
        at, axis = K.along(share, t)
        prisms.append({"name": f"Shield{k}{tag}", "spindle": share["name"], "kind": "health", "at": at,
                       "size": [0.6, 1.8, 3.0], "axis": axis})
    for i, (z0, sweep, reach) in enumerate(((-8.0, 0.7, 15.0), (-12.5, 0.95, 19.0), (-17.0, 1.2, 17.0))):
        tine = K.grown(f"Tine{k}{i}", "Beam", [P(0.8, z0), P(reach * 0.35, z0 - 4.0 * sweep), P(reach * 0.7, z0 - 10.0 * sweep),
                                                P(reach * 0.85, z0 - 17.0 * sweep), P(reach * 0.9, z0 - 24.0 * sweep)],
                       girth=(0.4, 0.08), design="whip", sway={"dir": "tangent", "amp": 2.5, "waves": 1.2, "phase": 0.7 * i + 3.1416 * k})
        limbs.append(tine)
        if i == 1:
            at, axis = K.along(tine, 0.5)
            prisms.append({"name": f"Tooth{k}", "spindle": tine["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 2.6], "axis": axis})
    end = K.find(limbs, f"Tine{k}2")["path"][-1]
    r, z = K.rz(end)
    prisms.append({"name": f"Sting{k}", "spindle": f"Tine{k}2", "kind": "danger", "role": "stinger", "at": P(r, z - 3.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Plowsnout",
    "premise": "A pack grazer with a plough for a snout and a harrow for a tail. It is the feeling of the front: a lane "
               "shoved open through the meadow with the whole pack behind you.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "lead": LEAD,
    "clade": {"real": "tapir, rooting boar, a plough team", "kept": ["a wide flat shoving snout", "the furrow behind"],
              "changed": ["the snout is a two-share plough blade ahead of the heart", "the furrow is a harrow of tines"],
              "vessel": "no hull is this"},
    "spindles": [beam] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "Quick and low; it shoves a lane open and the harrow whips at whatever follows."},
}
