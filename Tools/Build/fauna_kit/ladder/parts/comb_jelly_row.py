"""CombJellyRow: one stretch of a comb jelly's comb row: a raised ridge laid along the body's meridian, its crest a
run of bold comb plates standing up out of the clear body.

THE REAL ANIMAL: a ctenophore's eight comb rows (ctenes) run meridionally from the aboral pole toward the mouth;
each row is a line of transverse plates of fused cilia, the largest locomotory cilia known. The plates beat in
metachronal waves down each row, and the rainbow that runs along them is diffraction of light by the beating
cilia, not bioluminescence (Tamm 2014, Cilia and the life of ctenophores, Invertebrate Biology 133:1; from memory,
not looked up).
THE HYPERSEA'S: exaggerated. The crystal sits INSIDE the clear body under its row, where the real animal's
meridional canal runs (its +z points into the body), and a mast carries the row out to the surface; two half-rows (N = 2) run from under it both ways along the meridian, each a base rail lying on the body's
surface (an arc of radius CURVE) and a crest rail raised RIDGE above it, skinned between: a fin. Along the crest,
big plates and a comb of cilia (the `comb` design, light running down it). Three of these end to end draw a row.
"""
from _env import K, member, math

N = 2
DEPTH = 4.5         # how deep under the body's surface the crystal sits (in the glass, on the row's canal)
RIDGE = 3.4         # the crest's height above the surface
HALF = 7.0          # each half-row's length along the meridian
CURVE = 26.0        # the body's curvature along the meridian (radius): the rails follow the egg
PLATES = (0.18, 0.36, 0.54, 0.72, 0.9)      # where the comb plates sit along each crest
prisms, membranes, limbs = [], [], []


def arc(s, lift):
    """A point s along the meridian (the member's y), `lift` above the body's surface."""
    th = s / CURVE
    r = CURVE + lift
    return [0.0, round(r * math.sin(th), 5), round(CURVE - DEPTH - r * math.cos(th), 5)]


mast = K.grown("Mast", None, [[0, 0, 0.8], [0, 0, -2.0], [0, 0, -DEPTH], [0, 0, -DEPTH - RIDGE - 0.8]], girth=(0.7, 0.45), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
limbs.append(mast)
for k, sgn in enumerate((1.0, -1.0)):
    ss = [0.0, 0.25 * HALF, 0.5 * HALF, 0.75 * HALF, HALF]
    base = K.grown(f"Base{k}", "Mast", [[v[0], sgn * v[1], v[2]] for v in (arc(s, 0.0) for s in ss)], girth=(0.4, 0.25), design="vein",
                   step=2.0, sway={"dir": [0, 0, 1], "amp": 0.3, "waves": 0.3})
    crest = K.grown(f"Crest{k}", "Mast", [[v[0], sgn * v[1], v[2]] for v in (arc(s, RIDGE) for s in ss)], girth=(0.42, 0.3), design="comb",
                    step=2.2, sway={"dir": [0, 1, 0], "amp": 0.9, "waves": 1.0, "phase": 0.5 * k})
    limbs += [base, crest]
    membranes.append({"name": f"Fin{k}", "a": f"Base{k}", "b": f"Crest{k}", "across": 2})
    for i, t in enumerate(PLATES):
        at = arc(t * HALF, RIDGE + 0.6)
        at = [at[0], sgn * at[1], at[2]]
        th = t * HALF / CURVE
        prisms.append({"name": f"Comb{k}_{i}", "spindle": f"Crest{k}", "kind": "health", "at": at, "size": [4.2, 4.2, 1.0],
                       "axis": [0.0, round(sgn * math.cos(th), 5), round(math.sin(th), 5)]})

PART = member("CombJellyRow", N, limbs, prisms, membranes,
              premise="A stretch of one of the comb jelly's eight comb rows: a raised fin crested with beating plates.",
              feel="A wave of plates runs down it, rainbow light chasing the wave.", rear=HALF)
