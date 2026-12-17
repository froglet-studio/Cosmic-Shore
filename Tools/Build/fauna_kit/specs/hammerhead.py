"""Hammerhead: a HyperSea hunter whose whole face is a wide woven foil, sweeping the sea for light as it swims.

THE REAL ANIMAL (Sphyrna; the great hammerhead S. mokarran and the winghead Eusphyra blochii): a child draws a wide
hammer for a head, a long body and a tall tail fin. It swims rolled on its side by up to 75 degrees, its very tall
first dorsal fin doing the work of a lift surface (Payne et al. 2016, Nature Communications 7: 12289), and it swings
the cephalofoil side to side through a wide arc as it cruises to sweep the sea floor with the electrosensors along
the foil's edge (Kajiura & Holland 2002, J. Exp. Biol. 205); the tail drives a travelling wave down the trunk.
THE HYPERSEA'S: with no up, the one-sided fins come in mirrored pairs. ROUND 6: the whole icon lies in ONE plane, so a
single view shows a T-headed shark: the hammer, two sickle pectorals and the crescent tail (the real tail stands at
right angles to the head; here the mirror makes it a clean tall crescent, smaller than the hammer). The hammer is a
HEAD, not a fluke: a thin woven foil about 49 u across and 5 to 6 u front to back, a gently bowed scalloped leading
edge with a small central notch, the ends swept slightly back into a round eye knob each side (and a small knob out
of the plane for the three-quarter view), on a short visible neck (`lead` 10.5; the foil's front is at z 3).
A woven shark hull of eight ribs round a long tapering trunk on the axis, deepest just behind the head, five gill
slits on the flanks, tapering to a narrow tail stalk. At right angles to the icon's plane: two low swept first fins
(the dorsal and its mirror) and two small second fins. The sting rides the axis just behind the crescent.
Motion: the hammer swings side to side (its two halves half a beat apart: a yaw), the trunk carries a travelling wave
that the hull, fins and tail ride, the pectorals trim, the first fins flex with the stroke, the crescent lashes.
Outline (elements.py --silhouette), reported not chased: 0.376 (nearest the Worm Colony; bar 0.522), round 6.
ROUND 7 (Garrett, 2026-12-13, ladder item 20: "exaggerated in just the right places like a hammerhead's hammer
head"): the hammer is now about 75 u across on an 88 u body (was 49), its tips swelling into deep eye bulbs (front to
back about 8 u at the tip against 5 at the root) with the eye knobs standing 5 u out of the plane. Blind test 6:
"hammerhead shark" first from both judges, sure 3. Outline 0.394 (nearest the Dragonfly); the Narwhal twin (0.330)
is gone.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = 3.14159265 / 180.0
TAIL = 0.0      # the tail lies in the hammer's plane (round 6); the fins' plane is at 90
HW = 34.0       # the hammer's half-span (round 7, exaggerated): about 75 u across with the eye knobs, near the body's length
HR = 8.5        # the hull's widest radius, just behind the head
FD = 0.62       # the first fins' height, x
FT = 0.52       # the crescent's span, x
LH = 5.0        # how far each eye knob at the foil's tips stands out of its plane (round 7: a bold bulb)


def deep(a, side):
    """Q(r, h, z): r out along the hammer at angle a, h out of the hammer's plane on `side` (+1 or -1), z along the axis."""
    c, s = K.math.cos(a), K.math.sin(a)
    return lambda r, h, z: [round(r * c - side * h * s, 6), round(r * s + side * h * c, 6), round(z, 6)]


wave = {"dir": [1, 0, 0], "amp": 1.6, "waves": 1.0, "pow": 1.6}          # the travelling wave down the trunk
core = K.grown("Trunk", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -36.0], [0, 0, -52.0], [0, 0, -62.0]],
               girth=(1.5, 0.45), design="core", step=4.5, sway=wave)
spike = K.grown("Spike", "Trunk", [[0, 0, -62.0], [0, 0, -72.0], [0, 0, -82.0]], girth=(0.45, 0.1), design="whip",
                sway={"dir": [1, 0, 0], "amp": 2.4, "waves": 0.8, "pow": 1.4, "phase": 1.2})
limbs, membranes, prisms = [], [], []
# the hull: eight woven ribs round the trunk, a shark's body deepest just behind the head, tapering to the tail
HOFF = (0.0, 45.0, 90.0, 135.0)
GILLS = {"count": 5, "length": [2.6, 2.0], "angle": 90.0, "sides": 1, "dir": "tangent", "flutter": 0.15, "from": 0.1, "to": 0.22}
for k, a in enumerate(K.angles(N, phase=22.5)):
    for j, d in enumerate(HOFF):
        H = lambda r, z, a=a + d * deg: K.polar(r, a, z)
        limbs.append(K.grown(f"Hull{k}{j}", "Trunk", [H(0.6, -4.0), H(2.2, -7.0), H(HR * 0.8, -10.5), H(HR, -14.0), H(HR * 0.86, -23.0), H(HR * 0.56, -35.0), H(HR * 0.26, -46.0), H(0.9, -56.0)],
                             girth=(0.35, 0.15), design="rib", section=2, step=3.0, sway=wave,
                             barbs=GILLS if j == 0 else False))      # the five gill slits behind the head, on the flanks
        nxt = f"Hull{k}{j + 1}" if j + 1 < len(HOFF) else f"Hull{(k + 1) % N}0"
        membranes.append({"name": f"Skin{k}{j}", "a": f"Hull{k}{j}", "b": nxt, "across": 2})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)                               # the hammer's plane
    V = lambda r, z, a=a + 90.0 * deg: K.polar(r * FD if r > 2 else r, a, z)                  # the fins' plane, at right angles
    T = lambda r, z, a=a + TAIL * deg: K.polar(r * FT, a, z)                  # the tail's plane
    sweep = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.4, "pow": 1.2, "phase": 3.1416 * k}
    hlead = K.grown(f"Foil{k}", None, [P(0.6, -1.4), P(1.0, 1.8), P(2.4, 2.8), P(HW * 0.25, 3.0), P(HW * 0.45, 2.8), P(HW * 0.65, 2.3), P(HW * 0.8, 1.6), P(HW * 0.88, 1.0), P(HW * 0.93, 2.4), P(HW * 1.02, 3.4), P(HW * 1.1, 2.2), P(HW * 1.13, -1.5), P(HW * 1.07, -4.6), P(HW * 0.96, -4.4)],
                    girth=(0.7, 0.25), design="frond", step=2.1, sway=sweep)
    htrail = K.grown(f"FoilTrail{k}", "Trunk", [P(1.2, -3.0), P(HW * 0.2, -2.6), P(HW * 0.45, -2.7), P(HW * 0.7, -2.9), P(HW * 0.84, -3.2), P(HW * 0.96, -4.4)],
                     girth=(0.5, 0.2), design="vein", step=1.9, sway=dict(sweep, phase=3.1416 * k + 0.4))
    for j, side in enumerate((1.0, -1.0)):           # the eye bumps at the foil's tips, where the real animal's eyes sit: a small rounded knob each side of the plane
        Q = deep(a, side)
        limbs.append(K.grown(f"Lamp{k}{j}", f"Foil{k}", [Q(HW * 1.0, 0.0, 1.8), Q(HW * 1.05, LH * 0.8, 1.0), Q(HW * 1.05, LH, -0.8), Q(HW * 1.0, LH * 0.6, -2.2)],
                             girth=(0.5, 0.15), design="vein", step=1.6, sway=sweep))
    membranes.append({"name": f"Face{k}", "a": f"Lamp{k}0", "b": f"Lamp{k}1", "across": 3})
    membranes.append({"name": f"Foilweb{k}", "a": f"Foil{k}", "b": f"FoilTrail{k}", "across": 3})
    trim = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.7, "pow": 1.5}
    plead = K.grown(f"Pectoral{k}", "Trunk", [P(1.4, -14.0), P(7.5, -15.5), P(10.5, -18.5), P(12.5, -23.0), P(13.5, -27.5)],
                    girth=(0.55, 0.16), design="spar", section=2, step=1.8, sway=trim)
    ptrail = K.grown(f"PectoralTrail{k}", "Trunk", [P(1.2, -24.0), P(7.0, -23.5), P(10.0, -24.2), P(12.0, -25.8), P(13.5, -27.5)],
                     girth=(0.35, 0.12), design="vein", step=1.6, sway=dict(trim, phase=0.9))
    membranes.append({"name": f"Pectoralweb{k}", "a": f"Pectoral{k}", "b": f"PectoralTrail{k}", "across": 3})
    flex = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.6, "pow": 1.6, "phase": 0.6}
    dlead = K.grown(f"Fin{k}", "Trunk", [V(1.4, -17.0), V(7.0, -20.0), V(12.0, -24.0), V(16.5, -29.0), V(20.0, -34.0)],
                    girth=(0.55, 0.16), design="spar", section=2, step=1.8, sway=flex)
    dtrail = K.grown(f"FinTrail{k}", "Trunk", [V(1.2, -33.0), V(8.0, -33.5), V(14.0, -34.0), V(20.0, -34.0)],
                     girth=(0.35, 0.12), design="vein", step=1.6, sway=dict(flex, phase=1.2))
    membranes.append({"name": f"Finweb{k}", "a": f"Fin{k}", "b": f"FinTrail{k}", "across": 3})
    lash = {"dir": [1, 0, 0], "amp": 3.2, "waves": 0.6, "pow": 1.5, "phase": 1.6}
    tlead = K.grown(f"Lobe{k}", "Trunk", [T(1.0, -56.0), T(7.0, -59.0), T(14.0, -64.5), T(21.0, -71.5), T(26.0, -80.0)],
                    girth=(0.55, 0.14), design="spar", section=2, step=1.8, sway=lash)
    ttrail = K.grown(f"LobeTrail{k}", "Trunk", [T(0.8, -61.0), T(5.0, -63.5), T(11.0, -67.5), T(18.0, -73.5), T(26.0, -80.0)],
                     girth=(0.35, 0.12), design="vein", step=1.6, sway=dict(lash, phase=1.9))
    membranes.append({"name": f"Lobeweb{k}", "a": f"Lobe{k}", "b": f"LobeTrail{k}", "across": 3})
    slead = K.grown(f"Second{k}", "Trunk", [V(0.9, -44.0), V(4.0, -46.0), V(7.0, -49.5), V(8.5, -52.0)],
                    girth=(0.4, 0.12), design="spar", section=2, step=2.0, sway=dict(flex, phase=1.5))
    strail = K.grown(f"SecondTrail{k}", "Trunk", [V(0.8, -50.5), V(4.5, -51.5), V(8.5, -52.0)],
                     girth=(0.3, 0.1), design="vein", step=2.0, sway=dict(flex, phase=1.8))
    membranes.append({"name": f"Secondweb{k}", "a": f"Second{k}", "b": f"SecondTrail{k}", "across": 2})
    limbs += [hlead, htrail, plead, ptrail, dlead, dtrail, tlead, ttrail, slead, strail]
    for tag, limb, t, size in (("a", htrail, 0.8, [0.5, 1.0, 3.0]), ("b", htrail, 0.6, [0.5, 1.0, 3.0]), ("c", htrail, 0.4, [0.5, 1.0, 3.0]),
                               ("d", tlead, 0.86, [0.5, 1.2, 3.4]), ("e", dlead, 0.84, [0.5, 1.2, 3.4]), ("f", plead, 0.84, [0.5, 1.2, 3.0]),
                               ("g", tlead, 0.6, [0.5, 1.2, 3.4]), ("h", dlead, 0.58, [0.5, 1.2, 3.4]), ("i", plead, 0.56, [0.5, 1.2, 3.0])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": size, "axis": axis})
at, axis = K.along(core, 0.62)
prisms.append({"name": "Keel", "spindle": "Trunk", "kind": "health", "at": at, "size": [0.6, 1.4, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Spike", "kind": "danger", "role": "stinger", "at": [0, 0, -84.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Hammerhead's own anatomy for each element, on the one body above ----
# Each is one feeling; the element's style and the game's law are applied on top by elements.form.
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def sweep():
    """TIME, the sweep: joy. A long streamer flies from each eye bump of the foil, the furthest-flung part of the body,
    and every swing of the hammer writes an S behind it. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for j, side in enumerate((1.0, -1.0)):
            Q = deep(a, side)
            add.append(K.grown(f"Streamer{k}{j}", f"Lamp{k}{j}", [Q(HW * 1.0, LH * 0.6, -2.2), Q(HW * 0.85, LH + 4.0, -20.0), Q(HW * 0.9, LH + 7.0, -34.0), Q(HW * 0.8, LH + 12.0, -48.0), Q(HW * 0.86, LH + 14.0, -62.0)],
                               girth=(0.22, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.2 + 0.5 * j}))
    return {"feeling": "the sweep: joy. Streamers from the foil's tips write each swing.", "add": add}


def lyre():
    """CHARGE, the lyre: beautiful and dangerous. Each eye bump of the foil runs on into a great horn hooking back and
    in over the body, four horns like a lyre's arms, and the foil's front edge bristles with teeth standing forward.
    Every prism is danger (the game's law). Bonkers on purpose."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for j, side in enumerate((1.0, -1.0)):
            Q = deep(a, side)
            add.append(K.grown(f"Horn{k}{j}", f"Lamp{k}{j}", [Q(HW * 1.0, LH * 0.6, -2.2), Q(HW * 0.86, LH + 8.0, -13.0), Q(HW * 0.66, LH + 13.0, -21.0), Q(HW * 0.42, LH + 12.0, -30.0), Q(HW * 0.3, LH + 7.0, -36.0)],
                               girth=(0.55, 0.06), design="spar", section=2, barbs=False,
                               sway={"dir": [0, 0, 1], "amp": 1.4, "waves": 0.5, "pow": 1.4, "phase": 3.1416 * k}))
        change[f"Foil{k}"] = {"barbs": {"count": 14, "length": [2.4, 1.2], "angle": 80.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.2}}
        change[f"Pectoral{k}"] = {"barbs": {"count": 6, "length": [1.8, 0.6], "angle": 62.0, "sides": 1, "dir": out_of(a), "flutter": 0.3}}
        for n in ("FoilTrail", "PectoralTrail", "Fin", "FinTrail", "Lobe", "LobeTrail", "Second", "SecondTrail"):
            change[f"{n}{k}"] = {"barbs": False}
        for j in range(2):
            change[f"Lamp{k}{j}"] = {"barbs": False}
    change["Trunk"] = {"barbs": False}
    change["Spike"] = {"barbs": False}
    return {"feeling": "the lyre: beautiful and dangerous. Its hammer grows hooked horns.", "add": add, "change": change}


def anvil():
    """MASS, the anvil: heavy, calm, old. Each eye bump of the foil grows back into a block, a membrane woven between
    the tip and a cheek behind it, so the hammer becomes an anvil; an arched spine braces each first fin to the second
    fin behind it (round 6: both in the fins' plane). Nothing on it flutters. (A buttress from the foil to the pectoral filled the hammer's plane and read as the
    Manta hull; the arch stands out of that plane.)"""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for j, side in enumerate((1.0, -1.0)):
            Q = deep(a, side)
            add.append(K.grown(f"Cheek{k}{j}", f"FoilTrail{k}", [Q(HW * 0.96, 0.0, -4.4), Q(HW * 1.0, LH * 0.5, -11.0), Q(HW * 0.98, LH * 1.0, -17.0), Q(HW * 0.93, LH * 1.35, -22.0)],
                               girth=(0.5, 0.3), design="rib", step=2.0))
            webs.append({"name": f"Anvil{k}{j}", "a": f"Lamp{k}{j}", "b": f"Cheek{k}{j}", "across": 2})
    for k, a in enumerate(K.angles(N, phase=0.0)):
        fin, lobe = K.find(limbs, f"Fin{k}"), K.find(limbs, f"Second{k}")
        p, q = K.along(fin, 0.95)[0], K.along(lobe, 0.9)[0]
        mid = [(p[c] + q[c]) / 2 + K.polar(6.0, a + 90.0 * deg, 0.0)[c] for c in range(3)]      # bowed outward: an arch
        strut = K.grown(f"Spine{k}", f"Fin{k}", [p, mid, q], girth=(0.45, 0.32), design="rib", step=2.0)
        strut["to_limb"] = f"Second{k}"
        add.append(strut)
    change = {n: {"step": 3.4, "barbs": {"count": 3, "length": [2.6, 2.0], "angle": 90.0, "sides": 1, "dir": "tangent", "flutter": 0.1,
                                         "from": 0.1, "to": 0.22}} for k in range(N) for n in (f"Hull{k}0",)}
    change.update({f"Hull{k}{j}": {"step": 4.0} for k in range(N) for j in (1, 2, 3)})
    change.update({n: {"step": 2.6} for k in range(N) for n in (f"Fin{k}", f"Lobe{k}", f"Pectoral{k}", f"Foil{k}", f"FoilTrail{k}")})
    change["Trunk"] = {"step": 7.0}
    return {"feeling": "the anvil: heavy, calm, old. Its hammer grown into blocks.", "add": add, "membranes": webs, "change": change}


def drift():
    """SPACE, the drift: vast, thin, lonely. From each eye bump of the foil and each tip of the crescent a long fine
    line runs on outward and back, far apart from the next, like field lines the foil once felt for."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for j, side in enumerate((1.0, -1.0)):
            Q = deep(a, side)
            add.append(K.grown(f"Line{k}{j}", f"Lamp{k}{j}", [Q(HW * 1.0, LH * 0.6, -2.2), Q(HW * 0.9, LH + 10.0, -18.0), Q(HW * 0.98, LH + 19.0, -32.0), Q(HW * 0.92, LH + 26.0, -48.0)],
                               girth=(0.14, 0.02), design="vein",
                               sway={"dir": "radial", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.6 * j}))
        T = lambda r, z, a=a + TAIL * deg: K.polar(r * FT, a, z)
        add.append(K.grown(f"Drift{k}", f"Lobe{k}", [T(26.0, -80.0), T(30.0, -76.0), T(35.0, -74.0), T(40.0, -76.0)],
                           girth=(0.14, 0.02), design="vein",
                           sway={"dir": [1, 0, 0], "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 1.4}))
    return {"feeling": "the drift: vast and thin, lines let go from its foil and tail.", "add": add}


SPEC = {
    "species": "Hammerhead",
    "premise": "A hunter whose face is a wide woven foil: it swings the hammer side to side to sweep the sea for "
               "light, and a tall fin and a crescent tail drive it after what it finds. It is for dread with a "
               "grin in it: the strangest head in the sea, coming straight at you.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.5,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sphyrna and Eusphyra (hammerhead sharks)",
              "kept": ["the cephalofoil, wide and scalloped", "the tall falcate first fin", "the crescent tail",
                       "the head swinging side to side", "the wave down the trunk"],
              "changed": ["no up: the first fin and the tail's long lobe are mirrored pairs",
                          "the Etherion sits at the foil's centre", "the tail's axis carries a sting"],
              "vessel": "no hull is this; the kit's Shark is a plain torpedo, this is a T"},
    "spindles": [core] + limbs + [spike],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": sweep(), "Charge": lyre(), "Mass": anvil(), "Space": drift()},
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 6.0,
                   "suction": {"shape": "ram", "radius": 24.0},
                   "feel": "It sweeps: the wide foil eats whatever passes along its edge. Swing it side to side as you hunt."},
}
