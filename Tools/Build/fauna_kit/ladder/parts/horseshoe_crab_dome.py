"""HorseshoeCrabDome: the prosoma's great smooth dome: a lens of ridges running from one rounded front rim, skinned.

THE REAL ANIMAL: Limulus polyphemus's prosoma is a smooth horseshoe shield as wide as the animal is long without its
tail: rounded in front, a median ridge and two lateral ridges (the compound eyes sit on the lateral ones), the rear
corners drawn out into the genal spines (Shuster, Barlow and Brockmann 2003, The American Horseshoe Crab, Harvard UP).
A child draws: a big smooth U, open at the back.
THE HYPERSEA'S: with no up, the dome is a lens, the same shield on both faces. Every ridge springs from the front
point and runs back over the shield, so from above the ridges fan like the real carapace's; the colony sets the two
horn members (horseshoe_crab_horn) at its rear corners to finish the U. `shell` is shared with the horn and the
abdomen plates: one way of making a horseshoe crab's armour.
"""
from _env import K, member, math

N = 2


def _rot(p, k):
    """The point turned k half turns about the travel axis (the member's N = 2)."""
    return [round(v, 5) for v in ((-1) ** k * p[0], (-1) ** k * p[1], p[2])]


def shell(width, height, zf, zr, prisms, membranes, limbs, fs=(0.5, 0.86), steps=8, plates=None, plate=(0.6, 2.6, 3.6),
          parent="Keel", design="rib", girth=(0.5, 0.22), sway=None, rim_tail=None, prefix="", rib_design=None):
    """A lens of armour: ridges from the front point (0, 0, zf) back to zr, over an outline half-width width(z) and a
    crown height height(z). One ridge on top (f = 0), the ribs at shares `fs` of the half-width on each side, and the
    rim (f = 1, the outline) on the +x side; all turned once more by N = 2. Skin between neighbours round the lens.
    `rib_design`: a lighter wire for the ribs between ridge and rim (default `design`). `rim_tail`: points the rim runs on through behind zr (a genal spine, a marginal spike). `plates`: {line: [t, ...]}."""
    zs = [zf + (zr - zf) * (i / steps) ** 1.5 for i in range(steps + 1)]      # close near the front point, so the rim rounds
    sw = dict(sway or {"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
    lines = [("Rim", 1.0, 1)] + [(f"RibR{i}", fs[i], 1) for i in reversed(range(len(fs)))] + [("Ridge", 0.0, 1)] + \
            [(f"RibL{i}", fs[i], -1) for i in range(len(fs))]
    ring = []
    for k in range(N):
        for nm, f, sx in lines:
            pts = []
            for z in zs:
                w, h = width(z), height(z)
                pts.append([sx * f * w, h * math.sqrt(max(0.0, 1.0 - f * f)), z])
            if nm == "Rim" and rim_tail:
                pts += [list(p) for p in rim_tail]
            elif nm.startswith("Rib") and rim_tail and f > 0.7:      # the outer ribs close onto the tail's point, so the brim's skin tapers with it
                end, tip = pts[-1], [sx * rim_tail[-1][0], rim_tail[-1][1], rim_tail[-1][2]]
                pts += [[end[0] + (tip[0] - end[0]) * 0.55, end[1] * 0.35, end[2] + (tip[2] - end[2]) * 0.55], tip]
            pts = [_rot(p, k) for p in pts]
            name = f"{prefix}{nm}_{k}"
            g = (girth[0] * 1.3, girth[1]) if nm in ("Rim", "Ridge") else girth
            limb = K.grown(name, parent, pts, girth=g, design=design if nm in ("Rim", "Ridge") else (rib_design or design), step=1.85, sway=dict(sw, phase=0.15 * len(ring)))
            limbs.append(limb)
            ring.append(name)
            for i, t in enumerate((plates or {}).get(nm, ())):
                at, axis = K.along(limb, t)
                prisms.append({"name": f"{prefix}Plate{nm}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": list(plate), "axis": axis})
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        membranes.append({"name": f"{prefix}Skin{i}", "a": a, "b": b, "across": 2 if ("Rim" in a + b or "Rib" in a and "Rib" in b) else 3})     # the brim and the flanks: two strands do; three over the crown
    return ring


if True:      # the dome itself (the horn and the abdomen import `shell` and build their own)
    W, H, ZF, ZC, ZR = 26.0, 11.0, 12.0, -6.0, -20.0

    def width(z):          # the U: a half circle in front, straight sides behind
        return W * math.sqrt(max(0.0, 1.0 - ((z - ZC) / (ZF - ZC)) ** 2)) if z > ZC else W

    def height(z):         # the crown: highest a little behind the crystal, still high at the hinge
        zh = -2.0
        if z > zh:
            return H * math.sqrt(max(0.0, 1.0 - ((z - zh) / (ZF - zh)) ** 2))
        return H * (1.0 - 0.3 * (zh - z) / (zh - ZR))

    prisms, membranes, limbs = [], [], []
    keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, ZR]], girth=(0.9, 0.7), design="spar", step=1.8,
                   sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
    prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, 7.0], [0, 0, ZF]], girth=(0.7, 0.5), design="vein", step=1.8,
                   sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
    # the rim runs on past the hinge as a short genal point at each rear corner, so the dome alone is still a U
    shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", rim_tail=[[W * 0.97, 0, ZR - 6.0], [W * 0.9, 0, ZR - 13.0]], rib_design="vein",
          plates={"Ridge": [0.62, 0.88], "RibR0": [0.64, 0.9], "RibL0": [0.64, 0.9], "RibR1": [0.72], "RibL1": [0.72], "Rim": [0.7]})

    PART = member("HorseshoeCrabDome", N, [keel, prow] + limbs, prisms, membranes,
                  premise="The horseshoe crab's great smooth dome: one rounded rim, ridges fanning back over a lens of armour.",
                  feel="A shield that ploughs.", rear=-ZR, nest=0.0)
