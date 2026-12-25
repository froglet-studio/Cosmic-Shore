"""Abyssal Lance (Giant: 20 to 30 crystals): a giant squid: a long torpedo mantle tipped by a great diamond fin, a huge
eye on each side of the head, a tight bundle of eight arms, and two far longer feeding tentacles ending in broad
clubs, all streaming behind as it jets.

THE REAL ANIMAL (Architeuthis dux, the giant squid): a child draws a long pointed bag with a fin like an arrowhead at
its point, two big eyes, a bunch of arms and two extra-long ones with paddles. It swims mantle first by jets; the
mantle is about a sixth of its length, the arms a quarter, and the two tentacles reach far beyond with clubs of toothed
suckers; its eyes, up to 27 cm, are the largest of any animal (Roper and Boss 1982, Scientific American 246:96;
Nilsson et al. 2012, Current Biology 22:683).
THE HYPERSEA'S (exaggerated where it counts): the mantle is LONG (four smooth bands and the fin cone, longer than the
head and arms together), so it reads as a squid, never the Veil Octopus's round bulb; the fin is a diamond nearly
three mantles wide (the signature: from above, an arrowhead); the eyes are globes almost as wide as the head, set
on its flanks; the eight arms are short, thick and held close; the two tentacles lie in the icon plane (x, the view
from above), outside the arms, and end in clubs several times their width. Fins, eyes, tentacles and clubs share
that one plane. It is the Time form of the Giants: the fastest jet in the HyperSea, and the tentacle strike.
It is not the Kraken (the Kaiju squid, whose small fins and thin mantle vanish in its own length): this one is
a third of the size, all mantle, fin and eye.

THE CREW (30): the fin; four mantle bands (b4 behind the fin to b1, the collar); the head (with eight arm roots);
two eyes; eight arms of two reaches (a root reach and a tapering tip); two tentacles of two stalks and a club.

WHAT WITHERS (first to go first, ORDER): the eight arm tips, round and round (30 -> 22); the far stalk of each
tentacle, so the clubs draw in (-> 20); the band behind the fin (-> 19); the eight arm reaches, down to the head's
own arm roots (-> 11). At 11 it is still the whole squid: the fin, three bands, the head with its crown of arm roots,
both eyes, both tentacles with their clubs. Then the clubs (-> 9), the stalks, two bands, the eyes, the collar and
the fin; the head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 5.0                                       # every member's base scale (chosen: the colony about one cell long)
BAND = {"b4": 1.0, "b3": 1.02, "b2": 1.03, "b1": 1.0}     # each mantle band's scale by its place: widest a little behind the middle
FIN, HEAD, EYE = 1.0, 1.0, 1.15
ARM, ARMTIP = 1.0, 0.92
STALK, CLUB = 1.0, 1.15
ARM_AT = [22.5 + 45.0 * k for k in range(8)]
ARM_TILT = [4.0, -7.0]                        # degrees out from straight back, by reach: a bundle that flares a little, then closes (chosen)
TENT_AT = [0.0, 180.0]                        # the tentacles in the icon plane, outside the arms
TENT_TILT = [12.0, 5.0, 1.5]                  # stalk, stalk, club: they splay clear of the arms, then run straight back (chosen)
EYE_AT = (23.0, -19.0)                        # each eye's globe centre: out from the axis, along it (head scale 1); the globe's radius is 13
ROUND = [0, 4, 2, 6, 1, 5, 3, 7]              # arms take turns, opposite pairs first
ARM_RING, TENTACLE_RING, TENTACLE_Z = 11.6, 16.0, -36.0      # parts/giant_squid_head.py: where the arms and tentacles leave the head

ORDER = ([f"a{k}_2" for k in ROUND] + ["t0_2", "t1_2", "b4"] + [f"a{k}_1" for k in ROUND]
         + ["t0_club", "t1_club", "t0_1", "t1_1", "b3", "b2", "eye0", "eye1", "b1", "fin"])
assert len(ORDER) == 29 and len(set(ORDER)) == 29

# How it moves (science). A squid swims by jets: the mantle's ring muscle squeezes the water out through the funnel,
# then the mantle springs back and refills. Gosline and DeMont (1985, Scientific American 252:96) measured Loligo's
# mantle opening about 5% past rest, then its circumference falling by about 30% in the power stroke, a third of the
# cycle, the refill the rest; the squeeze runs from the apex back to the collar. The fins beat to steer and brake
# (here they flex with the cone, chosen). The arms trail as a bundle; the tentacles trail outside them. Chosen: 0.35
# Hz (a Giant's beat, slower than Loligo's 1 to 2 Hz), the bands squeezing to 0.78, the fin cone to 0.9.
# Arms and tentacles are hanging chains, solved JOINT BY JOINT: each root reach turns about its own crystal (at the
# head's arm ring, which does not move) by a small tilt; each later reach rides the tail point of the one before (its
# amplitude and lag are that tail's sine), and adds its own tilt, so the wave grows toward the tips and the joints
# stay shut.
MOTION = {"kind": "pulse", "frequency_hz": 0.35, "squeeze_share": 0.33,
          "mantle": {"chain": "mantle", "radius_open": 1.05, "radius_squeezed": 0.78, "fin": [1.02, 0.9], "runs": "apex to collar",
                     "lag_cycles_over_chain": 0.25},
          "limbs": {"tilt_by_reach": [0.05, 0.09, 0.12], "lag_root": 0.3,
                    "formula": "reach 1 turns about its crystal by tilt cos(2 pi (f t - lag)); reach i+1 rides reach i's tail: a = |A sin + B cos|, lag shifted by atan2(B, A) / 2 pi"},
          "source": "Gosline and DeMont 1985, Jet-propelled swimming in squids, Scientific American 252:96; amplitudes and the beat chosen"}

COLONY = {"name": "Abyssal Lance", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "cuttlefish",
          "premise": "A giant squid: a long torpedo mantle tipped by a great diamond fin, huge eyes, eight close arms and two far longer clubbed tentacles streaming behind as it jets.",
          "science": "Architeuthis: jet propulsion, the mantle squeezing apex to collar a third of each cycle (Gosline and DeMont 1985); the largest eyes of any animal (Nilsson et al. 2012); two long tentacles with toothed clubs.",
          "motion": MOTION}


def _ray(at_deg):
    a = math.radians(at_deg)
    return (math.cos(a), math.sin(a), 0.0)


def _tilted(rad, deg):
    t = math.radians(deg)
    return (rad[0] * math.sin(t), rad[1] * math.sin(t), -math.cos(t))


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    head_s = S * HEAD
    head = CO.load_part("giant_squid_head")
    out = [{"id": "head", "part": "giant_squid_head", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "s": head_s,
            "chain": "head", "u": 0.0}]
    # the mantle: fin first, then the bands to the collar, set down so the collar's rear takes the head's neck
    items = [(b, "giant_squid_collar" if b == "b1" else "giant_squid_band", "body", round(S * BAND[b], 4)) for b in ("b4", "b3", "b2", "b1") if b in have]
    if "fin" in have:
        items.insert(0, ("fin", "giant_squid_fin", "body", round(S * FIN, 4)))
    if items:
        mantle = CO.chain(items, name="mantle")
        last = CO.load_part(items[-1][1])
        collar_z = last["rear"] * items[-1][3] + (head["front"] - head["nest"]) * head_s
        dz = collar_z - mantle[-1]["p"][2]
        for st in mantle:
            st["p"] = [st["p"][0], st["p"][1], round(st["p"][2] + dz, 2)]
        out += mantle
    # the eyes, on the head's flanks in the icon plane, each facing out
    for k, sx in ((0, 1.0), (1, -1.0)):
        if f"eye{k}" in have:
            r = EYE_AT[0] * head_s + (13.0 - 2.6) * S * EYE      # the crystal at the globe's outer pole (parts/giant_squid_eye.py: R 13, centre 10.4 behind it)
            out.append({"id": f"eye{k}", "part": "giant_squid_eye", "role": "sense", "p": [round(sx * r, 2), 0.0, round(EYE_AT[1] * head_s, 2)],
                        "q": CO.quat_facing((sx, 0.0, 0.0), (0.0, 0.0, 1.0)), "s": round(S * EYE, 4), "chain": f"eye{k}", "u": 0.0})
    ring_z = -head["rear"] * head_s
    for k, at in enumerate(ARM_AT):
        n = sum(1 for i in (1, 2) if f"a{k}_{i}" in have)
        if not n:
            continue
        rad = _ray(at)
        start = (rad[0] * ARM_RING * head_s, rad[1] * ARM_RING * head_s, ring_z)
        parts = [("giant_squid_arm", ARM), ("giant_squid_armtip", ARMTIP)]
        items = [(f"a{k}_{i}", parts[i - 1][0], "limb" if i < n else "tail", round(S * parts[i - 1][1], 4)) for i in range(1, n + 1)]
        out += CO.chain(items, start=start, back=lambda i, rad=rad: _tilted(rad, ARM_TILT[i]), side=rad, name=f"arm{k}", first_at_start=False)
    for k, at in enumerate(TENT_AT):
        items = [(f"t{k}_{i}", "giant_squid_stalk", "limb", round(S * STALK, 4)) for i in (1, 2) if f"t{k}_{i}" in have]
        if f"t{k}_club" in have:
            items.append((f"t{k}_club", "giant_squid_club", "tail", round(S * CLUB, 4)))
        if not items:
            continue
        rad = _ray(at)
        start = (rad[0] * TENTACLE_RING * head_s, rad[1] * TENTACLE_RING * head_s, TENTACLE_Z * head_s)
        tilts = [TENT_TILT[0 if it[0].endswith("_1") else 1 if it[0].endswith("_2") else 2] for it in items]
        out += CO.chain(items, start=start, back=lambda i, rad=rad, tilts=tilts: _tilted(rad, tilts[i]), side=rad, name=f"tent{k}",
                        first_at_start=False)
    return out



def motion(c, sts):
    """The mantle squeezes apex to collar; each arm and tentacle is a hanging chain solved joint by joint."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    mt = MOTION["mantle"]
    for name, ch in chains.items():
        if name == "mantle":
            for st in ch:
                sq = tuple(mt["fin"]) if st["id"] == "fin" else (mt["radius_open"], mt["radius_squeezed"])
                out[st["id"]] = {"sq": sq, "lag": mt["lag_cycles_over_chain"] * st["u"]}
        elif name.startswith(("arm", "tent")):
            tilts = MOTION["limbs"]["tilt_by_reach"]
            amp, lag = (0.0, 0.0, 0.0), MOTION["limbs"]["lag_root"]
            for i, st in enumerate(ch):
                m = CO.quat_matrix(st["q"])
                across = (m[0][0], m[1][0], m[2][0])          # the member's own x: out from the axis, in its chain's plane
                hinge = (m[0][1], m[1][1], m[2][1])           # its own y: it turns about this to swing across
                th = tilts[min(i, len(tilts) - 1)] * (0.6 if name.startswith("tent") else 1.0)
                out[st["id"]] = {"a": tuple(round(v, 4) for v in amp), "lag": round(lag, 4), "tilt": th, "hinge": hinge}
                # the next reach rides this one's tail: its sine is this crystal's sine plus the tilt's swing of the tail
                R = CO.load_part(st["part"])["rear"] * st["s"]
                back = (-m[0][2], -m[1][2], -m[2][2])
                swing = CO._cross(hinge, back)                # d(tail)/d(tilt) per radian, times R
                A = [amp[j] for j in range(3)]
                B = [swing[j] * R * th for j in range(3)]
                # a sin(phi) + b cos(phi) along `across`: project both onto the across direction of the swing
                ua = CO._unit(swing)
                a1 = sum(A[j] * ua[j] for j in range(3))
                b1 = sum(B[j] * ua[j] for j in range(3))
                M = math.hypot(a1, b1)
                amp = tuple(ua[j] * M for j in range(3))
                lag = lag - math.atan2(b1, a1) / (2 * math.pi)
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
# Time leads: the fastest jet in the HyperSea, the mantle and fin that make it, the eyes that see the far glow, and
# the arms that time the strike. Blue leads the domains: the deep water's own.
EXPRESSES = ("Time", "Blue")
RECIPE = [
    ({"part": "giant_squid_fin"}, "Time", "Blue"),      # the diamond fin: steering at speed
    ({"part": "giant_squid_band"}, "Time", "Blue"),     # the mantle: the jet
    ({"part": "giant_squid_collar"}, "Time", "Blue"),
    ({"part": "giant_squid_head"}, "Mass", "Gold"),     # the head and the arm roots: the anchor of the crown
    ({"part": "giant_squid_eye"}, "Time", "Gold"),      # the great eyes: they see the far glow first
    ({"part": "giant_squid_arm"}, "Time", "Blue"),      # the arms: the hold, timed to the strike
    ({"part": "giant_squid_armtip"}, "Charge", "Jade"),  # the arm tips: hooks
    ({"part": "giant_squid_stalk"}, "Space", "Blue"),   # the stalks: reach
    ({"part": "giant_squid_club"}, "Charge", "Blue"),   # the clubs strike, and sting
]
