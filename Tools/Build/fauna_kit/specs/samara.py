"""The Samara: a maple key that never lands, GROWN. Two long flat veined blades in a V on two fat seeds, spinning as it falls.

STEP 1 (/fauna-maker):
1. A child draws: two long veined wings, joined at two seeds, like a propeller.
2. It moves (BONKERS ON PURPOSE): it autorotates without end. Both costae sweep round the travel axis together
   (tangent sway, in step), as if the body turned about it; the fan veins bow the blades back (coning); the trailing
   edges flutter out of the blade's plane, most at the tips, a beat behind; the stalk swings under it.
3. No vessel hull is a maple key (Assets/_Models/Vessel Models: no samara, no seed).
4. With no up: a samara is already two-fold (Acer keys come in mirrored pairs), so N = 2 IS the animal. The paired
   nutlets become the crystal and a woven husk round it; the stalk (pedicel) goes on the axis behind.

THE REAL SEED (true science, Acer; Lentink et al. 2009, Science 324, "Leading-edge vortices elevate lift of
autorotating plant seeds"): each wing has a thick, nearly straight leading vein (the costa), a thin trailing edge
narrow at the neck by the nutlet and widest in the outer third, a rounded tip, and fine veins that leave the costa
and fan back across the membrane to the trailing edge; the two keys of a pair diverge in a V (Acer saccharum /
rubrum, 60-100 degrees) from two fat round nutlets, and each blade is pitched like a propeller's.

ROUND 3 (recognition first): the two blades lie FLAT in one plane through the travel axis (the plane seen from the
side), swept back SWEEP from straight across, so the side and three-quarter views show both full faces: a V of two
veined keys on two round seeds. A small PITCH twists each blade toward the tip (the ahead view is a propeller). The
blade is drawn in its own frame (s along the costa, w across the membrane). Outline: 0.43 from the Silkmoth (bar
0.522); flat with no twist it was 0.36-0.39 (Silkmoth / Pterosaur), a broader blade went nearer the moths.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402
import math  # noqa: E402

N = 2
SWEEP = 0.85          # the wing's sweep back from straight across (radians): the two keys make a shallow V, a moustache
WIDTH = 0.75           # the membrane's width, as a share of the drawn profile
BLADE = 42.0          # the costa's length, nutlet to tip
STALK = -40           # where the stalk (the pedicel) ends behind the seeds
PITCH = 0.30          # radians the trailing edge lags round the axis at the wing's outer end: a propeller's twist, kept small so the blade stays flat
NUT_C, NUT_R = (6.4, -2.2), (5.8, 4.6, 5.0)   # the nutlet: centre (r, z) and radii (along the wing, round, fore-aft)
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.2, 0.45), design="core")
stalk = K.grown("Stalk", "Core", [[0, 0, -15.0], [0, 0, -15.0 + (STALK + 15.0) * 0.35], [0, 0, -15.0 + (STALK + 15.0) * 0.7], [0, 0, STALK]], girth=(0.35, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 0.9, "pow": 1.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + PITCH * min(1.0, r / 40.0), z)         # the hind edge sits a little round the axis: the blade is pitched
    u, v = [math.cos(a), math.sin(a), 0.0], [-math.sin(a), math.cos(a), 0.0]
    W = lambda y, x, z, u=u, v=v: [round(u[c] * y + v[c] * x + (z if c == 2 else 0.0), 6) for c in range(3)]   # the wing's own frame: y out, x round, z along
    spin = {"dir": "tangent", "amp": 5.0, "waves": 0.35, "pow": 1.4}          # both wings sweep round the axis together
    # THE NUTLET: a fat round seed at the root of each wing, four meridian ribs from the inner pole to the outer, skins between
    (yc, zc), (ry, rx, rz) = NUT_C, NUT_R
    for m, psi in enumerate((90.0, 0.0, -90.0, 180.0)):
        cp, sp = math.cos(math.radians(psi)), math.sin(math.radians(psi))
        pts = []
        for s in (0.08, 0.3, 0.5, 0.7, 0.92):
            th = math.pi * s
            rad = math.sin(th)
            pts.append(W(yc - ry * math.cos(th), rx * rad * cp, zc + rz * rad * sp))
        limbs.append(K.grown(f"Nut{m}{k}", "Core", pts, girth=(0.55, 0.45), design="rib", step=1.4,
                             sway={"dir": "radial", "amp": 0.5, "waves": 0.3}))
    nut_f, nut_b = K.find(limbs, f"Nut0{k}"), K.find(limbs, f"Nut2{k}")
    for m in range(4):
        membranes.append({"name": f"Hull{m}{k}", "a": f"Nut{m}{k}", "b": f"Nut{(m + 1) % 4}{k}", "across": 3})
    # THE COSTA: the thick, straight leading vein from the nutlet to the tip, swept back
    root = K.rz(K.along(nut_f, 0.72)[0])
    d_r, d_z, n_r, n_z = math.cos(SWEEP), -math.sin(SWEEP), -math.sin(SWEEP), -math.cos(SWEEP)
    B = lambda s, w, root=root: (root[0] + s * d_r + w * n_r, root[1] + s * d_z + w * n_z)   # the blade's own frame: s along the costa, w back across the membrane
    costa = K.grown(f"Costa{k}", "Nut0%d" % k, [K.along(nut_f, 0.72)[0]] + [P(*B(s, -bow)) for s, bow in ((10.0, 0.3), (20.0, 0.45), (30.0, 0.35), (BLADE, -0.4))],
                    girth=(1.1, 0.35), design="spar", step=1.8, sway=spin)
    # THE TRAILING EDGE: thin, narrow at the neck by the nutlet, bulging wide in the outer third, round at the tip
    edge = K.grown(f"Edge{k}", "Nut2%d" % k, [K.along(nut_b, 0.72)[0]] + [Q(*B(s, w * WIDTH)) for s, w in ((5.0, 8.5), (12.0, 10.5), (20.0, 12.5), (28.0, 14.0),
                                                                                                (34.0, 13.6), (38.5, 11.0), (41.5, 7.0), (42.6, 3.2))] + [P(*B(BLADE, 0.4))],
                   girth=(0.4, 0.12), design="vein", step=1.6, sway={"dir": "normal", "amp": 3.5, "waves": 1.2, "pow": 2.2, "phase": 0.9})   # the trailing edge flutters out of the blade, most at the tip
    limbs += [costa, edge]
    membranes.append({"name": f"Blade{k}", "a": f"Costa{k}", "b": f"Edge{k}", "across": 7})
    # THE VEINS: they leave the costa and fan back and out across the membrane to the trailing edge, curving
    for i, (t0, t1) in enumerate(((0.02, 0.16), (0.12, 0.33), (0.25, 0.5), (0.4, 0.65), (0.55, 0.78), (0.7, 0.89))):
        p0, p3 = K.along(costa, t0)[0], K.along(edge, t1)[0]
        bow = lambda w, p0=p0, p3=p3: [p0[c] + (p3[c] - p0[c]) * w for c in range(3)]
        p1, p2 = bow(0.33), bow(0.68)
        out = [u[c] * 2.2 for c in range(3)]                                 # bowed toward the tip: the fan
        p1 = [p1[c] + out[c] * 0.8 for c in range(3)]
        p2 = [p2[c] + out[c] for c in range(3)]
        vein = K.grown(f"Fan{k}{i}", costa["name"], [p0, p1, p2, p3], girth=(0.36, 0.14), design="vein", step=2.0,
                       sway={"dir": "tangent", "amp": 1.2 + 0.4 * i, "waves": 0.4, "pow": 1.5, "phase": 0.3 + 0.15 * i})
        vein["to_limb"] = edge["name"]
        limbs.append(vein)
    for i, t in enumerate((0.94, 0.79, 0.64, 0.49, 0.34)):                    # outermost first: it starves from the tip in
        at, axis = K.along(costa, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": costa["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
prisms.append({"name": "Nut", "spindle": "Core", "kind": "health", "at": [0, 0, -9.0], "size": [1.2, 1.2, 3.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Stalk", "kind": "danger", "role": "stinger", "at": [0, 0, STALK - 3.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Samara's own anatomy for each element ----
# Nothing hangs from the Stalk (it carries the sting) and nothing reaches behind the sting's back end (z = STALK - 6).
wings = [(k, a, K.find(limbs, f"Costa{k}"), K.find(limbs, f"Edge{k}")) for k, a in enumerate(K.angles(N, phase=90.0))]
around = lambda p: math.atan2(p[1], p[0])                                  # a point's angle round the travel axis


def whirligig():
    """TIME, the whirligig: joy. From each wingtip a streamer spirals on round the axis the way the key turns, the
    path of its spin written in the water behind it."""
    add = []
    for k, a, costa, _edge in wings:
        tip = K.along(costa, 1.0)[0]
        r, z = K.rz(tip)
        b = around(tip)
        S = lambda dr, db, dz, b=b: K.polar(r + dr, b + db, z + dz)
        add.append(K.grown(f"Spiral{k}", costa["name"], [tip, S(4.0, -0.25, -1.0), S(8.0, -0.6, -2.0), S(10.0, -1.0, -2.6), S(10.5, -1.45, -3.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the whirligig: joy. It spins and its streamers write the spin.", "add": add}


def burr():
    """CHARGE, the burr: beautiful and dangerous. Each wingtip runs on into a long hooked blade, curved back toward the
    seed like a sickle, and the veins of the costa stand forward as thorns."""
    add, change = [], {}
    for k, a, costa, edge in wings:
        tip = K.along(costa, 1.0)[0]
        r, z = K.rz(tip)
        b = around(tip)
        S = lambda dr, db, dz, b=b: K.polar(r + dr, b + db, z + dz)
        add.append(K.grown(f"Sickle{k}", costa["name"], [tip, S(7.0, 0.05, 3.0), S(11.0, 0.1, 8.5), S(10.0, 0.14, 13.5), S(6.0, 0.16, 17.5)],
                           girth=(0.45, 0.05), design="spar", barbs=False, sway={"dir": "tangent", "amp": 2.0, "waves": 0.5}))
        change[costa["name"]] = {"barbs": {"count": 8, "length": [2.4, 4.0], "angle": 48.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.9, "from": 0.18, "to": 0.92}}
        change[edge["name"]] = {"barbs": {"count": 10, "length": [1.4, 0.6], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the burr: beautiful and dangerous. Sickle-tipped, thorned; it cuts as it turns.", "add": add, "change": change}


def seedstone():
    """MASS, the seed-stone: heavy, calm, old. Struts vault each blade from costa to edge like the ribs of a hull, and
    between the wings a broad husk fans out from the seed, a bract grown thick with age."""
    add, webs = [], []
    for k, a, costa, edge in wings:
        for i, t in enumerate((0.3, 0.55, 0.8)):
            p, q = K.along(costa, t)[0], K.along(edge, t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            mid[2] += 1.0
            rib = K.grown(f"Strut{k}{i}", costa["name"], [p, mid, q], girth=(0.34, 0.24), design="rib", step=2.0, sway={"dir": "normal", "amp": 0.6, "waves": 0.4})
            rib["to_limb"] = edge["name"]
            add.append(rib)
    for k, g in enumerate(K.angles(N, phase=0.0)):                         # in the gaps between the wings
        for side, d in (("A", 0.3), ("B", -0.3)):
            B = lambda r, z, g=g, d=d: K.polar(r, g + d * min(1.0, r / 8.0), z)
            add.append(K.grown(f"Bract{side}{k}", "Core", [[0, 0, -8.0], B(5.0, -9.5), B(11.0, -13.0), B(15.0, -18.5), B(16.0, -24.0)],
                               girth=(0.6, 0.18), design="spar", sway={"dir": "radial", "amp": 1.0, "waves": 0.5}))
        webs.append({"name": f"Husk{k}", "a": f"BractA{k}", "b": f"BractB{k}", "across": 5})
    return {"feeling": "the seed-stone: heavy, calm, old. Ribbed blades, a thick husk.", "add": add, "membranes": webs}


def drifter():
    """SPACE, the drifter: vast, thin, lonely. From the outer half of each trailing edge, gossamer threads float away
    outward, each on its own, with wide gaps between, as if the key were coming apart into the dark."""
    add = []
    for k, a, _costa, edge in wings:
        for i, (t, reach) in enumerate(((0.62, 12.0), (0.78, 18.0), (0.92, 24.0))):
            at = K.along(edge, t)[0]
            r, z = K.rz(at)
            b = around(at)
            S = lambda dr, db, dz, b=b, r=r, z=z: K.polar(r + dr, b + db, z + dz)
            add.append(K.grown(f"Thread{k}{i}", edge["name"], [at, S(reach * 0.35, 0.04, -0.6), S(reach * 0.7, 0.0, 0.4), S(reach, 0.05, -0.4)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the drifter: vast and thin, gossamer floating off it into the dark.", "add": add}


SPEC = {
    "species": "Samara",
    "premise": "A maple key that never lands: two long veined wings joined at the seed it carries, spinning without end. "
               "It is for delight: the helicopter seed of every childhood autumn, falling forever through the HyperSea.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 4.5,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Acer (maple) samaras", "kept": ["two wings joined at the seeds", "the thick leading vein and thin trailing edge",
                                                         "the fan of veins", "the stalk"],
              "changed": ["the crystal is the seed pair", "the stalk carries a sting", "it never lands: it spins on and on"],
              "vessel": "no hull is a seed"},
    "spindles": [core] + limbs + [stalk],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": whirligig(), "Charge": burr(), "Mass": seedstone(), "Space": drifter()},
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "It whirls: quick to turn, drifting as it spins. Roll it and it spins harder."},
}
