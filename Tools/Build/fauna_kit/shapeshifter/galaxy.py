"""Where shapeshifters live: common at the galaxy's rim, rarer toward its centre.

The game's galaxy is the Milky Way in light years, the centre at the origin and Sol 26,000 ly out (HyperSea.cs). The
real disc is poorer in heavy elements the further out you go: iron falls by 0.071 +- 0.003 dex a kiloparsec between
5 and 20 kpc (Trentin et al. 2024, C-MetaLL VI, classical Cepheids). The rule here ties the share of fauna that are
shapeshifters to that measured gradient, so the map is the real galaxy's:

    metal(R) = 10 ^ (-GRADIENT * (R_kpc - SOL_kpc))          heavy elements against Sol's (science, measured)
    share(R) = min(1, AT_SOL * metal(R) ^ -FIXING)           shapeshifters among fauna (the game's, chosen)

AT_SOL (1 in 100 at Sol's radius) and FIXING (3.4: how strongly heavy elements fix a form) are CHOSEN numbers, a
co-owner's to tune. Inside 5 kpc the gradient is extrapolated (the real inner disc flattens); the rule keeps falling.

  python3 galaxy.py            the table and the checks
"""
import math

LY_PER_KPC = 3261.56
SOL_LY = 26000.0            # HyperSea.SolRadius
RIM_LY = 45000.0            # HyperSea.Dens: the disc thins past 45,000 ly (e-folding 3,000 ly)
TUMULT_LY = 2300.0          # Docs/Voyages/VOYAGE_BOARD.md
GRADIENT = 0.071            # dex per kpc, measured (Trentin et al. 2024); +- 0.003
AT_SOL = 0.01               # chosen
FIXING = 3.4                # chosen


def metal(r_ly):
    return 10 ** (-GRADIENT * (r_ly - SOL_LY) / LY_PER_KPC)


def share(r_ly, at_sol=AT_SOL, fixing=FIXING):
    return min(1.0, at_sol * metal(r_ly) ** -fixing)


def one_in(r_ly):
    return 1.0 / share(r_ly)


def table():
    rows = [("the centre", 0.0), ("Tumult", TUMULT_LY), ("10,000 ly", 10000.0), ("Sol", SOL_LY), ("35,000 ly", 35000.0),
            ("the rim (the disc thins)", RIM_LY), ("50,000 ly", 50000.0), ("55,000 ly", 55000.0)]
    return [dict(place=n, r_ly=r, metal=metal(r), share=share(r), one_in=one_in(r)) for n, r in rows]


def check():
    rs = [i * 500.0 for i in range(0, 121)]
    ss = [share(r) for r in rs]
    assert all(b >= a for a, b in zip(ss, ss[1:])), "the share must never fall going outward"
    assert abs(share(SOL_LY) - AT_SOL) < 1e-12
    assert share(RIM_LY) > 20 * share(SOL_LY) and share(0) < share(SOL_LY) / 20, "rim common, centre rare"
    lo, hi = share(RIM_LY, fixing=FIXING) / 1, None
    for g in (GRADIENT - 0.003, GRADIENT + 0.003):          # what the measurement's own error does to the rim
        v = min(1.0, AT_SOL * (10 ** (-g * (RIM_LY - SOL_LY) / LY_PER_KPC)) ** -FIXING)
        hi = v if hi is None else hi
        lo, hi = min(lo, v), max(hi, v)
    return dict(rim_share_range=[lo, hi], all_shapeshifters_from_ly=next(r for r in rs if share(r) >= 1.0))


if __name__ == "__main__":
    for r in table():
        print(f"{r['place']:28s} {r['r_ly']:8,.0f} ly   heavy elements x{r['metal']:.2f}   1 in {r['one_in']:,.1f}   ({100 * r['share']:.3g}%)")
    print(check())
