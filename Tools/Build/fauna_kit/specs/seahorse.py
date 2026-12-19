"""Seahorse: two seahorses crowned head to head round one Etherion, a heraldic pair, snouts first.

THE REAL ANIMAL (Hippocampus): a child draws a horse's head bent down at a right angle to its trunk, a tube snout, a
coronet, an arched neck, a pot belly of bony rings, a small dorsal fin and a tail curled into a spiral. It swims
upright by fanning its dorsal fin about 35 times a second (Consi et al. 2001, J. Exp. Biol. 204), steers with its
pectoral fins, and grips with a prehensile tail of square plates that coils and uncoils slowly (Porter et al. 2015,
Science 349).
THE HYPERSEA'S (N = 2): everything off the travel axis repeats twice, so the one profile is drawn in the plane seen
from the side and appears twice, mirrored across the axis: two seahorses crown to crown, like the pair on a crest or
a playing-card figure. The travel axis runs through the two coronets and along the snouts: each snout points
forward (the `lead`), each horse head sits just off the axis with the Etherion between the two crowns, each trunk
hangs out from the axis and a little back, and each tail curls FORWARD into a spiral, as a seahorse's does. The sting
is the holdfast: a spike on the axis behind the two crowns, reaching furthest back. Each profile is turned YAW
(30 degrees) about its own radial line, so the pair twists like a propeller: the side still shows both full horses,
and from ahead they make an S (flat in one plane the body read 0.27-0.37 from the Pterosaur and Worm Colony; turned,
0.43). The tail coils are turned a further TILT out of their profile for the same reason.
Motion: the dorsal fins flutter fast and small (tangent, many waves); the tails curl and uncurl slowly (radial sway,
growing to the tip), the two out of step; the trunks rock gently; the snouts nod; the holdfast swings.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402
import math  # noqa: E402

N = 2
DZ = -7.0                     # the whole profile sits this far behind the heart (the snouts reach forward of it)
REAR = -33.0
YAW = 30.0                    # degrees each profile is turned about its own radial line: the pair twists like a propeller
TILT = 20.0                   # degrees the tail coil is turned out of the profile (so it reads from ahead as well)
core = K.grown("Crown", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -10.0], [0, 0, -14.0]], girth=(1.3, 0.8), design="core", step=2.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
spike = K.grown("Holdfast", "Crown", [[0, 0, -14.0], [0, 0, -24.0], [0, 0, REAR]], girth=(0.6, 0.15), design="whip",
                sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
FRAME = {}

for k, a in enumerate(K.angles(N, phase=90.0)):
    # the profile's frame: u out from the axis, f forward (the travel axis turned YAW out of the plane through it), n its normal
    g = math.radians(YAW) * (1 if k == 0 else 1)
    u = [math.cos(a), math.sin(a), 0.0]
    v = [-math.sin(a), math.cos(a), 0.0]
    f = [math.sin(g) * v[0], math.sin(g) * v[1], math.cos(g)]
    n = [math.cos(g) * v[0], math.cos(g) * v[1], -math.sin(g)]
    W = lambda r, z, w, u=u, f=f, n=n: [round(r * u[c] + (z + DZ) * f[c] + w * n[c], 6) for c in range(3)]
    S = lambda r, z, W=W: W(r, z, 0.0)                                      # the profile: r out from the axis, z along it
    FRAME[k] = W
    ph = math.pi * k
    # THE HEAD: a horse head in profile, filled: the brow over the forehead, along the tube snout, round the mouth and
    # back under the snout and the cheek to the throat; and the crown's back edge over the jutting occiput to the throat
    brow = K.grown(f"Brow{k}", "Crown", [[0, 0, -2.5], S(2.6, -0.4), S(4.6, 2.2), S(5.7, 4.8), S(6.0, 8.5), S(6.2, 12.4), S(7.1, 13.5),
                                         S(8.2, 12.5), S(8.5, 8.6), S(9.4, 5.0), S(11.8, 2.0), S(13.4, -1.8)],
                   girth=(0.9, 0.7), design="rib", step=2.1, sway={"dir": "radial", "amp": 0.5, "waves": 0.4, "phase": ph})
    poll = K.grown(f"Poll{k}", "Crown", [[0, 0, -5.0], S(2.6, -8.6), S(5.2, -12.2), S(8.8, -12.4), S(11.4, -9.4), S(12.8, -5.4), S(13.4, -1.8)],
                   girth=(0.9, 0.7), design="rib", step=2.1, sway={"dir": "radial", "amp": 0.5, "waves": 0.4, "phase": ph})
    poll["to_limb"] = f"Brow{k}"
    ring = [S(6.4 + 1.6 * math.cos(t), -1.6 + 1.6 * math.sin(t)) for t in [i * math.pi / 4 for i in range(9)]]
    eye = K.grown(f"Ocellus{k}", f"Brow{k}", [K.along(brow, 0.12)[0]] + ring, girth=(0.5, 0.5), design="vein", barbs=False,
                  sway={"dir": "radial", "amp": 0.2, "waves": 0.4})
    # THE CORONET: a crown of spikes on the head's top, beside the axis
    coronet = K.grown(f"Coronet{k}", "Crown", [[0, 0, -3.5], S(2.0, -3.5), S(3.2, -5.8), S(3.0, -8.0)], girth=(0.7, 0.4), design="spar", step=2.2,
                      barbs={"count": 4, "length": [3.2, 2.0], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.15},
                      sway={"dir": "radial", "amp": 0.4, "waves": 0.5})
    # THE DORSAL LINE: from the occiput, the arched neck, the ridge down to the tail's root
    nape = K.grown(f"Nape{k}", f"Poll{k}", [S(8.8, -12.4), S(12.0, -11.2), S(16.0, -12.8), S(21.0, -14.6), S(26.0, -14.4), S(30.0, -12.4),
                                             S(33.5, -9.6), S(36.0, -7.4)], girth=(1.0, 0.6), design="spar", step=2.6,
                   barbs={"count": 5, "length": [2.2, 1.4], "angle": 80.0, "sides": 1, "dir": "radial", "flutter": 0.1},
                   sway={"dir": "tangent", "amp": 0.8, "waves": 0.4, "phase": ph})
    # THE KEEL: from the throat, the pot belly bulging forward, in to the tail's root
    keel = K.grown(f"Keel{k}", f"Brow{k}", [S(13.4, -1.8), S(16.5, -2.2), S(21.0, -0.4), S(26.0, 0.8), S(30.5, -1.2), S(34.0, -4.2), S(36.0, -7.4)],
                   girth=(0.9, 0.6), design="rib", step=2.4, sway={"dir": "tangent", "amp": 0.8, "waves": 0.4, "phase": ph})
    keel["to_limb"] = f"Nape{k}"
    limbs += [brow, poll, eye, coronet, nape, keel]
    membranes.append({"name": f"Hide{k}", "a": f"Nape{k}", "b": f"Keel{k}", "across": 6})
    membranes.append({"name": f"Face{k}", "a": f"Brow{k}", "b": f"Poll{k}", "across": 4})
    # THE RINGS: bony hoops round the trunk, nape to keel, bulging out of the profile on both faces
    for i, (tn, tb) in enumerate(((0.22, 0.12), (0.4, 0.32), (0.58, 0.52), (0.74, 0.7), (0.88, 0.86))):
        p = K.along(nape, tn)[0]
        q = K.along(keel, tb)[0]
        for side, w in (("f", 1.0), ("b", -1.0)):
            depth = 3.5 + 0.5 * min(math.dist(p, q), 14.0)
            m1 = [round(p[c] * 0.72 + q[c] * 0.28 + w * depth * n[c], 6) for c in range(3)]
            m2 = [round(p[c] * 0.28 + q[c] * 0.72 + w * depth * n[c], 6) for c in range(3)]
            hoop = K.grown(f"Ring{k}{i}{side}", f"Nape{k}", [p, m1, m2, q], girth=(0.5, 0.5), design="vein", step=2.6, barbs=False,
                           sway={"dir": "tangent", "amp": 0.4, "waves": 0.4, "phase": ph})
            hoop["to_limb"] = f"Keel{k}"
            limbs.append(hoop)
    # THE DORSAL FIN: a small fan on the ridge, fluttering fast
    flutter = {"dir": "tangent", "amp": 0.9, "waves": 3.0, "pow": 1.0, "phase": ph}
    f0 = K.along(nape, 0.55)[0]
    f1 = K.along(nape, 0.83)[0]
    fr = K.grown(f"FinRay{k}", f"Nape{k}", [f0, S(26.5, -18.5), S(28.5, -20.0)], girth=(0.4, 0.15), design="vein", sway=flutter)
    fe = K.grown(f"FinEdge{k}", f"Nape{k}", [f1, S(33.5, -15.0), S(31.0, -19.5)], girth=(0.35, 0.15), design="vein", sway=dict(flutter, phase=ph + 0.8))
    limbs += [fr, fe]
    membranes.append({"name": f"Fin{k}", "a": f"FinRay{k}", "b": f"FinEdge{k}", "across": 4})
    # THE PECTORAL FINS: a pair of little fans behind the cheek, one on each face, standing out of the profile
    p0 = K.along(poll, 0.72)[0]
    O = lambda dr, dz, dw, p0=p0, u=u, f=f, n=n: [round(p0[c] + dr * u[c] + dz * f[c] + dw * n[c], 6) for c in range(3)]
    for side, w in (("f", 1.0), ("b", -1.0)):
        fan = {"dir": "tangent", "amp": 0.8, "waves": 2.5, "phase": ph + (0.0 if w > 0 else 1.2)}
        r1 = K.grown(f"PecRay{k}{side}", f"Poll{k}", [p0, O(0.5, 0.5, w * 6.0), O(1.5, -0.5, w * 12.0)],
                     girth=(0.4, 0.15), design="vein", barbs=False, sway=fan)
        r2 = K.grown(f"PecEdge{k}{side}", f"Poll{k}", [p0, O(3.0, -2.5, w * 6.0), O(5.5, -5.0, w * 10.5)],
                     girth=(0.4, 0.15), design="vein", barbs=False, sway=dict(fan, phase=fan["phase"] + 0.7))
        limbs += [r1, r2]
        membranes.append({"name": f"Pectoral{k}{side}", "a": r1["name"], "b": r2["name"], "across": 3})
    # THE TAIL: down from the trunk, then curled FORWARD into a broad spiral that winds a little out of the profile
    # as it tightens (a real seahorse's grip is a flat coil drawn slightly into a helix)
    curl = {"dir": "radial", "amp": 2.5, "waves": 0.35, "pow": 1.6, "phase": ph}
    cr, cz, b = 49.0, 2.0 + DZ, math.radians(TILT)
    u2 = u
    v2 = [math.sin(b) * n[c] + math.cos(b) * f[c] for c in range(3)]      # the coil's second direction: forward, turned out of the profile by TILT
    cc = S(cr, cz - DZ)
    coil = []
    for i in range(19):
        th = 2 * math.pi * 1.8 * i / 18
        rho, phi = 11.0 * math.exp(-0.16 * th), -math.pi / 2 + th
        coil.append([round(cc[c] + rho * (math.cos(phi) * u2[c] + math.sin(phi) * v2[c]), 6) for c in range(3)])
    tail = K.grown(f"Tail{k}", f"Nape{k}", [S(36.0, -7.4), S(40.5, -9.0), S(44.0, -9.6)] + coil, girth=(1.7, 0.35), design="spar",
                   step=2.4, section=2, barbs={"count": 8, "length": [1.8, 0.7], "angle": 85.0, "sides": 2, "dir": "tangent", "flutter": 0.1},
                   sway=curl)
    limbs.append(tail)
    # PRISMS (outermost first): two on the tail, one on the keel, two on the ridge
    for tag, t in (("a", 0.36), ("b", 0.14)):
        at, axis = K.along(tail, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": tail["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
    for tag, lim, t in (("c", keel, 0.45), ("d", nape, 0.66), ("e", nape, 0.3)):
        at, axis = K.along(lim, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": lim["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Jewel", "spindle": "Crown", "kind": "health", "at": [0, 0, -9.0], "size": [1.2, 1.2, 2.6], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Holdfast", "kind": "danger", "role": "stinger", "at": [0, 0, REAR - 3.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Seahorse's own anatomy for each element, on the one body above ----
# Nothing hangs from the Holdfast (it carries the sting) and nothing reaches behind REAR.

def pennant():
    """TIME, the pennant: joy. A long streamer flies from each dorsal fin's tip, flung far out of the profile as the
    fins whirr; the body is the base body, faster."""
    add = []
    for k in range(N):
        W = FRAME[k]
        for i, (fin, sgn) in enumerate((("FinRay", 1.0), ("FinEdge", -1.0))):
            tip = K.along(K.find(limbs, f"{fin}{k}"), 1.0)[0]
            add.append(K.grown(f"Pennant{k}{i}", f"{fin}{k}", [tip] + [W(28.0 + 6 * j, -22.0 + 1.5 * j, sgn * 7.0 * j) for j in (1, 2, 3, 4)],
                               girth=(0.22, 0.03), design="whip", sway={"dir": "tangent", "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.2 + 0.7 * k + i}))
    return {"feeling": "the pennant: joy. Streamers flung wide from its whirring fins.", "add": add}


def knight():
    """CHARGE, the knight: beautiful and dangerous. From each coronet two great horns sweep out of the profile and
    hook back, and the ridge of each back bristles with long spines (true science pushed: the spiny seahorse,
    Hippocampus histrix, has short sharp spines on every ring; the horns are bonkers on purpose)."""
    add, change = [], {}
    for k in range(N):
        W = FRAME[k]
        change[f"Nape{k}"] = {"barbs": {"count": 5, "length": [6.5, 3.5], "angle": 70.0, "sides": 1, "dir": "radial", "flutter": 0.2}}
        at = K.along(K.find(limbs, f"Coronet{k}"), 0.7)[0]
        for side, w in (("f", 1.0), ("b", -1.0)):
            add.append(K.grown(f"Horn{k}{side}", f"Coronet{k}", [at, W(4.0, -5.0, w * 7.0), W(6.0, -6.0, w * 15.0), W(9.0, -9.0, w * 22.0), W(13.0, -14.0, w * 25.0)],
                               girth=(0.7, 0.06), design="spar", barbs=False, sway={"dir": "radial", "amp": 0.5, "waves": 0.4}))
    return {"feeling": "the knight: beautiful and dangerous. Great hooked horns, a spined ridge.", "add": add, "change": change}


def elder():
    """MASS, the elder: heavy, calm, old. True science: a male seahorse carries the brood in a pouch on his belly.
    Here each pot belly swells into a great woven brood pouch, bulging forward and out of the profile on both faces,
    and each tail coil is braced to it, so the coil holds still like an anchor's fluke."""
    add, change, webs = [], {}, []
    for k in range(N):
        W = FRAME[k]
        keel, tail = K.find(limbs, f"Keel{k}"), K.find(limbs, f"Tail{k}")
        p, q = K.along(keel, 0.3)[0], K.along(keel, 0.92)[0]
        for side, w in (("f", 1.0), ("b", -1.0)):
            rib = K.grown(f"Pouch{k}{side}", f"Keel{k}", [p, W(22.0, 6.0, w * 7.0), W(28.0, 7.0, w * 10.0), W(33.0, 3.0, w * 8.0), q],
                          girth=(0.6, 0.6), design="rib", step=2.4, barbs=False, sway={"dir": "tangent", "amp": 0.3, "waves": 0.3})
            rib["to_limb"] = f"Keel{k}"
            add.append(rib)
        webs.append({"name": f"Brood{k}", "a": f"Pouch{k}f", "b": f"Pouch{k}b", "across": 5})
        r, s2 = K.along(keel, 0.75)[0], K.along(tail, 0.55)[0]
        strut = K.grown(f"Brace{k}", f"Keel{k}", [r, [(r[c] + s2[c]) / 2 for c in range(3)], s2], girth=(0.55, 0.4), design="rib", step=2.4,
                        barbs=False, sway={"dir": "tangent", "amp": 0.3, "waves": 0.3})
        strut["to_limb"] = f"Tail{k}"
        add.append(strut)
    return {"feeling": "the elder: heavy, calm, old. A great brood pouch, its coils braced still.", "add": add, "membranes": webs}


def dragon():
    """SPACE, the sea dragon: vast, thin, lonely. True science pushed: the leafy sea dragon (Phycodurus eques) trails
    leaf-like skin lobes from its ridges. Long fronds leave each back and each tail coil and drift far out, apart."""
    add = []
    for k in range(N):
        W = FRAME[k]
        for i, (lim, t, pts) in enumerate((("Nape", 0.35, [(20.0, -24.0, -6.0), (24.0, -29.0, -14.0), (28.0, -31.0, -24.0)]),
                                           ("Nape", 0.75, [(36.0, -20.0, 6.0), (42.0, -26.0, 14.0), (48.0, -30.0, 22.0)]),
                                           ("Tail", 0.6, [(66.0, 0.0, 6.0), (76.0, -2.0, 12.0), (86.0, 1.0, 18.0)]))):
            at = K.along(K.find(limbs, f"{lim}{k}"), t)[0]
            add.append(K.grown(f"Frond{k}{i}", f"{lim}{k}", [at] + [W(*p) for p in pts],
                               girth=(0.16, 0.03), design="frond", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 2.2 + 0.7 * k + i}))
    return {"feeling": "the sea dragon: vast and thin, leafy fronds drifting far off its ridges and coils.", "add": add}

SPEC = {
    "species": "Seahorse",
    "premise": "Two seahorses crowned head to head round one Etherion, like the pair on a crest: tube snouts first, "
               "pot bellies ringed with plates, tails curled into springs. It drifts on fluttering fins and grips; it is for patience.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 7.5,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hippocampus (seahorses)", "kept": ["the horse head bent at a right angle with its tube snout", "the coronet",
                                                           "the arched neck and ringed pot belly", "the dorsal fin", "the tail curled forward into a spiral"],
              "changed": ["two seahorses mirrored crown to crown: no up", "the Etherion is the jewel between their crowns", "the holdfast spike stings"],
              "vessel": "no hull is a seahorse"},
    "spindles": [core] + limbs + [spike],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": pennant(), "Charge": knight(), "Mass": elder(), "Space": dragon()},
    "possession": {"top_speed": 18.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "It hovers on fluttering fins and turns on the spot; RT lashes the two curled tails."},
}
