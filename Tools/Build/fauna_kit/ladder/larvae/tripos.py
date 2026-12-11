"""Tripos: the anchor of the plankton, a single armoured cell with three horns, GROWN round its Etherion.

THE REAL ANIMAL (the dinoflagellate Tripos, once Ceratium; e.g. Tripos muelleri / T. furca): a child draws AN ANCHOR -
(1) a small round armoured body, (2) one long straight horn (the apical horn), (3) two horns that leave the body
sideways and curve round to run alongside the long one, like an anchor's flukes. Round its waist runs the girdle (the
cingulum), where the transverse flagellum beats as a travelling wave round the cell; the longitudinal flagellum
trails from the sulcus. The wave round the girdle makes the cell SPIN as it swims (Gaines & Taylor 1985; Fenchel
2001, "How dinoflagellates swim", Protist 152). The horns are rigid cellulose plates: they barely move.
THE HYPERSEA'S: the cell swims with its apical horn trailing (the sting rides its tip), so the anchor flies shank-last.
Round 4 (recognition first): the body is drawn as AN ANCHOR and nothing else. A compact faceted theca of six plated
ribs round the crystal (its plates are the thecal plates); one long straight tapering apical horn on the axis (the
shank); two stout antapical horns (the flukes), each a thick plated blade between an outer spar and an inner edge,
leaving the theca sideways and curving smoothly round to run back alongside the shank, points turned in toward it,
both in one plane. The girdle is a tight groove round the waist with a small rippling frill (the transverse
flagellum); the longitudinal flagellum is one modest whip on each face (N = 2), shorter than a horn. The round-1
halo (the girdle flung out to radius 28) is gone: it swamped the anchor ("a stingray, or a moth").
Motion (true science): girdle frill - a travelling wave round the ring (tangent sway, three waves); horns stiff
(amp 0.8-0.9, a slow flex); trailing flagella whip (two waves); the theca breathes a little.
Prisms: 2 health (one on each antapical horn) + 1 sting on the apical horn = 3. A LARVA (law L4 wants 3 health).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "specs"))   # a larva lives outside specs/ (law L4 is the owner's to decide)
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.2, 0.8), design="core", sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
# the apical horn: the anchor's shank, one long straight tapering spine on the axis (the sting rides its end)
horn = K.grown("Apex", "Core", [[0, 0, -13.0], [0, 0, -26.0], [0, 0, -42.0], [0, 0, -58.0]], girth=(1.7, 0.25), design="spar", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.9, "waves": 0.5, "pow": 1.6})
limbs, membranes, prisms = [], [], []

# the theca: a compact faceted shell, six plated ribs from the blunt front cap round the crystal, closing behind
# into the root of the apical horn; a plate woven between each pair of neighbours (the thecal plates of the real cell)
breathe = {"dir": "radial", "amp": 0.4, "waves": 0.3}
A6 = K.angles(6, phase=0.0)
for k, a in enumerate(A6):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Rib{k}", None, [P(0.3, 2.8), P(4.2, 4.2), P(7.4, 1.2), P(7.6, -3.0), P(5.6, -8.0), P(2.6, -12.0), P(1.2, -14.5)],
                         girth=(0.4, 0.25), design="rib", section=3, step=1.5, sway=breathe))
    membranes.append({"name": f"Plate{k}", "a": f"Rib{k}", "b": f"Rib{(k + 1) % 6}", "across": 5})

# the girdle: a tight groove round the waist (two half-rings, one per face), its transverse flagellum a small
# rippling frill; the wave runs round the ring and spins the cell
for k, a in enumerate(K.angles(N, phase=90.0)):
    pts = [K.polar(8.3 + (0.5 if i % 2 else 0.0), a - 1.5708 + 3.14159265 * i / 10, -0.9 + (0.5 if i % 2 else -0.3)) for i in range(11)]
    limbs.append(K.grown(f"Girdle{k}", f"Rib{3 * k}", pts, girth=(0.3, 0.3), design="frond", step=1.6,
                         barbs={"count": 16, "length": [1.3, 1.3], "angle": 80.0, "sides": 1, "flutter": 0.8},
                         sway={"dir": "tangent", "amp": 0.5, "waves": 3.0, "pow": 0.6, "phase": 3.1416 * k}))

for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # an antapical horn: the anchor's fluke. A thick blade in the horn plane: an outer spar leaves the theca sideways,
    # bends round and runs back alongside the shank to a point turned in toward it; an inner edge comes from lower
    # on the theca to the same point, and the plate between them makes the horn stout and tapering.
    outer = K.grown(f"Fluke{k}", "Core", [P(0.8, -2.0), P(6.8, -1.0), P(13.0, -2.6), P(19.0, -6.5), P(22.4, -13.0), P(22.6, -21.0), P(21.0, -29.0), P(18.0, -36.5), P(14.0, -43.0)],
                    girth=(1.3, 0.2), design="spar", step=1.8, sway={"dir": "radial", "amp": 0.8, "waves": 0.5, "pow": 1.6})
    inner = K.grown(f"Inner{k}", "Core", [P(0.8, -8.0), P(5.6, -7.6), P(10.0, -8.6), P(14.0, -12.5), P(16.2, -18.5), P(16.4, -25.5), P(15.6, -32.0), P(14.0, -43.0)],
                    girth=(0.6, 0.2), design="rib", section=3, step=1.8, sway={"dir": "radial", "amp": 0.8, "waves": 0.5, "pow": 1.6})
    inner["to_limb"] = outer["name"]
    limbs += [outer, inner]
    membranes.append({"name": f"Blade{k}", "a": outer["name"], "b": inner["name"], "across": 6})
    at, axis = K.along(outer, 0.6)
    prisms.append({"name": f"Horn{k}", "spindle": outer["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 4.0], "axis": axis})

for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the longitudinal flagellum, from the sulcus behind the girdle: one modest whip on each face (N = 2)
    limbs.append(K.grown(f"Lash{k}", "Core", [P(1.0, -5.0), P(4.5, -8.0), P(4.0, -15.0), P(5.5, -22.0), P(4.5, -28.0)],
                         girth=(0.22, 0.05), design="whip", sway={"dir": "tangent", "amp": 2.5, "waves": 2.0, "pow": 1.3, "phase": 1.6 * k}))

prisms.append({"name": "Sting", "spindle": "Apex", "kind": "danger", "role": "stinger", "at": [0, 0, -62.0],
               "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Tripos's own anatomy for each element, on the one body above ----
# The apical horn carries the sting, so nothing hangs from it; what a form adds hangs from the antapical horns.
flukes = [K.find(limbs, f"Fluke{k}") for k in range(N)]
inners = [K.find(limbs, f"Inner{k}") for k in range(N)]


def comet():
    """TIME, the comet: joy. A streamer leaves each fluke's tip and flies back and out, so the spin writes a spiral
    behind it. Time is the base body: it only adds."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        tip = flukes[k]["path"][-1]
        r0, z0 = K.rz(tip)
        add.append(K.grown(f"Stream{k}", flukes[k]["name"], [tip, K.polar(r0 + 2.0, a + 0.3, z0 - 10.0), K.polar(r0 + 5.0, a + 0.6, z0 - 20.0),
                                                             K.polar(r0 + 8.0, a + 0.9, z0 - 30.0)],
                           girth=(0.2, 0.03), design="whip", step=2.0,
                           sway={"dir": "tangent", "amp": 4.0, "waves": 2.4, "pow": 1.3, "phase": 1.4 + 3.1416 * k}))
    return {"feeling": "the comet: joy. It spins, and its streamers write the spiral behind it.", "add": add}


def storm():
    """CHARGE, the storm: beautiful and dangerous. The flukes bristle with spines along their outer edge (true of the
    spiny Tripos, T. horridum), and each tip hooks in further, a barb made to catch."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        tr, tz = K.rz(flukes[k]["path"][-1])
        add.append(K.grown(f"Bill{k}", flukes[k]["name"], [flukes[k]["path"][-1], P(tr - 3.0, tz - 4.0), P(tr - 7.0, tz - 6.0), P(tr - 10.0, tz - 5.0)],
                           girth=(0.6, 0.05), design="spar", step=1.4,
                           sway={"dir": "radial", "amp": 1.0, "waves": 0.5, "pow": 1.6}))
        change[flukes[k]["name"]] = {"barbs": {"count": 10, "length": [2.6, 1.0], "angle": 70.0, "sides": 1,
                                               "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "flutter": 0.6}}
    return {"feeling": "the storm: beautiful and dangerous. An anchor that bites, spined.", "add": add, "change": change}


def leviathan():
    """MASS, the leviathan: heavy, calm, old. Each fluke grows a broad flat plate standing across it on both faces,
    so the horn becomes a heavy girder (the flattened, winged horns of Tripos platycornis, turned on edge): the anchor
    is cast iron now. Nothing on it flutters."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for j, side in enumerate((1.0, -1.0)):
            off = lambda p, h, a=a, side=side: [p[c] + K.polar(side * h, a + 1.5708, 0.0)[c] for c in range(3)]
            pts = [K.along(flukes[k], t)[0] for t in (0.12, 0.3, 0.5, 0.7, 0.9)]
            path = [pts[0], off(pts[1], 6.0), off(pts[2], 8.5), off(pts[3], 7.5), pts[4]]
            plate = K.grown(f"Web{k}{j}", flukes[k]["name"], path, girth=(0.6, 0.3), design="rib", step=1.8,
                            sway={"dir": "radial", "amp": 0.6, "waves": 0.5, "pow": 1.6})
            plate["to_limb"] = flukes[k]["name"]
            add.append(plate)
            webs.append({"name": f"Leaf{k}{j}", "a": flukes[k]["name"], "b": plate["name"], "across": 4})
    return {"feeling": "the leviathan: heavy, calm, old. Its horns are cast-iron girders.", "add": add, "membranes": webs}


def ghost():
    """SPACE, the ghost: vast, thin, lonely. From each fluke two gossamer threads drift far out sideways: the cell has
    let go of its shape and is being carried."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for i, (t, side, drop) in enumerate(((0.55, 0.35, 6.0), (0.85, -0.3, 10.0))):
            at = K.along(flukes[k], t)[0]
            r, z = K.rz(at)
            b = a + side
            add.append(K.grown(f"Drift{k}{i}", flukes[k]["name"], [at, K.polar(r + 7.0, a + side * 0.3, z - drop * 0.3),
                                                                     K.polar(r + 15.0, a + side * 0.6, z - drop * 0.6), K.polar(r + 22.0, b, z - drop)],
                               girth=(0.12, 0.02), design="vein", step=2.0,
                               sway={"dir": "radial", "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 * i + 3.1416 * k}))
    return {"feeling": "the ghost: lonely. Gossamer drifting from its horns; carried.", "add": add}


SPEC = {
    "species": "Tripos",
    "larva": 3,
    "premise": "The anchor of the plankton: one armoured cell with a long straight horn and two curved ones, a frilled "
               "girdle spinning it as it swims. It is for wonder at small things: a whole drifting world is built of these.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tripos (Ceratium), dinoflagellates", "kept": ["one long apical horn", "two antapical horns curving alongside it",
                                                                   "the armoured theca", "the girdle's travelling wave", "the trailing flagellum"],
              "changed": ["it flies apical horn last", "the one longitudinal flagellum is two (no up)", "the apical horn carries a sting"],
              "vessel": "no hull is an anchor"},
    "spindles": [core] + limbs + [horn],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": comet(), "Charge": storm(), "Mass": leviathan(), "Space": ghost()},
    "possession": {"top_speed": 24.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "A spinning anchor: nimble, and its three horns swing as one when it strikes."},
}
