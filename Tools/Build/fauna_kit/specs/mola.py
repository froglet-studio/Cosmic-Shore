"""Mola: the ocean sunfish of the HyperSea, a great woven disc that sculls with two tall fins and has no tail.

THE REAL ANIMAL (Mola mola): a child draws a big round disc, one tall fin up, one tall fin down, and no tail; a
small beak of a mouth at the front, and the clavus, a scalloped frill where the tail should be.
HOW IT MOVES (science): it sculls. The dorsal and anal fins flap synchronously from side to side like one pair of
wings turned on edge, lift-based, while the body stays almost still (Watanabe & Sato 2008, PLoS ONE 3(10): e3446,
"Functional dorsoventral symmetry in relation to lift-based swimming in the ocean sunfish Mola mola"). The clavus is
built from elements of those same two fins (Johnson & Britz 2005, Nature 437); here it only ripples behind the stroke.
THE VESSEL: no hull is a disc with two blade fins; the Manta and Sparrow hulls are planes, this is a round sail.
NO UP (step 1, question 4): N = 2 gives exactly its two tall fins, so the one feature a mola has twice (dorsal and
anal) is the repetition. The disc lies in the plane of the fins; its two half-discs are mirrored copies. The beak and
the spike carrying the sting are on the axis.
MOTION, limb by limb: the disc's core and beak counter-sway a little against each stroke (the body's lateral
recoil); the small pectoral fins (which stand out of the disc's faces) flutter like paddles; the fins beat side to side in step (the same world direction, X = [1, 0, 0] across the disc, as a pair of wings);
the disc rim barely moves; the clavus ripples (two waves along it); the spike swings a little.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
PH = 90.0       # the disc stands in the side view's plane (y, z): the stranger sees its whole face
FIN = 26.0   # how far each tall fin stands out beyond the disc rim
LEAN = 0.8  # share of the first draft's backward lean of the fin tip
FB = -14.0    # where the fin's leading edge leaves the rim
R = 21.0       # the disc's half height; it is 33 long, 42 tall: taller than long
TH = 1.3        # the disc's thickness across its faces, as a share of the first draft: a lens about half as thick as tall
X = [1, 0, 0]   # across the disc: the way the fins scull
beak = K.grown("Beak", None, [[0, 0, 1.8], [0, 0, 4.6], [0, 0, 7.6]], girth=(1.2, 0.45), design="core",
                sway={"dir": X, "amp": 0.4, "waves": 0.3})
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -19.0], [0, 0, -27.6]], girth=(1.5, 0.8), design="core", strands=4, step=1.6,
                sway={"dir": X, "amp": 0.5, "waves": 0.3, "phase": 3.1416})
spike = K.grown("Spike", "Core", [[0, 0, -27.6], [0, 0, -30.5], [0, 0, -33.0]], girth=(0.45, 0.15), design="whip",
                sway={"dir": X, "amp": 0.8, "waves": 0.6, "pow": 1.5})
limbs, membranes, prisms = [], [], []
scull = {"dir": X, "amp": 7.0, "waves": 0.35, "pow": 1.6}
for k, a in enumerate(K.angles(N, phase=PH)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", "Beak", [P(0.8, 5.0), P(7.5, 4.3), P(13.5, 1.6), P(18.4, -3.6), P(R, -10.5), P(R - 0.3, -17.0), P(R - 2.0, -22.6), P(R - 4.5, -26.4), P(R - 6.5, -27.4)],
                  girth=(0.9, 0.5), design="spar", step=1.7, sway={"dir": X, "amp": 0.6, "waves": 0.5})
    fl = K.grown(f"FinLead{k}", f"Rim{k}", [P(R - 0.2, FB), P(R + 0.3 * FIN, FB + (-2.4 * LEAN)), P(R + 0.6 * FIN, FB - 5.6 * LEAN), P(R + 0.85 * FIN, FB - 8.8 * LEAN), P(R + FIN, -26.6 + 11.6 * (1 - LEAN))],
                 girth=(0.9, 0.25), design="spar", sway=scull)
    ft = K.grown(f"FinTrail{k}", f"Rim{k}", [P(R - 4.5, -26.4), P(R + 0.3 * FIN, -27.6), P(R + 0.6 * FIN, -28.2), P(R + 0.85 * FIN, -28.0 + 9 * (1 - LEAN)), P(R + FIN, -26.6 + 11.6 * (1 - LEAN))],
                 girth=(0.5, 0.15), design="vein", sway=dict(scull, phase=0.5))
    clav = K.grown(f"Clavus{k}", f"Rim{k}", [P(R - 6.5, -27.4), P(11.0, -27.9), P(7.0, -28.2), P(3.5, -28.2), P(1.0, -28.0)],
                   girth=(0.5, 0.2), design="frill", strands=3, step=1.5, sway={"dir": X, "amp": 1.4, "waves": 2.0, "pow": 1.0, "phase": 1.2},
                   barbs={"count": 10, "length": [4.2, 3.0], "angle": 85.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.6})
    Q = lambda r, z, a=a: K.polar(r, a + 1.5707963, z)       # across the disc: the flanks and the pectoral fins
    flank = K.grown(f"Flank{k}", "Beak", [Q(0.8, 4.6), Q(4.6 * TH, 2.6), Q(7.0 * TH, -4.0), Q(7.6 * TH, -12.0), Q(6.4 * TH, -20.0), Q(3.0 * TH, -27.0)],
                    girth=(0.5, 0.3), design="vein", step=1.6, sway={"dir": "radial", "amp": 0.4, "waves": 0.5})
    r0, z0 = K.rz(K.along(flank, 0.3)[0])
    pec = K.grown(f"Pectoral{k}", f"Flank{k}", [Q(r0, z0), Q(r0 + 2.0, z0 - 0.8), Q(r0 + 4.0, z0 - 2.6), Q(r0 + 4.6, z0 - 5.0), Q(r0 + 3.6, z0 - 6.8)],
                  girth=(0.45, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 1.4, "waves": 0.6, "pow": 1.4, "phase": 0.5 + 3.1416 * k},
                  barbs={"count": 6, "length": [2.0, 1.2], "angle": 75.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.8})
    limbs += [rim, fl, ft, clav, flank, pec]
    membranes.append({"name": f"Face{k}", "a": f"Rim{k}", "b": "Core", "across": 10})
    # the lens: each face's skin from the rim to the flanks either side
    membranes.append({"name": f"Shell{k}A", "a": f"Rim{k}", "b": f"Flank{k}", "across": 3})
    membranes.append({"name": f"Shell{k}B", "a": f"Rim{k}", "b": f"Flank{1 - k}", "across": 3})
    membranes.append({"name": f"FinWeb{k}", "a": f"FinLead{k}", "b": f"FinTrail{k}", "across": 6})
    for tag, limb, t in (("a", fl, 0.88), ("b", fl, 0.58), ("c", ft, 0.62), ("d", rim, 0.62), ("e", rim, 0.50), ("f", rim, 0.80)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
at, axis = K.along(core, 0.6)
prisms.append({"name": "Keel", "spindle": "Core", "kind": "health", "at": at, "size": [0.6, 1.6, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Spike", "kind": "danger", "role": "stinger", "at": [0, 0, -35.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Mola's own anatomy for each element, on the one body plan above ----
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]      # the way out along a fin


def _fins():
    for k, a in enumerate(K.angles(N, phase=PH)):
        yield k, a, K.find(limbs, f"FinLead{k}"), K.find(limbs, f"FinTrail{k}"), lambda r, z, a=a: K.polar(r, a, z)


def sunbeam():
    """TIME, the sunbeam: delight. A long streamer flies from each fin tip and whips out and back with every stroke,
    so the sculling writes itself on the water. Only added: a Time body is the base body going faster."""
    add = []
    for k, a, fl, _ft, P in _fins():
        r, z = K.rz(K.along(fl, 1.0)[0])
        add.append(K.grown(f"Streamer{k}", fl["name"], [P(r, z), P(r + 5.0, z - 3.0), P(r + 9.0, z - 7.5), P(r + 11.0, z - 11.5), P(r + 14.0, z - 14.5)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": X, "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 1.3}))
    return {"feeling": "the sunbeam: delight. Two streamers write each stroke on the water.", "add": add}


def scythe():
    """CHARGE, the scythe: beautiful and dangerous. Each fin tip runs on into a sickle hooked forward, 20 u long, and
    the disc's rim bristles with thorns (a real mola's skin is rough with denticles: here they stand out)."""
    add, change = [], {}
    for k, a, fl, _ft, P in _fins():
        r, z = K.rz(K.along(fl, 1.0)[0])
        add.append(K.grown(f"Sickle{k}", fl["name"], [P(r, z), P(r + 3.5, z + 4.0), P(r + 5.0, z + 10.5), P(r + 3.5, z + 17.0), P(r - 0.5, z + 21.0)],
                           girth=(0.45, 0.05), design="spar", barbs=False, sway={"dir": X, "amp": 1.0, "waves": 0.5, "pow": 1.5}))
        change[f"Rim{k}"] = {"barbs": {"count": 14, "length": [2.4, 1.2], "angle": 70.0, "sides": 1, "dir": out_of(a), "flutter": 0.3}}
    return {"feeling": "the scythe: beautiful and dangerous. Sickle-tipped, its rim all thorns.", "add": add, "change": change}


def elder():
    """MASS, the elder: heavy, calm, old. Its fins are braced by thick rays (a mola's fins are stiff with them), and
    from each flank a broad keel fans out across the disc, so the old one is as wide as it is deep."""
    add, membranes_ = [], []
    for k, a, fl, ft, P in _fins():
        for i, t in enumerate((0.25, 0.5, 0.75)):
            p, q = K.along(fl, t)[0], K.along(ft, t)[0]
            ray = K.grown(f"Ray{k}{i}", fl["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.28), design="rib", step=2.0)
            ray["to_limb"] = ft["name"]
            add.append(ray)
        Q = lambda r, z, a=a: K.polar(r, a + 1.5707963, z)
        flank = K.find(limbs, f"Flank{k}")
        r1, z1 = K.rz(K.along(flank, 0.38)[0])
        r2, z2 = K.rz(K.along(flank, 0.8)[0])
        add.append(K.grown(f"KeelFore{k}", flank["name"], [Q(r1, z1), Q(r1 + 6.0, z1 - 2.0), Q(r1 + 12.0, z1 - 6.0), Q(r1 + 16.0, z1 - 11.0)],
                           girth=(0.6, 0.25), design="spar", step=1.6, sway={"dir": [0, 0, 1], "amp": 0.6, "waves": 0.4}))
        add.append(K.grown(f"KeelAft{k}", flank["name"], [Q(r2, z2), Q(r2 + 6.0, z2 - 1.0), Q(r2 + 12.0, z2 - 2.5), Q(r1 + 16.0, z1 - 11.0)],
                           girth=(0.5, 0.25), design="vein", step=1.6, sway={"dir": [0, 0, 1], "amp": 0.6, "waves": 0.4, "phase": 0.5}))
        membranes_.append({"name": f"Keel{k}", "a": f"KeelFore{k}", "b": f"KeelAft{k}", "across": 5})
    return {"feeling": "the elder: calm and old. Ray-braced fins, keels as wide as it is deep.", "add": add, "membranes": membranes_}


def drifter():
    """SPACE, the drifter: vast, thin, lonely. Across the disc, out of its faces, long threads hang from the pectoral
    fins and the flanks and drift out and back, with gaps between them: the one form that reaches sideways out of the
    sail's plane. The body is the law's thinned spindle."""
    add = []
    for k, a in enumerate(K.angles(N, phase=PH)):
        Q = lambda r, z, a=a: K.polar(r, a + 1.5707963, z)
        pec, flank = K.find(limbs, f"Pectoral{k}"), K.find(limbs, f"Flank{k}")
        for i, (limb, t, reach, drop) in enumerate(((pec, 1.0, 26.0, 24.0), (flank, 0.62, 30.0, 26.0), (flank, 0.9, 22.0, 16.0))):
            r, z = K.rz(K.along(limb, t)[0])
            add.append(K.grown(f"Thread{k}{i}", limb["name"], [Q(r, z), Q(r + reach * 0.4, z - drop * 0.25), Q(r + reach * 0.7, z - drop * 0.6), Q(r + reach, z - drop)],
                               girth=(0.14, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the drifter: longing. Threads drift out of its faces; it goes on alone.", "add": add}


SPEC = {
    "species": "Mola",
    "premise": "A great round disc woven round its Etherion, two tall blade fins standing out from its rear third and "
               "a scalloped frill where a tail should be. It sculls with the two fins in step and the disc hangs still "
               "between them: something enormous, mild and slightly absurd, basking in the light.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mola mola (ocean sunfish)", "kept": ["the round disc", "two tall fins on the rear third",
                                                           "the clavus frill and no tail", "a small beak", "sculling in step"],
              "changed": ["two identical faces: no up", "the Etherion is the heart of the disc", "a spike behind the clavus carries the sting"],
              "vessel": "no hull is a disc with two blade fins"},
    "spindles": [beak, core] + limbs + [spike],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": sunbeam(), "Charge": scythe(), "Mass": elder(), "Space": drifter()},
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 5.0,
                   "feel": "Heavy and mild: it sculls, two fins in step. Slow to turn, steady as a sail."},
}
