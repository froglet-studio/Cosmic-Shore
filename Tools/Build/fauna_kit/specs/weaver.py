"""The Net Weaver: a slow hunter whose body IS its web, a great radial net spread across its path.

THE REAL ANIMAL (an orb-weaver, Araneus): a child draws a small knot in the middle of a wheel of spokes with rings of
thread between them. It moves slowly; it waits, and what touches the net is caught and hauled in.
THE HYPERSEA'S: legs are left out on purpose; the signature is the WHEEL. A web is already radial, so having no up
costs it nothing: six spokes from a hub just behind the crystal, a woven sheet between each pair (the capture
spiral), and rings of thread tying the spokes at three radii. The wheel is near flat and only lightly cupped, like a web in a
current, and it faces the way it travels so it sweeps a disc of the HyperSea. A short drag-line trails on the axis
and carries the sting. No hull is a web.
1. Child draws: a dot, a wheel of spokes, rings.  2. Moves: drifts slowly, the net breathing in and out.
3. Vessel: no hull is a wheel.  4. No up: a wheel has none to lose; the six-fold repeat IS the web.

For a rider: slow and heavy, but its reach is enormous and it eats on every side of the net.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
hub = K.grown("Hub", None, [[0, 0, -1.6], [0, 0, -3.2], [0, 0, -5.0]], girth=(1.2, 0.7), design="core")
drag = K.grown("Dragline", "Hub", [[0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0], [0, 0, -26.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
breathe = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.4, "pow": 1.3}
limbs, membranes, prisms = [], [], []
spokes = []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    sp = K.grown(f"Spoke{k}", "Hub", [P(0.8, -3.0), P(6.8, -3.4), P(13.5, -3.7), P(20.2, -4.5), P(25.5, -5.5)],
                 girth=(0.45, 0.14), design="spar", sway=breathe)
    spokes.append(sp)
    limbs.append(sp)
    membranes.append({"name": f"Snare{k}", "a": f"Spoke{k}", "b": f"Spoke{(k + 1) % N}", "across": 6})
    at, axis = K.along(sp, 0.86)
    prisms.append({"name": f"Knot{k}", "spindle": f"Spoke{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.2], "axis": axis})
for k, sp in enumerate(spokes):
    nxt = spokes[(k + 1) % N]
    for i, t in enumerate((0.45, 0.75)):
        p, q = K.along(sp, t)[0], K.along(nxt, t)[0]
        mid = [(p[c] + q[c]) / 2 * 0.93 for c in range(3)]
        ring = K.grown(f"Ring{k}_{i}", sp["name"], [p, mid, q], girth=(0.18, 0.15), design="vein", step=2.0)
        ring["to_limb"] = nxt["name"]
        limbs.append(ring)
prisms.append({"name": "Sting", "spindle": "Dragline", "kind": "danger", "role": "stinger", "at": [0, 0, -29.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Weaver",
    "premise": "A slow hunter whose whole body is a radial web spread across its path: six spokes, a woven snare between "
               "each, rings of thread. It does not chase; it sweeps a disc of the sea and hauls in what it touches. "
               "It is for dread: a net coming at you that is wider than you can steer round.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Araneidae (orb-weaver spiders)", "kept": ["the wheel of spokes", "the capture spiral between them", "waiting, then hauling in"],
              "changed": ["no legs: the body is the web", "the web faces its travel and moves with it", "the drag-line carries a sting"],
              "vessel": "no hull is a wheel"},
    "spindles": [hub] + limbs + [drag],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 19.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 22.0, "aim_cone": 180.0, "suction": {"shape": "all"},
                   "feel": "Slow and heavy, but the net is enormous: RT eats on every side of it, and the spokes snap shut on a vessel anywhere across the wheel."},
}
