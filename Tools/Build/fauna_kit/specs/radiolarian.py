"""The Radiolarian: a celestial radiolarian, GROWN. A lattice ball inside a lattice ball round its Etherion, and long
straight spines driven out through both in every direction, a burr of glass.

STEP 1. A child draws: a round lattice ball inside a bigger lattice ball, with long straight spines through both.
It moves (science; Haeckel 1887, Report on the Radiolaria, Challenger vol. 18; Anderson 1983, Radiolaria): a
radiolarian has no muscle and does not swim. It drifts, buoyed by its vacuolated cytoplasm; its silica spines are
rigid; its axopodia (fine pseudopodia stiffened by microtubule bundles) stream slowly in and out along the spines.
So: spines with only a tiny sway, the fine lines a slow shimmer, the two shells a gentle radial breath.
The vessel of that name: no hull is a radiolarian.
NO UP: a spumellarian is already radially symmetric; N = 4 with two spine tilts per copy gives eight long spines
(an acantharian's are in Muller's law, 20 spines in rings; eight in two rings is that law cut down to the prism count).
Real anatomy kept: two concentric latticed shells (medullary and cortical; the inner one woven in alternate panels so
the lattice reads as windows), radial spines piercing both, each spine forked near its tip into two apophyses (the
side branches of Haeckel's acantharian spines, e.g. Lithoptera), axopodia as fine lines along the spines.
Bonkers on purpose: one axial spine behind is a sting.
OUTLINE: the spines radiate from the shells' centre BEHIND the crystal (the Etherion sits at the front of the inner
shell, like the capsule's nucleus) so the burr reaches ahead within the lead; a sweep of spine tilts, lengths and fork
sizes found the forks are what lift it over the bar (0.42 to 0.50 without them, 0.54 with).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
SO = -12.5                   # where the spines radiate from (the shells' centre, on the core)
OC = SO                      # the cortical (outer) shell: centre z
OR = 15.6                    # and radius (its front pole lies ahead of the crystal, so the Etherion is inside it)
IC = SO                      # the medullary (inner) shell, concentric
IR = 9.1
# spine sets: (roll from the copy's angle in degrees, polar angle from ahead in degrees, length, carries prisms)
SETS = ((0.0, 78.6, 52.6, True), (45.0, 124.8, 84.4, True))
CORTEX = True
LATITUDES = (100.0,)         # the cortical shell's hoops, polar angles from ahead
FORK = (0.66, 16.3, 16.7)    # each spine's apophyses: where they leave it (share), how far out they run, how far they spread
TAIL = -66.7                 # the axial spine's end; the sting rides it

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, SO * 0.5 - 1.0], [0, 0, SO - 10.0]], girth=(1.0, 0.45), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
pole = K.grown("Pole", None, [[0, 0, 1.6], [0, 0, 3.8], [0, 0, OC + OR]], girth=(0.5, 0.3), design="core",
               sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
axial = K.grown("AxialSpine", "Core", [[0, 0, SO - 10.0], [0, 0, SO - 10.0 + (TAIL - SO + 10.0) * 0.4], [0, 0, SO - 10.0 + (TAIL - SO + 10.0) * 0.85], [0, 0, TAIL]],
                girth=(0.5, 0.12), design="spar", section=2, step=2.5,
                sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.3, "pow": 1.5})


def shell_pts(a, c, R, z0, r0, thetas):
    pts = [K.polar(r0, a, z0)]
    for th in thetas:
        t = math.radians(th)
        pts.append(K.polar(R * math.sin(t), a, c + R * math.cos(t)))
    return pts


breath = {"dir": "radial", "amp": 0.6, "waves": 0.3, "pow": 1.0}
limbs, membranes, prisms = [], [], []
A8 = K.angles(8, phase=90.0)
for j, a in enumerate(A8 if CORTEX else ()):
    outer = K.grown(f"Cortex{j}", "Pole", shell_pts(a, OC, OR, OC + OR, 0.4, (30, 65, 100, 135, 168)), girth=(0.3, 0.2),
                    design="rib", section=2, step=3.0, barbs=False, sway=dict(breath, phase=0.3 * j))
    limbs.append(outer)
hoops = []
for j, a in enumerate(A8 if CORTEX else ()):
    b = A8[(j + 1) % 8] + (2 * math.pi if j == 7 else 0.0)
    for h, th in enumerate(LATITUDES):
        t = math.radians(th)
        r, z = OR * math.sin(t), OC + OR * math.cos(t)
        hoop = K.grown(f"Hoop{j}{h}", f"Cortex{j}", [K.polar(r, a + (b - a) * f, z) for f in (0.0, 0.33, 0.67, 1.0)],
                       girth=(0.22, 0.2), design="rib", section=2, step=4.5, barbs=False, sway=dict(breath, phase=0.3 * j))
        hoop["to_limb"] = f"Cortex{(j + 1) % 8}"
        hoops.append(hoop)
for j, a in enumerate(A8):
    inner = K.grown(f"Medulla{j}", "Core", shell_pts(a, IC, IR, IC + IR, 0.4, (35, 80, 125, 168)), girth=(0.25, 0.15),
                    design="rib", section=2, step=3.2, barbs=False, sway=dict(breath, amp=0.3, phase=0.3 * j))
    limbs += [inner]
    if j % 2 == 0:                                   # every other panel woven: the lattice reads as windows
        membranes.append({"name": f"Lattice{j}", "a": f"Medulla{j}", "b": f"Medulla{(j + 1) % 8}", "across": 3})

spines, forks = [], []
for k, a in enumerate(K.angles(N)):
    for s, (roll, th, L, carry) in enumerate(SETS):
        aa = a + math.radians(roll)
        P = lambda r, z, aa=aa: K.polar(r, aa, z)
        e = math.radians(th)
        pts = [P(0.8, SO)] + [P(L * f * math.sin(e), SO + L * f * math.cos(e)) for f in (0.3, 0.62, 1.0)]
        name = f"Spine{k}{'abcdef'[s]}"
        sp = K.grown(name, "Core", pts, girth=(0.55, 0.12), design="spar", section=2, step=3.5,
                     barbs={"count": 4, "length": [3.0, 1.0], "angle": 70.0, "sides": 2, "dir": "tangent", "flutter": 0.4, "from": 0.35, "to": 0.9},
                     sway={"dir": "tangent", "amp": 0.9, "waves": 0.4, "pow": 1.5, "phase": 0.5 * k + 1.5 * s})
        spines.append(sp)
        if FORK:
            at0 = K.along(sp, FORK[0])[0]
            r0, z0 = K.rz(at0)
            for side in (-1, 1):
                r1 = r0 + FORK[1]
                da = side * FORK[2] / r1
                tip = lambda f: K.polar(r0 + FORK[1] * f, aa + da * f ** 0.8, z0 + (L * math.cos(e) / max(L * math.sin(e), 1)) * FORK[1] * f)
                forks.append(K.grown(f"Apophysis{k}{'abcdef'[s]}{'lr'[side > 0]}", name, [at0, tip(0.35), tip(0.7), tip(1.0)],
                                     girth=(0.3, 0.08), design="spar", section=2, step=4.0, barbs=False,
                                     sway={"dir": "tangent", "amp": 0.5, "waves": 0.4, "pow": 1.5, "phase": 0.5 * k + 1.5 * s}))
        for tag, t in ((("o", 0.9), ("i", 0.7)) if carry else ()):
            at, axis = K.along(sp, t)
            prisms.append({"name": f"Plate{k}{'abcdef'[s]}{tag}", "spindle": name, "kind": "health", "at": at, "size": [0.5, 0.8, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "AxialSpine", "kind": "danger", "role": "stinger", "at": [0, 0, TAIL - 2.0],
               "size": [1.0, 1.0, 8.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Radiolarian's own anatomy for each element ----
# The axial spine carries the sting, so nothing hangs from it (L5): every addition grows from a spine or an apophysis.
LIMBS = [core] + limbs + spines + forks
tip = lambda name: K.find(LIMBS, name)["path"][-1]


STREAM_SETS = (0,)           # which spine sets fling a streamer (0 = the equatorial set)
STREAM = (36.0, 1.5, 10.0)   # a streamer: how far out, how far round (radians), how far back


def comet():
    """TIME, the comet: joy. From the outer apophysis of each equatorial spine a long streamer flies out and round,
    all four the same way, so the burr becomes a pinwheel turning as it drifts. (Streamers on all eight spines, or
    flown straight back, made it read as the Wasp: 0.46 to 0.48 under the 0.522 bar.)"""
    add = []
    for k, a in enumerate(K.angles(N)):
        for s in STREAM_SETS:
            nm = f"Apophysis{k}{'abcdef'[s]}r"
            r, z = K.rz(tip(nm))
            aa = math.atan2(tip(nm)[1], tip(nm)[0])
            pts = [tip(nm)] + [K.polar(r + STREAM[0] * f, aa + STREAM[1] * f, z - STREAM[2] * f) for f in (0.3, 0.55, 0.8, 1.0)]
            add.append(K.grown(f"Streamer{k}{'abcdef'[s]}", nm, pts, girth=(0.16, 0.03), design="whip", step=2.0,
                               sway={"dir": "tangent", "amp": 3.5, "waves": 1.6, "pow": 1.3, "phase": 0.7 * k + 1.1 * s}))
    return {"feeling": "the comet: joy. Every spine flings a streamer; a pinwheel on the drift.", "add": add}


SCYTHE = (1.0, 1.8)          # a scythe blade: scale of its reach out, of its sweep round


def storm():
    """CHARGE, the storm: beauty with a hook in it. Each equatorial spine runs on into a great curved blade that
    sweeps round and back like a scythe, and the spines' fine lines stand stiff and forward as thorns."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        nm = f"Spine{k}a"
        r, z = K.rz(tip(nm))
        g, h = SCYTHE
        pts = [tip(nm), K.polar(r + 12.0 * g, a + 0.04 * h, z - 2.0), K.polar(r + 22.0 * g, a + 0.16 * h, z - 10.0), K.polar(r + 24.0 * g, a + 0.34 * h, z - 22.0), K.polar(r + 18.0 * g, a + 0.46 * h, z - 30.0)]
        add.append(K.grown(f"Scythe{k}", nm, pts, girth=(0.6, 0.06), design="spar", section=2, step=2.0, barbs=False,
                           sway={"dir": "tangent", "amp": 1.0, "waves": 0.5, "pow": 1.5, "phase": 0.5 * k}))
        for s in range(len(SETS)):
            change[f"Spine{k}{'abcdef'[s]}"] = {"barbs": {"count": 4, "length": [3.6, 1.6], "angle": 35.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.1,
                                                         "from": 0.35, "to": 0.9}}
    return {"feeling": "the storm: awe with a hook in it. Four scythes swing round the burr.", "add": add, "change": change}


def leviathan():
    """MASS, the leviathan: reverence. A third shell: struts brace every spine to the next one round, a heavy
    girdle of glass far outside the cortex, and a vane of silica is woven between each spine's apophyses."""
    add, webs = [], []
    for k in range(N):
        n1, n2 = f"Spine{k}b", f"Spine{(k + 1) % N}b"
        p, q = K.along(K.find(LIMBS, n1), 0.55)[0], K.along(K.find(LIMBS, n2), 0.55)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(3)]
        rm = math.hypot(mid[0], mid[1])
        mid = [mid[0] * (rm + 6.0) / rm, mid[1] * (rm + 6.0) / rm, mid[2] - 3.0]
        strut = K.grown(f"Brace{k}", n1, [p, mid, q], girth=(0.45, 0.4), design="rib", step=3.0, barbs=False,
                        sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.4 * k})
        strut["to_limb"] = n2
        add.append(strut)
        webs.append({"name": f"Vane{k}", "a": f"Apophysis{k}bl", "b": f"Apophysis{k}br", "across": 3})
    change = {h["name"]: {"step": 9.0} for h in hoops}                 # heavy tubes need few rings: the budget for the braces
    change.update({f["name"]: {"step": 6.0} for f in forks})
    change.update({c["name"]: {"step": 5.0} for c in limbs})
    return {"feeling": "the leviathan: reverence. A third shell of braces, vanes of glass; still.", "add": add, "membranes": webs,
            "change": change}


SILK = (40.0, 0.5, 10.0)     # a silk thread: how far out, how far round (radians), how far it sags back
SILK_SIDES = "r"             # from which apophysis of each spine


def ghost():
    """SPACE, the ghost: longing. The axopodia let go: from the outer apophysis of every spine a long fine thread
    streams out beyond the spines, turning a little and sagging back, a halo of loose silk with wide gaps between."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for s in range(len(SETS)):
            for side in SILK_SIDES:
                nm = f"Apophysis{k}{'abcdef'[s]}{side}"
                r, z = K.rz(tip(nm))
                aa = math.atan2(tip(nm)[1], tip(nm)[0])
                pts = [tip(nm)] + [K.polar(r + SILK[0] * f, aa + SILK[1] * f, z - SILK[2] * f * f) for f in (0.3, 0.65, 1.0)]
                add.append(K.grown(f"Silk{k}{'abcdef'[s]}{side}", nm, pts, girth=(0.1, 0.02), design="vein", step=2.5,
                                   sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.2, "pow": 1.4, "phase": 0.9 * k + 0.5 * s}))
    return {"feeling": "the ghost: longing. Its axopodia let go and stream away as silk.", "add": add}


SPEC = {
    "species": "Radiolarian",
    "premise": "A celestial radiolarian grown round its Etherion: a lattice ball inside a lattice ball, and long glass "
               "spines driven out through both. It is for wonder at small things: a snowflake that is alive.",
    "role": "herbivore",
    "symmetry": N,
    "lead": round(max(q[2] for sp in [core, pole] + limbs + hoops + spines + forks for q in sp["path"]) + 0.5, 1),
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Radiolaria (Spumellaria, Acantharia; Haeckel's plates)",
              "kept": ["two nested latticed shells", "rigid radial spines through both", "axopodia between the spines", "a passive drift"],
              "changed": ["the Etherion is the central capsule", "one axial spine is a sting"],
              "vessel": "no hull is a radiolarian"},
    "spindles": [core] + ([pole] if CORTEX else []) + limbs + hoops + spines + forks + [axial],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": comet(), "Charge": storm(), "Mass": leviathan(), "Space": ghost()},
    "possession": {"top_speed": 20.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "suction": {"shape": "all"}, "body_radius": 20.0, "aim_cone": 180.0,
                   "feel": "It drifts: slow to start, slow to stop, eating on every side; its attack whips all eight spines."},
}
