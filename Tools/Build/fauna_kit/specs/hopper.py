"""Hopper (Dune Hopper): a springy grazer that bounds from food patch to food patch.

THE REAL ANIMAL: a jerboa / springhare - a small body, two great folded hind springs, a long balancing tail with a
tuft. It moves in bounds: a hard kick, a float, a land.
THE HYPERSEA'S: with no up the folded spring appears three times round the axis, a triskelion of Z-shaped springs
opened wide, each with a broad pad (a web between the spring's knee strut and a heel line) where it would land. The
balancing tail goes straight behind on the axis and carries the sting as its tuft. A child draws: a small dot, three
zig-zags, a long tail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0.0, 0.0, -5.0], [0, 0, -9.0], [0, 0, -13.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -13.0], [0, 0, -22.0], [0, 0, -32.0], [0, 0, -42.0]], girth=(0.35, 0.08), design="whip",
               sway={"dir": "radial", "amp": 2.5, "waves": 1.0})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    spring = K.grown(f"Spring{k}", None, [P(1.2, -2.0), P(12.0, -3.0), P(7.0, -9.0), P(19.0, -12.0), P(15.0, -18.0), P(24.0, -21.0)],
                     girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 3.5, "waves": 0.6, "pow": 1.3})
    heel = K.grown(f"Heel{k}", f"Spring{k}", [P(19.0, -12.0), P(23.0, -13.0), P(27.0, -16.0), P(29.0, -22.0)],
                   girth=(0.3, 0.1), design="vein", sway={"dir": "radial", "amp": 3.0, "waves": 0.7, "pow": 1.3})
    limbs += [spring, heel]
    membranes.append({"name": f"Pad{k}", "a": f"Heel{k}", "b": f"Spring{k}", "across": 5})
    at, axis = K.along(spring, 0.85)
    prisms.append({"name": f"Pad{k}Plate", "spindle": f"Spring{k}", "kind": "health", "at": at, "size": [0.5, 1.8, 3.0], "axis": axis})
    at, axis = K.along(heel, 0.8)
    prisms.append({"name": f"Heel{k}Plate", "spindle": f"Heel{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

springs = [K.find(limbs, f"Spring{k}") for k in range(N)]
heels = [K.find(limbs, f"Heel{k}") for k in range(N)]


def bound():
    """TIME, the bound: mid-leap, a streamer is flung out from each heel and trails wide behind, the arc of the jump
    drawn in the drift. The body is the body."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r0, z0 = K.rz(heels[k]["to"])
        add.append(K.grown(f"Stream{k}", heels[k]["name"], [P(r0, z0), P(38.0, -26.0), P(47.0, -31.0), P(55.0, -36.0), P(62.0, -41.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 5.0, "waves": 2.4, "pow": 1.3, "phase": 0.8 * k}))
    return {"feeling": "the bound: delight. Streamers arc out from its heels mid-leap.", "add": add}


def kick():
    """CHARGE, the kick: each heel runs on into a long hooked claw that curls forward round the pad, the springs
    bristle outward with thorns. The leap now ends in a strike."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r0, z0 = K.rz(heels[k]["to"])
        add.append(K.grown(f"Claw{k}", heels[k]["name"], [P(r0, z0), P(36.0, -20.0), P(41.0, -14.0), P(42.0, -7.0), P(38.0, -2.5)],
                           girth=(0.5, 0.05), design="spar", barbs=False))
        change[springs[k]["name"]] = {"barbs": {"count": 10, "length": [2.4, 0.8], "angle": 62.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.1}}
    return {"feeling": "the kick: pretty and dangerous. Its heels end in forward-hooked claws.",
            "add": add, "change": change}


def burrow():
    """MASS, the burrow: braces lock each spring to the next so the three are one frame, and each heel spreads a short
    broad web. It sits low and does not leap."""
    import math
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        W = lambda r, z, d, a=a: K.polar(r, a + math.radians(d), z)
        nxt = springs[(k + 1) % N]
        p, q = K.along(springs[k], 0.6)[0], K.along(nxt, 0.6)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(2)] + [(p[2] + q[2]) / 2 - 2.0]
        brace = K.grown(f"Brace{k}", springs[k]["name"], [p, mid, q], girth=(0.5, 0.4), design="rib", step=2.0)
        brace["to_limb"] = nxt["name"]
        add.append(brace)
        r0, z0 = K.rz(heels[k]["to"])
        for side, d in (("A", 1.0), ("B", -1.0)):
            add.append(K.grown(f"Web{k}{side}", heels[k]["name"], [P(r0, z0), W(r0 + 3.5, z0 - 1.5, 10.0 * d), W(r0 + 6.0, z0 - 3.0, 17.0 * d)],
                               girth=(0.5, 0.3), design="spar", step=2.0))
        webs.append({"name": f"Foot{k}", "a": f"Web{k}A", "b": f"Web{k}B", "across": 5})
    return {"feeling": "the burrow: calm. Braced spring to spring, broad-footed, staying put.",
            "add": add, "membranes": webs}


def float_():
    """SPACE, the float: the top of a leap that never comes down. Threads hang from each spring's knee and heel and
    drift behind, apart, like seeds."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        kr, kz = K.rz(K.along(springs[k], 0.2)[0])
        add.append(K.grown(f"Seed{k}K", springs[k]["name"], [P(kr, kz), P(kr + 3.0, kz - 12.0), P(kr + 1.0, kz - 25.0), P(kr + 4.0, kz - 38.0)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 4.0, "waves": 1.4, "phase": 0.6 * k}))
        for i, (t, off) in enumerate(((0.5, 3.0), (1.0, 7.0))):
            hr, hz = K.rz(K.along(heels[k], t)[0])
            add.append(K.grown(f"Seed{k}{i}", heels[k]["name"], [P(hr, hz), P(hr + off * 0.5, hz - 6.0), P(hr + off, hz - 12.0), P(hr + off * 0.8, hz - 18.0)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 4.5, "waves": 1.5, "phase": 0.9 + 0.5 * i}))
    return {"feeling": "the float: lonely. A leap that never lands; seed-threads drift behind.",
            "add": add}


SPEC = {
    "species": "Hopper",
    "premise": "A Dune Hopper: a small grazer on three great folded springs that bounds from one food patch to the next. "
               "It is for delight and nervousness: it is always about to leap away.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "jerboas, springhares, kangaroo rats", "kept": ["folded Z hind springs", "a long balancing tail with a tuft", "bounding"],
              "changed": ["three springs round the axis (no up)", "a woven pad on each spring where it lands", "the tuft is the sting"],
              "vessel": "no hull is a jerboa"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": bound(), "Charge": kick(), "Mass": burrow(), "Space": float_()},
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.2, "glide": 0.45, "glide_turn": 10.0},
                   "feel": "It bounds: a hard kick, a float in which it turns sharply, a kick again. Nimble, nervous, quick to graze."},
}
