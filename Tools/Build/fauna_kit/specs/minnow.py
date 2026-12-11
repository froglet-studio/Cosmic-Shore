"""Minnow (Mirror Minnow): a little school of silver fish swimming as one body round a shared crystal.

THE REAL ANIMAL: a child draws a minnow as a lens (two arcs) with a forked tail, and draws the school as several of
them side by side. It moves as a flicker: every fish turns at once, the silver flashing.
THE HYPERSEA'S: 1. Draw: three little lenses with forked tails, nose-in round one heart. 2. Move: a quick shared
flicker, the flanks beating together. 3. Vessel: no hull is a school; the Sparrow and Manta took the single dart and
the diamond, so this takes the many. 4. No up: the minnow's own body is one-sided, so the repetition IS the animal: the
school. Three fish round the axis is the shoal a child draws, and its safety is that it is three.
Plan: a SCHOOL - small woven lens bodies, each tethered nose-in to the crystal, forked tails out (no existing plan).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -14.0], [0, 0, -20.0]], girth=(1.2, 0.4), design="core")
wake = K.grown("Wake", "Core", [[0, 0, -20.0], [0, 0, -26.0], [0, 0, -31.0], [0, 0, -35.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.4})
flick = {"dir": "tangent", "amp": 2.2, "waves": 0.8}
limbs, prisms = [], []
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    tether = K.grown(f"Tether{k}", "Core", [P(0.0, -3.0), P(5.0, -3.4), P(10.0, -4.6), P(13.5, -6.0)], girth=(0.4, 0.25), design="rib")
    outer = K.grown(f"FlankOut{k}", f"Tether{k}", [P(13.5, -6.0), P(16.5, -9.0), P(17.5, -13.0), P(16.0, -17.0), P(14.0, -19.5)],
                    girth=(0.5, 0.25), design="spar", sway=flick)
    inner = K.grown(f"FlankIn{k}", f"Tether{k}", [P(13.5, -6.0), P(10.8, -9.0), P(10.0, -13.0), P(11.6, -17.0), P(13.6, -19.5)],
                    girth=(0.5, 0.25), design="spar", sway=dict(flick, phase=0.3))
    fork_o = K.grown(f"ForkOut{k}", f"FlankOut{k}", [P(14.0, -19.5), P(15.5, -22.0), P(17.8, -24.5), P(19.0, -27.0)],
                     girth=(0.35, 0.1), design="vein", sway=dict(flick, phase=0.6, amp=3.0))
    fork_i = K.grown(f"ForkIn{k}", f"FlankIn{k}", [P(13.6, -19.5), P(12.6, -22.0), P(10.6, -24.5), P(9.6, -27.0)],
                     girth=(0.35, 0.1), design="vein", sway=dict(flick, phase=0.6, amp=3.0))
    limbs += [tether, outer, inner, fork_o, fork_i]
    for limb, t in ((outer, 0.5), (inner, 0.5)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Scale{limb['name']}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wake", "kind": "danger", "role": "stinger", "at": [0, 0, -38.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})
membranes = [{"name": f"Silver{k}", "a": f"FlankOut{k}", "b": f"FlankIn{k}", "across": 5} for k in range(N)]

# ---- THE FOUR ELEMENT FORMS (elements.py): the Minnow's own anatomy for each element, on the school above ----
FISH = K.angles(N, phase=45.0)
flanks = [K.find(limbs, f"FlankOut{k}") for k in range(N)]
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def dart():
    """TIME, the dart: quick joy. From every fish's widest flank a silver streamer flies out and back, so the school
    scatters light as it turns."""
    add = []
    for k, a in enumerate(FISH):
        T = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        add.append(K.grown(f"Glint{k}", f"FlankOut{k}", [T(17.5, 0.0, -13.0), T(23.0, 7.0, -17.0), T(29.0, 3.0, -21.5), T(35.0, 9.0, -26.0), T(40.0, 5.0, -31.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the dart: quick joy. Silver streamers scatter light as the school turns.", "add": add}


def pike():
    """CHARGE, the sword school: bright and dangerous. Every fish raises one great dorsal spine straight out, raked
    back like a sail-fish's first ray, and its flanks bristle. Three silver blades round one heart."""
    add, change = [], {}
    for k, a in enumerate(FISH):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Spine{k}", f"FlankOut{k}", [P(17.5, -12.0), P(24.0, -12.5), P(30.0, -14.0), P(37.0, -16.5)],
                           girth=(0.55, 0.04), design="spar", step=2.0,
                           barbs={"count": 5, "length": [2.0, 0.6], "angle": 40.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.1}))
        change[f"FlankOut{k}"] = {"barbs": {"count": 6, "length": [1.6, 0.5], "angle": 62.0, "sides": 1, "dir": out_of(a), "flutter": 0.5}}
    return {"feeling": "the sword school: bright and dangerous. Three spined blades round one heart.",
            "add": add, "change": change}


def shoal():
    """MASS, the bait ball: old and calm. Struts lock the three fish flank to flank into one braced triangle, and
    every forked tail fills in to a broad short fan. The school is one heavy body now."""
    add, membranes = [], []
    for k, a in enumerate(FISH):
        p = K.along(flanks[k], 0.5)[0]
        q = K.along(flanks[(k + 1) % N], 0.5)[0]
        mid = [(p[c] + q[c]) / 2 * 1.2 for c in range(2)] + [(p[2] + q[2]) / 2 - 1.0]
        bar = K.grown(f"Lock{k}", f"FlankOut{k}", [p, mid, q], girth=(0.5, 0.5), design="rib", step=2.0)
        bar["to_limb"] = f"FlankOut{(k + 1) % N}"
        add.append(bar)
        membranes.append({"name": f"Fluke{k}", "a": f"ForkOut{k}", "b": f"ForkIn{k}", "across": 4})
    return {"feeling": "the bait ball: old and calm. Three fish locked into one heavy, fanned body.",
            "add": add, "membranes": membranes}


def scatter():
    """SPACE, the scatter: vast and lonely. From every fish's flank and tail long threads fall away outward and drift,
    far apart: the school spread thin across open water."""
    add = []
    for k, a in enumerate(FISH):
        T = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        for i, (limb, t, drop, d) in enumerate(((f"FlankOut{k}", 0.35, 18.0, -10.0), (f"ForkOut{k}", 0.95, 7.0, 10.0))):
            r, z = K.rz(K.along(K.find(limbs, limb), t)[0])
            add.append(K.grown(f"Strand{k}{i}", limb, [T(r, 0.0, z), T(r + 5.0, d * 0.4, z - drop * 0.35), T(r + 10.0, d * 0.8, z - drop * 0.7), T(r + 15.0, d, z - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 0.6 + 0.7 * i}))
    return {"feeling": "the scatter: vast and lonely. Threads drift off a school spread thin.", "add": add}


SPEC = {
    "species": "Minnow",
    "premise": "A Mirror Minnow: three little silver fish swimming nose-in round one Etherion, a school that is one "
               "body. It is for the safety of numbers: the flash of many turning together.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "minnows, shiners, sardines in a bait ball", "kept": ["the lens and forked tail", "the school's shared flicker"],
              "changed": ["three fish round one crystal: the school is the body"],
              "vessel": "no hull is a school"},
    "spindles": [core] + limbs + [wake],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": dart(), "Charge": pike(), "Mass": shoal(), "Space": scatter()},
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 3.5,
                   "feel": "A school under you: quick to dart and quicker to stop. Turn sharp; stay together."},
}
