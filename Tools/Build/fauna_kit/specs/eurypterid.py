"""Eurypterid: a sea scorpion of the HyperSea, rowing on two oars, pincers reaching ahead, its sting held high.

THE REAL ANIMAL (Eurypterida, e.g. Eurypterus remipes; Pterygotus for the big pincers; Silurian seas): a child draws
a SCORPION: a rounded head shield, two big pincers reaching forward, a broad body of armour bands tapering to a
narrow ringed tail with a spike on the end, plus the sea scorpion's own two big swimming paddles. Motion (from
memory, not looked up): the sixth pair of prosomal limbs are broad paddles that row in step like oars, or beat as
underwater wings in subaqueous flight (Selden 1981, Trans. R. Soc. Edinburgh; Plotnick 1985, Palaeontology); the
walking limbs step in a metachronal wave; the metasoma and telson flex up and down as a rudder; the chelicerae
(the pincers) open and shut.
THE HYPERSEA'S: no up, so with N = 2 the body is flat and the two sides are its two rows: a dorsal view seen from both
faces. A rounded woven shield (the prosoma) round the crystal; two pincer arms out of it reaching ahead (the lead),
each a claw of two toothed fingers; three walking limbs a side, spined and splayed; one broad oar a side, a blade
woven between a leading spar and a trailing edge, held out and back; seven overlapping tergite bands (each rear edge
a flared hoop, membranes between) tapering into five round tail rings and the telson, a long spike on the axis:
the sting is literally the sting.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = math.pi / 180.0
SHIELD_TIP = 6.0
# the shield's outline from its front back to its rear edge: (half-width, z)
SHIELD = [(4.6, 5.0), (7.6, 2.6), (9.2, -1.0), (9.8, -5.0), (9.6, -9.0)]
# the tergites' rear edges (half-width, z), then the five tail rings
TERGITES = [(10.4, -12.5), (11.2, -16.0), (11.4, -19.5), (10.8, -23.0), (9.6, -26.5), (8.0, -30.0), (6.0, -33.5)]
TAIL = [(3.0, -38.5), (2.8, -43.5), (2.6, -48.5), (2.4, -53.5), (2.2, -58.5)]
TAIL_END = -58.5
STING_BACK = -76.0
FLAT_SHIELD, FLAT_BODY, FLAT_TAIL = 0.45, 0.55, 0.9     # thickness off the body's plane, as a share of the half-width
SEG = 5                                                  # points round a half hoop
LIP = 0.9                                                # each band's rear edge stands proud of the outline
# the walking limbs: root z, sweep (deg; negative is forward), reach
LEAN = 26.0 * math.pi / 180.0
STRIDERS = [(-6.0, -30.0, 24.0), (-7.5, -8.0, 26.0), (-9.0, 16.0, 26.0)]
CLAW_Z = 5.0       # where the pincer's palm ends and its fingers begin
LEAD = 19.0

core = K.grown("Core", None, [[0, 0, 3.0], [0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, TAIL_END]], girth=(1.2, 0.5),
               design="rib", section=2, step=6.0, sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.6})
rostrum = K.grown("Rostrum", "Core", [[0, 0, 3.0], [0, 0, 4.2], [0, 0, 5.2], [0, 0, SHIELD_TIP + 0.4]], girth=(1.0, 0.8), design="shell",
                  strands=5, step=1.2, sway={"dir": [1, 0, 0], "amp": 0.2, "waves": 0.3})
telson = K.grown("Telson", "Core", [[0, 0, TAIL_END], [0, 0, -63.0], [0, 0, -69.0], [0, 0, STING_BACK]], girth=(2.4, 0.3),
                 design="shell", strands=4, step=1.4, sway={"dir": [1, 0, 0], "amp": 2.6, "waves": 0.4, "pow": 1.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    u = (math.cos(a), math.sin(a))                  # out along the body's plane
    w = (-math.sin(a), math.cos(a))                 # off the plane

    def hoop(r, z, flat, u=u, w=w):
        return [[round(r * math.cos(math.pi * s / (SEG - 1)) * u[0] + flat * r * math.sin(math.pi * s / (SEG - 1)) * w[0], 6),
                 round(r * math.cos(math.pi * s / (SEG - 1)) * u[1] + flat * r * math.sin(math.pi * s / (SEG - 1)) * w[1], 6),
                 round(z, 6)] for s in range(SEG)]

    flex = {"dir": [1, 0, 0], "amp": 0.5, "waves": 0.5, "phase": 0.0}
    pts = [P(0.0001, SHIELD_TIP)] + [P(r, z) for r, z in SHIELD] + [P(r, z) for r, z in TERGITES] + [P(r, z) for r, z in TAIL]
    limbs.append(K.grown(f"Stave{k}", "Rostrum", pts, girth=(0.5, 0.3), design="rib", section=2, step=4.5, sway=flex))
    names = []
    for i, (r, z) in enumerate(SHIELD[0::2]):           # three hoops weave the shield; the stave draws its full outline
        names.append(f"Shield{k}{i}")
        limbs.append(K.grown(names[-1], f"Stave{k}", hoop(r, z, FLAT_SHIELD), girth=(0.45, 0.45), design="vein", step=4.6,
                             sway=dict(flex, phase=0.2 * i)))
    for i, (r, z) in enumerate(TERGITES):
        names.append(f"Tergite{k}{i}")
        limbs.append(K.grown(names[-1], f"Stave{k}", hoop(r + LIP, z, FLAT_BODY), girth=(0.6, 0.6), design="vein", step=4.6,
                             sway=dict(flex, phase=1.0 + 0.3 * i)))
    for i, (r, z) in enumerate(TAIL):
        names.append(f"Ring{k}{i}")
        limbs.append(K.grown(names[-1], f"Stave{k}", hoop(r + 0.4, z, FLAT_TAIL), girth=(0.5, 0.5), design="vein", step=3.0,
                             sway=dict(flex, amp=1.2 + 0.4 * i, phase=3.0 + 0.4 * i)))
    for i in range(len(names) - 1):
        if names[i].startswith("Ring") and int(names[i][-1]) % 2 == 1:
            continue        # the tail's skin is woven on alternate rings, so its five segments read as bands
        membranes.append({"name": f"Skin{k}{i}", "a": names[i], "b": names[i + 1], "across": 2})

    # the pincer: an arm out of the shield bending forward, a palm, two toothed fingers reaching ahead
    arm = K.grown(f"PincerArm{k}", "Core", [P(1.0, -5.0), P(6.0, -4.6), P(9.5, -1.8), P(11.0, 1.5), P(11.0, CLAW_Z)],
                  girth=(1.6, 0.9), design="spar", step=2.0, sway={"dir": [0, 0, 1], "amp": 0.6, "waves": 0.3})
    pinch = {"dir": [0, 0, 1], "amp": 0.4, "waves": 0.3}
    palm_out = K.grown(f"PalmOut{k}", f"PincerArm{k}", [P(11.0, CLAW_Z), P(12.8, CLAW_Z + 2.0), P(13.2, CLAW_Z + 4.6), P(12.6, CLAW_Z + 7.0)],
                       girth=(1.0, 0.6), design="rib", sway=pinch)
    palm_in = K.grown(f"PalmIn{k}", f"PincerArm{k}", [P(11.0, CLAW_Z), P(9.8, CLAW_Z + 1.8), P(9.5, CLAW_Z + 4.4), P(9.8, CLAW_Z + 6.6)],
                      girth=(1.0, 0.6), design="rib", sway=pinch)
    limbs += [arm, palm_out, palm_in]
    membranes.append({"name": f"Palm{k}", "a": f"PalmOut{k}", "b": f"PalmIn{k}", "across": 5})
    limbs.append(K.grown(f"Pincer{k}", f"PalmOut{k}", [P(12.6, CLAW_Z + 7.0), P(13.2, CLAW_Z + 10.0), P(12.4, CLAW_Z + 12.8), P(10.6, LEAD - 0.3)],
                         girth=(0.9, 0.18), design="spar", step=1.4,
                         barbs={"count": 4, "length": [1.8, 0.8], "angle": 80.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05},
                         sway={"dir": "radial", "amp": 1.6, "waves": 0.3, "pow": 1.5}))
    limbs.append(K.grown(f"Prong{k}", f"PalmIn{k}", [P(9.8, CLAW_Z + 6.6), P(9.0, CLAW_Z + 9.4), P(9.0, CLAW_Z + 12.2), P(10.0, LEAD - 0.6)],
                         girth=(0.8, 0.18), design="spar",
                         barbs={"count": 3, "length": [1.6, 0.8], "angle": 80.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05},
                         sway={"dir": "radial", "amp": 0.3, "waves": 0.3}))
    at, axis = K.along(arm, 0.22)
    prisms.append({"name": f"PincerPlate{k}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 2.4], "axis": axis})

    # three walking limbs, spined, kinked once at a knee, stepping in a wave back to front
    for j, (zr, th, ln) in enumerate(STRIDERS):
        c, sn = math.cos(th * deg), math.sin(th * deg)
        al = a + LEAN * (1 if j % 2 == 0 else -1)          # alternate limbs lean off the plane, one to each face
        R = lambda d, off, zc=zr, c=c, sn=sn, al=al: K.polar(d * c + off * sn, al, zc - d * sn + off * c)
        step = {"dir": [0, 0, 1], "amp": 1.4, "waves": 0.4, "phase": 1.2 * (2 - j)}
        strider = K.grown(f"Strider{k}{j}", "Core", [P(1.0, zr), R(ln * 0.3, 0.8), R(ln * 0.55, 2.4), R(ln * 0.8, 0.0), R(ln, -4.6)],
                          girth=(1.5, 0.4), design="spar", section=2, step=3.6,
                          barbs={"count": 3, "length": [2.6, 1.2], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05}, sway=step)
        limbs.append(strider)
        if j == 0:
            continue        # the front strider carries none: its prism is the paddle's second (every prism behind z -1.78)
        at, axis = K.along(strider, (0.2, 0.4, 0.55)[j])
        prisms.append({"name": f"StriderPlate{k}{j}", "spindle": strider["name"], "kind": "health", "at": at, "size": [0.6, 1.2, 2.6], "axis": axis})

    # the paddle: a broad oar, a blade woven between a leading spar and a trailing edge, held out and back
    row = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.3, "pow": 1.3, "phase": 0.0}
    paddle = K.grown(f"Paddle{k}", "Core", [P(1.0, -10.0), P(8.0, -11.0), P(15.0, -14.0), P(21.0, -19.0), P(25.0, -24.0)],
                     girth=(1.1, 0.4), design="spar", step=2.0, sway=row)
    trail = K.grown(f"PaddleTrail{k}", f"Paddle{k}", [P(8.0, -11.2), P(10.0, -15.0), P(14.0, -21.5), P(20.0, -27.5), P(25.0, -24.2)],
                    girth=(0.5, 0.25), design="vein", step=3.0, sway=dict(row, phase=0.6))
    limbs += [paddle, trail]
    membranes.append({"name": f"Blade{k}", "a": f"Paddle{k}", "b": f"PaddleTrail{k}", "across": 6})
    for i, t in enumerate((0.88, 0.6)):
        at, axis = K.along(paddle, t)
        prisms.append({"name": f"PaddlePlate{k}{i}", "spindle": paddle["name"], "kind": "health", "at": at, "size": [0.6, 1.6, 3.0], "axis": axis})

prisms.append({"name": "Sting", "spindle": "Telson", "kind": "danger", "role": "stinger", "at": [0, 0, STING_BACK + 2.5],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Eurypterid's own anatomy for each element, on the one body above ----
FRAME = [n for n in (l["name"] for l in limbs) if n.startswith(("Stave", "Shield", "Tergite", "Ring"))]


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


def regatta():
    """TIME, the regatta: glee. A long ribbon streams off each oar's tip, flung out and back, and another off each
    front strider, so it rows trailing light. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k in range(N):
        rib = {"dir": [0, 0, 1], "amp": 4.0, "waves": 1.6, "pow": 1.3, "phase": 0.0}
        add.append(_out(f"Paddle{k}", "StreamOar", k, 1.0, (1.0, -0.2, 0.0), 24.0, (0.3, 0.03), "whip", rib, bend=(0.0, -6.0, 0.0)))
        add.append(_out(f"Strider{k}0", "StreamFore", k, 1.0, (1.0, 0.3, 0.0), 18.0, (0.25, 0.03), "whip", dict(rib, phase=1.2), bend=(0.0, -5.0, 0.0)))
    return {"feeling": "the regatta: glee. Ribbons stream off its oars as it rows.", "add": add}


def mixopterus():
    """CHARGE, the raptor: beautiful and dangerous. Mixopterus kiaeri's front walking limbs carried long paired spines
    that made a catching basket (true science, from memory); here each front strider grows one great spine flung out
    and forward, and the striders and fingers bristle. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k in range(N):
        add.append(_out(f"Strider{k}0", "Spine", k, 0.7, (1.0, 0.45, 0.0), 30.0, (1.6, 0.12), "spar",
                        {"dir": [0, 0, 1], "amp": 0.8, "waves": 0.3}, bend=(0.0, -4.0, 0.0),
                        barbs={"count": 6, "length": [3.0, 1.0], "angle": 70.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05}, step=1.6))
        add.append(_out(f"Strider{k}1", "Spur", k, 0.75, (1.0, -0.5, 0.0), 20.0, (1.2, 0.1), "spar",
                        {"dir": [0, 0, 1], "amp": 0.6, "waves": 0.3}, barbs=False, step=1.8))
        for j in range(3):
            change[f"Strider{k}{j}"] = {"barbs": {"count": 4, "length": [3.4, 1.6], "angle": 55.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05}}
    for n in FRAME + ["Core", "Rostrum", "Telson"] + [f"{x}{k}" for x in ("PincerArm", "PalmOut", "PalmIn", "Paddle", "PaddleTrail") for k in range(N)]:
        change.setdefault(n, {"barbs": False})
    return {"feeling": "the raptor: beautiful and dangerous. A basket of great spines.", "add": add, "change": change}


def trilobite_age():
    """MASS, the old armour: heavy, calm, old. The walking limbs of each side are braced by thick struts, and a broad
    fan of cuticle stands off each oar's root like a gill plate; the striders are coarser rings."""
    add, membranes_, change = [], [], {}
    for k in range(N):
        for j in (1,):
            p = _tip(f"Strider{k}{j}", 0.7)
            q = _tip(f"Strider{k}{j + 1}", 0.7)
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Brace{k}{j}", f"Strider{k}{j}", [p, mid, q], girth=(0.7, 0.5), design="rib", step=5.0, strands=1)
            strut["to_limb"] = f"Strider{k}{j + 1}"
            add.append(strut)
        add.append(_out(f"Paddle{k}", "FanA", k, 0.45, (1.0, 0.7, 0.0), 18.0, (1.0, 0.4), "rib", {"dir": [0, 0, 1], "amp": 0.3, "waves": 0.3}, step=2.0, strands=1))
        add.append(_out(f"Paddle{k}", "FanB", k, 0.45, (1.0, -0.15, 0.0), 18.0, (1.0, 0.4), "rib", {"dir": [0, 0, 1], "amp": 0.3, "waves": 0.3}, step=2.0, strands=1))
        membranes_.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
        for j in range(3):
            change[f"Strider{k}{j}"] = {"step": 4.4, "strands": 1}
    for n in FRAME:
        change[n] = {"step": 6.0, "strands": 1}
    for n in ("Core", "Telson"):
        change[n] = {"step": 3.0}
    change["Rostrum"] = {"step": 2.0, "strands": 3}
    for k in range(N):
        for x, st in (("PincerArm", 3.0), ("PalmOut", 2.4), ("PalmIn", 2.4), ("Pincer", 3.0), ("Prong", 3.0), ("Paddle", 3.0), ("PaddleTrail", 4.0)):
            change[f"{x}{k}"] = {"step": st, "strands": 2}
    return {"feeling": "the old armour: heavy, calm, old. Braced limbs, a fan of plate.", "add": add,
            "membranes": membranes_, "change": change}


def drift():
    """SPACE, the drift: vast, thin, lonely. A narrow veil hangs far out from each oar tip, like a moulted exuvia let go
    in the current (eurypterids moulted whole, and most fossils are moults), and a fine thread drifts from each hind
    strider, far apart."""
    add, membranes_ = [], []
    for k in range(N):
        line = {"dir": "tangent", "amp": 3.5, "waves": 1.3, "pow": 1.2, "phase": 0.9 + k}
        add.append(_out(f"Paddle{k}", "Drift", k, 1.0, (1.0, 0.35, 0.0), 28.0, (0.16, 0.03), "vein", line, bend=(0.0, -6.0, 0.0)))
        add.append(_out(f"PaddleTrail{k}", "DriftB", k, 0.97, (1.0, -0.15, 0.0), 28.0, (0.16, 0.03), "vein", dict(line, phase=1.3 + k), bend=(0.0, -4.0, 0.0)))
        membranes_.append({"name": f"Veil{k}", "a": f"Drift{k}", "b": f"DriftB{k}", "across": 4})
        add.append(_out(f"Strider{k}2", "Thread", k, 1.0, (1.0, 0.5, -0.5), 20.0, (0.14, 0.02), "vein", dict(line, phase=2.0 + k), bend=(0.0, -3.0, 0.0)))
    return {"feeling": "the drift: vast and thin, a veil let go like a moulted skin.", "add": add, "membranes": membranes_}



SPEC = {
    "species": "Eurypterid",
    "premise": "A sea scorpion grown round its Etherion: a rounded shield, two pincers reaching ahead, two oars and a "
               "banded body tapering to a ringed tail and a spike. It is for the old dread of the Silurian sea.",
    "role": "predator",
    "symmetry": N,
    "lead": LEAD,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "eurypterids (Eurypterus remipes; Pterygotus; Silurian to Permian seas)",
              "kept": ["a rounded prosomal shield", "two pincers reaching ahead", "three walking limbs a side",
                       "two broad swimming paddles that row in step", "seven tergites tapering to five tail rings and a telson spike"],
              "changed": ["no up: the body is flat and its two faces are the same", "the telson spike carries the sting"],
              "vessel": "no hull is a sea scorpion"},
    "spindles": [core, rostrum] + limbs + [telson],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": regatta(), "Charge": mixopterus(), "Mass": trilobite_age(), "Space": drift()},
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 6.0,
                   "feel": "It rows: two oars in step, pincers ahead, the tail steering like a rudder."},
}
