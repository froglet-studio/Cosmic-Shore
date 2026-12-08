"""Ion Beetle: a slow, armoured grazer of the HyperSea that shuts itself inside two great clamshell plates.

THE REAL ANIMAL: a child draws a beetle as a fat oval split down the middle by two wing-cases, and a stubby rear.
It plods; when it moves the cases part a little and close again.
THE HYPERSEA'S: with no up, the two wing-cases become TWO mirrored clamshells round the travel axis (N = 2), each a
broad domed shell woven between an outer rim and an inner seam, opened out wide. The heavy plates ride the rims; a
short blunt spur on the axis carries the sting. No hull is this (no Beetle vessel).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.5], [0, 0, -21.0], [0, 0, -30.0]], girth=(1.7, 0.6), design="core")
spur = K.grown("Spur", "Core", [[0, 0, -30.0], [0, 0, -35.0], [0, 0, -40.0]], girth=(0.6, 0.18), design="spar",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.6})
limbs, membranes, prisms = [], [], []
clap = {"dir": "radial", "amp": 1.6, "waves": 0.5}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # each case is long and swept: the rim twists a little one way round the axis and the seam the other, so the
    # shell opens as a broad plate across the angle between them
    Q = lambda r, z, f, a=a: K.polar(r, a + math.radians(f), z)
    rim = K.grown(f"Rim{k}", None, [P(1.6, -1.8), Q(10.8, -4.5, 2.4), Q(19.8, -12.0, 5.6), Q(20.7, -24.0, 8.0), Q(13.5, -33.0, 8.0)],
                  girth=(1.0, 0.35), design="spar", sway=clap)
    seam = K.grown(f"Seam{k}", None, [P(1.8, -2.4), Q(12.6, -7.5, -2.4), Q(19.8, -15.0, -5.6), Q(18.9, -24.0, -8.0), Q(10.8, -30.0, -8.0)],
                   girth=(0.7, 0.25), design="rib", sway=dict(clap, phase=0.4))
    limbs += [rim, seam]
    membranes.append({"name": f"Shell{k}", "a": f"Rim{k}", "b": f"Seam{k}", "across": 8})
    for i, t in enumerate((0.45, 0.68, 0.9)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": f"Rim{k}", "kind": "health", "at": at,
                       "size": [0.9, 3.4, 5.0], "axis": axis})
    at, axis = K.along(seam, 0.7)
    prisms.append({"name": f"Scute{k}", "spindle": f"Seam{k}", "kind": "health", "at": at, "size": [0.7, 2.0, 3.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Spur", "kind": "danger", "role": "stinger", "at": [0, 0, -43.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

rims = [K.find(limbs, f"Rim{k}") for k in range(N)]
seams = [K.find(limbs, f"Seam{k}") for k in range(N)]


def scarab():
    """TIME, the scarab in flight: joy. From the widest point of each shell two streamers are flung out sideways and
    back, rippling as it hurries; nothing else changes, because a Time body is the base body going faster."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, (t, reach, fall, fan) in enumerate(((0.5, 32.0, 8.0, -24.0), (0.78, 28.0, 6.0, 24.0))):
            at = K.along(rims[k], t)[0]
            r, z = K.rz(at)
            P = lambda rr, zz, f=0.0, a=a: K.polar(rr, a + math.radians(f), zz)
            add.append(K.grown(f"Stream{k}{i}", rims[k]["name"],
                               [at, P(r + reach * 0.35, z - fall * 0.4, fan * 0.3), P(r + reach * 0.7, z - fall * 0.8, fan * 0.7), P(r + reach, z - fall, fan)],
                               girth=(0.2, 0.03), design="whip",
                               sway={"dir": "radial", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 0.7 * i}))
    return {"feeling": "the scarab in flight: joy. Its shells fling streamers out as it hurries.", "add": add}


def stag():
    """CHARGE, the stag beetle: beautiful and dangerous. Each shell's rim runs out into one great hooked mandible
    that curls a quarter turn round the body like a closing pincer, and thorns stand outward along every rim."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        at = K.along(rims[k], 0.55)[0]
        r, z = K.rz(at)
        hook = [(r, 0.0, z), (r + 6.0, 20.0, z + 2.0), (r + 12.0, 45.0, z + 2.0), (r + 14.0, 70.0, z - 2.0), (r + 10.0, 90.0, z - 6.0)]
        add.append(K.grown(f"Mandible{k}", rims[k]["name"],
                           [at] + [K.polar(rr, a + math.radians(d), zz) for rr, d, zz in hook[1:]],
                           girth=(0.8, 0.05), design="spar", barbs=False))
        change[rims[k]["name"]] = {"barbs": {"count": 10, "length": [2.6, 0.8], "angle": 64.0, "sides": 1,
                                             "dir": K.polar(1.0, a, 0.0), "flutter": 0.2}}
    return {"feeling": "the stag beetle: do not touch. Hooked mandibles and thorned rims.", "add": add, "change": change}


def tortoise():
    """MASS, the tortoise beetle: heavy, calm, old. Ribs vault each shell from rim to seam, and a short broad flange
    of armour stands out from the back of every rim."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, t in enumerate((0.35, 0.65)):
            p, q = K.along(rims[k], t)[0], K.along(seams[k], t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            rib = K.grown(f"Rib{k}{i}", seams[k]["name"], [q, mid, p], girth=(0.45, 0.32), design="rib", step=2.0)
            rib["to_limb"] = rims[k]["name"]
            add.append(rib)
        for i, (t, dz, fan) in enumerate(((0.3, 6.0, -40.0), (0.9, -6.0, 40.0))):
            at = K.along(rims[k], t)[0]
            r, z = K.rz(at)
            Q = lambda rr, zz, f, a=a: K.polar(rr, a + math.radians(f), zz)
            add.append(K.grown(f"Flange{k}{i}", rims[k]["name"], [at, Q(r + 14.0, z + dz * 0.5, fan * 0.4), Q(r + 28.0, z + dz, fan)],
                               girth=(0.8, 0.5), design="spar", step=2.0))
        webs.append({"name": f"FlangeWeb{k}", "a": f"Flange{k}0", "b": f"Flange{k}1", "across": 6})
    return {"feeling": "the tortoise beetle: heavy, calm, old. Ribbed shells, broad flanges.", "add": add, "membranes": webs}


def husk():
    """SPACE, the husk: vast, thin, lonely. From the outer rim of each shell long threads hang out and drift apart,
    a shed skin coming loose, with wide gaps between them."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for i, (t, off, reach) in enumerate(((0.35, -26.0, 34.0), (0.85, 26.0, 30.0))):
            b = a + math.radians(off)
            P = lambda r, z, b=b: K.polar(r, b, z)
            at = K.along(rims[k], t)[0]
            r, z = K.rz(at)
            pts = [at, P(r + reach * 0.35, z - 3.0), P(r + reach * 0.7, z - 5.0), P(r + reach, z - 6.0)]
            add.append(K.grown(f"Thread{k}{i}", rims[k]["name"], pts, girth=(0.14, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.8 * i}))
    return {"feeling": "the husk: vast, thin, lonely. Loose threads drifting off the shells.", "add": add}


SPEC = {
    "species": "Beetle",
    "premise": "The Ion Beetle: a slow grazer shut inside two great clamshells, heavy with plates. It is for "
               "patience and toughness: few of them, hard to crack, plodding through the flora.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "beetles (Coleoptera), clams", "kept": ["two wing-cases", "a plodding clap"],
              "changed": ["the cases are mirrored round the axis and opened wide as clamshells", "no legs or head"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [spur],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": scarab(), "Charge": stag(), "Mass": tortoise(), "Space": husk()},
    "possession": {"top_speed": 19.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "feel": "Heavy and armoured: slow to start, slow to turn, and very hard to stop."},
}
