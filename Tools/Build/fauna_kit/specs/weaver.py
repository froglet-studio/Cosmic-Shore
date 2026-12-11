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

# ---- THE FOUR ELEMENT FORMS (elements.py): the Weaver's own anatomy for each element (/fauna-maker step 6.5) ----
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]      # the way out along a spoke


def gossamer():
    """TIME, the gossamer: delight. A loose thread flies from every spoke tip, flung outward and back, so the wheel
    spins a halo of silk as it goes."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, z, da, a=a: K.polar(r, a + da, z)
        add.append(K.grown(f"Stream{k}", f"Spoke{k}", [Q(25.5, -5.5, 0.0), Q(31.0, -8.5, 0.06), Q(37.0, -12.0, 0.14), Q(43.0, -16.5, 0.2), Q(48.0, -21.0, 0.28)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.5 * k}))
    return {"feeling": "the gossamer: delight. Every spoke flings loose silk; the wheel spins a halo.", "add": add}


def snare():
    """CHARGE, the snare: beauty that bites. Every spoke tip runs on into a sickle hooked round the rim, so the wheel
    is a blade of six scythes, and the spokes bristle with thorns standing forward, toward what it meets."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, z, da, a=a: K.polar(r, a + da, z)
        add.append(K.grown(f"Sickle{k}", f"Spoke{k}", [Q(25.5, -5.5, 0.0), Q(31.5, -6.0, 0.08), Q(37.0, -6.8, 0.2), Q(40.0, -7.6, 0.36), Q(39.0, -8.2, 0.52)],
                           girth=(0.4, 0.05), design="spar", barbs=False, step=2.0))
        change[f"Spoke{k}"] = {"barbs": {"count": 5, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1, "from": 0.2, "to": 0.95}, "step": 2.4}
        for i in range(2):
            change[f"Ring{k}_{i}"] = {"step": 3.0}
    return {"feeling": "the snare: beauty that bites. A wheel of six sickles, thorned toward you.", "add": add, "change": change}


def millwheel():
    """MASS, the millwheel: old and unhurried. A rim of heavy struts joins the spoke tips into one frame, and each tip
    carries a broad short paddle swept back, like the floats of a mill wheel turning in the current."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, z, da, a=a: K.polar(r, a + da, z)
        sp, nxt = K.find(limbs, f"Spoke{k}"), K.find(limbs, f"Spoke{(k + 1) % N}")
        p, q = K.along(sp, 0.98)[0], K.along(nxt, 0.98)[0]
        mid = [(p[c] + q[c]) / 2 * 0.98 for c in range(3)]
        rim = K.grown(f"Rim{k}", sp["name"], [p, mid, q], girth=(0.45, 0.35), design="rib", step=2.0)
        rim["to_limb"] = nxt["name"]
        add.append(rim)
        add.append(K.grown(f"FloatA{k}", sp["name"], [Q(25.5, -5.5, 0.0), Q(29.0, -10.0, -0.1), Q(31.0, -15.0, -0.16)], girth=(0.5, 0.3), design="spar", step=2.0))
        add.append(K.grown(f"FloatB{k}", sp["name"], [Q(25.5, -5.5, 0.0), Q(29.0, -10.0, 0.1), Q(31.0, -15.0, 0.16)], girth=(0.5, 0.3), design="spar", step=2.0))
        webs.append({"name": f"Float{k}", "a": f"FloatA{k}", "b": f"FloatB{k}", "across": 4})
    return {"feeling": "the millwheel: old and unhurried. A heavy rim, broad floats turning in the current.",
            "add": add, "membranes": webs}


def dew():
    """SPACE, the dew-line: loneliness. From each spoke tip two long threads hang back and drift apart, beaded with
    nothing, so the wheel trails a sparse skirt of gossamer with wide gaps between the strands."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, z, da, a=a: K.polar(r, a + da, z)
        for i, (da, sgn) in enumerate(((-0.12, -1), (0.12, 1))):
            add.append(K.grown(f"Thread{k}{i}", f"Spoke{k}", [Q(25.5, -5.5, 0.0), Q(27.0, -10.0, da * 0.5), Q(28.5, -15.5, da), Q(29.0, -20.0, da * 1.4), Q(30.0, -24.5, da * 1.7)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.6 * k + 1.1 * i}))
    return {"feeling": "the dew-line: loneliness. A sparse skirt of thread drifting behind the wheel.", "add": add}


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
    "forms": {"Time": gossamer(), "Charge": snare(), "Mass": millwheel(), "Space": dew()},
    "possession": {"top_speed": 19.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 22.0, "aim_cone": 180.0, "suction": {"shape": "all"},
                   "feel": "Slow and heavy, but the net is enormous: RT eats on every side of it, and the spokes snap shut on a vessel anywhere across the wheel."},
}
