"""Orbit Kestrel: a hovering hunter on two long beating spars that circles, holds still, then drops.

THE REAL ANIMAL (a kestrel): a child draws two long pointed wings, a body and a FANNED TAIL spread wide while it hangs
in the wind. It hovers in place, circles, then stoops on prey; the hover is costly and it tires.
THE HYPERSEA'S: (1) shapes: two long swept wings, a short core, a broad fanned tail. (2) motion: a fast shallow beat
that holds it still, then a drop. (3) no vessel is a kestrel. (4) no up: N = 2, so the bird's one tail fan appears
twice: two fans spread out sideways behind, each three spars with membrane between, like a split kite tail.
PLAN: WINGS AND A FAN. A long membrane wing ahead (lead and trail spar from the core) and, behind, a rump spar ending
in three fanned tail spars with membrane between them: a sheet at both ends of the body.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0]], girth=(1.4, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -18.0], [0, 0, -30.0], [0, 0, -42.0]], girth=(0.4, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.6})
limbs, membranes, prisms = [], [], []
hover = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.3, "pow": 1.4}
fanwave = {"dir": "radial", "amp": 1.2, "waves": 0.5}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", "Core", [P(1.4, -2.5), P(16.0, -1.0), P(34.0, -4.0), P(50.0, -9.0), P(58.0, -14.0)], girth=(0.8, 0.2), design="spar", sway=hover)
    trail = K.grown(f"Trail{k}", "Core", [P(1.4, -6.0), P(14.0, -9.0), P(30.0, -11.0), P(46.0, -13.0), P(56.0, -16.0)], girth=(0.6, 0.15), design="spar", sway=dict(hover, phase=0.15))
    rump = K.grown(f"Rump{k}", "Core", [P(1.2, -14.0), P(4.0, -18.0), P(7.0, -22.0), P(9.0, -26.0)], girth=(0.6, 0.35), design="spar", sway=fanwave)
    fan = [
        K.grown(f"Fan{k}A", f"Rump{k}", [P(9.0, -26.0), P(13.0, -27.0), P(18.0, -30.0), P(22.0, -33.0)], girth=(0.35, 0.1), design="spar", sway=fanwave),
        K.grown(f"Fan{k}B", f"Rump{k}", [P(9.0, -26.0), P(12.0, -30.0), P(16.0, -34.0), P(19.0, -38.0)], girth=(0.35, 0.1), design="spar", sway=dict(fanwave, phase=0.2)),
        K.grown(f"Fan{k}C", f"Rump{k}", [P(9.0, -26.0), P(10.5, -31.0), P(12.0, -36.0), P(12.5, -41.0)], girth=(0.35, 0.1), design="spar", sway=dict(fanwave, phase=0.4)),
    ]
    limbs += [lead, trail, rump] + fan
    membranes.append({"name": f"Wing{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 6})
    membranes.append({"name": f"Fan{k}AB", "a": f"Fan{k}A", "b": f"Fan{k}B", "across": 5})
    membranes.append({"name": f"Fan{k}BC", "a": f"Fan{k}B", "b": f"Fan{k}C", "across": 5})
    for limb, t in [(lead, 0.8), (fan[0], 0.7), (fan[1], 0.7)]:
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{limb['name']}Plate", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

leads = [K.find(limbs, f"Lead{k}") for k in range(N)]
trails = [K.find(limbs, f"Trail{k}") for k in range(N)]
fans = [K.find(limbs, f"Fan{k}A") for k in range(N)]
LIGHT = {"step": 1.6}                       # the long wing spars take fewer rings in the heavy forms, to make room


def stream():
    """TIME, the stream: from each wingtip two streamers are flung out and back, one off each face of the wing, the
    hover broken into a dash. The body is the body."""
    add = []
    for k, a in enumerate(K.angles(N)):
        tip = leads[k]["to"]
        for side, sx in (("U", 1.0), ("D", -1.0)):
            pts = [tip] + [[tip[0] + sx * dx, tip[1] * f, tip[2] - dz] for dx, f, dz in ((5.0, 1.06, 6.0), (11.0, 1.1, 13.0), (17.0, 1.13, 20.0), (22.0, 1.15, 27.0))]
            add.append(K.grown(f"Stream{k}{side}", leads[k]["name"], pts, girth=(0.2, 0.03), design="whip",
                               sway={"dir": [0, 0, 1], "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.1 * k}))
    return {"feeling": "the stream: joy. Streamers fling off both faces of its wingtips.", "add": add}


def talon():
    """CHARGE, the talon: each wingtip runs on into a great talon hooked forward, and thorns stand forward along the
    leading edges. The stoop now ends in a blade."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r0, z0 = K.rz(leads[k]["to"])
        add.append(K.grown(f"Talon{k}", leads[k]["name"], [P(r0, z0), P(64.0, -11.0), P(67.0, -6.0), P(66.0, -2.5), P(62.0, -0.5)],
                           girth=(0.5, 0.05), design="spar", barbs=False))
        change[leads[k]["name"]] = dict(LIGHT, barbs={"count": 10, "length": [2.6, 0.8], "angle": 62.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1})
        change[trails[k]["name"]] = dict(LIGHT)
    return {"feeling": "the talon: beauty and danger. Its wingtips hook forward into blades.",
            "add": add, "change": change}


def anvil():
    """MASS, the anvil: a great hoop of struts runs from wingtip to wingtip round the body, sagging back like a yoke,
    and a rib braces each wing near its tip. Wing and wing are one frame; it hangs in the air like a weight."""
    import math
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        nxt = leads[(k + 1) % N]
        p = K.along(leads[k], 0.9)[0]
        r, z = K.rz(p)
        pts = [p] + [[r * math.cos(a + math.pi * i / 6), r * math.sin(a + math.pi * i / 6), z - 22.0 * math.sin(math.pi * i / 6)] for i in range(1, 6)]
        pts.append(K.along(nxt, 0.9)[0])
        hoop = K.grown(f"Hoop{k}", leads[k]["name"], pts, girth=(0.55, 0.45), design="rib", step=2.0)
        hoop["to_limb"] = nxt["name"]
        add.append(hoop)
        p, q = K.along(leads[k], 0.8)[0], K.along(trails[k], 0.8)[0]
        rib = K.grown(f"Rib{k}", leads[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.6, 0.45), design="rib", step=2.0)
        rib["to_limb"] = trails[k]["name"]
        add.append(rib)
        change[leads[k]["name"]] = dict(LIGHT)
        change[trails[k]["name"]] = dict(LIGHT)
    return {"feeling": "the anvil: calm weight. A great yoke hoops wingtip to wingtip.",
            "add": add, "change": change}


def wane():
    """SPACE, the wane: threads hang from each wingtip, the outer hind edge and the mid wing, and drift back
    and away off both faces of the wing, wide apart. The hover held for ever, far up."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for i, (limb, t, drop) in enumerate(((trails[k], 0.95, 24.0), (leads[k], 1.0, 26.0), (leads[k], 0.6, 28.0))):
            at = K.along(limb, t)[0]
            for side, sx in (("U", 1.6), ("D", -1.6)):
                pts = [[at[0] + sx * drop * f, at[1], at[2] - drop * f] for f in (0.0, 0.35, 0.7, 1.0)]
                add.append(K.grown(f"Wane{k}{i}{side}", limb["name"], pts, girth=(0.12, 0.02), design="vein",
                                   sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 1.4, "phase": 0.9 + 0.55 * i}))
    return {"feeling": "the wane: longing. Threads drift far off both faces of its wings.",
            "add": add}

SPEC = {
    "species": "Orbit Kestrel",
    "premise": "A hunter that hangs still on two long beating wings, its tail fans spread, circling what it has seen "
               "before it drops. Holding still costs it: it is for patience, then one fall.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Falco tinnunculus (common kestrel)", "kept": ["the long pointed wings", "the fanned tail", "the hover and the stoop"],
              "changed": ["the one tail fan is two, spread either side of the axis", "the hover is a pulse: still, then a drop"],
              "vessel": "no hull is a kestrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": stream(), "Charge": talon(), "Mass": anvil(), "Space": wane()},
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.6,
                   "motion": {"kind": "pulse", "period": 2.6, "kick": 2.2, "glide": 0.35, "glide_turn": 12.0},
                   "feel": "It hangs nearly still and circles tight in the hover, then drops in a short hard stoop it cannot hold."},
}
