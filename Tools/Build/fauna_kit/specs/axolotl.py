"""Axolotl: a smiling paddler of the HyperSea, its crystal inside a broad flat head crowned with feathered gills.

THE REAL ANIMAL (Ambystoma mexicanum, the axolotl of Lake Xochimilco): a child draws a wide smiling head, three
feathery gill plumes on each side like a crown, four small splayed limbs with fingers, a long finned tail.
THE HYPERSEA'S (round 3: the animal first, at true proportions): N = 2. The head is the biggest shape: a broad flat
cap of six woven ribs with skins between, twice as wide as it is high, about a third of the body's length across,
leading the crystal a little, with a pair of small ring lumens (eyes) on the brow. Three gill rami a side (a shaft
with dense barbs laid in the plume's own plane, so they read as feathers) leave the back of the cheeks and sweep out
and back at three angles, each about as long as the head is wide. A soft tubular body (four ribs and skins), four
short splayed limbs kinked at the elbow with little fingers, and a long tail with a fin from mid-back to the tip in
the plane across the limbs, so the mirror gives the fin above and below; the tail ends in a spike that carries the
sting.
ROUND 7 (Garrett, 2026-12-13, ladder item 20: "exaggerate ... like an axolotl's gills"; celestial, alien and fun,
never sloppy): blind judges called the round-3 body "copepod" and "water flea" because its gills stood in one plane
and its tail fin at right angles, so no single view showed an axolotl. Now gills, limbs and fin share ONE plane: the
head is broader (26 u), the three gill fronds a side are fatter and longer (to about 24 u out from the head, 18 barbs
each) and fan out and back in the head's plane, the limbs splay at 50 degrees so they show in both views, and the
fin is a broad leaf from behind the hips to the tip. Blind test 6: "axolotl" first from both judges, sure 3.
Outline 0.334 from the Anglerfish (each is a big disc in the side plane); the Eurypterid twin is gone (0.365 apart).
Motion (science, from natural-history accounts of the living animal; no paper checked here): the axolotl keeps its
larval external gills and every few seconds flicks the rami back together to refresh the water over them, so the
six plumes beat back in one phase, slowly. It swims by a lateral travelling wave down the tail (the tail and fin
sway side to side, the wave growing toward the tip) and walks or paddles slowly with its limbs in a diagonal gait
(front and hind half a cycle apart, left and right opposed).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = math.pi / 180.0
# Proportions (the animal first, round 3): the head is the biggest shape, about as wide as a third of the body's
# length; each gill plume is about as long as the head is wide; the tail is half the body, its fin tall.
HW, HH = 13.0, 6.0          # the head's half-width (in the gill plane) and half-height (across it): broad and flat
TL = 66.0                   # the tail's end
FA = 0.0                    # the fin plane, measured from the gill plane: the SAME plane (round 7, the whole icon in one view)
WAVE = {"dir": [0, 1, 0], "amp": 4.0, "waves": 1.1, "pow": 1.5}           # the tail's lateral travelling wave


def ell(phi):
    """The head's radius at angle phi from the gill plane: an ellipse, wide and flat."""
    return HW * HH / math.sqrt((HH * math.cos(phi)) ** 2 + (HW * math.sin(phi)) ** 2)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -19.0], [0, 0, -28.0]], girth=(1.5, 0.8), design="core", step=2.2,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
tail = K.grown("Tail", "Core", [[0, 0, -28.0], [0, 0, -40.0], [0, 0, -53.0], [0, 0, -TL]], girth=(0.8, 0.3), design="spar", step=2.4, strands=2,
               sway=WAVE)
spike = K.grown("Spike", "Tail", [[0, 0, -TL], [0, 0, -TL - 3.5], [0, 0, -TL - 7.0]], girth=(0.4, 0.12), design="whip",
                sway=dict(WAVE, amp=1.6, phase=1.6))
limbs, membranes, prisms = [], [], []

# THE HEAD: a broad flat cap of eight ribs round the axis (an ellipse twice as wide as it is high), each leaving the
# core behind the crystal, swelling to the cheeks and closing in a blunt rounded snout; skins between them.
RIBS = (0.0, 60.0, 120.0)
HEADZ = ((-5.0, 0.05), (-3.0, 0.8), (0.0, 1.0), (3.0, 1.0), (5.6, 0.9), (7.4, 0.62), (8.3, 0.05))
for k, a in enumerate(K.angles(N)):
    for j, d in enumerate(RIBS):
        R = ell(d * deg)
        P = lambda r, z, a=a + d * deg: K.polar(r, a, z)
        limbs.append(K.grown(f"Skull{k}{j}", "Core", [P(max(0.0001, f * R), z) for z, f in HEADZ],
                             girth=(0.5, 0.25), design="rib", section=2, step=2.2, sway={"dir": "radial", "amp": 0.3, "waves": 0.4}))
for k in range(N):
    for j in range(len(RIBS)):
        nk, nj = (k, j + 1) if j + 1 < len(RIBS) else ((k + 1) % N, 0)
        membranes.append({"name": f"Face{k}{j}", "a": f"Skull{k}{j}", "b": f"Skull{nk}{nj}", "across": 3})

# THE LUMENS (its eyes): a small ring on each side of the brow, set wide on the broad head (the mirror gives the pair).
for k, a in enumerate(K.angles(N)):
    brow = K.find(limbs, f"Skull{k}1")
    t0 = min((t / 40 for t in range(41)), key=lambda t: abs(K.along(brow, t)[0][2] - 3.0))
    p = K.along(brow, t0)[0]
    out = [v / max(1e-6, math.hypot(p[0], p[1])) for v in (p[0], p[1])]
    ring = []
    for i in range(9):
        th = 2 * math.pi * i / 8
        ring.append([p[0] + out[0] * 1.3 * (1 - math.cos(th)), p[1] + out[1] * 1.3 * (1 - math.cos(th)), p[2] + 1.3 * math.sin(th)])
    limbs.append(K.grown(f"Lumen{k}", f"Skull{k}1", ring, girth=(0.35, 0.35), design="rib", section=2, step=0.9,
                         sway={"dir": "radial", "amp": 0.2, "waves": 0.3}))

# THE GILLS: three feathered plumes a side, from behind the cheeks, sweeping up, out and back like a headdress; each
# about as long as the head is wide, its barbs laid flat in the plume's own plane so they read as feathers.
GILLS = ((10.0, -0.4, (14.0, 0.5), (24.0, -5.5)), (0.0, -2.2, (14.0, -6.5), (22.0, -14.0)), (-10.0, -4.0, (10.0, -12.0), (14.5, -22.5)))
for k, a in enumerate(K.angles(N)):
    for g, (d, zb, mid, tip) in enumerate(GILLS):
        aa = a + d * deg
        P = lambda r, z, aa=aa: K.polar(r, aa, z)
        skull = K.find(limbs, f"Skull{k}0")
        base = K.along(skull, min((t / 40 for t in range(41)), key=lambda t: abs(K.along(skull, t)[0][2] - zb)))[0]
        r0, z0 = K.rz(base)
        plume = K.grown(f"Gill{k}{g}", f"Skull{k}0", [base, P(r0 + 3.0, z0 - 1.0), P(r0 + mid[0] - 3.0, z0 + mid[1] + 2.0),
                                                       P(r0 + mid[0], z0 + mid[1]), P(r0 + tip[0], z0 + tip[1])],
                        girth=(1.3, 0.35), design="rachis", section=2, step=3.4, strands=2,
                        barbs={"count": 18, "length": [5.8, 2.2], "angle": 60.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.4, "from": 0.12},
                        sway={"dir": [0, 0, -1], "amp": 2.2, "waves": 0.5, "pow": 1.6})
        limbs.append(plume)
        tt = next((t for t in (0.72, 0.78, 0.66, 0.84, 0.6, 0.9, 0.95) if K.along(plume, t)[0][2] < -3.6), 0.95)
        at, axis = K.along(plume, tt)
        prisms.append({"name": f"Gillplate{k}{g}", "spindle": plume["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})

# THE BODY: a soft tube, four ribs from the back of the head to the hips with skins between, a little narrower than
# the head so the head stays the biggest shape.
for k, a in enumerate(K.angles(N)):
    for j, (d, R) in enumerate(((0.0, 5.0), (90.0, 4.2))):
        P = lambda r, z, a=a + d * deg: K.polar(r, a, z)
        limbs.append(K.grown(f"Flank{k}{j}", "Core", [P(0.0001, -3.0), P(R * 0.8, -6.0), P(R, -11.0), P(R, -19.0), P(R * 0.8, -26.0), P(R * 0.45, -31.0), P(0.6, -35.0)],
                             girth=(0.45, 0.3), design="rib", section=2, step=2.8, sway=dict(WAVE, amp=1.0, pow=1.0)))
for k in range(N):
    membranes.append({"name": f"Hide{k}0", "a": f"Flank{k}0", "b": f"Flank{k}1", "across": 3})
    membranes.append({"name": f"Hide{k}1", "a": f"Flank{k}1", "b": f"Flank{(k + 1) % N}0", "across": 3})

# THE LIMBS: a front and a hind pair, short and splayed, kinked at the elbow, each ending in a little hand of fingers.
FINGERS = {"count": 2, "length": [1.6, 1.6], "angle": 50.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.2, "from": 0.86, "to": 1.0}
LA = 50.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a + LA * deg: K.polar(r, a, z)
    for n, (z, ph) in enumerate(((-16.0, 0.0), (-27.0, math.pi))):
        arm = K.grown(f"Paddle{k}{n}", "Core", [P(0.8, z), P(5.0, z - 0.8), P(8.0, z - 2.8), P(9.8, z - 1.0), P(11.0, z + 1.6)],
                      girth=(1.0, 0.5), design="spar", section=2, step=2.4, barbs=FINGERS,
                      sway={"dir": [0, 0, 1], "amp": 2.2, "waves": 0.5, "pow": 1.2, "phase": ph + math.pi * k})
        limbs.append(arm)
        for tag, tt in (("a", 0.82), ("b", 0.5)):
            at, axis = K.along(arm, tt)
            prisms.append({"name": f"Paddleplate{k}{n}{tag}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.5, 1.1, 2.6], "axis": axis})

# THE TAIL FIN: a ridge from mid-back rising to a tall fin along the whole tail, in the plane across the gills; the
# mirror gives the fin above and below.
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a + FA * deg: K.polar(r, a, z)
    root = K.grown(f"Finroot{k}", "Core", [P(0.0001, -20.0), P(4.6, -24.0), P(4.8, -30.0), P(3.6, -38.0), P(1.8, -50.0), P(0.8, -60.0), P(0.3, -TL)],
                   girth=(0.3, 0.15), design="vein", step=3.4, sway=dict(WAVE, phase=0.2))
    fin = K.grown(f"Finedge{k}", f"Finroot{k}", [P(4.6, -24.0), P(6.4, -29.0), P(7.6, -37.0), P(7.6, -46.0), P(6.0, -55.0), P(3.2, -62.0), P(0.4, -TL - 1.0)],
                  girth=(0.35, 0.12), design="vein", step=3.0, sway=dict(WAVE, phase=0.3))
    limbs += [root, fin]
    membranes.append({"name": f"Fin{k}", "a": f"Finroot{k}", "b": f"Finedge{k}", "across": 3})

at, axis = K.along(core, 0.75)
prisms.append({"name": "Spineplate", "spindle": "Core", "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Spike", "kind": "danger", "role": "stinger", "at": [0, 0, -TL - 5.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Axolotl's own anatomy for each element, on the one body above ----
def _gill(k, g):
    return K.find(limbs, f"Gill{k}{g}")


def ribbon():
    """TIME, the ribbon: joy. A long streamer flies from the tip of each middle gill, the widest part of the body, and
    writes its wake behind it. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k, a in enumerate(K.angles(N)):
        r, z = K.rz(_gill(k, 1)["path"][-1])
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Streamer{k}", f"Gill{k}1", [P(r, z), P(r + 3.0, z - 8.0), P(r + 1.0, z - 18.0), P(r + 5.0, z - 28.0),
                                                         P(r + 2.0, z - 38.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 0, -1], "amp": 4.0, "waves": 2.0, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the ribbon: joy. A streamer flies from each middle gill.", "add": add}


def dragon():
    """CHARGE, the water dragon (the axolotl's own name: Atl, water, and Xolotl, the god of fire and lightning):
    beautiful and dangerous. Two great sickles grow from the tail fin's edge and sweep back like the tines of a
    trident, and the fin's edge is thorned outward. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a + FA * deg: K.polar(r, a, z)
        fin = K.find(limbs, f"Finedge{k}")
        p0 = K.along(fin, 0.5)[0]
        r, z = K.rz(p0)
        add.append(K.grown(f"Sickle{k}", f"Finedge{k}", [p0, P(r + 7.0, z - 2.0), P(r + 15.0, z - 7.5), P(r + 20.0, z - 17.5), P(r + 18.0, z - 25.0)],
                           girth=(0.9, 0.08), design="spar", barbs=False, step=1.6, sway={"dir": "radial", "amp": 0.8, "waves": 0.4}))
        change[f"Finedge{k}"] = {"barbs": {"count": 10, "length": [2.6, 1.0], "angle": 55.0, "sides": 1,
                                           "dir": [round(v, 6) for v in K.polar(1.0, a + FA * deg, 0.0)], "flutter": 0.1}}
    return {"feeling": "the water dragon: beautiful and dangerous. Sickles on its tail.", "add": add, "change": change}


def elder():
    """MASS, the elder: heavy, calm, old. Each crown of gills is braced into one frame by struts between neighbouring
    gills, and the tail fin is braced to the tail; the gills' filaments still, the beat slow."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        for g, t in ((0, 0.38), (1, 0.62)):
            p = K.along(_gill(k, g), t)[0]
            q = K.along(_gill(k, g + 1), t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            mid[2] -= 2.0
            s = K.grown(f"Brace{k}{g}", f"Gill{k}{g}", [p, mid, q], girth=(0.45, 0.35), design="rib", step=2.0,
                          sway={"dir": [0, 0, -1], "amp": 1.2, "waves": 0.4})
            s["to_limb"] = f"Gill{k}{g + 1}"
            add.append(s)
        for g in range(3):
            change[f"Gill{k}{g}"] = {"barbs": {"count": 10, "length": [4.8, 2.0], "angle": 75.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.1, "from": 0.18}}
    webs = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        z0 = -TL * 0.62
        add.append(K.grown(f"Fanlead{k}", "Tail", [P(0.2, z0), P(7.5, z0 - 1.0), P(16.5, z0 - 4.0), P(24.0, z0 - 9.0), P(27.0, z0 - 14.0)],
                           girth=(0.6, 0.3), design="rib", step=2.2, sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 0.5, "phase": 0.3}))
        add.append(K.grown(f"Fantrail{k}", "Tail", [P(0.2, z0 - 16.0), P(7.5, z0 - 17.0), P(16.5, z0 - 17.0), P(24.0, z0 - 15.5), P(27.0, z0 - 14.0)],
                           girth=(0.5, 0.3), design="rib", step=2.2, sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 0.5, "phase": 0.5}))
        webs.append({"name": f"Fan{k}", "a": f"Fanlead{k}", "b": f"Fantrail{k}", "across": 3})
    return {"feeling": "the elder: heavy, calm, old. Its gills braced into frames.", "add": add, "membranes": webs,
            "change": change}


def drift():
    """SPACE, the drifter: vast, thin, lonely. From the tail fin's outer edge fine threads drift out and back, far
    apart, like filaments let go into the dark; the crown of gills stays as it is."""
    add = []
    for k, a in enumerate(K.angles(N)):
        fe = K.find(limbs, f"Finedge{k}")
        for i, tt in enumerate((0.3, 0.55)):
            pt = K.along(fe, tt)[0]
            r, z = K.rz(pt)
            ang = math.atan2(pt[1], pt[0])
            Q = lambda r, z, d, ang=ang: K.polar(r, ang + d, z)
            add.append(K.grown(f"Thread{k}{i}", f"Finedge{k}", [pt, Q(r + 8.0, z - 4.0, 0.5), Q(r + 16.0, z - 9.0, 1.0), Q(r + 24.0, z - 16.0, 1.4)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.7 * i}))
    return {"feeling": "the drifter: vast and thin, threads let go from its fin.", "add": add}


SPEC = {
    "species": "Axolotl",
    "premise": "A paddler grown round its Etherion: a broad smiling face leads, three feathered gills fan from each "
               "side like a crown, four small hands paddle, and a long finned tail waves behind. It is for the "
               "pleasure of something that never grew up and does not mind.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ambystoma mexicanum (the axolotl)",
              "kept": ["the broad blunt head", "three external gill rami a side, feathered with filaments",
                       "four small splayed limbs with fingers", "the long tail with a fin above and below",
                       "gill flicks; a lateral tail wave; limbs that paddle alternately"],
              "changed": ["two identical faces: no up", "the Etherion sits behind the face", "the tail's tip carries the sting"],
              "vessel": "no hull is an axolotl"},
    "spindles": [core] + limbs + [tail, spike],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": ribbon(), "Charge": dragon(), "Mass": elder(), "Space": drift()},
    "possession": {"top_speed": 22.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 6.0,
                   "feel": "It paddles and waves: unhurried, then a sudden gulp. RT lashes the gills."},
}
