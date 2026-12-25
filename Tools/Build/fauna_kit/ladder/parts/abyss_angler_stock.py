"""AbyssAnglerStock: the Lantern Maw's tail stock: a slim tapering barrel carrying the soft fin above and its twin
below, swept back toward the tail fan.

THE REAL ANIMAL (Melanocetus): one short soft dorsal fin and one short anal fin sit far back, opposite each other,
just ahead of the slim caudal peduncle (Pietsch 2009; from memory, not looked up).
THE HYPERSEA'S: the two soft fins are one member's two faces (the turn makes the twin), in the icon plane, each a
leading and a hind ray with a web between, swept back like a sail.
"""
from _env import K, member, math

N = 2
LEN = 16.0
R0, R1 = 5.6, 2.8
THICK = 0.72
prisms, membranes, limbs = [], [], []


def rad(a, z):
    u = min(1.0, max(0.0, -z / LEN))
    A = R1 + (R0 - R1) * (1.0 - u)
    B = THICK * A
    return A * B / math.sqrt((A * math.cos(a)) ** 2 + (B * math.sin(a)) ** 2)


keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -LEN]], girth=(0.8, 0.6), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.9, "waves": 0.4})
limbs.append(keel)
UPPER = [90.0, 30.0, 150.0]
for k in range(N):
    for j, a0 in enumerate(UPPER):
        a = math.radians(a0 + 180.0 * k)
        pts = [[0, 0, 2.2], K.polar(rad(a, 0.0) * 0.85, a, 0.4)] + [K.polar(rad(a, z), a, z) for z in (-4.0, -9.0, -LEN)]
        st = K.grown(f"Stave{j}_{k}", "Keel", pts, girth=(0.55, 0.35) if j == 0 else (0.4, 0.25), design="rib" if j == 0 else "vein",
                     section=2, step=2.2, sway={"dir": "radial", "amp": 0.6, "waves": 0.35, "phase": 0.3 * j})
        limbs.append(st)
        for i, t in enumerate((0.55, 0.85) if j == 0 else (0.75,)):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Plate{j}_{k}_{i}", "spindle": st["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 2.8], "axis": axis})
    # the soft fin on this face: a leading ray and a hind ray from the outline, swept back, a web between
    P = lambda r, z, a=math.radians(90.0 + 180.0 * k): K.polar(r, a, z)
    st = K.find(limbs, f"Stave0_{k}")
    p0, p1 = K.along(st, 0.3)[0], K.along(st, 0.78)[0]
    r0, z0 = K.rz(p0)
    r1, z1 = K.rz(p1)
    fin = {"dir": "tangent", "amp": 1.2, "waves": 0.5, "pow": 1.3}
    lead = K.grown(f"SoftLead{k}", st["name"], [p0, P(r0 + 4.0, z0 - 3.0), P(r0 + 8.0, z0 - 8.0), P(r0 + 9.5, z0 - 13.0)],
                   girth=(0.5, 0.2), design="spar", step=1.6, sway=fin)
    hind = K.grown(f"SoftHind{k}", st["name"], [p1, P(r1 + 2.5, z1 - 2.5), P(r0 + 9.5, z0 - 13.0)],
                   girth=(0.35, 0.15), design="vein", step=1.6, sway=dict(fin, phase=0.5))
    limbs += [lead, hind]
    membranes.append({"name": f"Soft{k}", "a": f"SoftLead{k}", "b": f"SoftHind{k}", "across": 3})
    for i, t in enumerate((0.4, 0.75)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Ray{k}{i}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
ring = sorted(((a0 + 180.0 * k) % 360.0, f"Stave{j}_{k}") for k in range(N) for j, a0 in enumerate(UPPER))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Hide{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})

PART = member("AbyssAnglerStock", N, limbs, prisms, membranes,
              premise="The Lantern Maw's tail stock: a slim barrel with a soft swept fin above and its twin below.",
              feel="It sculls.", rear=LEN, nest=3.0)
