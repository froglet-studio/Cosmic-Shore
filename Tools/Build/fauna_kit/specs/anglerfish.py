"""Anglerfish: a lamp-bearing ambusher of the HyperSea, a woven globe that is mostly mouth.

THE REAL ANIMAL (Melanocetus, Lophiiformes / Ceratioidei, the deep-sea anglerfishes): a child draws a ball, a huge
open mouth of needle teeth, and a rod with a lamp on it. The rod is the illicium (a modified first dorsal spine) and
the lamp the esca, lit by symbiotic bioluminescent bacteria. It hangs nearly still, sculling with small pectoral fins;
the lure is jigged (a slow sway with a quick flick), and the jaw gapes and snaps (Pietsch 2009, Oceanic Anglerfishes).
THE HYPERSEA'S (round 5, for recognition): drawn for the PROFILE. On each face's plane the body is a teardrop, fat
in front and tapering to a small tail fan, and its front third IS an open mouth: one thick jaw a face (the N = 2
mirror makes the upper and lower jaw a pair) runs from a hinge far behind the heart out and forward to its tip, so
the gape is an empty wedge like a sprung bear trap, the Etherion the light in its throat. Each jaw carries seven long,
thick, slightly curved fangs (Melanocetus's depressible needle teeth) pointing across the gape like bars. A skin
(Hide) fills the teardrop between the jaw-tip crown line and a seam near the axis, never across the gape. The lure:
one stout rod a face rises from the brow, arches up, forward and over, and hangs a dense glowing lamp (ring, cross
hoop and starburst) out in front of the teeth: two lamps, one per mirrored half (the deliberate bonkers choice).
Tiny pectoral paddles in the other plane; a short whip behind carries the sting.
Motion: the hide breathes (radial), the jaw and fangs gnash (radial, slow), the lures jig (tangent sway, flicked
tip), the paddles scull (hind edge a beat behind), the tail fan sculls.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = 3.14159265 / 180.0
LEAD = 13.5
# the profile, on each face's own plane as (r, z): the mirror makes the upper and lower jaw a pair
JAW = [(3.0, -18.0), (6.5, -12.0), (11.0, -5.0), (15.5, 1.5), (19.5, 7.5)]          # hinge (far behind the heart) to jaw tip
BACK = [(22.5, 3.0), (23.0, -5.0), (21.0, -14.0), (16.5, -23.0), (11.0, -30.0), (6.5, -35.0), (3.5, -39.0), (2.0, -41.0)]
SEAM = [(2.6, -23.0), (2.3, -29.0), (2.0, -34.0), (1.6, -40.0)]
FANGS = [(0.36, 5.5), (0.47, 7.5), (0.58, 9.0), (0.69, 10.5), (0.80, 11.5), (0.90, 11.0), (0.99, 9.5)]   # (share along the jaw, length)
ROD = [(26.5, -4.5), (28.5, 1.5), (27.0, 8.0), (22.5, 12.5), (17.0, 13.3), (15.0, 12.8)]
ESCA = (13.0, 10.6)             # the lamp's centre (r, z): out in front of the teeth
SP = -54.0                      # where the spine (and the sting) ends


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -32.0]], girth=(1.6, 0.7), design="core", step=2.0)
spine = K.grown("Spine", "Core", [[0, 0, -32.0], [0, 0, -39.0], [0, 0, -46.0], [0, 0, SP]], girth=(0.6, 0.2), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.6, "pow": 1.5})
breathe = {"dir": "radial", "amp": 0.8, "waves": 0.4, "pow": 1.0}
gnash = {"dir": "radial", "amp": 1.6, "waves": 0.4, "pow": 1.3}
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the jaw: from the heart back to the hinge, then out and forward to the jaw's tip (the mirror makes its twin)
    jaw = K.grown(f"Jaw{k}", None, [[0, 0, -1.6], *[P(r, z) for r, z in JAW]], girth=(2.0, 1.6), design="spar", section=2,
                  step=2.4, sway=gnash)
    # the body's outline: from the jaw's tip over the brow and round to the tail, a teardrop fat in front
    back = K.grown(f"Crown{k}", f"Jaw{k}", [jaw["to"], *[P(r, z) for r, z in BACK]], girth=(1.0, 0.4), design="rib", section=2,
                   step=2.6, sway=breathe)
    seam = K.grown(f"Seam{k}", f"Jaw{k}", [K.along(jaw, 0.2)[0], *[P(r, z) for r, z in SEAM]], girth=(0.6, 0.3), design="rib",
                    section=2, step=2.8, sway=dict(breathe, phase=0.5))
    limbs += [jaw, back, seam]
    membranes.append({"name": f"Hide{k}", "a": f"Crown{k}", "b": f"Seam{k}", "across": 4})
    # the fangs (Melanocetus: long, depressible, inward-curved needle teeth): bars across the gape, pointing at the axis
    for i, (t, ln) in enumerate(FANGS):
        p, d = K.along(jaw, t)
        r, z = K.rz(p)
        dr, dz = K.rz([p[c] + d[c] for c in range(3)])
        tr, tz = dr - r, dz - z
        m = (tr * tr + tz * tz) ** 0.5
        tr, tz = tr / m, tz / m
        nr, nz = -tz - 0.6 * tr, tr - 0.6 * tz
        m = (nr * nr + nz * nz) ** 0.5
        nr, nz = nr / m, nz / m
        pts = [p, P(r + nr * ln * 0.5 + tr * ln * 0.12, z + nz * ln * 0.5 + tz * ln * 0.12), P(r + nr * ln - tr * ln * 0.12, z + nz * ln - tz * ln * 0.12)]
        limbs.append(K.grown(f"Fang{k}{i}", f"Jaw{k}", pts, girth=(1.5, 0.25), design="spar", section=2, step=1.6,
                             sway=dict(gnash, phase=0.1 * i)))
    at, axis = K.along(jaw, 0.5)
    prisms.append({"name": f"Tusk{k}", "spindle": jaw["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    at, axis = K.along(back, 0.42)
    prisms.append({"name": f"Brow{k}", "spindle": back["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    # the lure: one stout rod from the brow, arching up, forward and over, its lamp hanging out in front of the teeth
    rod = K.grown(f"Rod{k}", f"Crown{k}", [K.along(back, 0.2)[0], *[P(r, z) for r, z in ROD]], girth=(1.1, 0.5), design="spar",
                  section=2, step=2.2, sway={"dir": "tangent", "amp": 2.0, "waves": 0.6, "pow": 2.0, "phase": 1.2 * k})
    er, ez = ESCA
    ring = [(er + 2.2, ez + 2.0), (er + 2.8, ez - 0.6), (er + 1.2, ez - 2.6), (er - 1.4, ez - 2.6), (er - 2.8, ez - 0.4),
            (er - 1.6, ez + 2.2), (er + 0.6, ez + 2.8), (er + 2.2, ez + 2.0)]
    lamp = K.grown(f"Lamp{k}", f"Rod{k}", [P(r, z) for r, z in ring], girth=(1.9, 1.5), design="rib",
                   glow={"bright": [1.0, 1.0], "waves": 2.0},
                   barbs={"count": 12, "length": [4.2, 3.4], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6},
                   sway={"dir": "tangent", "amp": 1.0, "waves": 0.5, "phase": 1.2 * k + 0.4})
    hoop = [(0.0, 1.6), (-1.6, 1.2), (-2.4, -0.2), (-1.6, -1.8), (1.6, -1.8), (2.4, -0.2), (1.6, 1.2), (0.0, 1.6)]
    bulb = K.grown(f"Bulb{k}", f"Rod{k}", [rod["to"]] + [K.polar(er - 0.15 * abs(t), a + t * 57.29578 / er * deg, ez + dz) for t, dz in hoop],
                   girth=(1.6, 1.3), design="rib", glow={"bright": [1.0, 1.0], "waves": 2.0},
                   barbs={"count": 8, "length": [3.4, 2.8], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6},
                   sway={"dir": "tangent", "amp": 1.0, "waves": 0.5, "phase": 1.2 * k + 0.6})
    limbs += [rod, lamp, bulb]
    for tag, t in (("a", 0.02), ("b", 0.15)):
        at, axis = K.along(rod, t)
        prisms.append({"name": f"Lure{k}{tag}", "spindle": rod["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    # a small pectoral paddle in the other plane, sculling
    R = lambda r, z, a=a - 90.0 * deg: K.polar(r, a, z)
    scull = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.6, "pow": 1.4}
    flead = K.grown(f"FinLead{k}", f"Seam{k}", [K.along(seam, 0.15)[0], R(8.5, -18.0), R(11.5, -22.0)], girth=(0.5, 0.15),
                    design="spar", section=2, sway=scull)
    ftrail = K.grown(f"FinTrail{k}", f"Seam{k}", [K.along(seam, 0.4)[0], R(8.5, -25.0), R(11.5, -22.0)], girth=(0.35, 0.1),
                     design="vein", sway=dict(scull, phase=0.9))
    limbs += [flead, ftrail]
    membranes.append({"name": f"Paddle{k}", "a": f"FinLead{k}", "b": f"FinTrail{k}", "across": 3})
    at, axis = K.along(flead, 0.7)
    prisms.append({"name": f"Oar{k}", "spindle": flead["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.2], "axis": axis})
    # the tail fan: two rays a side on the face's plane (the caudal fin, seen from the side), a web between
    fan = {"dir": "tangent", "amp": 1.8, "waves": 0.6, "pow": 1.4}
    for j, (r1, z1) in enumerate(((5.0, -47.0), (11.0, -44.0))):
        limbs.append(K.grown(f"Fan{k}{j}", f"Crown{k}", [K.along(back, 0.97)[0], P(2.4 + 1.2 * j, -41.5), P(r1 * 0.65, (z1 - 41.5) / 2.0), P(r1, z1)],
                             girth=(0.5, 0.15), design="vein", sway=dict(fan, phase=0.4 * j)))
    membranes.append({"name": f"Caudal{k}", "a": f"Fan{k}0", "b": f"Fan{k}1", "across": 3})
    at, axis = K.along(K.find(limbs, f"Fan{k}1"), 0.7)
    prisms.append({"name": f"Fin{k}", "spindle": f"Fan{k}1", "kind": "health", "at": at, "size": [0.5, 1.0, 2.2], "axis": axis})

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
        add.append(K.grown(f"Streak{k}", f"Lamp{k}", [lamp["to"], P(r0 + 7.0, z0 - 4.0), P(r0 + 14.0, z0 - 12.0), P(r0 + 16.0, z0 - 22.0), P(r0 + 12.0, z0 - 32.0)],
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
        change[f"Bulb{k}"] = {"barbs": {"count": 6, "length": [THORN * 0.8, THORN * 0.6], "angle": 88.0, "sides": 1, "dir": [0, 0, 1],
                                        "flutter": 0.2}}
    for n in ["Core", "Spine"] + [f"{p}{k}" for p in ("FinLead", "FinTrail") for k in range(N)] + \
             [f"Fan{k}{j}" for k in range(N) for j in range(2)]:
        change[n] = {"barbs": False}
    return {"feeling": "the thorn-lamp: beautiful and dangerous. Its lamps are morning stars.", "add": add, "change": change}


FLUKE = [(12.0, -38.0), (26.0, -34.0)]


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
    "premise": "An ambusher grown round its Etherion: a woven globe that is mostly mouth, a fanged gape round the "
               "light in its throat, and two rods arching forward over the jaws with lamps hanging in front of them. It hangs and "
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
