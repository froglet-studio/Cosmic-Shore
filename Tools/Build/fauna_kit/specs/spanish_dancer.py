"""The Spanish Dancer: a sea slug that is all skirt. The crystal leads, and the skirt swims.

THE REAL ANIMAL: a child draws a wide oval with a ruffled hem, two horns in front and a feathery flower behind.
Hexabranchus sanguineus crawls with its mantle rolled up; to swim it unrolls the mantle into a skirt whose edges beat in
a wave from front to back while the whole body flexes, which is why divers call it a dancer.
THE HYPERSEA'S: N = 2, so the two faces are the same and there is no belly to crawl on: it never lands, it only dances.
The skirt, the horns and the sting's tail lie in ONE plane so one view shows the whole animal; the gill flower goes round
the axis, where a rosette belongs.

PRISMS: 4 on each half of the hem (8) + 6 on the gill plumes + 1 sting = 15.
MOTION (science): the parapodial wave, front to back, about one and a half waves on the hem at a time, the inner margin
a beat ahead of the hem, so the ruffle travels.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
BEAT = {"dir": [0, 1, 0], "waves": 1.6, "pow": 0.6}


def off(r, y, a, z):
    """A point r out along this copy's angle and y to its side: the ruffle, turned with the copy (law L6)."""
    return K.polar(math.hypot(r, y), a + math.atan2(y, r), z)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -39.0]], girth=(1.9, 0.5), design="core", step=2.2,
               sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.8})
tail = K.grown("Tail", "Core", [[0, 0, -39.0], [0, 0, -47.0], [0, 0, -55.0]], girth=(0.35, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.4, "waves": 0.8})
hems, inners, horns, plumes, membranes, prisms = [], [], [], [], [], []
# the hem: an oval a little over twice as long as each half is wide, scalloped five times. Where a scallop reaches out
# the ruffle stands up, where it draws in it hangs down, so it is a ruffle from above, from the side and from ahead.
def hem_line(turns=5, points=25, out=18.0, front=2.5, back=-40.0, deep=2.5, tall=6.0):
    line = []
    for i in range(points):
        t = i / (points - 1)
        grow = math.sin(math.pi * t) ** 0.55                              # the oval: quick to open, round at both ends
        wave = math.sin(2 * math.pi * turns * t) * min(1.0, 5 * t, 5 * (1 - t))
        line.append((1.2 + (out - 1.2) * grow + deep * wave, tall * wave * grow, front + (back - front) * (0.5 - 0.5 * math.cos(math.pi * t)) ** 0.9 if 0 < i else -2.4))
    return line


HEM = hem_line()
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hem = K.grown(f"Hem{k}", "Core", [off(r, y, a, z) for r, y, z in HEM], girth=(0.45, 0.3), design="spar", strands=2, step=1.9,
                  sway=dict(BEAT, amp=4.6, phase=0.9), barbs=False)
    inner = K.grown(f"Margin{k}", "Core", [P(1.2, -3.4), P(3.0, -9.0), P(3.6, -18.0), P(3.0, -29.0), P(0.8, -38.0)], girth=(0.4, 0.2), design="vein", step=2.4,
                    sway=dict(BEAT, amp=1.6))
    horn = K.grown(f"Horn{k}", "Core", [P(1.2, -1.8), P(3.8, 2.6), P(5.4, 7.4), P(10.5, 12.0)], girth=(1.0, 0.7), design="spar",
                   sway={"dir": "radial", "amp": 1.2, "waves": 0.4}, barbs={"count": 9, "length": [2.0, 1.2], "angle": 85.0, "sides": 2, "dir": "tangent", "flutter": 0.2, "from": 0.45, "to": 0.98})
    hems.append(hem), inners.append(inner), horns.append(horn)
    membranes.append({"name": f"Skirt{k}", "a": f"Margin{k}", "b": f"Hem{k}", "across": 6})
    for tag, t in (("a", 0.26), ("b", 0.42), ("c", 0.58), ("d", 0.76)):
        at, axis = K.along(hem, t)
        prisms.append({"name": f"Frill{k}{tag}", "spindle": hem["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.4], "axis": axis})
for k, a in enumerate(K.angles(6, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    plume = K.grown(f"Plume{k}", "Core", [P(0.6, -30.0), P(3.2, -34.0), P(6.4, -41.0), P(12.5, -46.5), P(22.0, -45.0)], girth=(0.42, 0.12), design="rachis", step=2.0,
                    sway={"dir": "radial", "amp": 1.8, "waves": 0.6, "phase": 1.2}, barbs={"count": 9, "length": [4.2, 3.6], "angle": 62.0, "sides": 2, "dir": "tangent", "flutter": 0.5})
    plumes.append(plume)
    at, axis = K.along(plume, 0.62)
    prisms.append({"name": f"Gill{k}", "spindle": plume["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.8], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -58.5],
               "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})
limbs = hems + inners + horns + plumes

# ---- THE FOUR ELEMENT FORMS (elements.py): what only the dancer grows, on the one body plan above ----
sides = list(enumerate(K.angles(N, phase=0.0)))
faces = list(enumerate(K.angles(N, phase=90.0)))             # the two faces: straight out of the skirt's plane
rim = lambda k, t: K.along(hems[k], t)[0]


def flourish():
    """TIME, the flourish: joy. Two ribbons fly out from the skirt's widest scallops, as a dancer's sleeves do."""
    add = []
    for k, _a in sides:
        for i, (t, reach, drift) in enumerate(((0.3, 24.0, 10.0), (0.62, 20.0, -11.0))):
            p = rim(k, t)
            out = 1.0 if p[0] > 0 else -1.0
            add.append(K.grown(f"Ribbon{k}{i}", hems[k]["name"], [p] + [[p[0] + out * reach * f, p[1] * (1 - f) + out * w, p[2] + drift * f * f * 1.6] for f, w in ((0.3, 1.6), (0.6, -1.8), (0.85, 1.4), (1.0, 0.0))],
                               girth=(0.3, 0.06), design="whip", sway={"dir": [0, 1, 0], "amp": 4.5, "waves": 1.6, "pow": 1.2, "phase": 0.9 + i}))
    return {"feeling": "the flourish: joy. Its sleeves fly out and it turns inside them.", "add": add}


def nettleskirt():
    """CHARGE, the stolen sting: beautiful and not to be touched. Sea slugs keep the stinging cells of what they eat and
    carry them in horn-like cerata; here two great sickles stand forward from the skirt, and the hem is thorned."""
    add, change = [], {}
    for k, a in sides:
        p = rim(k, 0.46)
        out = 1.0 if p[0] > 0 else -1.0
        add.append(K.grown(f"Sickle{k}", hems[k]["name"], [p, [p[0] + out * 13.0, p[1] * 0.6, p[2] - 3.0], [p[0] + out * 24.0, p[1] * 0.3, p[2] + 5.0], [p[0] + out * 25.0, 0.0, p[2] + 19.0], [p[0] + out * 17.0, 0.0, p[2] + 30.0]],
                           girth=(0.8, 0.08), design="spar", step=2.0, sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.3}, barbs=False))
        change[f"Hem{k}"] = {"barbs": {"count": 14, "length": [3.0, 3.0], "angle": 85.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.6, "from": 0.12, "to": 0.9}}
    return {"feeling": "the stolen sting: lovely, thorned, and not to be touched.", "add": add, "change": change}


def cathedral():
    """MASS, the old one: reverence. A broad ribbed fan stands from each face like a sail, still and heavy."""
    add, webs = [], []
    for k, a in faces:
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, (r, z) in enumerate(((19.0, -1.0), (30.0, -13.0), (24.0, -29.0))):
            root = -10.0 - 5.0 * i
            add.append(K.grown(f"Rib{k}{i}", "Core", [P(1.4, root), P(r * 0.45, (root + z) / 2 + 1.0), P(r * 0.8, z + 1.2), P(r, z)],
                               girth=(0.5, 0.25), design="rib", step=2.6, sway={"dir": "tangent", "amp": 1.2, "waves": 0.4, "phase": 0.5 * i}))
        webs += [{"name": f"Sail{k}{i}", "a": f"Rib{k}{i}", "b": f"Rib{k}{i + 1}", "across": 3} for i in range(2)]
    return {"feeling": "the old one: reverence. Two ribbed sails, still as a nave.", "add": add, "membranes": webs}


def farewell():
    """SPACE, the farewell: longing. Long thin trains hang outward from the hem, wide apart, and drift after it."""
    add = []
    for k, _a in sides:
        for i, t in enumerate((0.24, 0.42, 0.6)):
            p = rim(k, t)
            out, far = (1.0 if p[0] > 0 else -1.0), 20.0 + 7.0 * i
            add.append(K.grown(f"Train{k}{i}", hems[k]["name"], [p, [p[0] + out * far * 0.4, p[1] + out * 2.0, p[2] + 1.0], [p[0] + out * far * 0.75, p[1] - out * 1.6, p[2] - 4.0], [p[0] + out * far, p[1], p[2] - 12.0]],
                               girth=(0.2, 0.03), design="vein", sway={"dir": [0, 1, 0], "amp": 5.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the farewell: longing. Vast, thin, its trains still leaving after it has left.", "add": add}


SPEC = {
    "species": "SpanishDancer",
    "premise": "A sea slug that is all skirt: a wide ruffled mantle whose hem beats in a wave from front to back, two "
               "ringed horns reaching ahead of the light it carries, a flower of gills opening behind. It is for delight.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hexabranchus sanguineus (the Spanish dancer nudibranch)",
              "kept": ["the wide ruffled mantle", "two ringed horns in front", "the gill flower behind", "the wave down the hem"],
              "changed": ["two identical faces: no belly, so it never crawls", "the gill flower opens round the axis", "a sting on its tail"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flourish(), "Charge": nettleskirt(), "Mass": cathedral(), "Space": farewell()},
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4,
                   "feel": "It dances: slow, buoyant, the hem rippling under you. Turn hard and the skirt flares."},
}
