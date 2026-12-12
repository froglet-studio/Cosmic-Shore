"""The Turtle: a celestial sea turtle in flight, GROWN round its Etherion.

THE REAL ANIMAL (Chelonia mydas, the green sea turtle): a child draws a domed oval shell, four flippers (two long,
two short) and a small head. It flies under water: the long front flippers beat together, in step, in a figure of
eight (a downstroke that sweeps them down and back, an upstroke that feathers them up and forward); the short rear
flippers only steer and trim (Wyneken 1997, "Sea turtle locomotion", The Biology of Sea Turtles ch. 7; Davenport,
Munks & Oxford 1984, Proc. R. Soc. B 220, on Chelonia's "aquatic flight").
THE HYPERSEA'S: with no up (N = 2) the shell is two domes face to face, a lens: an oval rim in the flipper plane, and
over each face a row of vaulted arches with the plates woven between them, so the scutes read in rows. The head
leads the heart a little; the crystal sits where the neck meets the shell. Two long, narrow front flippers sweep out
and back like wings (a thick leading spar, a thin trailing vein, a membrane between); two short round rear paddles;
a short tail on the axis carries the sting.
MOTION: the front flippers heave in step and their trailing edges run a beat behind the leading ones, so each
flipper twists (feathers) through the stroke, the pitch change that makes the tip's figure of eight; the rear
paddles yaw a little round the axis, steering; the shell barely moves; the head bobs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2


def R(x, y, z, a):
    """The point (x, y, z) of the copy at angle 0, turned to the copy at angle a (x out along the flippers, y up a dome)."""
    return [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -22.0], [0, 0, -30.0]], girth=(1.2, 0.4), design="core", section=2, step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4, "phase": 0.3})
# a tiny tail: just past the rear paddles, carrying the sting
tail = K.grown("Tail", "Core", [[0, 0, -30.0], [0, 0, -36.5], [0, 0, -42.0]], girth=(0.5, 0.15), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4})
limbs, membranes, prisms = [], [], []
beat = {"dir": [0, 1, 0], "amp": 6.5, "waves": 0.55, "pow": 1.6}
steer = {"dir": "tangent", "amp": 1.4, "waves": 0.4, "pow": 1.3}
# the dome's height over the crest, nose to tail (z, h)
CREST = [(1.6, 2.0), (-4.0, 9.0), (-13.0, 12.0), (-22.0, 10.2), (-31.0, 2.4)]


def crest(z):
    z = min(max(z, CREST[-1][0]), CREST[0][0])
    for (z0, h0), (z1, h1) in zip(CREST, CREST[1:]):
        if z1 <= z <= z0:
            u = (z0 - z) / (z0 - z1)
            return h0 + (h1 - h0) * u
    return CREST[-1][1]


for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the shell's rim: half an oval in the flipper plane, from beside the neck round to the tail
    rim = K.grown(f"Rim{k}", None, [P(2.6, 1.6), P(11.0, 2.0), P(17.5, -6.0), P(17.0, -18.0), P(11.0, -29.0), P(2.0, -35.0)],
                  girth=(0.9, 0.5), design="rib", section=2, step=2.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
    rx = lambda z, rim=rim: K.rz(min((abs(K.along(rim, j / 40.0)[0][2] - z), K.along(rim, j / 40.0)[0]) for j in range(41))[1])[0]
    # the head: a short thick neck, then a blunt rounded head wider than the neck, two lobes a copy
    lobe = K.grown(f"Lobe{k}", None, [P(2.6, 1.8), P(2.8, 3.4), P(4.5, 5.2), P(4.3, 7.8), P(3.1, 9.7), P(1.2, 10.4), P(0.3, 10.45)], girth=(0.6, 0.25), design="rib",
                   section=2, sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.3})
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    jaw = K.grown(f"Jaw{k}", None, [Q(2.2, 1.8), Q(2.3, 3.4), Q(3.4, 5.2), Q(3.3, 7.8), Q(2.4, 9.7), Q(1.0, 10.4), Q(0.3, 10.45)], girth=(0.5, 0.2), design="rib",
                  section=2, sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.3})
    # the vertebral row's two edges on this copy's side: one over each face, so the big middle plates run as a band
    zs = (1.4, -4.0, -13.0, -22.0, -31.0)
    spu = K.grown(f"Spine{k}u", None, [R(1.0, 1.4, 1.4, a)] + [R(0.4 * rx(z), 0.9 * crest(z), z, a) for z in zs[1:]], girth=(0.6, 0.3), design="rib", section=2,
                  step=2.4, sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.5})
    spd = K.grown(f"Spine{k}d", None, [R(1.0, -1.4, 1.4, a)] + [R(0.4 * rx(z), -0.9 * crest(z), z, a) for z in zs[1:]], girth=(0.6, 0.3), design="rib", section=2,
                  step=2.4, sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.5})
    limbs += [rim, lobe, jaw, spu, spd]
    if k == 0:
        membranes.append({"name": "Crown", "a": "Lobe0", "b": "Lobe1", "across": 3})
        membranes.append({"name": "Jowl", "a": "Jaw0", "b": "Jaw1", "across": 3})
    # the costal plates: rim up to the vertebral edge on both faces; the vertebral band between the two edges of one face
    membranes.append({"name": f"Dome{k}a", "a": f"Rim{k}", "b": f"Spine{k}u", "across": 4})
    membranes.append({"name": f"Dome{k}b", "a": f"Rim{k}", "b": f"Spine{k}d", "across": 4})
    membranes.append({"name": f"Vert{k}", "a": f"Spine{k}u", "b": f"Spine{(k + 1) % N}d", "across": 3})
    # the scute seams: three hoops across this face, rim to rim over the crest, so the plates read as cells in rows
    for i, zt in enumerate((-3.5, -13.0, -22.5)):
        t = min((abs(K.along(rim, j / 100.0)[0][2] - zt), j / 100.0) for j in range(8, 92))[1]
        p = K.along(rim, t)[0]
        r0, z = K.rz(p)
        h = crest(z)
        arch = K.grown(f"Seam{k}{i}", f"Rim{k}", [p, R(0.4 * r0, 0.9 * h, z, a), R(0.0, h + 0.2, z, a), R(-0.4 * r0, 0.9 * h, z, a), R(-r0, 0.0, z, a)],
                       girth=(0.4, 0.3), design="rib", section=2, step=2.6, sway={"dir": "radial", "amp": 0.3, "waves": 0.3, "phase": 0.5 + i})
        arch["to_limb"] = f"Rim{(k + 1) % N}"
        limbs.append(arch)
    # the long front flipper: leading spar and trailing vein meeting at a swept-back tip
    s0 = K.along(rim, 0.2)[0]
    s1 = K.along(rim, 0.34)[0]
    Pf = lambda r, z, a=a: K.polar(r, a - math.radians(35.0), z)
    Pp = lambda r, z, a=a: K.polar(r, a - math.radians(-15.0), z)
    lead = K.grown(f"Lead{k}", f"Rim{k}", [s0, Pf(24.0, -2.0), Pf(33.0, -7.0), Pf(41.0, -15.0), Pf(45.0, -25.0)],
                   girth=(0.8, 0.15), design="spar", step=2.2, sway=beat)
    trail = K.grown(f"Trail{k}", f"Rim{k}", [s1, Pf(24.0, -10.0), Pf(32.0, -14.0), Pf(39.5, -19.5), Pf(45.0, -25.0)],
                    girth=(0.4, 0.12), design="vein", sway=dict(beat, phase=0.9))
    membranes.append({"name": f"Fin{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 6})
    # the short rear paddle: steering only
    s2 = K.along(rim, 0.74)[0]
    s3 = K.along(rim, 0.86)[0]
    plead = K.grown(f"Plead{k}", f"Rim{k}", [s2, Pp(18.0, -27.0), Pp(21.5, -31.0), Pp(21.5, -35.0), Pp(19.0, -38.0)],
                    girth=(0.6, 0.15), design="spar", section=2, sway=steer)
    ptrail = K.grown(f"Ptrail{k}", f"Rim{k}", [s3, Pp(11.0, -33.0), Pp(14.5, -36.0), Pp(17.0, -38.0), Pp(19.0, -38.0)],
                     girth=(0.35, 0.1), design="vein", sway=dict(steer, phase=0.6))
    membranes.append({"name": f"Paddle{k}", "a": f"Plead{k}", "b": f"Ptrail{k}", "across": 5})
    limbs += [lead, trail, plead, ptrail]
    # eight health prisms a side, outermost first: flipper, rim, paddle
    for tag, limb, t, size in (("f0", lead, 0.86, [0.5, 1.6, 3.4]), ("f1", lead, 0.62, [0.5, 1.8, 3.6]), ("f2", trail, 0.55, [0.5, 1.6, 3.2]),
                               ("p0", plead, 0.78, [0.5, 1.6, 3.0]), ("p1", ptrail, 0.6, [0.5, 1.4, 2.8]),
                               ("r0", rim, 0.42, [0.8, 2.4, 4.0]), ("r1", rim, 0.555, [0.8, 2.4, 4.0]), ("r2", rim, 0.685, [0.8, 2.2, 3.6])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": size, "axis": axis})
at, axis = K.along(core, 0.55)
prisms.append({"name": "Keel", "spindle": "Core", "kind": "health", "at": at, "size": [0.8, 0.8, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -44.0],
               "size": [0.6, 0.6, 4.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Turtle's own anatomy for each element, on the one body plan above ----
leads = [K.find(limbs, f"Lead{k}") for k in range(N)]
trails = [K.find(limbs, f"Trail{k}") for k in range(N)]
rims = [K.find(limbs, f"Rim{k}") for k in range(N)]
ridges = [K.find(limbs, f"Spine{k}u") for k in range(N)]
pleads = [K.find(limbs, f"Plead{k}") for k in range(N)]


def hatchling():
    """TIME, the hatchling's dash: joy. Two long streamers fly from each front flipper's tip and one from each rear
    paddle, whipping behind it as it races for open water; nothing else changes."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        tip = K.along(leads[k], 1.0)[0]
        r, z = K.rz(tip)
        Pf = lambda rr, zz, a=a: K.polar(rr, a - math.radians(35.0), zz)
        add.append(K.grown(f"Stream{k}", leads[k]["name"], [tip, Pf(r + 1.6, z - 8.0), Pf(r + 0.2, z - 17.0), Pf(r + 2.0, z - 26.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.4}))
        ptip = K.along(pleads[k], 1.0)[0]
        r, z = K.rz(ptip)
        Pp = lambda rr, zz, a=a: K.polar(rr, a + math.radians(15.0), zz)
        add.append(K.grown(f"Wake{k}", pleads[k]["name"], [ptip, Pp(r + 4.0, z - 4.0), Pp(r + 7.0, z - 9.0), Pp(r + 11.0, z - 12.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": "tangent", "amp": 3.0, "waves": 2.0, "pow": 1.3, "phase": 0.6}))
    return {"feeling": "the hatchling's dash: joy. Streamers fly from every flipper as it races.", "add": add}


def snapper():
    """CHARGE, the spined one: beautiful and dangerous. The crest of each dome rises into one great swept horn (the
    horned turtles, Meiolania, wore horns; this one wears them on its back), thorns stand out all round the rim, and the
    front flippers' leading edges are serrated."""
    add, change = [], {"Core": {"barbs": False}, "Tail": {"barbs": False}}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        top = K.along(ridges[k], 0.5)[0]
        up = [round(v, 6) for v in R(0.0, 1.0, 0.0, a)]
        out = lambda d, back, side=0.0, a=a: [top[0] + up[0] * d + R(side, 0.0, 0.0, a)[0], top[1] + up[1] * d + R(side, 0.0, 0.0, a)[1], top[2] - back]
        add.append(K.grown(f"Horn{k}", ridges[k]["name"], [top, out(7.0, 3.0), out(14.0, 9.0), out(19.0, 16.0), out(21.0, 23.0)],
                           girth=(1.0, 0.06), design="spar", barbs=False, sway={"dir": "radial", "amp": 0.6, "waves": 0.4}))
        sp = K.along(rims[k], 0.6)[0]
        r, z = K.rz(sp)
        P = lambda rr, zz, a=a: K.polar(rr, a + math.radians(45.0), zz)
        add.append(K.grown(f"Spur{k}", rims[k]["name"], [sp, P(r + 5.0, z - 1.5), P(r + 14.0, z - 5.0), P(r + 20.0, z - 11.0), P(r + 23.0, z - 18.0)],
                           girth=(0.9, 0.05), design="spar", barbs=False, sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4}))
        change[rims[k]["name"]] = {"barbs": {"count": 14, "length": [2.6, 1.2], "angle": 80.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "flutter": 0.3}}
        change[leads[k]["name"]] = {"barbs": {"count": 10, "length": [2.2, 0.6], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.6}}
        for name in (f"Spine{k}u", f"Spine{k}d", f"Seam{k}0", f"Seam{k}1", f"Seam{k}2", f"Jaw{k}", f"Lobe{k}", f"Ptrail{k}", f"Trail{k}"):
            change[name] = {"barbs": False}
    return {"feeling": "the spined one: awe with fear in it. Horned domes, spurred rim; touch nothing.", "add": add, "change": change}


def archelon():
    """MASS, Archelon: heavy, calm, old (the giant sea turtle of the Cretaceous sea). Ribs vault each front flipper
    from edge to edge, and the shell's back margin spreads into a broad scalloped skirt, a fan woven between two short
    flanges. It is armoured (the game's law) and it is in no hurry at all."""
    add, webs, change = [], [], {"Core": {"step": 4.0}}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        change[f"Lead{k}"] = {"step": 2.6}
        change[f"Rim{k}"] = {"step": 3.0}
        change[f"Spine{k}u"] = {"step": 3.0}
        change[f"Spine{k}d"] = {"step": 3.0}
        for i, t in enumerate((0.35, 0.7)):
            p, q = K.along(leads[k], t)[0], K.along(trails[k], t)[0]
            rib = K.grown(f"Strut{k}{i}", leads[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.34, 0.24), design="rib", step=2.0)
            rib["to_limb"] = trails[k]["name"]
            add.append(rib)
        Pq = lambda rr, zz, f, a=a: K.polar(rr, a + math.radians(f), zz)
        flanges = []
        for i, (t, fan, reach) in enumerate(((0.48, 40.0, 18.0), (0.66, 80.0, 22.0))):
            at = K.along(rims[k], t)[0]
            r, z = K.rz(at)
            add.append(K.grown(f"Flange{k}{i}", rims[k]["name"], [at, Pq(r + reach * 0.4, z - 2.0, fan * 0.5), Pq(r + reach * 0.75, z - 4.5, fan * 0.85), Pq(r + reach, z - 7.0, fan)],
                               girth=(0.8, 0.4), design="spar", step=2.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.3}))
            flanges.append(f"Flange{k}{i}")
        webs.append({"name": f"Skirt{k}", "a": flanges[0], "b": flanges[1], "across": 5})
    return {"feeling": "Archelon: reverence. Vaulted flippers, a skirted shell, old as the sea.", "add": add, "membranes": webs, "change": change}


def drifter():
    """SPACE, the drifter: longing. Long weed hangs from the outer half of each front flipper's trailing edge, longest
    at the tip, with wide gaps between the strands: an old turtle that has been out in the deep so long the sea grows
    on it. The body is the law's eroded spindle, vast and thin."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        Pf = lambda rr, zz, a=a: K.polar(rr, a - math.radians(35.0), zz)
        for i, (t, drop) in enumerate(((0.55, 12.0), (0.75, 18.0), (0.95, 22.0))):
            at = K.along(trails[k], t)[0]
            r, z = K.rz(at)
            add.append(K.grown(f"Weed{k}{i}", trails[k]["name"], [at, Pf(r + 2.5, z - drop * 0.33), Pf(r + 1.0, z - drop * 0.68), Pf(r + 4.0, z - drop)],
                               girth=(0.12, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.5, "pow": 1.2, "phase": 0.9 + 0.55 * i}))
    return {"feeling": "the drifter: longing. Weed trailing from its flippers; the one you watch leave.", "add": add}


SPEC = {
    "species": "Turtle",
    "premise": "A sea turtle grown round its Etherion: a lens of a shell, two domes face to face with the plates "
               "woven in rows, two long flippers that fly it and two short ones that steer. It is for calm: an old, "
               "patient flier that has crossed the whole sea.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.5,
    "sway_hz": 0.42,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chelonia mydas (green sea turtle), Cheloniidae", "kept": ["a domed oval shell with its scutes in rows",
              "two long front flippers that beat in step", "two short rear paddles that steer", "a small head ahead"],
              "changed": ["the shell is two domes face to face: no up", "the Etherion sits at the neck", "the tail carries a sting"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": hatchling(), "Charge": snapper(), "Mass": archelon(), "Space": drifter()},
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "feel": "It flies: long strokes of its front flippers, steady and unhurried, and it turns wide."},
}
