"""Tardigrade: a plump water bear of the HyperSea, lumbering through the void on eight clawed stumps.

THE REAL ANIMAL (Eutardigrada, e.g. Hypsibius exemplaris, about 0.3 mm): a child draws a plump segmented sausage like
a gummy bear or a vacuum-cleaner bag, eight stubby legs in four pairs each ending in a bunch of curved claws, and a
round snout with a little tube mouth. It walks slowly: within a side the legs step in a metachronal wave from back to
front, the hind pair first, neighbours a fixed lag apart, like an insect's gait scaled down (Nirody et al. 2021,
PNAS 118, "Tardigrades exhibit robust interlimb coordination across walking speeds and terrains"; cited from memory).
Each eutardigrade leg carries two double claws (a primary and a secondary branch each). The cuticle is folded in
annular creases between the trunk segments, and the body flexes at them as it walks. Inside the head two calcified
stylets run back from the buccal tube to the pharynx.
THE HYPERSEA'S: no up, so with N = 2 the legs are two rows of four down the two sides (a dorsal view, from both faces).
The trunk is a barrel of four fat segments woven as hoops with membranes: narrow crease hoops between fat bulge hoops,
so the folds read as creases. The crystal sits in the head; a rounded cap leads a little ahead (the lead) with the
tube mouth on the axis and two stylet lines running back inside it. Each stump (lobopod) is a short thick ribbed cone
tipped with two double claws (hooked limbs with one barb each: true science). The hind pair points backward, as on
the real animal. A short spine on the axis behind carries the sting.
Motion: stumps step in a wave from the hind pair forward (phase lag 1.2 rad a pair, rear first), claws flex a quarter
cycle after their stump, the trunk flexes at its creases (staves sway with a slow travelling wave), the spine swings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LEAD = 6.5
# the trunk's outline, crease and bulge rings from the neck back: (radius, z, is_crease)
FAT = 1.15
RINGS = [(r * FAT, z, c) for r, z, c in [(7.0, -1.5, True), (8.6, -6.0, False), (7.4, -10.5, True), (9.0, -15.0, False), (7.6, -19.5, True),
         (8.8, -24.0, False), (7.0, -28.5, True), (7.2, -32.5, False), (3.0, -36.0, True)]]
BULGES = [i for i, r in enumerate(RINGS) if not r[2]]
LEAN = math.radians(18.0)
CLAW = 1.35
CAPS = [(3.6, LEAD - 1.6), (6.6, LEAD - 3.0), (8.4 * FAT / 1.25, 1.0)]   # the rounded head cap ahead of the neck
SEG = 7          # points round a half hoop

core = K.grown("Core", None, [[0, 0, 3.0], [0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -34.0]], girth=(1.0, 0.5),
               design="rib", section=2, step=3.0, sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.6})
spine = K.grown("Spine", "Core", [[0, 0, -34.0], [0, 0, -39.0], [0, 0, -44.0], [0, 0, -49.5]], girth=(0.6, 0.18), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5})
snout = K.grown("Snout", "Core", [[0, 0, 3.0], [0, 0, 4.6], [0, 0, 6.0], [0, 0, LEAD + 1.2]], girth=(1.3, 1.0), design="shell",
                strands=6, step=0.8, sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    wave = {"dir": "radial", "amp": 0.6, "waves": 1.2, "phase": 0.0}
    # the stave: the body's side outline from the cap to the tail, every ring sits on it
    pts = [P(0.0001, LEAD - 1.2)] + [P(r, z) for r, z in CAPS] + [P(r, z) for r, z, _ in RINGS]
    stave = K.grown(f"Stave{k}", "Snout", pts, girth=(0.5, 0.3), design="rib", section=2, step=2.4, sway=wave)
    limbs.append(stave)
    # the cap: a half hoop round the head ahead of the neck
    for i, (r, z) in enumerate(CAPS + [(r, z) for r, z, _ in RINGS]):
        crease = i >= len(CAPS) and RINGS[i - len(CAPS)][2]
        j = i - len(CAPS)
        name = f"Cap{k}{i}" if j < 0 else (f"Crease{k}{j}" if crease else f"Hoop{k}{j}")
        ring = [K.polar(r, a + math.pi * s / (SEG - 1), z) for s in range(SEG)]
        limbs.append(K.grown(name, f"Stave{k}", ring, girth=(0.35 if crease else 0.5, 0.35 if crease else 0.5), design="vein",
                             step=2.6, sway=dict(wave, phase=0.4 * i)))
    names = [f"Cap{k}{i}" for i in range(len(CAPS))] + [(f"Crease{k}{j}" if RINGS[j][2] else f"Hoop{k}{j}") for j in range(len(RINGS))]
    for i in range(len(names) - 1):
        membranes.append({"name": f"Skin{k}{i}", "a": names[i], "b": names[i + 1], "across": 2})
    # four stumps a side, each a short ribbed cone with two double claws; alternate pairs lean off the side plane,
    # one to each face, so the rows read from every side (a real tardigrade's legs are ventrolateral)
    for j, bi in enumerate(BULGES):
        r0, z0, _ = RINGS[bi]
        al = a + LEAN * (1 if j % 2 == 0 else -1)
        S = lambda r, z, al=al: K.polar(r, al, z)
        step = {"dir": [0, 0, 1], "amp": 1.4, "waves": 0.4, "phase": 1.2 * (3 - j)}
        if j < 3:
            path = [S(r0 - 0.4, z0), S(r0 + 2.2, z0 - 0.5), S(r0 + 4.4, z0 - 1.4), S(r0 + 6.2, z0 - 2.6)]
        else:
            path = [S(r0 - 0.4, z0), S(r0 + 1.4, z0 - 2.4), S(r0 + 2.6, z0 - 5.0), S(r0 + 3.0, z0 - 7.6)]
        hoop = f"Hoop{k}{bi}" if (al - a) >= 0 else f"Hoop{1 - k}{bi}"
        stump = K.grown(f"Stump{k}{j}", hoop, path, girth=(4.0, 1.8), design="shell", strands=6, step=1.6, sway=step)
        limbs.append(stump)
        tip = path[-1]
        rt, zt = K.rz(tip)
        d = (1.0, -0.35) if j < 3 else (0.3, -1.0)
        n = math.hypot(*d)
        d = (d[0] / n, d[1] / n)
        u = (math.cos(al), math.sin(al))                 # out, in the stump's plane
        t = (-math.sin(al), math.cos(al))                # round the axis
        for c, side in enumerate((1.0, -1.0)):
            def q(f, off, hook, side=side):
                # f along the stump, off spread round the axis, hook curls the point back toward the tail
                r = rt + d[0] * f - d[1] * hook
                z = zt + d[1] * f + d[0] * hook
                return [round(r * u[0] + off * side * t[0], 6), round(r * u[1] + off * side * t[1], 6), round(z, 6)]
            claw = K.grown(f"Claw{k}{j}{c}", f"Stump{k}{j}", [q(0, 0, 0), q(1.8, 1.2 * CLAW, 0.6), q(3.6 * CLAW, 2.2 * CLAW, 0.4),
                                                               q(5.0 * CLAW, 2.6 * CLAW, -0.8), q(5.2 * CLAW, 2.4 * CLAW, -2.2 * CLAW)],
                           girth=(0.5, 0.12), design="vein", step=1.2,
                           barbs={"count": 1, "length": [2.6, 2.6], "angle": 50.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05},
                           sway=dict(step, dir="tangent", amp=0.5, phase=step["phase"] + 1.57))
            limbs.append(claw)
        at, axis = K.along(stump, 0.55)
        prisms.append({"name": f"StumpPlate{k}{j}", "spindle": stump["name"], "kind": "health", "at": at, "size": [0.8, 1.4, 2.4], "axis": axis})
    # the stylets: two lines inside the cap from the mouth back to the pharynx
    limbs.append(K.grown(f"Stylet{k}", "Snout", [[0, 0, LEAD - 1.5], P(0.8, LEAD - 3.0), P(1.6, LEAD - 5.0), P(2.0, LEAD - 7.0)],
                         girth=(0.2, 0.08), design="vein", sway={"dir": "radial", "amp": 0.2, "waves": 0.3}))
for i, z in enumerate((-14.0, -21.5, -29.0)):
    prisms.append({"name": f"Gut{i}", "spindle": "Core", "kind": "health", "at": [0, 0, z], "size": [1.2, 1.2, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Spine", "kind": "danger", "role": "stinger", "at": [0, 0, -47.0],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Tardigrade's own anatomy for each element, on the one body above ----
FRAME = [n for n in (l["name"] for l in limbs) if n.startswith(("Stave", "Cap", "Crease", "Hoop", "Stylet"))]


def _tip(name, t=1.0):
    return K.along(K.find(limbs, name), t)[0]


def _out(name, prefix, k, t, d, L, girth, design, sway, bend=(0.0, 0.0, 0.0), **own):
    """A limb the form grows from `name` at share t: L long along d = (out from the axis, along z, round the axis),
    bending by `bend` (the same three) at its far end."""
    p0 = _tip(name, t)
    a = math.atan2(p0[1], p0[0])
    u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    n = math.sqrt(sum(v * v for v in d))
    dr, dz, dt = (v / n for v in d)
    pts = [p0]
    for f in (0.3, 0.65, 1.0):
        r, z, t2 = dr * L * f + bend[0] * f * f, dz * L * f + bend[1] * f * f, dt * L * f + bend[2] * f * f
        pts.append([round(p0[0] + r * u[0] + t2 * w[0], 6), round(p0[1] + r * u[1] + t2 * w[1], 6), round(p0[2] + z, 6)])
    return K.grown(f"{prefix}{k}", name, pts, girth=girth, design=design, sway=sway, **own)


def scamper():
    """TIME, the scamper: glee. A long ribbon streams off the outer claw of the first and last stumps, flung out
    sideways and forward, so it trails light as it hurries. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k in range(N):
        rib = {"dir": "tangent", "amp": 3.5, "waves": 1.6, "pow": 1.3, "phase": 0.7 * k}
        add.append(_out(f"Claw{k}00", "StreamF", k, 1.0, (1.0, 0.25, 0.0), 22.0, (0.25, 0.03), "whip", rib, bend=(0.0, -6.0, 0.0)))
        add.append(_out(f"Claw{k}30", "StreamH", k, 1.0, (1.0, 0.1, 0.0), 20.0, (0.25, 0.03), "whip", dict(rib, phase=1.6 + 0.7 * k), bend=(0.0, -2.0, 0.0)))
    return {"feeling": "the scamper: glee. Ribbons stream off its stumps as it hurries.", "add": add}


def scythe():
    """CHARGE, the scythe-claw: beautiful and dangerous. The first stump's primary claw is drawn out into one great
    hooked scythe held forward (a Milnesium's long claw pushed to bonkers), and the fat bulge hoops grow thorns.
    Every prism is danger (the game's law)."""
    add, change = [], {}
    for k in range(N):
        add.append(_out(f"Stump{k}0", "Scythe", k, 1.0, (0.75, 0.9, 0.0), 22.0, (1.6, 0.12), "spar",
                        {"dir": "tangent", "amp": 0.6, "waves": 0.3}, bend=(5.0, -16.0, 0.0), barbs=False, step=1.4))
        for j in BULGES:
            change[f"Hoop{k}{j}"] = {"barbs": {"count": 5, "length": [2.4, 2.4], "angle": 85.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05}}
    for n in FRAME + ["Core", "Snout", "Spine"]:
        change.setdefault(n, {"barbs": False})
    for k in range(N):
        for j in range(4):
            change[f"Stump{k}{j}"] = {"barbs": False}
    return {"feeling": "the scythe-claw: beautiful and dangerous. One great hooked claw.", "add": add, "change": change}


def tun():
    """MASS, the tun: heavy, calm, old. In its cryptobiotic tun a tardigrade can wait out decades; here the stumps of
    each side are braced in pairs by thick struts, and a broad cuticle plate stands off each
    middle stump. Its stumps are coarser rings (the weight of it)."""
    add, membranes_, change = [], [], {}
    for k in range(N):
        for j in (0, 2):
            p = _tip(f"Stump{k}{j}", 0.75)
            q = _tip(f"Stump{k}{j + 1}", 0.75)
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Brace{k}{j}", f"Stump{k}{j}", [p, mid, q], girth=(0.6, 0.4), design="rib", step=3.0, strands=1)
            strut["to_limb"] = f"Stump{k}{j + 1}"
            add.append(strut)
        add.append(_out(f"Stump{k}1", "PlateA", k, 0.9, (1.0, 0.6, 0.0), 10.0, (0.9, 0.4), "rib", {"dir": "radial", "amp": 0.3, "waves": 0.3}, step=2.0, strands=1))
        add.append(_out(f"Stump{k}1", "PlateB", k, 0.9, (1.0, -0.9, 0.0), 10.0, (0.9, 0.4), "rib", {"dir": "radial", "amp": 0.3, "waves": 0.3}, step=2.0, strands=1))
        membranes_.append({"name": f"Plate{k}", "a": f"PlateA{k}", "b": f"PlateB{k}", "across": 4})
        for j in range(4):
            change[f"Stump{k}{j}"] = {"step": 2.6, "strands": 3}
            for c in range(2):
                change[f"Claw{k}{j}{c}"] = {"step": 2.0, "strands": 1}
    for n in FRAME:
        change[n] = {"step": 5.0, "strands": 1}
    change["Snout"] = {"step": 1.6, "strands": 3}
    return {"feeling": "the tun: heavy, calm, old. Its stumps braced, it can wait for ever.", "add": add,
            "membranes": membranes_, "change": change}


def exuvia():
    """SPACE, the shed cuticle: vast, thin, lonely. A tardigrade moults whole and leaves its empty skin behind; here
    long fine threads drift out from the claws of the middle stumps, far apart, like a cuticle let go."""
    add = []
    for k in range(N):
        line = {"dir": "tangent", "amp": 3.5, "waves": 1.3, "pow": 1.2, "phase": 0.9 + k}
        add.append(_out(f"Claw{k}11", "Drift", k, 1.0, (1.0, 0.3, 0.6), 22.0, (0.14, 0.02), "vein", line, bend=(0.0, -4.0, 0.0)))
        add.append(_out(f"Claw{k}20", "Thread", k, 1.0, (1.0, -0.1, -0.6), 20.0, (0.14, 0.02), "vein", dict(line, phase=2.0 + k), bend=(0.0, -3.0, 0.0)))
    return {"feeling": "the shed cuticle: vast and thin, threads let go like a moulted skin.", "add": add}


SPEC = {
    "species": "Tardigrade",
    "premise": "A water bear grown round its Etherion: a plump creased barrel on eight clawed stumps, a round snout with "
               "a tube mouth. It is for the comic menace of something slow, soft and indestructible coming for you.",
    "role": "herbivore",
    "symmetry": N,
    "lead": LEAD + 1.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "eutardigrades (Hypsibius exemplaris; Ramazzottius varieornatus)",
              "kept": ["a plump barrel of four segments with creases", "eight stumpy legs in four pairs, the hind pair backward",
                       "two double claws on each leg", "a round head with a tube mouth and two stylets",
                       "a slow metachronal walk, back to front"],
              "changed": ["no up: the legs are two rows down the two sides", "a short tail spine carries the sting"],
              "vessel": "no hull is a tardigrade"},
    "spindles": [core, snout] + limbs + [spine],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": scamper(), "Charge": scythe(), "Mass": tun(), "Space": exuvia()},
    "possession": {"top_speed": 18.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.5,
                   "feel": "It lumbers: slow and soft, eight stumps stepping in a wave. Unstoppable."},
}
