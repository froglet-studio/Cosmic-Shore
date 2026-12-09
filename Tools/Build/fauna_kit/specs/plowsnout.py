"""The Plowsnout: a celestial swarm grazer, GROWN. A broad plough blade sweeps ahead of the Etherion, a short beam
runs behind it, and a harrow of tines rakes out on either side.

THE REAL ANIMAL (a tapir, a boar rooting, a plough team): a wide flat snout that shoves through soil, a low body, and
behind it the furrow it leaves; a pack of them roots across a field as one front.
THE HYPERSEA'S: the snout is the PLOUGH, the shape a child draws: one wide blade, here two mirrored shares (two-fold)
woven between a leading edge and a trailing edge, swept ahead of the heart (a stated lead). Behind it the furrow is
drawn by the HARROW: a beam on the axis with three tines raking out from it on each side, so the body reads as
plough-and-rake from above. The outer tines carry the stings.
From the burrowing-grazer lab (Tools/Build/fauna_kit/grazer_lab): the Plowsnout swarm, held-out 0.711, a moving
grazing front.

For a rider: quick and low; it shoves a lane through a meadow and whips the harrow at what follows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LEAD = 6.0
beam = K.grown("Beam", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -20.0]], girth=(1.3, 0.7), design="core",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", None, [P(1.8, 0.5), P(7.0, 4.5), P(14.0, 5.8), P(21.0, 4.0), P(25.0, 0.5)],
                   girth=(0.6, 0.25), design="spar", sway={"dir": [0, 0, 1], "amp": 1.0, "waves": 0.4, "phase": 3.1416 * k})
    share = K.grown(f"Share{k}", None, [P(2.0, -1.4), P(7.0, -3.5), P(14.0, -4.0), P(20.5, -3.0), P(25.0, -0.8)],
                    girth=(0.6, 0.25), design="spar", sway={"dir": [0, 0, 1], "amp": 1.0, "waves": 0.4, "phase": 3.1416 * k})
    limbs += [edge, share]
    membranes.append({"name": f"Blade{k}", "a": f"Edge{k}", "b": f"Share{k}", "across": 6})
    for tag, t in (("a", 0.45), ("b", 0.62)):
        at, axis = K.along(share, t)
        prisms.append({"name": f"Shield{k}{tag}", "spindle": share["name"], "kind": "health", "at": at,
                       "size": [0.6, 1.8, 3.0], "axis": axis})
    for i, (z0, sweep, reach) in enumerate(((-8.0, 0.7, 17.0), (-12.5, 0.95, 22.0), (-17.0, 1.2, 19.5))):
        tine = K.grown(f"Tine{k}{i}", "Beam", [P(0.8, z0), P(reach * 0.35, z0 - 4.0 * sweep), P(reach * 0.7, z0 - 10.0 * sweep),
                                                P(reach * 0.85, z0 - 17.0 * sweep), P(reach * 0.9, z0 - 24.0 * sweep)],
                       girth=(0.4, 0.08), design="whip", sway={"dir": "tangent", "amp": 2.5, "waves": 1.2, "phase": 0.7 * i + 3.1416 * k})
        limbs.append(tine)
        if i == 1:
            at, axis = K.along(tine, 0.5)
            prisms.append({"name": f"Tooth{k}", "spindle": tine["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 2.6], "axis": axis})
    end = K.find(limbs, f"Tine{k}2")["path"][-1]
    r, z = K.rz(end)
    prisms.append({"name": f"Sting{k}", "spindle": f"Tine{k}2", "kind": "danger", "role": "stinger", "at": P(r, z - 3.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


edge = [K.find(limbs, f"Edge{k}") for k in range(N)]
share = [K.find(limbs, f"Share{k}") for k in range(N)]
tines = {(k, i): K.find(limbs, f"Tine{k}{i}") for k in range(N) for i in range(3)}


def furrower():
    """TIME, the furrower: joy. From each blade's outer tip a long streamer is flung out and back, the spray of a
    plough running fast across a field."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        at = K.along(edge[k], 1.0)[0]
        r, z = K.rz(at)
        add.append(K.grown(f"Spray{k}", edge[k]["name"], [at, P(r + 8.0, z - 4.0, 0.15), P(r + 16.0, z - 10.0, 0.3),
                                                         P(r + 22.0, z - 17.0, 0.4)],
                           girth=(0.3, 0.04), design="whip",
                           sway={"dir": "tangent", "amp": 4.0, "waves": 1.8, "pow": 1.3, "phase": 3.1416 * k}))
    return {"feeling": "the furrower: joy. Spray flung off the blade tips as it runs.", "add": add}


def coulter():
    """CHARGE, the coulter: beautiful and dangerous. Each share runs on into one great scythe that sweeps out sideways
    and hooks back like a reaping blade, and thorns stand forward along the leading edge."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        at = K.along(share[k], 1.0)[0]
        r, z = K.rz(at)
        scythe = [(r + 6.0, 0.06, z + 1.5), (r + 13.0, 0.12, z + 1.0), (r + 19.0, 0.2, z - 2.5), (r + 21.0, 0.3, z - 8.0)]
        add.append(K.grown(f"Scythe{k}", share[k]["name"], [at] + [K.polar(rr, a + d, zz) for rr, d, zz in scythe],
                           girth=(0.8, 0.05), design="spar", barbs=False))
        change[edge[k]["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.8], "angle": 55.0, "sides": 1,
                                             "dir": [0, 0, 1], "flutter": 0.2}}
    return {"feeling": "the coulter: do not touch. Reaping scythes off the plough.", "add": add, "change": change}


def ox():
    """MASS, the ox: heavy, calm, old. Struts brace every blade from edge to share like a yoke, and a broad fan of
    armour spreads between the first two tines on each side."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for i, t in enumerate((0.4, 0.75)):
            p, q = K.along(edge[k], t)[0], K.along(share[k], t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Yoke{k}{i}", share[k]["name"], [q, mid, p], girth=(0.45, 0.32), design="rib", step=2.0)
            strut["to_limb"] = edge[k]["name"]
            add.append(strut)
        for i in range(2):
            lb = tines[(k, i)]
            at = K.along(lb, 0.35)[0]
            r, z = K.rz(at)
            add.append(K.grown(f"Plate{k}{i}", lb["name"], [at, K.polar(r + 6.0, a, z - 2.0), K.polar(r + 11.0, a, z - 5.0)],
                               girth=(0.8, 0.5), design="spar", step=2.0))
        webs.append({"name": f"PlateWeb{k}", "a": f"Plate{k}0", "b": f"Plate{k}1", "across": 5})
    return {"feeling": "the ox: heavy and calm. Yoked blades, an armoured fan.", "add": add, "membranes": webs}


def fallow():
    """SPACE, the fallow: vast, thin, lonely. From the blade tips and the middle tines long threads hang out and drift
    apart, wide gaps between them, a field left to go wild."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        for i, (lb, t, off, reach) in enumerate(((edge[k], 0.95, -0.35, 26.0), (tines[(k, 1)], 0.9, 0.3, 24.0))):
            b = a + off
            P = lambda r, z, b=b: K.polar(r, b, z)
            at = K.along(lb, t)[0]
            r, z = K.rz(at)
            pts = [at, P(r + reach * 0.35, z - 2.0), P(r + reach * 0.7, z - 4.0), P(r + reach, z - 5.0)]
            add.append(K.grown(f"Weed{k}{i}", lb["name"], pts, girth=(0.14, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.8 * i}))
    return {"feeling": "the fallow: vast and lonely. Wild threads drifting off the plough.", "add": add}


SPEC = {
    "species": "Plowsnout",
    "premise": "A pack grazer with a plough for a snout and a harrow for a tail. It is the feeling of the front: a lane "
               "shoved open through the meadow with the whole pack behind you.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "lead": LEAD,
    "clade": {"real": "tapir, rooting boar, a plough team", "kept": ["a wide flat shoving snout", "the furrow behind"],
              "changed": ["the snout is a two-share plough blade ahead of the heart", "the furrow is a harrow of tines"],
              "vessel": "no hull is this"},
    "spindles": [beam] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": furrower(), "Charge": coulter(), "Mass": ox(), "Space": fallow()},
    "possession": {"top_speed": 28.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "Quick and low; it shoves a lane open and the harrow whips at whatever follows."},
}
