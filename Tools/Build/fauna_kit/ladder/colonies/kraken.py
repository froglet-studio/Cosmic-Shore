"""Kraken (Kaiju: 50 to 100 crystals): a giant squid longer than three cells: a mantle with fins, a lensed crown,
eight arms and two far longer tentacles that end in clubs.

THE REAL ANIMAL: the giant squid (Architeuthis): it swims mantle first by jets; the mantle is a sixth of its
length, the eight arms a quarter, and the two tentacles reach far beyond, bare stalks ending in sucker clubs. A
child draws: a pointed bag with fins, big eyes, a skirt of arms, two long ones.
THE HYPERSEA'S: one member a crystal, 100 at its top: 13 of mantle (the tip and 12 bands), the crown, 8 arms of 7
reaches, 2 tentacles of 14 reaches and a club. At 4.97 times a member's own size (the worm colony's Kaiju scale)
it is more than three cells long.

WHAT WITHERS: the arms shorten from their tips, round and round; then the tentacles draw in (a reach goes from
behind the club, so the clubs and their stings stay); the mantle shortens behind its tip only after the arms have;
so it is a kraken at 100, at 50 and at 31: mantle, fins, crown, a skirt of arms, two long clubs. Below 30 crystals
it is a siphonophore's size, and the generator still lays out every count down to the crown alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
BANDS, REACHES, STALKS = 12, 7, 14
# a band's scale by its place from the collar (m1) to the tip (m12): a torpedo, widest a third of the way along
BAND = [0.90, 0.96, 1.0, 1.0, 1.0, 0.97, 0.93, 0.87, 0.80, 0.72, 0.63, 0.54]
TIP_OVER = 0.85                      # the tip's scale over the band behind it: its cone ends inside that band's wall
CROWN = 0.85
ARM_TAPER, ARM_ROOT = 0.88, 1.0      # each reach of an arm is 0.88 of the one before: thick at the crown, fine at the tip
STALK_TAPER, CLUB = 0.995, 1.6
ARM_SPIN = 7.0                       # degrees an arm winds round the axis with each reach: the skirt is a slow vortex
TENT_LIFT = [0.0, 3.0, 5.0, 5.0, 3.0, 0.0, -3.0, -5.0, -5.0, -3.0, 0.0, 3.0, 4.0, 3.0, 0.0]      # and out of its own plane, so the two never hide each other
ARM_TILT = [38.0, 30.0, 20.0, 10.0, 0.0, -10.0, -18.0]        # degrees out from straight back, by reach: a skirt that flares, then closes
TENT_TILT = [16.0, 10.0, 5.0, 2.0, 0.0, -2.0, -3.0, -3.0, -2.0, 0.0, 2.0, 3.0, 3.0, 2.0, 0.0]
ARM_AT = [22.5 + 45.0 * k for k in range(8)]
TENT_AT = [0.0, 180.0]
ARM_RING, TENTACLE_RING = 17.0, 8.0      # where the arms and the tentacles leave the crown, at its scale 1 (parts/kraken_crown.py)
ROUND = [0, 4, 2, 6, 1, 5, 3, 7]     # the arms take turns to shorten, opposite pairs first


def _order():
    """Every member but the crown, in the order it withers (first to go first). Its reverse is the order they are born."""
    o = []
    o += [f"a{k}_{i}" for i in (7, 6, 5, 4) for k in ROUND]                  # 100 -> 68: the arms shorten to three reaches
    o += [f"t{k}_{i}" for i in range(14, 8, -1) for k in (0, 1)]              # 68 -> 56: the tentacles draw in to eight reaches and a club
    o += [f"a{k}_3" for k in ROUND]                                           # 56 -> 48
    o += [f"m{j}" for j in (12, 11, 10, 9)]                                   # 48 -> 44: only now the mantle, from behind its tip
    o += [f"t{k}_{i}" for i in (8, 7, 6, 5) for k in (0, 1)]                  # 44 -> 36
    o += [f"a{k}_2" for k in ROUND]                                           # 36 -> 28: at 31 three arms still have two reaches
    o += [f"t{k}_{i}" for i in (4, 3, 2) for k in (0, 1)]                     # 28 -> 22
    o += [f"m{j}" for j in (8, 7, 6, 5, 4)]                                   # 22 -> 17
    o += [f"a{k}_1" for k in ROUND]                                           # 17 -> 9
    o += ["t0_club", "t1_club", "t0_1", "t1_1", "m3", "m2", "m1", "tip"]      # 9 -> 1: the crown is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99

# How it moves (science). A squid swims by jets: the mantle's ring muscle squeezes the water out through the funnel,
# then the mantle springs back and refills. Gosline and DeMont (1985, Scientific American 252:96) and Gosline et al.
# (1983, J. Exp. Biol. 104:97) measured the mantle of Loligo over a jet: it opens about 5% past rest, then its
# circumference falls by about 30% in the power stroke (we use a radius of 1.05 falling to 0.75), the squeeze taking
# about a third of the cycle and the refill the rest. The squeeze starts at the tip and runs back to the collar, so
# the water is driven toward the funnel. The arms do nothing in a jet: they trail, and each surge runs down them as
# a slow wave (0.07 of an arm's length at the tips, one wave an arm). A kaiju's cycle is slow: 0.2 Hz.
MOTION = {"kind": "pulse", "frequency_hz": 0.2, "squeeze_share": 0.33,
          "mantle": {"chain": "mantle", "radius_open": 1.05, "radius_squeezed": 0.75, "squeeze_share": 0.33, "runs": "tip to collar",
                     "lag_cycles_over_chain": 0.25,
                     "formula": "a band at share u (0 the tip, 1 the collar) is scaled across by r(phase - 0.25 u), r falling 1.05 -> 0.75 over the first 0.33 of the cycle and rising back over the rest"},
          "surge": {"body_lengths_per_jet": 0.04, "formula": "the whole body's speed peaks at the end of the squeeze and coasts through the refill"},
          "arms": {"chains": "arm*, tent*", "amplitude_tip": 0.07, "amplitude_pow": 1.5, "wavelength": 1.0, "lag_cycles": 0.33,
                   "formula": "a reach at share u along its arm is moved across by amplitude_tip * arm length * u^1.5 * sin(2 pi (u / wavelength - 0.2 t) - lag)"},
          "source": "Gosline and DeMont 1985, Jet-propelled swimming in squids, Scientific American 252:96; Gosline, Steeves, Harman and DeMont 1983, J. Exp. Biol. 104:97"}

COLONY = {"name": "Kraken", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "siphonophore",
          "premise": "A giant squid longer than three cells: a jetting mantle, a lensed crown, eight arms and two long tentacles whose clubs sting.",
          "science": "Jet propulsion: the mantle opens 5% past rest and squeezes to 0.75 of its radius, tip to collar, a third of each cycle; the arms trail in a slow wave (Gosline and DeMont 1985).",
          "motion": MOTION}


def _way(at_deg, tilts, spin=0.0, lifts=None):
    """A chain's way for each member: straight back, tilted out toward at_deg by that member's tilt; `spin` winds
    the outward side round the axis a little more with each member; `lifts` tilts it across its own plane."""
    def rad(i):
        a = math.radians(at_deg + spin * i)
        return (math.cos(a), math.sin(a), 0.0)

    def back(i):
        r = rad(i)
        t = math.radians(tilts[min(i, len(tilts) - 1)])
        v = [r[0] * math.sin(t), r[1] * math.sin(t), -math.cos(t)]
        if lifts:
            l = math.sin(math.radians(lifts[min(i, len(lifts) - 1)]))
            v[0] += -r[1] * l
            v[1] += r[0] * l
        return tuple(v)
    return rad(0), back


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()          # the last c - 1 of the wither order are still here
    crown_s = K * CROWN
    crown = CO.load_part("kraken_crown")
    out = [{"id": "crown", "part": "kraken_crown", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "s": round(crown_s, 4),
            "chain": "crown", "u": 0.0}]
    # the mantle: tip first, then the bands down to the collar; set down so the collar's rear takes the crown's neck
    bands = [j for j in range(BANDS, 0, -1) if f"m{j}" in have]
    items = [(f"m{j}", "kraken_mantle", "body", round(K * BAND[j - 1], 4)) for j in bands]
    if "tip" in have:
        behind = items[0][3] if items else crown_s
        items.insert(0, ("tip", "kraken_tip", "body", round(behind * TIP_OVER, 4)))
    if items:
        mantle = CO.chain(items, name="mantle")
        last = CO.load_part(items[-1][1])
        collar_z = last["rear"] * items[-1][3] + (crown["front"] - crown["nest"]) * crown_s
        dz = collar_z - mantle[-1]["p"][2]
        for st in mantle:
            st["p"] = [st["p"][0], st["p"][1], round(st["p"][2] + dz, 2)]
        out += mantle
    rear_z = -crown["rear"] * crown_s
    for k, at in enumerate(ARM_AT):
        n = sum(1 for i in range(1, REACHES + 1) if f"a{k}_{i}" in have)
        if n:
            rad, back = _way(at, [t * (1.0 if k % 2 == 0 else 0.62) for t in ARM_TILT], spin=ARM_SPIN)
            start = (rad[0] * ARM_RING * crown_s, rad[1] * ARM_RING * crown_s, rear_z)
            items = [(f"a{k}_{i}", "kraken_arm", "limb", round(K * ARM_ROOT * ARM_TAPER ** (i - 1), 4)) for i in range(1, n + 1)]
            out += CO.chain(items, start=start, back=back, side=rad, name=f"arm{k}", first_at_start=False)
    for k, at in enumerate(TENT_AT):
        n = sum(1 for i in range(1, STALKS + 1) if f"t{k}_{i}" in have)
        items = [(f"t{k}_{i}", "kraken_stalk", "limb", round(K * STALK_TAPER ** (i - 1), 4)) for i in range(1, n + 1)]
        if f"t{k}_club" in have:
            items.append((f"t{k}_club", "kraken_club", "tail", round(K * CLUB, 4)))
        if items:
            rad, back = _way(at, TENT_TILT, lifts=TENT_LIFT)
            start = (rad[0] * TENTACLE_RING * crown_s, rad[1] * TENTACLE_RING * crown_s, rear_z)
            out += CO.chain(items, start=start, back=back, side=(0.0, 1.0, 0.0), name=f"tent{k}", first_at_start=False)
    return out


def motion(c, sts):
    """Each station's share of the jet (colony.MOTION_FORMULA): the mantle's bands squeeze one after another from the
    tip to the collar; every reach of an arm or a tentacle sways across its own line, more toward its end and later."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    for name, ch in chains.items():
        if name == "mantle":
            for st in ch:
                out[st["id"]] = {"sq": (MOTION["mantle"]["radius_open"], MOTION["mantle"]["radius_squeezed"]),
                                 "lag": MOTION["mantle"]["lag_cycles_over_chain"] * st["u"]}
        elif name.startswith(("arm", "tent")):
            length = math.dist(ch[0]["p"], CO.tail_point(ch[-1]))
            arms = MOTION["arms"]
            for i, st in enumerate(ch):
                u = (i + 0.5) / len(ch)
                m = CO.quat_matrix(st["q"])
                across = (m[0][0], m[1][0], m[2][0])                      # the member's own x: out from the body's axis
                amp = arms["amplitude_tip"] * length * u ** arms["amplitude_pow"] * (0.5 if name.startswith("tent") else 1.0)
                hinge = (m[0][1], m[1][1], m[2][1])                       # its own y: the reach turns about it to lie along the wave
                out[st["id"]] = {"a": tuple(v * amp for v in across), "lag": arms["lag_cycles"] + u / arms["wavelength"],
                                 "tilt": math.atan(amp * 2 * math.pi / (arms["wavelength"] * length)), "hinge": hinge}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Charge", "Ruby")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "kraken_crown"}, "Space", "Ruby"),     # the crown at the arms' root
    ({"part": "kraken_tip"}, "Mass", "Blue"),
    ({"part": "kraken_mantle"}, "Mass", "Ruby"),     # the mantle: the armoured body
    ({"part": "kraken_arm"}, "Charge", "Ruby"),      # eight arms of hooks: Charge
    ({"part": "kraken_club"}, "Charge", "Blue"),     # the two clubs strike
    ({"part": "kraken_stalk"}, "Time", "Blue"),      # the two long feeding tentacles shoot out: Time
]
