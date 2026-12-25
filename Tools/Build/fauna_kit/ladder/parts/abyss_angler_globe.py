"""AbyssAnglerGlobe: the Lantern Maw's great round globe, which is mostly mouth: one closed woven ball cut open at the
front by a gape far wider than a quarter of the ball, its two jaws a horseshoe rim each, the Etherion burning in the
throat between them.

THE REAL ANIMAL (Melanocetus johnsonii, the humpback anglerfish; Ceratioidei): a child draws a ball that is mostly
mouth, needle teeth, and a rod with a lamp. The female's head and body are one near-round globe; the jaws reach back
past the eye and the gape opens wider than a right angle, so it swallows prey longer than itself (Pietsch 2009,
Oceanic Anglerfishes, University of California Press; from memory, not looked up).
THE HYPERSEA'S: the ball is drawn in ONE plane (the icon plane, the member's own y), and given its girth across
(an ellipse, 0.72 as wide as it is deep). The gape is a wedge cut through the whole ball: every stave starts on the
jaw's rim and runs back over the ball, so the mouth stays open in every view and from ahead it is an oval maw ringed
by the rims. The two jaws are mirror images (the body has no up): the rims are the members the fangs stand on.
"""
from _env import K, member, math

N = 2
R = 24.0          # the ball's radius in the icon plane, at scale 1
ZC = -8.0         # the ball's centre, behind the crystal
ZH = -6.0         # the jaw's hinge on the axis (the gape's back corner), just ahead of the centre
GAPE = 41.0       # each jaw's angle off the axis, degrees: the gape is 82 degrees (chosen: wider than a right angle reads as "all mouth")
ZE = -40.0        # where the ball hands on to the trunk
RE = 8.5          # the ball's half-depth there
THICK = 0.72      # the girth across the icon plane as a share of the depth


def major(z):
    """The ball's half-depth (in the icon plane) at z: a circle ahead of a point behind its centre, then a soft taper."""
    zt = ZC - 6.0
    if z >= zt:
        return math.sqrt(max(0.0, R * R - (z - ZC) ** 2))
    a0 = math.sqrt(R * R - (zt - ZC) ** 2)
    u = min(1.0, (zt - z) / (zt - ZE))
    return RE + (a0 - RE) * (1.0 - u * u) ** 0.9 if u < 1.0 else RE


def radius(a, z):
    """The ball's radius at polar angle a (radians from the member's x) and z: an ellipse, deep in the icon plane."""
    A = max(0.6, major(z))
    B = max(0.6, THICK * A)
    return A * B / math.sqrt((A * math.cos(a)) ** 2 + (B * math.sin(a)) ** 2)


def rim_z(a):
    """Where the jaw's rim crosses the stave at polar angle a: the ball's surface meets the cut plane y = (z - ZH) tan(GAPE)."""
    s = abs(math.sin(a))
    lo, hi = ZH, ZC + R - 0.01
    f = lambda z: radius(a, z) * s - (z - ZH) * math.tan(math.radians(GAPE))
    if f(lo) <= 0.0:
        return lo
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def rim(a):
    """The rim point at polar angle a (radians): [x, y, z] in the member's frame."""
    z = rim_z(a)
    return K.polar(radius(a, z), a, z)


def stave_path(a, zs=(8.0, 4.0, 0.0, -4.0, -8.0, -12.0, -16.0, -21.0, -26.0, -31.0, -36.0, ZE)):
    z0 = rim_z(a)
    pts = [rim(a)]
    for z in zs:
        if z < z0 - 2.0:
            pts.append(K.polar(radius(a, z), a, z))
    return pts


deg = math.pi / 180.0
UPPER = [90.0, 54.0, 126.0, 18.0, 162.0]            # the staves' angles in the upper half (the turn makes the lower half)
JAW_R = [0.0, 18.0, 36.0, 54.0, 72.0, 90.0]          # the rim from the mouth's corner (0) to the lip's tip (90)
JAW_L = [90.0, 108.0, 126.0, 144.0, 162.0, 180.0]

prisms, membranes, limbs = [], [], []
gnash = {"dir": "radial", "amp": 0.9, "waves": 0.35, "pow": 1.2}
breathe = {"dir": "radial", "amp": 0.6, "waves": 0.35}
keel = K.grown("Keel", None, [[0, 0, -1.6], [0, 0, ZH], [0, 0, -18.0], [0, 0, -30.0], [0, 0, ZE + 1.0]], girth=(1.4, 0.8),
               design="core", step=2.4, sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
limbs.append(keel)
for k in range(N):
    off = 180.0 * k
    corner = rim(off * deg)
    pivot = K.grown(f"Pivot{k}", "Keel", [K.polar(0.4, off * deg, ZH), K.polar(0.5 * math.hypot(corner[0], corner[1]), off * deg, ZH), corner],
                    girth=(0.9, 0.9), design="rib", section=2, step=2.0, sway=gnash)
    jr = K.grown(f"JawR{k}", f"Pivot{k}", [rim((a + off) * deg) for a in JAW_R], girth=(1.5, 1.3), design="rib", section=2, step=1.8, sway=gnash)
    jl = K.grown(f"JawL{k}", f"JawR{k}", [rim((a + off) * deg) for a in JAW_L], girth=(1.3, 1.5), design="rib", section=2, step=1.8, sway=gnash)
    limbs += [pivot, jr, jl]
    for j, a in enumerate(UPPER):
        parent = f"JawR{k}" if a <= 90.0 else f"JawL{k}"
        crown = a == 90.0
        st = K.grown(f"Stave{j}_{k}", parent, stave_path((a + off) * deg), girth=(1.1, 0.6) if crown else (0.6, 0.35),
                     design="rib" if crown else "vein", section=2, step=2.6 if crown else 2.8, sway=dict(breathe, phase=0.3 * j))
        limbs.append(st)
        shares = (0.42, 0.57, 0.72, 0.88) if crown else ((0.5, 0.78) if j in (1, 2) else (0.6,))
        for i, t in enumerate(shares):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Plate{j}_{k}_{i}", "spindle": st["name"], "kind": "health", "at": at,
                           "size": [0.6, 2.6, 3.8] if crown else [0.6, 2.4, 3.4], "axis": axis})
# the hide: skin between neighbouring staves all the way round, so the ball is closed behind its rims
ring = sorted(((a + 180.0 * k) % 360.0, f"Stave{j}_{k}") for k in range(N) for j, a in enumerate(UPPER))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Hide{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})
# the glint: a small bright ring on the flank above the hinge (the one cue that says FISH), the turn puts its twin below
for k in range(N):
    a = (54.0 + 180.0 * k) * deg
    st = K.find(limbs, f"Stave1_{k}")
    c = min((K.along(st, i / 40.0)[0] for i in range(41)), key=lambda q: abs(q[2] - (ZH - 6.0)))
    rr, zz = K.rz(c)
    pts = [K.polar(rr + 0.3, a + 2.6 / rr * math.sin(2 * math.pi * i / 8), zz + 2.6 * math.cos(2 * math.pi * i / 8)) for i in range(9)]
    pts[0] = c
    limbs.append(K.grown(f"Glint{k}", st["name"], pts, girth=(0.8, 0.8), design="rib", step=1.0, glow={"bright": [1.0, 1.0], "waves": 1.0},
                         sway=dict(breathe, amp=0.3)))

PART = member("AbyssAnglerGlobe", N, limbs, prisms, membranes,
              premise="The Lantern Maw's globe: a round woven ball that is mostly mouth, the Etherion burning in the throat between two horseshoe jaws.",
              feel="It hangs, breathing, and the maw is always open.", rear=-ZE - 2.0)
