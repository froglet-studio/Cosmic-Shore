"""Anglerfish: a lamp-bearing ambusher of the HyperSea, a round fish that is mostly mouth.

THE REAL ANIMAL (Melanocetus, Lophiiformes / Ceratioidei, the deep-sea anglerfishes): a child draws a ball, a huge
open mouth of needle teeth, and a rod with a lamp on it. The rod is the illicium (a modified first dorsal spine) and
the lamp the esca, lit by symbiotic bioluminescent bacteria. It hangs nearly still, sculling with small pectoral fins;
the lure is jigged (a slow sway with a quick flick), and the jaw gapes and snaps (Pietsch 2009, Oceanic Anglerfishes).
THE HYPERSEA'S (round 6, for recognition): drawn for the PROFILE, mirrored top to bottom. On the face plane the body
is ONE closed, deep, almost round disc: each face's woven Hide runs from the outer brow line in to a seam on the axis,
so the halves join solid behind the jaw hinge. The mouth is a wedge cut into the front only: the hinge on the axis a
third of the body back from the lips, the lips some 35 degrees off the axis, the Etherion the light in its throat.
Each lip carries five long fangs, thick at the root and needle-tipped, pointing into the gape. One thin rod a face
rises from the brow and arches forward over the mouth, hanging one round glowing lamp in front of the lips. A short
stalk and a small tail fan behind; tiny pectoral paddles in the other plane; a whip carries the sting.
Motion: the hide breathes (radial), the jaw and fangs gnash (radial, slow), the lures jig (tangent sway), the
paddles scull (hind edge a beat behind), the tail fan sculls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = 3.14159265 / 180.0
LEAD = 13.5
# the profile, on each face's own plane as (r, z): the mirror makes the upper and lower halves one round fish
LIP = (14.0, 7.0)                                                                  # the lip's tip (the body's front)
JAW = [(1.0, -12.0), (5.0, -5.5), (9.5, 1.0), LIP]                                 # hinge on the axis to the lip: the mouth wedge
CROWN = [(16.5, 4.5), (19.5, -0.5), (22.0, -7.0), (22.5, -15.0), (20.5, -23.0), (16.0, -30.5), (10.0, -35.5), (5.0, -38.5), (2.5, -40.0)]
SEAM = [(1.0, -12.0), (0.9, -19.0), (0.9, -26.0), (0.9, -33.0), (1.0, -39.5)]       # down the jaw, then back along the axis
FANGS = [(0.50, 5.0), (0.65, 7.5), (0.80, 9.0), (0.95, 9.5)]         # (share along the jaw, length)
ROD = [(25.0, -10.0), (28.0, -3.0), (27.5, 4.5), (23.5, 10.5), (16.0, 13.3), (9.0, 13.3)]
ESCA = (6.5, 10.8)              # the lamp's centre (r, z): hanging in front of the lips
SP = -54.0                      # where the spine (and the sting) ends


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -38.0]], girth=(1.6, 0.8), design="core", step=2.0)
spine = K.grown("Spine", "Core", [[0, 0, -38.0], [0, 0, -43.0], [0, 0, -48.0], [0, 0, SP]], girth=(0.7, 0.2), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.6, "pow": 1.5})
breathe = {"dir": "radial", "amp": 0.8, "waves": 0.4, "pow": 1.0}
gnash = {"dir": "radial", "amp": 1.4, "waves": 0.4, "pow": 1.3}
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the jaw: from the heart back to the hinge on the axis, then out and forward to the lip (the mirror makes its twin)
    jaw = K.grown(f"Jaw{k}", None, [[0, 0, -1.6], *[P(r, z) for r, z in JAW]], girth=(1.9, 1.6), design="rib", section=2,
                  step=2.0, sway=gnash)
    # the outline: from the lip over the round brow and down to the tail
    crown = K.grown(f"Crown{k}", f"Jaw{k}", [jaw["to"], *[P(r, z) for r, z in CROWN]], girth=(1.2, 0.5), design="rib", section=2,
                    step=2.6, sway=breathe)
    # the seam: from the lip back down the jaw to the hinge, then along the axis to the tail, so the hide is one solid half-disc
    seam = K.grown(f"Seam{k}", f"Jaw{k}", [jaw["to"], P(9.5, 1.0), P(5.0, -5.5), *[P(r, z) for r, z in SEAM]], girth=(0.7, 0.4),
                   design="rib", section=2, step=2.6, sway=dict(breathe, phase=0.5))
    limbs += [jaw, crown, seam]
    # the eye: a small ring on the hide above the hinge (the one cue that says FISH), a bright pupil in it
    eye_pts = [P(14.5 + 2.2 * math.cos(j * math.pi / 4), -7.5 + 2.2 * math.sin(j * math.pi / 4)) for j in range(9)]
    limbs.append(K.grown(f"Glint{k}", f"Crown{k}", [K.along(crown, 0.2)[0]] + eye_pts, girth=(1.0, 1.0), design="rib", glow={"bright": [1.0, 1.0], "waves": 1.0},
                         sway=dict(breathe, amp=0.4)))
    limbs.append(K.grown(f"Spark{k}", f"Glint{k}", [eye_pts[0], P(14.5, -6.9), P(14.5, -8.1)], girth=(0.6, 0.6), design="shell",
                         sway=dict(breathe, amp=0.4)))
    membranes.append({"name": f"Hide{k}", "a": f"Crown{k}", "b": f"Seam{k}", "across": 4})
    # the fangs: few, long, thick at the root, needle-tipped, standing on the lip and pointing into the wedge
    for i, (t, ln) in enumerate(FANGS):
        p, d = K.along(jaw, t)
        r, z = K.rz(p)
        dr, dz = K.rz([p[c] + d[c] for c in range(3)])
        tr, tz = dr - r, dz - z
        m = (tr * tr + tz * tz) ** 0.5
        tr, tz = tr / m, tz / m
        nr, nz = -tz - 0.12 * tr, tr - 0.12 * tz   # nearly square to the lip, into the gape, raked a little back
        m = (nr * nr + nz * nz) ** 0.5
        nr, nz = nr / m, nz / m
        pts = [p, P(r + nr * ln * 0.5, z + nz * ln * 0.5 + 0.4), P(r + nr * ln, z + nz * ln)]
        limbs.append(K.grown(f"Fang{k}{i}", f"Jaw{k}", pts, girth=(2.0, 0.12), design="shell", section=2, step=1.4,
                             sway=dict(gnash, phase=0.1 * i)))
    at, axis = K.along(jaw, 0.33)
    prisms.append({"name": f"Tusk{k}", "spindle": jaw["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    at, axis = K.along(crown, 0.45)
    prisms.append({"name": f"Brow{k}", "spindle": crown["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    # the lure: a thin rod from the brow arching up, forward and over the mouth, one round lamp hanging in front of the lips
    rod = K.grown(f"Rod{k}", f"Crown{k}", [K.along(crown, 0.3)[0], *[P(r, z) for r, z in ROD]], girth=(0.9, 0.45), design="spar",
                  section=2, step=2.2, sway={"dir": "tangent", "amp": 1.6, "waves": 0.6, "pow": 2.0, "phase": 1.2 * k})
    er, ez = ESCA
    import math as _m
    ring = [(er + 2.5 * _m.sin(j * _m.pi / 5), ez + 2.5 * _m.cos(j * _m.pi / 5)) for j in range(11)]
    lamp = K.grown(f"Lamp{k}", f"Rod{k}", [rod["to"]] + [P(r, z) for r, z in ring], girth=(2.0, 2.0), design="rib",
                   glow={"bright": [1.0, 1.0], "waves": 2.0},
                   sway={"dir": "tangent", "amp": 0.8, "waves": 0.5, "phase": 1.2 * k + 0.4})
    limbs += [rod, lamp]
    for tag, t in (("a", 0.0), ("b", 0.09)):
        at, axis = K.along(rod, t)
        prisms.append({"name": f"Lure{k}{tag}", "spindle": rod["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.4], "axis": axis})
    # a small pectoral paddle in the other plane, sculling
    R = lambda r, z, a=a - 90.0 * deg: K.polar(r, a, z)
    scull = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.6, "pow": 1.4}
    flead = K.grown(f"FinLead{k}", f"Seam{k}", [K.along(seam, 0.45)[0], R(7.5, -14.0), R(10.0, -18.0)], girth=(0.5, 0.15),
                    design="spar", section=2, sway=scull)
    ftrail = K.grown(f"FinTrail{k}", f"Seam{k}", [K.along(seam, 0.6)[0], R(7.0, -21.0), R(10.0, -18.0)], girth=(0.35, 0.1),
                     design="vein", sway=dict(scull, phase=0.9))
    limbs += [flead, ftrail]
    membranes.append({"name": f"Paddle{k}", "a": f"FinLead{k}", "b": f"FinTrail{k}", "across": 3})
    at, axis = K.along(flead, 0.7)
    prisms.append({"name": f"Oar{k}", "spindle": flead["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.2], "axis": axis})
    # the tail: a short stalk (the spine) and a small fan, two rays a side on the face's plane, a web between
    fan = {"dir": "tangent", "amp": 1.8, "waves": 0.6, "pow": 1.4}
    for j, (r1, z1) in enumerate(((4.0, -51.5), (11.0, -49.5))):
        limbs.append(K.grown(f"Fan{k}{j}", f"Crown{k}", [crown["to"], P(1.6 + 0.6 * j, -42.0), P(r1 * 0.6, (z1 - 42.0) / 2.0), P(r1, z1)],
                             girth=(0.5, 0.15), design="vein", sway=dict(fan, phase=0.4 * j)))
    membranes.append({"name": f"Caudal{k}", "a": f"Fan{k}0", "b": f"Fan{k}1", "across": 3})
    at, axis = K.along(K.find(limbs, f"Fan{k}1"), 0.7)
    prisms.append({"name": f"Fin{k}", "spindle": f"Fan{k}1", "kind": "health", "at": at, "size": [0.5, 1.0, 2.0], "axis": axis})

at, axis = K.along(core, 0.6)
prisms.append({"name": "Keel", "spindle": "Core", "kind": "health", "at": at, "size": [0.5, 1.0, 2.8], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Spine", "kind": "danger", "role": "stinger", "at": [0, 0, SP + 1.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Anglerfish's own anatomy for each element, on the one body above ----
LURE = [(k, a, a) for k, a in enumerate(K.angles(N, phase=90.0))]
out_of = lambda ang: [round(v, 6) for v in K.polar(1.0, ang, 0.0)]


def lantern():
    """TIME, the lantern-bearer: joy. Each lamp throws a long streamer of light that swings out and back behind it,
    so the two lamps write two bright arcs where it has been. Nothing on the body changes."""
    add = []
    for k, a, la in LURE:
        P = lambda r, z, a=la: K.polar(r, a, z)
        lamp = K.find(limbs, f"Lamp{k}")
        r0, z0 = K.rz(lamp["to"])
        add.append(K.grown(f"Streak{k}", f"Lamp{k}", [lamp["to"], P(r0 + 9.0, z0 - 1.5), P(r0 + 19.0, z0 - 5.0), P(r0 + 25.0, z0 - 14.0), P(r0 + 25.0, z0 - 26.0)],
                           girth=(0.6, 0.12), design="spar", glow={"bright": [1.0, 0.4], "waves": 3.0},
                           sway={"dir": "tangent", "amp": 5.0, "waves": 2.0, "pow": 1.3, "phase": 1.2 + 0.5 * k}))
    return {"feeling": "the lantern-bearer: joy. Its two lamps write bright arcs behind it.", "add": add}


GAFF_DEG = -45.0
THORN = 8.0
GAFF = [(24.0, -12.0), (31.0, -16.0), (34.0, -24.0), (30.0, -30.0)]


def gulper():
    """CHARGE, the thorn-lamp: beautiful and dangerous. Each lamp bursts into a crown of long spines, the lure become a
    morning star, and two hooked gaffs trail from the globe beside the spine; the globe bristles with short thorns.
    Every prism is danger (the game's law). (Blades swept out from the rods read as wings: Butterfly 0.43.)"""
    add, change = [], {}
    for k, a, la in LURE:
        P = lambda r, z, a=la: K.polar(r, a, z)
        Q = lambda r, z, a=a + GAFF_DEG * deg: K.polar(r, a, z)
        g = K.find(limbs, f"Crown{k}")
        at = K.along(g, 0.3)[0]
        add.append(K.grown(f"Gaff{k}", f"Crown{k}", [at, *[Q(r, z) for r, z in GAFF]],
                           girth=(0.7, 0.06), design="spar", barbs=False, step=1.8,
                           sway={"dir": "tangent", "amp": 1.2, "waves": 0.5, "pow": 1.5}))
        change[f"Crown{k}"] = {"barbs": {"count": 9, "length": [2.8, 1.4], "angle": 80.0, "sides": 1,
                                          "dir": out_of(a), "flutter": 0.2, "from": 0.15, "to": 0.85}}
    for k, a, la in LURE:
        change[f"Lamp{k}"] = {"barbs": {"count": 7, "length": [THORN, THORN * 0.8], "angle": 88.0, "sides": 1, "dir": out_of(la),
                                        "flutter": 0.2}}
    for n in ["Core", "Spine"] + [f"{p}{k}" for p in ("FinLead", "FinTrail") for k in range(N)] + \
             [f"Fan{k}{j}" for k in range(N) for j in range(2)]:
        change[n] = {"barbs": False}
    return {"feeling": "the thorn-lamp: beautiful and dangerous. Its lamps are morning stars.", "add": add, "change": change}


FLUKE = [(7.0, -53.0), (14.0, -51.0)]


def abyss():
    """MASS, the old one of the abyss: heavy, calm. Each rod is braced to the globe at its root by two struts and a
    web between them (a cowl), so the lamps are held, not jigged; the tail fan broadens into two heavy webbed flukes."""
    add, webs = [], []
    for k, a, la in LURE:
        rod = K.find(limbs, f"Rod{k}")
        glob = K.find(limbs, f"Crown{k}")
        names = []
        for i, (tr, tg) in enumerate(((0.22, 0.3), (0.38, 0.6))):
            p, q = K.along(rod, tr)[0], K.along(glob, tg)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            mid[2] += 1.5
            strut = K.grown(f"Brace{k}{i}", f"Rod{k}", [p, mid, q], girth=(0.45, 0.32), design="rib", step=2.0)
            strut["to_limb"] = f"Crown{k}"
            add.append(strut)
            names.append(strut["name"])
        webs.append({"name": f"Cowl{k}", "a": names[0], "b": names[1], "across": 3})
        # the fluke: the tail fan broadened into a heavy paddle, two stout rays and a web between
        S = lambda r, z, a=a + 90.0 * deg: K.polar(r, a, z)
        fl = []
        for j in range(2):
            fan = K.find(limbs, f"Fan{k}{j}")
            r0, z0 = K.rz(fan["to"])
            r1, z1 = FLUKE[j]
            add.append(K.grown(f"Fluke{k}{j}", f"Fan{k}{j}", [fan["to"], S((r0 + r1) / 2 + 1.0, (z0 + z1) / 2), S(r1, z1)],
                               girth=(0.55, 0.3), design="rib", step=2.0,
                               sway={"dir": "tangent", "amp": 1.2, "waves": 0.5, "pow": 1.3, "phase": 0.4 * j}))
            fl.append(f"Fluke{k}{j}")
        webs.append({"name": f"FlukeWeb{k}", "a": fl[0], "b": fl[1], "across": 3})
    return {"feeling": "the old one of the abyss: heavy and calm. Its lamps are held, braced.", "add": add,
            "membranes": webs, "change": {**{f"Rod{k}": {"step": 3.6} for k in range(N)}, **{f"Jaw{k}": {"step": 3.2} for k in range(N)}, **{f"Crown{k}": {"step": 3.6} for k in range(N)}, "Core": {"step": 3.0}}}


DRIFT = 12.0
SPACE_LINES, SPREAD = ((0.55, 46.0), (0.85, 52.0)), 4.0


def drift():
    """SPACE, the drifter: vast, thin, lonely. Each lamp's tuft is drawn out into long threads streaming behind it,
    and two lines hang from each rod's tip, like line paid out into the dark."""
    add = []
    for k, a, la in LURE:
        P = lambda r, z, d=0.0, a=la: K.polar(r, a + d, z)
        rod = K.find(limbs, f"Rod{k}")
        for i, (t, drop) in enumerate(SPACE_LINES):
            r, z = K.rz(K.along(rod, t)[0])
            add.append(K.grown(f"Line{k}{i}", f"Rod{k}", [P(r, z), P(r + SPREAD * 0.3, z - drop * 0.35, 0.03), P(r + SPREAD * 0.6, z - drop * 0.7, 0.06), P(r + SPREAD, z - drop, 0.09)],
                               girth=(0.35, 0.06), design="vein",
                               sway={"dir": "tangent", "amp": 4.0, "waves": 1.5, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    change = {f"Lamp{k}": {"barbs": {"count": 6, "length": [DRIFT, DRIFT * 0.7], "angle": 30.0, "sides": 1, "dir": [0, 0, -1], "flutter": 1.0}}
              for k in range(N)}
    return {"feeling": "the drifter: vast and thin, line paid out into the dark.", "add": add, "change": change}


SPEC = {
    "species": "Anglerfish",
    "premise": "An ambusher grown round its Etherion: a round woven fish that is mostly mouth, a fanged gape round the "
               "light in its throat, and two rods arching forward over the jaws with a lamp hanging in front of each lip. It hangs and "
               "waits, and it is for the dread and delight of the lure in the dark.",
    "role": "predator",
    "symmetry": N,
    "lead": LEAD,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Melanocetus, the deep-sea anglerfishes (Ceratioidei)",
              "kept": ["the globe body", "the gaping mouth of needle teeth", "the rod and lamp (illicium and esca)",
                       "small sculling pectoral fins", "the jigged lure"],
              "changed": ["two identical faces: no up, so TWO lures, a tuning fork of lights",
                          "the Etherion is the light in its throat", "a spine behind carries the sting"],
              "vessel": "no hull is an anglerfish"},
    "spindles": [core] + limbs + [spine],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": lantern(), "Charge": gulper(), "Mass": abyss(), "Space": drift()},
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0,
                   "feel": "It hangs and waits. RT snaps the jaw and flicks both lures."},
}
