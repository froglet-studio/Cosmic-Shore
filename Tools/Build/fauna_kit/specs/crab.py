"""Crab: a scuttling armoured walker of the HyperSea, claws first, eight jointed striders splayed round a wide shell.

THE REAL ANIMAL (a brachyuran crab, e.g. Carcinus maenas, the shore crab): a child draws a wide flat shell, two big
claws held up in front, four jointed legs out each side. It walks by a metachronal gait: on each side the walking
legs step in a wave, neighbours about a third of a cycle apart (Hui & Barclay 1968, J. Exp. Biol.; Full, Blickhan &
Ting 1991, J. Exp. Biol. 158: ghost crab gait), and the claws (chelae) open and shut, the movable finger (dactyl)
hinging against the fixed one (pollex).
THE HYPERSEA'S: no up, so the shell is a lens (two shallow domes face to face) woven round the crystal, wider than
long, its front rim toothed. N = 2: one claw and four striders on each side of the 2-fold body. Each strider is two
limbs (a merus that arches out to a knee, then a prong that kinks again down to its point), so the joints read.
Each claw is an arm out from the shell, a swollen palm (two edges and a membrane), and a pincer of two curved fingers
reaching forward (the lead). Two stalked sensors stand on the front rim. A short tail spine on the axis carries the
sting. The striders are swept back, as a crab's are when it runs (the numbers below were tuned on the outline check:
a crab's fan of limbs sits close to the moths, the bats and the hornet, and this pose is the one that stands clear).
Motion: the striders step in a metachronal wave (phase 2.094 = a third of a cycle between neighbours, the point
lifting a quarter cycle after its merus swings), the movable finger (Pincer) opens and shuts against the still one
(Prong), the shell breathes, the sensors sway, the spine swings a little.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = math.pi / 180.0
STRIDERS = [(-5.0, 5.8, 28.6), (-6.5, 27.8, 32.0), (-9.0, 50.0, 30.0), (-11.5, 53.2, 24.1)]   # root z, sweep back (deg), reach
KNEE = 0.43
ARCH = 4.0
SHELL = 20.43      # the shell's half-width
DOME = 4.55        # how far each face of the lens rises
SPINE_PAST = 5.13  # how far the sting's spine reaches past the hindmost strider
BEND = 10.44        # how far each strider's point is swept back from its knee
PADDLE = 0      # the hind striders' paddle (0: none)
HORN = 0       # the shell's lateral spines (0: none)
CLAW = 1.01        # the claws' size
TILT = 12.18       # how far the claws are held off the shell's plane (deg)


def Q(r, a, z, h=0.0):
    """A point r out at angle a, z along, pushed h off the body's plane (toward a + 90 degrees)."""
    p = K.polar(r, a, z)
    q = K.polar(h, a + math.pi / 2, 0.0)
    return [p[0] + q[0], p[1] + q[1], p[2]]


core = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.3, 0.5), design="core", step=1.6,
                sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4})
TIPS = min(zr - ln * math.sin(th * deg) - 1.6 * math.cos(th * deg) for zr, th, ln in STRIDERS)
SPINE_END = min(TIPS, -20.0) - SPINE_PAST
LEAD = min(13.25, -SPINE_END / 4.0)
CZ = LEAD - 13.1 * CLAW                      # the claws sit as far forward as the lead allows
spine = K.grown("Spine", "Core", [[0, 0, -15.0], [0, 0, -18.0 + SPINE_END * 0.1], [0, 0, (SPINE_END - 15.0) * 0.6], [0, 0, SPINE_END]], girth=(0.6, 0.18), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, h=0.0, a=a: Q(r, a, z, h)
    # the shell: a toothed front rim, a hind rim, and two shallow dome ribs (one each face) meeting at the side spine
    W = SHELL / 15.0
    front = K.grown(f"FrontRim{k}", "Core", [P(0.0001, 2.6), P(5.0 * W, 3.0), P(10.0 * W, 1.0), P(13.5 * W, -2.5), P(15.0 * W, -6.0)],
                    girth=(0.5, 0.2), design="frond", sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
    hind = K.grown(f"HindRim{k}", "Core", [P(0.0001, -16.0), P(6.0 * W, -16.0), P(11.0 * W, -13.5), P(14.0 * W, -10.0), P(15.0 * W, -6.0)],
                   girth=(0.45, 0.2), design="rib", section=2, sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
    limbs += [front, hind]
    if HORN:                           # the blue crab's lateral spine: the shell's corner drawn out into a horn
        limbs.append(K.grown(f"Horn{k}", f"FrontRim{k}", [P(15.0 * W, -6.0), P(15.0 * W + HORN * 0.35, -5.4), P(15.0 * W + HORN * 0.7, -4.6), P(15.0 * W + HORN, -3.6)],
                             girth=(0.7, 0.12), design="spar", sway={"dir": "radial", "amp": 0.3, "waves": 0.3}))
    for s, h in (("U", DOME), ("D", -DOME)):
        dome = K.grown(f"Dome{s}{k}", "Core", [P(0.0001, -7.0), P(5.0 * W, -7.0, h), P(10.0 * W, -6.8, h * 0.8), P(13.5 * W, -6.3, h * 0.3), P(15.0 * W, -6.0)],
                       girth=(0.4, 0.18), design="rib", section=2, step=1.6, sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
        limbs.append(dome)
        membranes.append({"name": f"ShellF{s}{k}", "a": f"FrontRim{k}", "b": f"Dome{s}{k}", "across": 5})
        membranes.append({"name": f"ShellH{s}{k}", "a": f"Dome{s}{k}", "b": f"HindRim{k}", "across": 5})
    # two stalked sensors on the front rim
    sp = K.along(front, 0.22)[0]
    r0, z0 = K.rz(sp)
    limbs.append(K.grown(f"Stalk{k}", f"FrontRim{k}", [P(r0, z0), P(r0 + 0.6, z0 + 1.4), P(r0 + 1.6, z0 + 2.6), P(r0 + 2.6, z0 + 3.0)],
                         girth=(0.5, 0.16), design="spar", sway={"dir": "tangent", "amp": 0.6, "waves": 0.4, "phase": 0.5}))
    # the claw: an arm out from the shell, a swollen palm, a pincer of two fingers reaching forward
    C = lambda r, z, a=a: K.polar(r * CLAW, a - TILT * deg, z * CLAW + CZ)      # the claws are held in a plane tilted off the shell's
    arm = K.grown(f"ClawArm{k}", "Core", [P(1.0, -3.0), P(8.0, -6.0), C(16.0, -6.5), C(21.0, -3.0), C(21.0, 1.0)],
                  girth=(1.2, 0.7), design="spar", step=2.0, sway={"dir": [0, 0, 1], "amp": 0.8, "waves": 0.3})
    outer = K.grown(f"PalmOut{k}", f"ClawArm{k}", [C(21.0, 1.0), C(26.0, 4.0), C(26.5, 8.5), C(23.0, 11.0)],
                    girth=(0.9, 0.5), design="rib", sway={"dir": [0, 0, 1], "amp": 0.5, "waves": 0.3})
    inner = K.grown(f"PalmIn{k}", f"ClawArm{k}", [C(21.0, 1.0), C(17.0, 2.0), C(15.0, 5.0), C(16.0, 8.0)],
                    girth=(0.9, 0.5), design="rib", sway={"dir": [0, 0, 1], "amp": 0.5, "waves": 0.3})
    limbs += [arm, outer, inner]
    membranes.append({"name": f"Palm{k}", "a": f"PalmOut{k}", "b": f"PalmIn{k}", "across": 6})
    limbs.append(K.grown(f"Pincer{k}", f"PalmOut{k}", [C(23.0, 11.0), C(20.0, 13.0), C(14.0, 13.1), C(8.5, 10.5)],
                         girth=(0.8, 0.15), design="spar", step=1.5,
                         barbs={"count": 7, "length": [1.4, 0.6], "angle": 80.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05}, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3, "pow": 1.5}))
    limbs.append(K.grown(f"Prong{k}", f"PalmIn{k}", [C(16.0, 8.0), C(13.0, 7.6), C(10.5, 7.0), C(8.0, 8.0)],
                         girth=(0.7, 0.15), design="spar",
                         barbs={"count": 5, "length": [1.2, 0.6], "angle": 80.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05}, sway={"dir": [0, 0, 1], "amp": 0.3, "waves": 0.3}))
    at, axis = K.along(arm, 0.4)
    prisms.append({"name": f"ClawPlate{k}", "spindle": f"ClawArm{k}", "kind": "health", "at": at, "size": [0.6, 1.4, 3.0], "axis": axis})
    # four striders a side, each two limbs: a merus that arches out to a knee, a dactyl that kinks down to its point
    for j, (zr, th, ln) in enumerate(STRIDERS):
        c, sn = math.cos(th * deg), math.sin(th * deg)
        R = lambda d, off, zc=zr: (d * c + off * sn, zc - d * sn + off * c)      # d along the spoke, off to its fore side
        step = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.4, "phase": 2.094 * j}
        kd = ln * KNEE
        (r1, z1), (r2, z2), (rk, zk) = R(kd * 0.35, 1.0), R(kd * 0.7, 2.2), R(kd, 2.4)
        mer = K.grown(f"Strider{k}{j}", "Core", [P(1.0, zr), P(max(r1, 2.0), z1, ARCH * 0.3), P(r2, z2, ARCH * 0.8), P(rk, zk, ARCH)],
                      girth=(0.8, 0.45), design="spar", section=2, step=2.2, sway=step)
        (r3, z3), (r4, z4), (rt, zt) = R(kd + (ln - kd) * 0.3, 2.6 - BEND * 0.15), R(kd + (ln - kd) * 0.75, 0.6 - BEND * 0.6), R(ln, -1.6 - BEND)
        dac = K.grown(f"Dactyl{k}{j}", f"Strider{k}{j}", [P(rk, zk, ARCH), P(r3, z3, ARCH * 0.9), P(r4, z4, ARCH * 0.1), P(rt, zt, -ARCH * 0.4)],
                      girth=(0.45, 0.12), design="spar", section=2, step=2.2, sway=dict(step, dir="tangent", phase=2.094 * j + 1.57))
        limbs += [mer, dac]
        if j == 3 and PADDLE:          # the swimming crab's hind pair: a flat paddle (Portunidae)
            pts = [R(kd + (ln - kd) * f, o) for f, o in ((0.3, 2.6 - BEND * 0.15), (0.45, -PADDLE * 0.8 - BEND * 0.3), (0.75, -PADDLE - BEND * 0.6), (1.0, -1.6 - BEND))]
            hs = (ARCH * 0.9, ARCH * 0.6, ARCH * 0.1, -ARCH * 0.4)
            limbs.append(K.grown(f"Paddle{k}", f"Dactyl{k}{j}", [P(r, z, h) for (r, z), h in zip(pts, hs)], girth=(0.3, 0.1), design="vein",
                                 sway=dict(step, dir="tangent", phase=2.094 * j + 2.2)))
            membranes.append({"name": f"PaddleWeb{k}", "a": f"Dactyl{k}{j}", "b": f"Paddle{k}", "across": 5})
        at, axis = K.along(dac, 0.4)
        prisms.append({"name": f"DactylPlate{k}{j}", "spindle": dac["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 3.0], "axis": axis})
        at, axis = K.along(mer, 0.7)
        prisms.append({"name": f"StriderPlate{k}{j}", "spindle": mer["name"], "kind": "health", "at": at, "size": [0.6, 1.2, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Spine", "kind": "danger", "role": "stinger", "at": [0, 0, SPINE_END + 1.0],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Crab's own anatomy for each element, on the one body above ----
def _end(name, t=1.0):
    return K.rz(K.along(K.find(limbs, name), t)[0])


def _spur(name, prefix, k, a, t, d, L, curl, girth, design, sway, **own):
    """A limb the form grows from `name` at share t of it: L long, heading d = (out, along, off the plane), bending
    `curl` along the travel axis as it goes."""
    p0 = K.along(K.find(limbs, name), t)[0]
    r0, z0 = K.rz(p0)
    h0 = p0[0] * math.cos(a + math.pi / 2) + p0[1] * math.sin(a + math.pi / 2)
    n = math.sqrt(sum(v * v for v in d))
    dr, dz, dh = (v / n for v in d)
    pts = [p0] + [Q(r0 + dr * L * f, a, z0 + dz * L * f + curl * f * f, h0 + dh * L * f) for f in (0.35, 0.7, 1.0)]
    return K.grown(f"{prefix}{k}", name, pts, girth=girth, design=design, sway=sway, **own)


def scuttle():
    """TIME, the scuttle: glee. A long streamer flies off each hind strider's point, flung out and off the shell's
    plane, so it trails ribbons as it runs sideways. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k, a in enumerate(K.angles(N)):
        ribbon = {"dir": "tangent", "amp": 4.0, "waves": 1.8, "pow": 1.3, "phase": 1.0}
        add.append(_spur(f"Dactyl{k}3", "Streamer", k, a, 0.94, (0.95, -0.43, 0.99), 24.6, 0.2, (0.25, 0.03), "whip", ribbon))
    return {"feeling": "the scuttle: glee. Ribbons fly off its hind striders as it runs.", "add": add}


def spined():
    """CHARGE, the spined crab: beautiful and dangerous. Each claw grows one great spur off its outer edge, standing
    off the shell's plane like a raised blade (pushed from the spined claws of the king crabs), and every strider's
    merus is thorned along its outer edge. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        add.append(_spur(f"PalmOut{k}", "Spur", k, a, 0.82, (-0.05, -0.18, -0.5), 19.3, -1.1, (1.0, 0.08), "spar",
                         {"dir": "radial", "amp": 0.4, "waves": 0.3}, barbs=False, step=1.6))
        out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
        for j in range(4):
            change[f"Strider{k}{j}"] = {"barbs": {"count": 5, "length": [1.6, 0.8], "angle": 62.0, "sides": 1, "dir": out, "flutter": 0.1}}
            change[f"Dactyl{k}{j}"] = {"barbs": False}
        for n in (f"HindRim{k}", f"DomeU{k}", f"DomeD{k}", f"PalmIn{k}", f"PalmOut{k}", f"ClawArm{k}", f"Stalk{k}"):
            change[n] = {"barbs": False}
    change["Core"] = {"barbs": False}
    change["Spine"] = {"barbs": False}
    return {"feeling": "the spined crab: beautiful and dangerous. A blade on each claw.", "add": add, "change": change}


def armoured():
    """MASS, the old armoured crab: heavy, calm, old. Each strider is braced to its neighbour by a strut across the
    gap, so the four on each side move as one jointed rake, and a thick prop stands off each hind strider."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        for j in range(3):
            p = K.along(K.find(limbs, f"Dactyl{k}{j}"), 0.45)[0]
            q = K.along(K.find(limbs, f"Dactyl{k}{j + 1}"), 0.45)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Brace{k}{j}", f"Dactyl{k}{j}", [p, mid, q], girth=(0.45, 0.3), design="rib", step=2.0)
            strut["to_limb"] = f"Dactyl{k}{j + 1}"
            add.append(strut)
        add.append(_spur(f"Dactyl{k}3", "Prop", k, a, 0.36, (-0.4, -0.42, 0.86), 10.1, -1.9, (0.9, 0.3), "rib",
                         {"dir": "radial", "amp": 0.3, "waves": 0.3}, step=2.0))
        for j in range(4):
            change[f"Dactyl{k}{j}"] = {"step": 2.8}
            change[f"Strider{k}{j}"] = {"step": 2.8}
    return {"feeling": "the armoured crab: heavy, calm, old. Its striders braced.", "add": add, "change": change}


def moult():
    """SPACE, the moult: vast, thin, lonely. Fine threads hang from a strider's point and from each claw's tip, far
    apart, and drift out and away off the shell's plane, like a shed skin let go."""
    add = []
    for k, a in enumerate(K.angles(N)):
        line = {"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9}
        add.append(_spur(f"Dactyl{k}2", "Thread", k, a, 0.86, (0.78, 0.05, 0.43), 19.7, -5.0, (0.14, 0.02), "vein", line))
        add.append(_spur(f"PalmOut{k}", "Drift", k, a, 0.99, (-0.25, -0.71, 0.22), 24.3, 0.8, (0.14, 0.02), "vein", dict(line, phase=1.7)))
    return {"feeling": "the moult: vast and thin, a thread let go like a shed skin.", "add": add}


SPEC = {
    "species": "Crab",
    "premise": "An armoured walker grown round its Etherion: a wide toothed shell, two heavy pincers held out ahead, "
               "and eight jointed striders splayed round it in a stepping wave. It is for the comedy and menace of "
               "something that comes at you sideways with its claws up.",
    "role": "omnivore",
    "symmetry": N,
    "lead": LEAD,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "brachyuran crabs (Carcinus maenas, the shore crab; Ocypode, the ghost crab)",
              "kept": ["a wide shell, wider than long, with a toothed front rim", "two chelae of two curved fingers",
                       "four jointed walking limbs a side, kinked twice", "stalked sensors", "a metachronal walk"],
              "changed": ["two identical faces: no up, the shell is a lens", "a short tail spine carries the sting"],
              "vessel": "no hull is a crab"},
    "spindles": [core] + limbs + [spine],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": scuttle(), "Charge": spined(), "Mass": armoured(), "Space": moult()},
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "It scuttles: quick and twitchy, eight striders in a wave. RT snaps the striders out."},
}
