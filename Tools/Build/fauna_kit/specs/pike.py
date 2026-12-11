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
import math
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

# ---- THE FOUR ELEMENT FORMS (elements.py): the Pike's own anatomy for each element, on the one body above ----
# The Tail carries the sting: nothing hangs from it and nothing reaches behind z -44. Ahead, nothing passes the
# lead (z 11).
jaw_of = [K.find(jaws, f"Jaw{k}") for k in range(N)]
lure_of = [K.find(jaws, f"Lure{k}") for k in range(N)]
fin_of = [K.find(fins, f"FinLead{k}") for k in range(N)]
GAP = 60.0                                         # half the step between copies: a point turned this far sits between them


def off(limb, t, dr, dz, turn=0.0):
    """A point dr further out and dz along from the point a share t down `limb`, turned `turn` degrees round the axis."""
    p = K.along(limb, t)[0]
    r, z = K.rz(p)
    return K.polar(r + dr, math.atan2(p[1], p[0]) + math.radians(turn), z + dz)


def bolt():
    """TIME, the bolt: joy. A streamer flies back from every lantern lure, the widest thing it has, and whips the
    whole length of the shaft, so the lunge leaves three bright lines behind it."""
    add = []
    for k in range(N):
        u = lure_of[k]
        add.append(K.grown(f"Stream{k}", u["name"], [off(u, 1.0, 0, 0), off(u, 1.0, 2.0, -10, 4), off(u, 1.0, 1.0, -21, 8), off(u, 1.0, 2.5, -32, 12), off(u, 1.0, 1.5, -42, 15)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 1.3}))
    return {"feeling": "the bolt: joy. It fires and three bright streamers write the lunge behind it.", "add": add}


def gaff():
    """CHARGE, the gaff: beautiful and deadly. From each rear fan's tip a great barbed gaff sweeps out and hooks
    forward along the bare shaft, and the jaws are thorned forward."""
    add, change = [], {}
    for k in range(N):
        f = fin_of[k]
        add.append(K.grown(f"Gaff{k}", f["name"], [off(f, 1.0, 0, 0), off(f, 1.0, 6, 4, 6), off(f, 1.0, 11, 10, 12), off(f, 1.0, 13, 17, 16), off(f, 1.0, 12, 23, 18)],
                           girth=(0.42, 0.05), design="spar", barbs=False))
        change[jaw_of[k]["name"]] = {"barbs": {"count": 8, "length": [2.4, 0.8], "angle": 58.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.8}}
    return {"feeling": "the gaff: beautiful and deadly. Gaffed fans, thorned jaws; it waits, and it strikes.",
            "add": add, "change": change}


def elder():
    """MASS, the elder: dread grown old. Struts brace every jaw back to the shaft, and a broad short collar flares forward
    from the middle of the bare shaft like the gill plates of an ancient fish. (Swept back, the collar read as the
    Clawfish, 0.517 under the 0.522 bar; flared forward it clears it.) It barely moves; it does not need to."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        j = jaw_of[k]
        brace = K.grown(f"Brace{k}", "Shaft", [P(1.2, -9.0), off(j, 0.45, 2.0, -6.0), K.along(j, 0.45)[0]], girth=(0.36, 0.26), design="rib", step=2.0)
        brace["to_limb"] = j["name"]
        add.append(brace)
    for k, a in enumerate(K.angles(N, phase=90.0 + GAP)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for h, turn in enumerate((-18.0, 18.0)):
            Q = lambda r, z, turn=turn, a=a: K.polar(r, a + math.radians(turn * r / 14.0), z)
            add.append(K.grown(f"Collar{k}{h}", "Shaft", [P(1.1, -15.0), Q(6.0, -14.0), Q(11.0, -13.0), Q(14.0, -12.0)], girth=(0.55, 0.2), design="spar", step=1.5))
        webs.append({"name": f"CollarWeb{k}", "a": f"Collar{k}0", "b": f"Collar{k}1", "across": 5})
    return {"feeling": "the elder: dread grown old. Braced jaws, a plated collar; still, and in no hurry.",
            "add": add, "membranes": webs}


def abyss():
    """SPACE, the abyss: loneliness. Long threads hang back from every lure and every fan tip with gaps between them,
    and the pike drifts in the dark like a lamp nobody is holding."""
    add = []
    for k in range(N):
        sw = {"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2}
        u, f = lure_of[k], fin_of[k]
        for i, t in enumerate((0.6, 1.0)):
            add.append(K.grown(f"Thread{k}{i}", u["name"], [off(u, t, 0, 0), off(u, t, 1.5, -8), off(u, t, 0.5, -17), off(u, t, 2.0, -26 + 6 * i)],
                               girth=(0.12, 0.02), design="vein", sway=dict(sw, phase=0.8 + 0.6 * i)))
        add.append(K.grown(f"Wisp{k}", f["name"], [off(f, 1.0, 0, 0), off(f, 1.0, 6, -1.5), off(f, 1.0, 12, -3.0), off(f, 1.0, 18, -4.0)],
                           girth=(0.12, 0.02), design="vein", sway=dict(sw, phase=1.9)))
    return {"feeling": "the abyss: loneliness. Threads hang from its lamps; a light nobody is holding.", "add": add}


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
    "forms": {"Time": bolt(), "Charge": gaff(), "Mass": elder(), "Space": abyss()},
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "charge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "for": "duel", "charge": {"speed_scale": 4.5, "seconds": 0.5, "rest": 4.0},
                   "feel": "Slow and still until RT: one huge lunge along your aim, then 4 s spent. Wait for the shot."},
}
