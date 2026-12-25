"""CuttlefishMantle: the middle band of the Lantern Cuttle's shield, the widest: a flat oval barrel of staves round a
keel, skinned, and down each side of it the fin skirt, a hem that ripples in a travelling wave.

THE REAL ANIMAL (Sepia officinalis): a broad, flattened oval mantle, a little over half as wide as it is long, with a
narrow fin running all the way down both sides; the fin swims by waves that travel along it, so a cuttlefish hovers and
creeps without its jet (fin waves: Kier 1989, Biol. Bull. 177:58 on the fin's musculature; the hovering by fin
undulation is from memory, not looked up). Inside lies the cuttlebone, the chambered float it trims with.
THE HYPERSEA'S (exaggerated): the shield is wider still (its width with the skirt is 0.9 of its length), and the skirt
is a frank ruffle, scalloped in and out of the shield's plane so it reads as a rippling hem from above, the side and
ahead. The hem lies in the icon plane (the member's x), the same plane as the arms' fan and the club tentacles.

This file also holds the ONE shape the three mantle bands are cut from (`band`): the shield's outline and the hem's
offset curve are one curve in the colony's frame, so the bands meet with no step and the skirt runs on unbroken.
"""
import math

from _env import K, member, staves, skin

N = 2
LM = 130.0          # the shield's length at scale 1, nose to neck (chosen)
WMAX = 40.0         # its widest half-width (chosen: exaggerated broad)
FIN = 17.0          # the skirt's width out from the shield's edge (chosen: wider than any real fin)
DEPTH = 0.38        # the shield's thickness over its width (flattened, as Sepia's is)
NOSE = 4.0          # how far the shield's nose stands ahead of u = 0
RUFFLE = (6.5, 2.8, 9)   # the hem's scallop: out of the plane, in and out within it, and how many scallops a side


def width(u):
    """The shield's half-width a share u of the way from nose (0) to neck (1): an oval that stays a neck wide behind."""
    e = 1.0 - ((u - 0.47) / 0.5) ** 2
    w = WMAX * math.sqrt(max(0.0, e))
    return max(w, 0.5 * WMAX) if u > 0.5 else w


def outline(n=60):
    """The shield's edge in the icon plane, nose to neck: [(x, z_global)], z = 0 at u = 0, falling backward."""
    pts = [(0.0, NOSE)]
    for i in range(1, n + 1):
        u = -0.03 + 1.03 * i / n
        pts.append((width(u), -LM * u))
    return pts


def hem(n=90):
    """The skirt's hem: the outline offset FIN outward, round the nose and down the side, narrowing to nothing at the
    neck. Each point is (x, y, z_global, s) with s the share along the hem; y is the ruffle out of the plane."""
    src = outline(n)
    out = []
    for i in range(len(src)):
        a = src[max(0, i - 1)]
        b = src[min(len(src) - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, tz) or 1.0
        nx, nz = tz / ln, -tx / ln         # outward normal (x out, z ahead at the nose)
        if nx < 0:
            nx, nz = -nx, -nz
        u = -src[i][1] / LM
        f = FIN * min(1.0, max(0.0, (0.93 - u) / 0.26)) ** 0.7
        out.append([src[i][0] + nx * f, 0.0, src[i][1] + nz * f, u])
    out.insert(0, [0.0, 0.0, NOSE + FIN, -0.05])      # the two hems meet on the axis ahead of the nose: one ring
    # the scallops, by share of arc length so they stay even round the nose
    arc = [0.0]
    for i in range(1, len(out)):
        arc.append(arc[-1] + math.hypot(out[i][0] - out[i - 1][0], out[i][2] - out[i - 1][2]))
    turns = RUFFLE[2]
    for i, p in enumerate(out):
        s = arc[i] / arc[-1]
        fade = min(1.0, 6 * s, max(0.0, (0.9 - p[3]) / 0.2))
        w = math.sin(2 * math.pi * turns * s)
        p[1] = RUFFLE[0] * w * fade
        p[0] += RUFFLE[1] * math.cos(2 * math.pi * turns * s) * fade
    return [(p[0], p[1], p[2], p[3]) for p in out]


HEM = hem()


def at_z(limb, z):
    """The point of a limb nearest to local depth z (never ahead of -4: prisms trail the crystal), and its direction."""
    z = min(z, -4.0)
    best = min((abs(K.along(limb, i / 40)[0][2] - z), i / 40) for i in range(41))
    return K.along(limb, best[1])


def band(name, a, b, crystal_u, plates, frills, nose=False, neck=False, prem="", rear_overhang=0.0, skirt_across=3):
    """One band of the shield from u = a to u = b; its crystal at u = crystal_u. Returns the member.
    plates: [(stave shape index, t)], frills: shares along this band's hem where its edge plates sit."""
    zc = -LM * crystal_u                        # the crystal, in the colony's mantle frame
    loc = lambda zg: zg - zc
    prisms, membranes = [], []
    zf = loc(NOSE if nose else -LM * a)
    zb = loc(-LM * b)
    keel = K.grown("Keel", None, [[0, 0, 0.0], [0, 0, 0.5 * zb], [0, 0, zb]], girth=(0.9, 0.7), design="core", step=4.5,
                   sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
    # the barrel: four stave shapes turned twice (x side, the two diagonals, the face), each an oval section's radius
    us = [a + (b - a) * i / 6 for i in range(7)]
    if nose:
        us = [-0.03, 0.0] + us[1:]

    def ring_r(u, ang):
        w = width(u)
        d = DEPTH * w
        return w * d / math.hypot(d * math.cos(ang), w * math.sin(ang)) if w > 0 else 0.0

    shapes = []
    for off, ang in ((-90.0, 0.0), (-45.0, math.radians(45.0)), (45.0, math.radians(135.0)), (0.0, math.radians(90.0))):
        pts = []
        if nose:
            pts.append((1.0, zf - 0.6))
            pts += [(max(1.2, ring_r(u, ang)), loc(-LM * u)) for u in us[1:]]
        else:
            pts.append((1.0, 0.0))
            pts.append((ring_r(a, ang) * 0.92, loc(-LM * a) - 1.0))
            pts += [(ring_r(u, ang), loc(-LM * u)) for u in us[1:]]
        shapes.append((off, pts, []))
    wall = staves(N, "Keel", shapes, [], design="vein", girth=(0.5, 0.3), step=4.0,
                  sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
    skin(N, shapes, membranes, across=2)
    for j, t in plates:
        for k in range(N):
            limb = K.find(wall, f"Stave{j}_{k}")
            at, axis = at_z(limb, t * zb)
            prisms.append({"name": f"Spot{j}_{k}_{int(t * 100)}", "spindle": limb["name"], "kind": "health", "at": at,
                           "size": [0.6, 3.0, 4.2], "axis": axis})
    # the skirt: the hem's stretch over this band, rooted on the side stave
    lo = -0.05 if nose else a - 0.02
    seg = [p for p in HEM if lo <= p[3] <= b + 1e-6]
    limbs = []
    for k, ang in enumerate(K.angles(N, phase=0.0)):
        c, s = math.cos(ang), math.sin(ang)
        side = K.find(wall, f"Stave0_{k}")
        root = K.along(side, 0.02 if nose else 0.12)[0]
        pts = [root] + [[round(p[0] * c - p[1] * s, 4), round(p[0] * s + p[1] * c, 4), round(loc(p[2]), 4)] for p in seg]
        h = K.grown(f"Hem{k}", side["name"], pts, girth=(0.5, 0.35), design="spar", strands=2, step=3.8, barbs=False,
                    sway={"dir": [0, 1, 0], "amp": 3.6, "waves": 1.4, "pow": 0.6, "phase": 0.0})
        limbs.append(h)
        membranes.append({"name": f"Skirt{k}", "a": side["name"], "b": h["name"], "across": skirt_across})
        for i, t in enumerate(frills):
            at, axis = at_z(h, t * zb)
            prisms.append({"name": f"Frill{k}_{i}", "spindle": h["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 3.6], "axis": axis})
    m = member(name, N, [keel] + wall + limbs, prisms, membranes, premise=prem,
               feel="It hovers, and the skirt ripples round it.", rear=-zb + rear_overhang)
    if not nose:
        m["nest"] = m["front"]          # its crystal sits exactly where the band ahead ends: one shield, no step
    return m


# the middle band: u 0.26 to 0.62, its crystal at its front
PART = band("CuttlefishMantle", 0.26, 0.62, 0.26, plates=[(0, 0.45), (0, 0.8), (1, 0.55), (2, 0.55), (3, 0.5)],
            frills=[0.2, 0.45, 0.7, 0.92],
            prem="The widest band of the Lantern Cuttle's shield, ringed by the rippling skirt that swims it.")
