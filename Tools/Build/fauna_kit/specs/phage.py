"""The Phage: a celestial bacteriophage, GROWN. A faceted head round the Etherion, a ringed sheath, six kneed fibres.

THE REAL ANIMAL (enterobacteria phage T4; Leiman et al. 2010, Virology Journal 7:355; Taylor et al. 2016, Nature
533:346): a prolate icosahedral capsid holding the genome, a short neck with whiskers (fibritin), a contractile tail
sheath of stacked rings round a rigid tube, a hexagonal baseplate, and six long tail fibres each bent once at a knee.
1. A child draws: an angular head (an icosahedron), a straight tail, six bent legs.
2. It moves: the fibres flex and probe for a surface like walking legs, then the sheath contracts and drives the
   tail tube through the cell wall (the injection). Here: the fibres step in alternate threes (a walking sway), the
   sheath shortens and lengthens along the axis, and the body swims in pulses (possession.motion pulse).
3. The vessel of that name: no hull is a phage.
4. With no up: a phage is already radially symmetric round its tail (six-fold baseplate, six fibres), so it loses
   nothing. N = 6: six faceted capsid ribs with a facet between each pair, six whiskers, six fibres.
THE HYPERSEA'S: the genome is the Etherion, so the capsid is a cage woven round the crystal and leads it; the tail
tube runs on past the baseplate as the needle, and the sting rides it (the injection made a weapon).
LARVA: two prisms (one on the sheath, one sting), the second rung of the prism ladder. Both are health prisms under law
L4 (Garrett, 2026-12-13: every prism on a lifeform is a health prism, whatever its state).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
# the tail: a sheath of stacked rings on the axis (T4's sheath is six helical strands of subunits in 23 rings) (it contracts: its sway runs ALONG the axis), the needle beyond it
# the portal: the thin tube the genome leaves by, from the heart through the capsid's floor to the neck
portal = K.grown("Portal", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(0.5, 0.45), design="rib")
sheath = K.grown("Sheath", "Portal", [[0, 0, -13.0], [0, 0, -19.0], [0, 0, -25.5], [0, 0, -32.0]], girth=(2.0, 1.7),
                 design="shell", strands=6, twist=0.0, section=2, step=1.25, ties=2, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.25, "pow": 1.0})
needle = K.grown("Needle", "Sheath", [[0, 0, -32.0], [0, 0, -38.0], [0, 0, -44.0]], girth=(0.5, 0.2), design="whip",
                 sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
KR, KZ, TZ, TO = 24.0, -27.0, -42.0, 8.0 # the fibre's knee (radius, z), its tip's z, and how far further out the tip is
HR = 7.5      # the capsid's radius at its flat sides
walk = {"dir": "radial", "amp": 3.2, "waves": 0.6, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the capsid: an angular rib from the apex ahead of the crystal, out to the prolate head's flat side, in to the neck
    rib = K.grown(f"Rib{k}", None, [P(0.4, 2.8), P(0.9, 8.0), P(1.6, 7.9), P(HR - 0.3, 4.4), P(HR, 3.4), P(HR, -6.4), P(HR - 0.3, -7.4),
                                     P(2.4, -12.2), P(1.8, -12.6)],
                  girth=(0.35, 0.2), design="rib", step=1.4, sway={"dir": "radial", "amp": 0.8, "waves": 0.3})
    membranes.append({"name": f"Facet{k}", "a": f"Rib{k}", "b": f"Rib{(k + 1) % N}", "across": 4})
    # the collar's whiskers (fibritin): short, out and back
    whisker = K.grown(f"Whisker{k}", "Sheath", [[0, 0, -13.5], P(2.6, -14.0), P(5.2, -15.6), P(6.6, -18.4)],
                      girth=(0.2, 0.06), design="vein", sway={"dir": "tangent", "amp": 0.8, "waves": 0.6, "phase": 0.5 * k})
    # a tail fibre: out from the baseplate and forward to the knee, then kinked down and back to the tip
    # the baseplate: a hexagonal plate of six short spokes with a web between neighbours
    spoke = K.grown(f"Spoke{k}", "Sheath", [[0, 0, -31.0], P(2.0, -31.5), P(4.2, -31.8), P(6.2, -31.4)], girth=(0.5, 0.35),
                    design="rib", sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    membranes.append({"name": f"Plate{k}", "a": f"Spoke{k}", "b": f"Spoke{(k + 1) % N}", "across": 3})
    fibre = K.grown(f"Fibre{k}", f"Spoke{k}", [P(6.2, -31.4), P(9.0, -29.0), P(KR - 1.2, KZ + 0.3), P(KR, KZ - 0.4), P(KR + TO * 0.55, (KZ + TZ) / 2), P(KR + TO, TZ)],
                    girth=(0.45, 0.1), design="spar", step=1.8, sway=dict(walk, phase=3.1416 * (k % 2)))
    # a short tail pin (gp12, the short fibre folded under the baseplate): a hook back from the plate's corner
    pin = K.grown(f"Pin{k}", f"Spoke{k}", [P(6.2, -31.4), P(7.0, -33.2), P(6.4, -35.4), P(5.0, -36.6)], girth=(0.3, 0.1),
                  design="vein", sway={"dir": "radial", "amp": 0.6, "waves": 0.5, "phase": 1.2 + 3.1416 * (k % 2)})
    limbs += [rib, whisker, spoke, fibre, pin]
at, axis = K.along(sheath, 0.55)
prisms.append({"name": "SheathPlate", "spindle": "Sheath", "kind": "health", "at": [0, 0, at[2]], "size": [1.6, 1.6, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Needle", "kind": "danger", "role": "stinger", "at": [0, 0, -47.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Phage's own anatomy for each element, on the one body above ----
ribs = [K.find(limbs, f"Rib{k}") for k in range(N)]
fibres = [K.find(limbs, f"Fibre{k}") for k in range(N)]
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]
HALF = 3.1416 / N                                     # half a step round the axis: the gaps between the fibres


ST = (26.0, 8.0)      # how far out and forward each streamer is flung from the capsid's shoulder
# (flung back through the gaps, the streamers filled the outline toward the Mote, 0.45; flung out sideways they stand clear)


def swarm():
    """TIME, the swarm: glee. Six ribbons whip out sideways from the capsid's shoulders, a quarter turn off the fibres,
    like a dancer's sleeves flung wide in a spin. Nothing on the body changes."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        src = ribs[k]
        at = K.along(src, 0.5)[0]
        r, z = K.rz(at)
        g = a + HALF * 0.5
        Q = lambda rr, zz, g=g: K.polar(rr, g, zz)
        add.append(K.grown(f"Stream{k}", src["name"], [at, Q(r + ST[0] * 0.1, z + ST[1] * 0.12), Q(r + ST[0] * 0.4, z + ST[1] * 0.4), Q(r + ST[0] * 0.75, z + ST[1] * 0.7), Q(r + ST[0], z + ST[1])],
                           girth=(0.22, 0.03), design="whip", section=2, step=1.6,
                           sway={"dir": "tangent", "amp": 5.0, "waves": 2.0, "pow": 1.3, "phase": 0.7 * k}))
    return {"feeling": "the swarm: glee. Ribbons whip out from its head like sleeves in a spin.", "add": add}


def mine():
    """CHARGE, the mine: beautiful and dangerous. Six great spikes stand straight out of the capsid's flanks, the head
    become a sea mine, and the fibres grow thorns that point outward. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Spike{k}", ribs[k]["name"], [P(HR, -1.0), P(HR + 5.0, -0.6), P(HR + 11.0, 0.2), P(HR + 18.0, 1.6)],
                           girth=(0.7, 0.05), design="spar", section=2, step=1.6, barbs=False))
        for part in ("Rib", "Whisker", "Spoke", "Pin"):
            change[f"{part}{k}"] = {"barbs": False}          # no sparks on the frame: the spikes and thorns are the warning
        change[f"Fibre{k}"] = {"barbs": {"count": 8, "length": [2.2, 0.8], "angle": 70.0, "sides": 1, "dir": out_of(a), "flutter": 0.6}}
    for part in ("Portal", "Sheath", "Needle"):
        change[part] = {"barbs": False}
    return {"feeling": "the mine: beautiful and dangerous. Its head bristles with spikes; do not touch.", "add": add, "change": change}


HT, HB = 1.0, 1.4      # where along the fibres the Mass form's braces and arches hold, and how far each arch bows out
# (a straight hoop at the knees read as the Owl, 0.50; bowed out between the tips the form stands clear)


def lander():
    """MASS, the lander: heavy, calm, old. A brace runs from the collar to every fibre's tip and an arch bowed outward
    ties tip to tip, so the six fibres stand as one trussed frame: a landing gear that set down long ago."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        knee = K.along(fibres[k], HT)[0]
        nxt = K.along(fibres[(k + 1) % N], HT)[0]
        brace = K.grown(f"Brace{k}", "Sheath", [[0, 0, -17.0], K.lerp([0, 0, -17.0], knee, 0.5), knee], girth=(0.5, 0.4), design="rib", step=2.0)
        brace["to_limb"] = fibres[k]["name"]
        hoop = K.grown(f"Hoop{k}", fibres[k]["name"], [knee, [v * HB for v in K.lerp(knee, nxt, 0.5)], nxt], girth=(0.45, 0.4), design="rib", step=2.0)
        hoop["to_limb"] = fibres[(k + 1) % N]["name"]
        add += [brace, hoop]
    # the Mass wire is a tube with a strand more: the fibres and capsid ribs take coarser rings so the form fits the bar
    change = {f"{part}{k}": {"step": st} for k in range(N) for part, st in (("Fibre", 2.6), ("Rib", 2.0))}
    change["Sheath"] = {"step": 1.8}
    return {"feeling": "the lander: calm. Braced to every tip, arched tip to tip; long since landed.", "add": add, "change": change}


SD = (0.0, 46.0)      # how far out and along each drifting thread runs from its fibre's tip


def marionette():
    """SPACE, the marionette: lonely. From every fibre's tip a long thread rises past the head, so the phage hangs in
    six strings far longer than itself, with nothing between them, like a puppet no one is working. (Run out and back
    from the tips, the threads made a flat star that read as the Lurker, 0.41; risen, it stands 0.56 from the Owl.)"""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        tip = K.along(fibres[k], 1.0)[0]
        r, z = K.rz(tip)
        add.append(K.grown(f"Drift{k}", fibres[k]["name"], [P(r, z), P(r + SD[0] * 0.22, z + SD[1] * 0.22), P(r + SD[0] * 0.5, z + SD[1] * 0.5), P(r + SD[0] * 0.78, z + SD[1] * 0.78), P(r + SD[0], z + SD[1])],
                           girth=(0.14, 0.02), design="vein", section=2, step=1.6,
                           sway={"dir": "tangent", "amp": 4.0, "waves": 1.2, "pow": 1.3, "phase": 0.9 * k}))
    return {"feeling": "the marionette: lonely. It hangs in six long strings; nobody holds them.", "add": add}


K.stout_all(["Fibre#"], limbs, membranes, N, (1.6, 1.1), every=6.0)          # wide enough to see in the game
SPEC = {
    "species": "Phage",
    "premise": "A celestial bacteriophage grown round its Etherion: a faceted cage of a head, a ringed sheath, six "
               "kneed fibres splayed beneath it, a needle where its tail ends. It is for unease: something small, "
               "exact and mechanical that lands on you and pumps.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.0,
    "larva": 2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tevenvirinae (phage T4)", "kept": ["the prolate icosahedral head", "the collar and whiskers",
                                                         "the ringed contractile sheath", "six tail fibres kneed once"],
              "changed": ["the genome is the Etherion", "the tail tube runs on as a needle and carries the sting"],
              "vessel": "no hull is a phage"},
    "spindles": [portal, sheath] + limbs + [needle],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": swarm(), "Charge": mine(), "Mass": lander(), "Space": marionette()},
    "possession": {"top_speed": 22.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 1.9, "glide": 0.5, "glide_turn": 9.0},
                   "feel": "It swims in pumps, like a sheath contracting. Six fibres whip when it strikes."},
}
