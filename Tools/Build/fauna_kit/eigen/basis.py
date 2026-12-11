#!/usr/bin/env python3
"""THE CHOICE OF EIGENMODELS: correspondence and a full-rank basis chosen for meaning, over mesh genomes (genome.py).

    python3 basis.py match            # which strand is which across every body (the travel-minimizing assignment)
    python3 basis.py search           # the full-rank basis whose components read best, and the report
    python3 basis.py export <json>    # everything the page needs

Garrett, 2026-12-10: "we are not looking for dimension reduction ... we are looking for situations where degeneracy
produces more than one choice for principle components ... the choice of principle components that result in the
most meaningful component labels."

TWO FREEDOMS, kept apart because they do different things:

1. CORRESPONDENCE (what a straight line does). A genome is 32 strands, but which strand of the Shark is the partner of
   which strand of the Brittlestar is not given by the fits: any permutation of strands of a kind, either direction
   along a strand, and a turn of a tube by a third (of a ribbon by a half) describe the SAME mesh. These are exact
   degeneracies of the genome, and they decide what every straight line between two bodies looks like. `match` picks
   them so the corpus moves as little as possible along its lines (Hungarian assignment against a running mean, as a
   generalized Procrustes), and `viability` measures the lines.

2. THE BASIS (what the dials say). Every body is kept exactly: the basis spans the whole corpus (full rank, nothing
   truncated), so the two ends of any blend are the bodies themselves. Any orthonormal basis of that span is equally
   exact; PCA's is one choice, unique only where eigenvalues are well apart. `search` turns the basis freely inside
   near-degenerate eigenvalue groups and pays to mix eigenvalues far apart, looking for components that each read as
   one nameable quality of the body (a label correlation one-hot per component) and move few strands (local).
   A straight line is a straight line in every basis, so this choice changes the names, never the bodies.
"""
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import genome as G  # noqa: E402

WORK = os.environ.get("BASIS_WORK", "/tmp/genome_basis")
KEYS = ("ctrl", "width", "roll", "centre", "L", "trunk", "u", "off")


def load_fits():
    """{name: [genome dicts by seed]} from genome.py's fits."""
    out = {}
    for f in sorted(glob.glob(os.path.join(G.OUT, "*.npz"))):
        z = np.load(f)
        g = {k: np.array(z[k]) for k in KEYS}
        g["err"] = json.loads(str(z["err"]))
        g["seed"] = int(z["seed"])
        out.setdefault(str(z["name"]), []).append(g)
    for v in out.values():
        v.sort(key=lambda g: g["seed"])
    return out


# ------------------------------------------------------------------ 1. correspondence

def centre_lines(g, m=12):
    """(NS, m, 3) strand centrelines, resampled, in the normalized body frame."""
    B = G.bspline_matrix(G.NC, m)
    return np.einsum("rc,scd->srd", B, g["ctrl"])


LIMBS = [i for i in range(1, G.NR)]       # limb i = tube NR+i with ribbon i on it; limb 0 is the trunk with ribbon 0


def absolute_np(g):
    import torch
    with torch.no_grad():
        c = G.absolute(torch.as_tensor(g["trunk"], dtype=torch.float32), torch.as_tensor(g["u"], dtype=torch.float32),
                       torch.as_tensor(g["off"], dtype=torch.float32), torch.tensor(G.bspline_matrix(), dtype=torch.float32))
    return c.numpy()


def oriented(g, perm, flip, roll_shift):
    """The same mesh, renamed: limb i of the result is limb perm[i] of g (its tube and its ribbon together); flip
    reverses the trunk (its children's joins move to 1 - u); roll_shift turns strands by a third or a half."""
    sl = np.arange(G.NS)
    for i in range(1, G.NR):
        sl[i] = perm[i]
        sl[G.NR + i] = G.NR + perm[i]
    h = {k: (np.array(g[k])[sl].copy() if k in ("width", "roll", "u", "off") else np.array(g[k]).copy()) for k in ("width", "roll", "u", "off", "trunk")}
    h.update(centre=g["centre"], L=g["L"])
    if flip:
        h["trunk"] = h["trunk"][::-1].copy()
        h["width"][G.TRUNK] = h["width"][G.TRUNK][::-1]
        h["roll"][G.TRUNK] = -h["roll"][G.TRUNK][::-1]
        kids = [s for s in range(G.NS) if G.PARENT[s] == G.TRUNK]
        h["u"][kids] = 1 - h["u"][kids]
    h["roll"] = h["roll"] + roll_shift[:, None]
    h["ctrl"] = absolute_np(h)
    return h


def _assign(g, ref):
    from scipy.optimize import linear_sum_assignment
    best = None
    for flip in (False, True):
        h = oriented(g, np.arange(G.NR), flip, np.zeros(G.NS))
        A, R_ = centre_lines(h), centre_lines(ref)
        lc = lambda s1, s2: ((A[s1] - R_[s2]) ** 2).sum(-1).mean()
        cost = np.array([[lc(G.NR + i, G.NR + j) + lc(i, j) for j in LIMBS] for i in LIMBS])
        rr, cc = linear_sum_assignment(cost.T)                         # ref limb rr <- my limb cc
        perm = np.arange(G.NR)
        perm[np.array(LIMBS)[rr]] = np.array(LIMBS)[cc]
        tot = cost[cc, rr].sum() + lc(G.TRUNK, G.TRUNK) + lc(0, 0)
        if best is None or tot < best[0]:
            best = (tot, perm, flip)
    tot, perm, flip = best
    h = oriented(g, perm, flip, np.zeros(G.NS))
    step = np.array([2 * math.pi / k for k in G.SIDES])
    shift = np.round((ref["roll"].mean(1) - h["roll"].mean(1)) / step) * step
    return oriented(g, perm, flip, shift), float(tot / G.NR)


NEG_SLACK = 1.0      # a fit may stand in for a body only if its skin is within 1 point of the body's best negative space


def _respect_space(alts):
    """Indices of the fits whose negative space (skin more than 1% off the body) is within NEG_SLACK of the best:
    a degenerate alternative is a free choice only among fits that are equally good, and a ribbon across a hole is not."""
    ns = [(a.get("err") or {}).get("negative_space_pct") for a in alts]
    if any(v is None for v in ns):
        return set(range(len(alts)))
    best = min(ns)
    return {i for i, v in enumerate(ns) if v <= best + NEG_SLACK}


def match(fits, rounds=6, pick=None):
    """Bring every body to one correspondence. pick: {name: seed index} (default 0). Returns {name: genome}."""
    names = sorted(fits)
    pick = pick or {}
    gs = {n: fits[n][pick.get(n, 0)] for n in names}
    ref = gs["Shark"] if "Shark" in gs else gs[names[0]]
    for rnd in range(rounds):
        out, cost = {}, []
        for n in names:
            ok = _respect_space(fits[n])                                    # only fits that keep their skin on the body
            alts = [_assign(f, ref) + (i,) for i, f in enumerate(fits[n]) if i in ok]   # each an equally exact choice
            h, c, i = min(alts, key=lambda a: a[1])
            h["err"] = fits[n][i]["err"]
            out[n] = h
            pick[n] = i
            cost.append(c)
        ref = {k: np.mean([out[n][k] for n in names], 0) for k in ("ctrl", "width", "roll", "trunk", "u", "off")}
        print("match round", rnd, "mean strand distance", round(float(np.mean(cost)), 5), flush=True)
    print("fits chosen among alternatives:", {n: i for n, i in pick.items() if len(fits[n]) > 1}, flush=True)
    return out


# ------------------------------------------------------------------ genome vectors

ROLL_W = 0.02          # a roll of one radian counts as 2% of the body: it turns a thin ribbon, it hardly moves a vertex
WIDTH_W = 3.0


def vec(g):
    """The numbers a straight line runs along: the trunk's control points, then every other strand's join (u, scaled)
    and its control points from that join, widths, rolls, and the size. Joins and offsets are RELATIVE, so a blend
    moves each part with what it hangs on."""
    return np.concatenate([g["trunk"].ravel(), U_W * g["u"].ravel(), g["off"].ravel(), WIDTH_W * g["width"].ravel(),
                           ROLL_W * g["roll"].ravel(), [0.3 * math.log(g["L"])]])


U_W = 0.3
DIM = G.NC * 3 + G.NS + G.NS * (G.NC - 1) * 3 + 2 * G.NS * G.NC + 1


def unvec(x, centre=(0, 0, 0)):
    i = 0

    def take(n, shape):
        nonlocal i
        a = x[i:i + n].reshape(shape)
        i += n
        return a
    g = {"trunk": take(G.NC * 3, (G.NC, 3)), "u": np.clip(take(G.NS, (G.NS,)) / U_W, 0, 1), "off": take(G.NS * (G.NC - 1) * 3, (G.NS, G.NC - 1, 3)),
         "width": np.clip(take(G.NS * G.NC, (G.NS, G.NC)) / WIDTH_W, 1e-4, None), "roll": take(G.NS * G.NC, (G.NS, G.NC)) / ROLL_W}
    g["L"] = math.exp(x[i] / 0.3)
    g["centre"] = np.asarray(centre, float)
    g["ctrl"] = absolute_np(g)
    return g


# ------------------------------------------------------------------ viability of straight lines

def mesh_norm(g):
    """Template vertices in the normalized frame (no centre, no scale)."""
    V, _ = G.decode(dict(g, centre=np.zeros(3), L=1.0))
    return V


def viability(ga, gb, ts=(0.25, 0.5, 0.75)):
    """How a straight line from ga to gb behaves. travel: mean vertex path (of the body's length); shrink: the worst
    strand's length on the line against the shorter of its two ends (below 1: it crumples on the way); apart: share of strands that drift off the body
    (centre further than 0.25 from every other strand's) at any t, the fragments an iso-surface made."""
    xa, xb = vec(ga), vec(gb)
    Va, Vb = mesh_norm(ga), mesh_norm(gb)
    travel = float(np.linalg.norm(Vb - Va, axis=1).mean())
    la = np.linalg.norm(np.diff(centre_lines(ga, 24), axis=1), axis=-1).sum(1)
    lb = np.linalg.norm(np.diff(centre_lines(gb, 24), axis=1), axis=-1).sum(1)
    worst_shrink, apart = 1.0, 0.0
    for t in ts:
        g = unvec((1 - t) * xa + t * xb)
        cl = centre_lines(g, 24)
        lm = np.linalg.norm(np.diff(cl, axis=1), axis=-1).sum(1)
        worst_shrink = min(worst_shrink, float((lm / np.maximum(np.minimum(la, lb), 1e-3)).min()))      # a strand crumpling mid-way
        d = np.sqrt(((cl[:, None, :, None] - cl[None, :, None]) ** 2).sum(-1)).min((-1, -2))
        np.fill_diagonal(d, np.inf)
        apart = max(apart, float((d.min(1) > 0.25).mean()))
    return {"travel": travel, "shrink": worst_shrink, "apart": apart}


# ------------------------------------------------------------------ labels a person can read

def labels(names, recs, gs):
    """{label: (n,) values}: what the body is (family, element, game) and how it is shaped (read off its genome)."""
    Y = {}
    fams = sorted({recs[n]["family"] for n in names})
    for f in fams:
        Y[f"one of: {f}"] = np.array([1.0 if recs[n]["family"] == f else 0.0 for n in names])
    for el in ("Charge", "Mass", "Space"):
        Y[f"{el} form"] = np.array([1.0 if recs[n].get("element") == el else 0.0 for n in names])
    Y["in the game"] = np.array([1.0 if recs[n].get("in_game") else 0.0 for n in names])
    Y["size"] = np.array([math.log(gs[n]["L"]) for n in names])
    geo = {}
    for n in names:
        for k, v in geo_of(gs[n]).items():
            geo.setdefault(k, []).append(v)
    for k, v in geo.items():
        Y[k] = np.array(v, float)
    return {k: v for k, v in Y.items() if v.std() > 1e-9}


def geo_of(g):
    """Shape qualities read off a genome's own mesh (normalized frame), each a number a person can check by eye."""
    from scipy.spatial import cKDTree
    V = mesh_norm(g)
    mu = V.mean(0)
    w_, evec = np.linalg.eigh(np.cov((V - mu).T))
    ev = np.sort(w_)[::-1]
    out = {"long for its girth": math.log(math.sqrt(ev[0] / max(ev[1], 1e-9))),
           "flat (a disc or a sheet)": math.log(math.sqrt(ev[1] / max(ev[2], 1e-9)))}
    ax = evec[:, int(np.argmin(w_))]                                    # the short axis: what arms would ring
    P = V - mu
    u = np.cross(ax, [1, 0, 0] if abs(ax[0]) < 0.9 else [0, 1, 0]); u /= np.linalg.norm(u)
    w = np.cross(ax, u)
    th, rr = np.arctan2(P @ w, P @ u), np.hypot(P @ u, P @ w)
    out["arms radiate round an axis"] = max(abs(np.sum(rr * np.exp(1j * k * th))) / (rr.sum() + 1e-9) for k in range(3, 9))
    cl = centre_lines(g, 24)
    tang = np.diff(cl, axis=1)
    cosang = (tang[:, 1:] * tang[:, :-1]).sum(-1) / (np.linalg.norm(tang[:, 1:], axis=-1) * np.linalg.norm(tang[:, :-1], axis=-1) + 1e-9)
    out["coiled, curling strands"] = float(np.median(np.arccos(np.clip(cosang, -1, 1)).sum(1)))
    out["wide ribbons"] = float(g["width"][:G.NR].mean())
    out["strands reach far from the body"] = float(np.percentile(np.linalg.norm(P, axis=1), 95))
    mir = V.copy(); mir[:, 0] = 2 * mu[0] - mir[:, 0]
    out["a mirror-image pair of sides"] = -float(cKDTree(V).query(mir)[0].mean())
    out["bulk forward (a head)"] = float((P[:, 2] ** 3).mean() / ((P[:, 2] ** 2).mean() ** 1.5 + 1e-9))
    return out


def dial_check(mu, Q, C, rep, steps=(-2, -1, 0, 1, 2)):
    """Does each dial do what its name says? For a component named after a shape quality, decode the mean body moved
    along it and see if that quality rises (or falls, by the sign) the whole way: Spearman's rho of the steps."""
    from scipy.stats import spearmanr
    out = []
    for j, x in enumerate(rep):
        sd = C[:, j].std()
        vals = [geo_of(unvec(mu + s * sd * Q[:, j])).get(x["label"]) for s in steps]
        if vals[0] is None:
            out.append(None)
            continue
        out.append(float(x["sign"] * spearmanr(steps, vals).correlation))
    return out


# ------------------------------------------------------------------ 2. the full-rank basis, chosen for meaning

def search(X, Y, owner, iters=3000, gap_cost=1.0, seed=0, log=True):
    """X (n, D) genome vectors (matched), Y {label: (n,)}, owner (D,) strand index of each coordinate (-1 for none).
    Returns (mean, Q (D, r) orthonormal full-rank basis, eigenvalues, report)."""
    import torch
    mu = X.mean(0)
    Xc = X - mu
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    r = int((S > S[0] * 1e-6).sum())                                    # every direction the corpus spans: nothing dropped
    V0 = Vt[:r].T
    lam = S[:r] ** 2 / (len(X) - 1)
    C0 = Xc @ V0                                                        # PCA coefficients
    Ym = np.stack([(v - v.mean()) / v.std() for v in Y.values()], 1)
    lab = list(Y)
    # what each direction DOES to the readable shape qualities, at the mean body: d quality / d coefficient
    gk = list(geo_of(unvec(mu)))
    J = np.zeros((len(lab), r))
    sdq = {k: np.std(Y[k]) for k in gk if k in Y}
    for i in range(r):
        h = 0.5 * math.sqrt(lam[i])
        up, dn = geo_of(unvec(mu + h * V0[:, i])), geo_of(unvec(mu - h * V0[:, i]))
        for k in sdq:
            J[lab.index(k), i] = (up[k] - dn[k]) / (2 * h) * math.sqrt(lam[i]) / (sdq[k] + 1e-12)
    Jn = J / (np.linalg.norm(J, axis=1, keepdims=True) + 1e-12)
    is_geo = np.array([k in sdq for k in lab], float)
    torch.manual_seed(seed)
    A = torch.zeros(r, r, requires_grad=True)
    with torch.no_grad():
        A.add_(1e-3 * torch.randn(r, r))
    Ct = torch.tensor(C0, dtype=torch.float32)
    Yt = torch.tensor(Ym, dtype=torch.float32)
    L = torch.tensor(np.log(lam), dtype=torch.float32)
    gap = (L[:, None] - L[None]) ** 2                                    # mixing far-apart eigenvalues costs
    own = torch.tensor(owner)
    V0t = torch.tensor(V0, dtype=torch.float32)
    Jt = torch.tensor(Jn, dtype=torch.float32)
    geo_t = torch.tensor(is_geo, dtype=torch.float32)
    opt = torch.optim.Adam([A], lr=0.01)
    for it in range(iters):
        R = torch.matrix_exp(A - A.T)
        C = Ct @ R
        Cz = (C - C.mean(0)) / (C.std(0) + 1e-9)
        cor = Cz.T @ Yt / (len(X) - 1)                                   # (r, labels)
        eff = (R.T @ Jt.T) ** 2                                          # (r, labels): cos^2 of a component with a quality's gradient
        c2 = cor ** 2 * (1 - geo_t) + 0.5 * (cor ** 2 + eff) * geo_t     # a shape quality must also be what the dial DOES
        p = c2 / (c2.sum(1, keepdim=True) + 1e-9)
        clarity = (c2.max(1).values * (p ** 2).sum(1)).sum()             # each component: one label, strongly
        Q = V0t @ R
        e = Q[own >= 0] ** 2
        per = torch.zeros(G.NS, r).index_add_(0, own[own >= 0], e)
        per = per / (per.sum(0, keepdim=True) + 1e-9)
        local = (per ** 2).sum(0).mean()                                 # each component moves few strands
        mixing = ((R ** 2) * gap).sum() / r
        loss = -clarity - 2.0 * local + gap_cost * mixing
        opt.zero_grad(); loss.backward(); opt.step()
        if log and it % 500 == 0:
            print(it, f"clarity {clarity.item():.2f} local {local.item():.3f} mixing {mixing.item():.3f}", flush=True)
    with torch.no_grad():
        R = torch.matrix_exp(A - A.T).numpy()
    Q = V0 @ R
    C = Xc @ Q
    order = np.argsort(-C.var(0))
    Q, C = Q[:, order], C[:, order]
    rep = report(C, Ym, lab)
    rep0 = report(C0, Ym, lab)
    return mu, Q, C, lam, rep, rep0, V0, C0


def anchored(X, Y, gap_tol=0.35, alpha=1.0):
    """The label-anchored full-rank basis. For each readable quality, the direction in the corpus's span that tracks it
    (ridge regression in PCA coordinates; for a shape quality averaged with what moving the mean body actually does to
    it). Greedily, the quality that is predicted best out of sample AND carries the most corpus variance takes the next
    dial; the rest are made orthogonal to it. Dials no quality claims are the PCA of what is left. Every dial set is
    orthonormal and spans the whole corpus, so every body is still exact.
    gap_tol: how far (in log eigenvalue) a dial may reach from the eigenvalues it replaces before it counts as leaving
    the degenerate freedom; reported, not enforced."""
    mu = X.mean(0)
    Xc = X - mu
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    r = int((S > S[0] * 1e-6).sum())
    V0 = Vt[:r].T
    lam = S[:r] ** 2 / (len(X) - 1)
    C0 = Xc @ V0
    Z = C0 / math.sqrt(lam.sum())                                       # PCA coordinates, NOT whitened: the ridge prefers directions the corpus really spreads along
    lab = list(Y)
    gk = set(geo_of(unvec(mu)))
    dirs, loo = {}, {}
    n = len(X)
    ZZ = Z.T @ Z
    for k in lab:
        y = (Y[k] - Y[k].mean()) / Y[k].std()
        best = None
        folds = np.arange(n) % 10
        for a_ in (1e-3, 1e-2, 1e-1, 1.0):                              # the ridge strength that predicts best out of sample
            pred = np.zeros(n)
            for f in range(10):                                         # ten-fold: each tenth predicted by a fit to the rest
                tr_, te_ = folds != f, folds == f
                zm, ym = Z[tr_].mean(0), y[tr_].mean()
                Zt_ = Z[tr_] - zm
                A = Zt_.T @ Zt_ + a_ * np.trace(ZZ) / r * np.eye(r)
                b_ = np.linalg.solve(A, Zt_.T @ (y[tr_] - ym))
                pred[te_] = (Z[te_] - zm) @ b_ + ym
            c_ = float(np.corrcoef(pred, y)[0, 1])
            if best is None or c_ > best[0]:
                best = (c_, np.linalg.solve(ZZ + a_ * np.trace(ZZ) / r * np.eye(r), Z.T @ y))
        loo[k], beta = best
        d = beta / np.linalg.norm(beta)
        if k in gk:                                                     # and what the direction DOES at the mean body
            h = 0.5
            g = np.zeros(r)
            for i in range(r):
                if lam[i] < lam[0] * 1e-4:
                    continue
                st_ = h * math.sqrt(lam[i])
                g[i] = (geo_of(unvec(mu + st_ * V0[:, i]))[k] - geo_of(unvec(mu - st_ * V0[:, i]))[k]) / (2 * st_)
            if np.linalg.norm(g) > 0:
                g = g * np.sqrt(lam)                                    # per unit of each direction's own spread
                g = g / np.linalg.norm(g)
                d = d + g * np.sign(d @ g if d @ g else 1.0)
                d = d / np.linalg.norm(d)
        dirs[k] = d
    chosen, basis = [], []
    left = [k for k in lab if loo[k] > 0.3]
    while left:
        best, bs, bd = None, -1, None
        for k in left:
            d = dirs[k].copy()
            for b in basis:
                d -= (d @ b) * b
            if np.linalg.norm(d) < 0.3:                                 # mostly claimed already by earlier dials
                continue
            d /= np.linalg.norm(d)
            share = float((d ** 2 * lam).sum() / lam.sum())             # the corpus variance this dial carries
            score = loo[k] * math.sqrt(share)
            if score > bs:
                best, bs, bd = k, score, d
        if best is None:
            break
        chosen.append(best)
        basis.append(bd)
        left.remove(best)
    B = np.array(basis).T if basis else np.zeros((r, 0))
    P = np.eye(r) - B @ B.T                                             # the rest: PCA of what no quality claims
    Cr = C0 @ P
    _, _, vt = np.linalg.svd(Cr, full_matrices=False)
    rest = [v for v in vt if np.linalg.norm(P @ v) > 0.5][: r - B.shape[1]]
    R = np.concatenate([B, np.array(rest).T], 1) if rest else B
    R, _ = np.linalg.qr(R)                                              # exact orthonormality
    R = R * np.sign(np.sum(R * np.concatenate([B, np.array(rest).T], 1), 0))
    Q = V0 @ R
    C = Xc @ Q
    named = len(chosen)
    reach = []
    for j in range(R.shape[1]):
        lj = float((R[:, j] ** 2 * np.log(lam)).sum())                  # the log-eigenvalue this dial sits at
        reach.append(lj)
    return mu, Q, C, lam, chosen, loo, V0, C0, reach, named


def report(C, Ym, lab):
    Cz = (C - C.mean(0)) / (C.std(0) + 1e-9)
    cor = Cz.T @ Ym / (len(C) - 1)
    out = []
    for j in range(C.shape[1]):
        k = int(np.argmax(np.abs(cor[j])))
        srt = np.sort(np.abs(cor[j]))[::-1]
        out.append({"label": lab[k], "sign": int(np.sign(cor[j, k])), "r": float(abs(cor[j, k])), "second": float(srt[1]), "var": float(C[:, j].var())})
    return out


def owners():
    """Strand index of each genome coordinate (vec's layout); -1 for the size number."""
    o = [np.full(G.NC * 3, G.TRUNK), np.arange(G.NS), np.repeat(np.arange(G.NS), (G.NC - 1) * 3), np.repeat(np.arange(G.NS), G.NC),
         np.repeat(np.arange(G.NS), G.NC), [-1]]
    return np.concatenate(o).astype(int)


# ------------------------------------------------------------------ export for the page

def _f16(a):
    import base64
    return base64.b64encode(np.ascontiguousarray(np.asarray(a, np.float32).astype(np.float16)).tobytes()).decode()


def chamfer_pct(g, rec):
    """The symmetric surface distance the PCA and neural pages measured, between the genome's mesh and the shipped
    mesh, as % of the body length (space.py's L): comparable across the three pages."""
    import surface as SF
    from scipy.spatial import cKDTree
    V, T = G.decode(g)
    A = SF.surface_points([(V, T)], 0.004 * rec["L"])
    B = SF.surface_points([rec["mesh"]], 0.004 * rec["L"])
    return 100 * 0.5 * (cKDTree(B).query(A)[0].mean() + cKDTree(A).query(B)[0].mean()) / rec["L"]


def _lines(gs, names, pairs):
    rows = [viability(gs[names[a]], gs[names[b]]) for a, b in pairs]
    tr = np.array([r["travel"] for r in rows]); ap = np.array([r["apart"] for r in rows]); sr = np.array([r["shrink"] for r in rows])
    return {"travel": float(np.median(tr)), "apart_pct": float(100 * (ap > 0).mean()), "shrink_med": float(np.median(sr)), "shrink_p5": float(np.percentile(sr, 5))}


def _names(rep, C, names, Y, named=None):
    out = []
    for j, x in enumerate(rep):
        o = np.argsort(C[:, j])
        lo, hi = [names[i] for i in o[:2]], [names[i] for i in o[::-1][:2]]
        if x["sign"] < 0:
            lo, hi = hi, lo
        lab = x["label"][8:] if x["label"].startswith("one of: ") else x["label"]
        if named is not None and j >= named:
            out.append({"name": f"unnamed variation {j + 1 - named}", "read": "", "lo": "one end: " + ", ".join([names[i] for i in o[:2]]),
                        "hi": "other end: " + ", ".join([names[i] for i in o[::-1][:2]]), "sign": 1})
            continue
        read = f"r {x['r']:.2f}" + (f", {x['loo']:.2f} out of sample" if "loo" in x else "")
        out.append({"name": lab, "read": read, "lo": "less: " + ", ".join(lo), "hi": "more: " + ", ".join(hi), "sign": x["sign"]})
    return out


def export(path):
    import base64
    fits = load_fits()
    gs = np.load(os.path.join(WORK, "matched.npy"), allow_pickle=True).item()
    bz = np.load(os.path.join(WORK, "basis.npy"), allow_pickle=True).item()
    recs = G.bodies(("fauna",), base_only=False)
    names = bz["names"]
    order = sorted(range(len(names)), key=lambda i: (recs[names[i]]["family"], names[i]))
    names_o = [names[i] for i in order]
    Xm = np.array([vec(gs[n]) for n in names_o])
    Xr = np.array([vec(fits[n][0]) for n in names_o])
    rng = np.random.default_rng(1)
    pairs = [tuple(rng.choice(len(names_o), 2, replace=False)) for _ in range(int(os.environ.get("PAIRS", 300)))]
    raw = {n: fits[n][0] for n in names_o}
    Lm, Lr = _lines(gs, names_o, pairs), _lines(raw, names_o, pairs)
    print("lines", Lm, Lr, flush=True)
    fit = {}
    for n in names_o:
        e = dict(gs[n].get("err") or fits[n][0]["err"])
        fit[n] = e
    ex = [n for n in ("Shark", "Brittlestar", "Worm Colony Head", "Worm Colony Segment", "Worm Colony Tail", "Clawfish", "QuadFish", "Tadpole") if n in gs]
    ch = {n: chamfer_pct(gs[n], recs[n]) for n in ex}
    pca = {"Shark": 2.7, "Brittlestar": 1.8, "Worm Colony": 1.0, "Clawfish": 1.9, "QuadFish": 7.7, "Tadpole": 2.4}
    neural = {"Shark": 1.1, "Brittlestar": 1.2, "Worm Colony": 1.2, "Clawfish": 0.8, "QuadFish": 2.5, "Tadpole": 1.0}
    fit_table = [["Shipped creature", "Mesh genome", "Neural (SDF)", "PCA, 24 a part"]]
    for n in ex:
        fit_table.append([n, f"{ch[n]:.2f}%", f"{neural[n]:.1f}%" if n in neural else "", f"{pca[n]:.1f}%" if n in pca else ""])
    bv = [fit[n]["body_verts"] for n in names_o]
    nd = [fit[n]["normal_deg"] for n in names_o]
    fit_table.append([f"All {len(names_o)} fauna: shipped vertex to genome (median)", f"{np.median(bv):.2f}%", "", ""])
    fit_table.append(["Face normals, mean turn (median body)", f"{np.median(nd):.0f}°", "", ""])
    ns = [fit[n].get("negative_space_pct") for n in names_o if fit[n].get("negative_space_pct") is not None]
    if ns:
        fit_table.append(["Skin more than 1% off the body (median body)", f"{np.median(ns):.1f}%", "", ""])
    furn = furniture_before_after(names_o, recs)
    if furn:
        fit_table.append(["Skin inside a prism or the crystal (median body; worst)", f"{furn['after_med']:.1f}%; {furn['after_max']:.1f}%", "", ""])
    line_table = [[f"Across {len(pairs)} random pairs", "Searched", "As fitted"],
                  ["Vertex travel, median (body lengths)", f"{Lm['travel']:.3f}", f"{Lr['travel']:.3f}"],
                  ["Lines that leave a strand alone", f"{Lm['apart_pct']:.1f}%", f"{Lr['apart_pct']:.1f}%"],
                  ["Most-crumpled strand keeps of its length, median", f"{100 * Lm['shrink_med']:.0f}%", f"{100 * Lr['shrink_med']:.0f}%"],
                  ["... in the worst 5% of lines", f"{100 * Lm['shrink_p5']:.0f}%", f"{100 * Lr['shrink_p5']:.0f}%"],
                  ["Vertices at every point of every line", f"{G.NVERT:,}", f"{G.NVERT:,}"]]
    Y = bz["labels"]
    rep, rep0 = bz["rep"], bz["rep0"]
    dc, dc0 = bz.get("dial", []), bz.get("dial0", [])
    r = bz["Q"].shape[1]

    named = int(bz.get("named", 0))
    tv, tv0 = bz["C"].var(0).sum(), bz["C0"].var(0).sum()
    k_ = [v for v in dc[:named] if v is not None]
    k0 = [v for v in dc0[:named] if v is not None]
    basis_table = [["First dials (both bases full rank: every body exact)", "Dials", "Read clearly (|r| > 0.6)", "Shape dials that move as named", "Corpus variance they carry"],
                   ["Named by quality (out of sample r median " + f"{np.median([x['loo'] for x in rep[:named]]):.2f})", f"{named}",
                    f"{sum(x['r'] > 0.6 for x in rep[:named])} of {named}", f"{sum(v > 0.8 for v in k_)} of {len(k_)}", f"{100 * bz['C'][:, :named].var(0).sum() / tv:.0f}%"],
                   ["PCA as it comes, its first " + str(named), f"{named}", f"{sum(x['r'] > 0.6 for x in rep0[:named])} of {named}",
                    f"{sum(v > 0.8 for v in k0)} of {len(k0)}", f"{100 * bz['C0'][:, :named].var(0).sum() / tv0:.0f}%"]]
    mu = bz["mu"]
    sdC, sdC0 = bz["C"].std(0), bz["C0"].std(0)
    bases = [{"title": "Chosen for meaning", "Q": _f16(bz["Q"]), "C": _f16(bz["C"]), "r": r, "sd": [float(v) for v in sdC],
              "names": _names(rep, bz["C"], names, Y, named),
              "lede": f"All {r} directions the {len(names)} bodies span, none dropped, so every body is exactly a setting of these dials. The first {named} are each the direction that tracks one quality, chosen greedily by how well it predicts that quality on bodies it was not fitted to (r out of sample) and how much the corpus really spreads along it; for a shape quality the direction is also what moving the average body actually does to it. The rest are the PCA of what no quality claims."},
             {"title": "PCA as it comes", "Q": _f16(bz["V0"]), "C": _f16(bz["C0"]), "r": r, "sd": [float(v) for v in sdC0],
              "names": _names(rep0, bz["C0"], names, Y),
              "lede": f"The same {r} directions as PCA returns them, ordered by variance, named the same way for comparison."}]
    real = {}
    for n in ("Shark", "Brittlestar", "Worm Colony Head", "Worm Colony Segment", "Worm Colony Tail", "Manta"):
        if n not in recs or n not in gs:
            continue
        v, t = recs[n]["mesh"]
        g = gs[n]
        vn = (np.asarray(v, float) - g["centre"]) / g["L"]
        real[n] = {"v": _f16(vn), "t": base64.b64encode(np.asarray(t, np.uint32).tobytes()).decode()}
    fam = [recs[n]["family"] for n in names_o]
    data = {"ns": G.NS, "nr": G.NR, "nc": G.NC, "rings": G.RINGS, "sides": G.SIDES, "roll_w": ROLL_W, "width_w": WIDTH_W,
            "u_w": U_W, "dim": DIM, "trunk": G.TRUNK, "parent": G.PARENT,
            "meta": [{"name": n, "family": f, "element": recs[n].get("element"), "in_game": bool(recs[n].get("in_game"))} for n, f in zip(names_o, fam)],
            "genomes": _f16(Xm), "unmatched": _f16(Xr), "mu": _f16(mu), "bases": bases, "fit": fit, "real": real,
            "lines": {"matched": Lm, "raw": Lr}, "fit_table": fit_table, "line_table": line_table, "basis_table": basis_table}
    # the basis was fitted on bz order; the page reads coefficients from the genome itself (x - mu) . Q, so order does not matter
    data["text"] = texts(len(names_o), r, Lm, Lr, ch, np.median(bv), furn)
    json.dump(data, open(path, "w"), separators=(",", ":"))
    print("wrote", path, os.path.getsize(path) // 1024, "KB", fit_table, line_table, basis_table)


def furniture_before_after(names, recs):
    """Share of each genome's skin inside its prisms or crystal, before the furniture term (BEFORE_DIR's fits) and now:
    the same measure (furniture.inside_share, faces past half a percent of the body deep) on both."""
    import furniture as FU
    before_dir = os.environ.get("BEFORE_DIR", "/tmp/genome_v3")
    shelved = set(n for n in names if recs[n]["family"].startswith("Shelved"))
    b, a, both = {}, {}, []
    for n in names:
        fu = G.furniture(recs[n])
        if fu is None or n in shelved:
            continue
        safe = "".join(ch if ch.isalnum() else "_" for ch in n)
        for d, out in ((G.OUT, a), (before_dir, b)):
            fs = sorted(glob.glob(os.path.join(d, safe + ".*.npz")))
            if fs:
                g = dict(np.load(fs[0], allow_pickle=True))
                v, t = G.decode(g)
                out[n] = FU.inside_share(v, t, fu, 0.005 * float(g["L"]))
        if n in a and n in b:
            both.append(n)
    if not a:
        return None
    swallowed = sorted(n for n in a if a[n] > 90)             # the crystal (one world size, §64) is bigger than the body
    both = [n for n in both if n not in swallowed]
    A = np.array([a[n] for n in a if n not in swallowed])
    out = {"after_med": float(np.median(A)), "after_max": float(A.max()), "n": len(A), "swallowed": swallowed}
    if both:
        out.update(before_med=float(np.median([b[n] for n in both])), after_both_med=float(np.median([a[n] for n in both])),
                   better=sum(a[n] < b[n] for n in both), both=len(both))
    print("furniture", out, flush=True)
    return out


def texts(n, r, Lm, Lr, ch, med, furn=None):
    fu = ""
    if furn and furn.get("both"):
        fu = (f" Prisms and the crystal: the skin is now kept out of them too (the body's own skin inside them is no target, since some shipped and grown bodies run "
              f"their skin through their own prisms). Across the {furn['both']} kept bodies the median share of skin inside a prism or the crystal went from "
              f"{furn['before_med']:.1f}% to {furn['after_both_med']:.1f}%, {furn['better']} of {furn['both']} better, the worst {furn['after_max']:.1f}%.")
        if furn.get("swallowed"):
            fu += f" {', '.join(furn['swallowed'])}: the crystal is bigger than the whole body (every heart is one world size), so nothing can keep out of it."
    return {
        "lede": f"Every fauna we have, {n} species with the Shark, the Brittlestar and the Worm Colony, as one wire mesh of {G.NVERT:,} vertices: {G.NR} ribbons and {G.NT} three-sided tubes swept along curves, the two parts every shipped body is built from. Each body is a setting of that mesh, fitted by comparing vertices and face normals. Pick any two: the slider runs the straight line between them, and every point of it is a whole body with the same vertices.",
        "fit_note": "Symmetric surface distance as a share of body length, the measure the PCA and neural pages used. The genome is the template's own mesh; no iso-surface is taken anywhere. Negative space: before the fit kept every face on the body, the median body had 12.6% of its skin more than 1% off the surface (ribbons spanning holes); now 3.6%, and 89 of 91 fits improved, for a small rise in vertex error (median 0.70% to 0.85%)." + fu,
        "line_note": "'As fitted' pairs strand i of one body with strand i of the other, whatever each happens to be. 'Searched' first renames strands (which is which, which end is the root, how far a tube is turned) so the corpus moves least; both are the same meshes at the ends.",
        "basis_note": f"Both bases keep all {r} directions, so both rebuild every body exactly and draw the same straight lines; they differ only in which directions the dials are. With as many directions as bodies, a basis could be turned to fit any label over the corpus perfectly, which proves nothing; so a named dial is chosen by how well its direction predicts its quality on bodies left out of the fit, and the shape column moves the average body along each dial and checks that the named quality rises the whole way.",
        "how": [f"<b>The genome.</b> {G.NS} strands; each is a cubic B-spline of {G.NC} control points with a width and a roll at each, swept into {G.RINGS} rings (a ribbon's ring is two vertices, a tube's three) along a rotation-minimizing frame. The trunk leaves the heart; fifteen limbs join the trunk and sixteen ribbons join the limbs, each at a point along its parent that is itself a number of the genome, with its other control points measured from that join. That is {DIM:,} numbers a body, and the same {G.NVERT:,} vertices every time. Because every strand starts on its parent, no setting of the numbers can set a part loose.",
                "<b>The fit.</b> Gradient descent on the genome against each body's own mesh: every genome vertex to the body's surface (and its worst 5%, so no strand strays), every surface sample to the genome's faces, every body vertex to the genome's vertices, every face's centre to the body (so no ribbon spans a hole: the negative space stays empty), the faces' normals two-sided, and even ring spacing and smooth curves. Strands start on k-means clusters of the surface; another seed starts them elsewhere and finds an equally good, different genome.",
                "<b>The degenerate freedom.</b> Which strand of one body is the partner of which strand of another is not fixed by the fits: permutations, reversals and turns of a tube by a third leave every mesh unchanged. The search picks them to make straight lines short (a Hungarian assignment against a running mean). Separately, the basis is free inside groups of near-equal eigenvalues; the search turns it there to make each dial read as one quality and move few strands."],
        "limits": [f"The template is one size: {G.NS} strands. The Worm Colony is not one body: its head, body segment and tail are three members with a genome each, and the colony is laid out and moved by WormFauna's rules on the page.",
                   "Face normals are the weakest number: a ribbon net's faces are small and many, and the genome lays fewer, longer ribbons over them.",
                   "Prisms and the crystal are not genes: they come from each species' own spec and are drawn beside the genome, which is fitted to keep out of them. The element picker shows each element's armour and crystal; a Space body's eroded girth and each element's own form are not drawn.",
                   "Motion is the game's own wherever the game has one (grown bodies' per-vertex wave, the Shark's swim clip, the QuadFish and Tadpole sway shader, the Manta's wing beats, the worm colony's steering). The Clawfish and the Brittlestar have none in the game but their rig, so they swim by published models (carangiform swimming at Strouhal 0.3; brittle-star rowing), and the Brittlestar's stride length of half an arm is assumed.",
                   "Curation (curation.py) is a judgement by eye from a contact sheet, grouped by silhouette clusters: shelved bodies keep their fits and stay in the lists, under Shelved.",
                   "Element forms of the Manta's lines are fitted as their own bodies; the shipped element forms share one mesh, so they are fitted once."],
    }


if __name__ == "__main__":
    cmd = sys.argv[1]
    os.makedirs(WORK, exist_ok=True)
    if cmd == "match":
        fits = load_fits()
        gs = match(fits)
        np.save(os.path.join(WORK, "matched.npy"), {n: {k: g[k] for k in KEYS + ("err",)} for n, g in gs.items()}, allow_pickle=True)
        print(len(gs), "bodies matched")
    elif cmd == "anchor":
        gs = np.load(os.path.join(WORK, "matched.npy"), allow_pickle=True).item()
        names = sorted(gs)
        recs = G.bodies(("fauna",), base_only=False)
        Y = labels(names, recs, gs)
        X = np.array([vec(gs[n]) for n in names])
        mu, Q, C, lam, chosen, loo, V0, C0, reach, named = anchored(X, Y)
        Ym = np.stack([(v - v.mean()) / v.std() for v in Y.values()], 1)
        rep = report(C, Ym, list(Y))
        for j in range(named):                                          # a named dial is named after its own quality
            k = chosen[j]
            cz = (C[:, j] - C[:, j].mean()) / C[:, j].std()
            yz = (Y[k] - Y[k].mean()) / Y[k].std()
            rr = float(cz @ yz / (len(cz) - 1))
            rep[j] = {"label": k, "sign": int(np.sign(rr)), "r": abs(rr), "loo": loo[k], "second": 0.0, "var": float(C[:, j].var())}
        rep0 = report(C0, Ym, list(Y))
        dc, dc0 = dial_check(mu, Q, C, rep), dial_check(mu, V0, C0, rep0)
        np.save(os.path.join(WORK, "basis.npy"), {"names": names, "mu": mu, "Q": Q, "C": C, "lam": lam, "rep": rep, "rep0": rep0, "V0": V0, "C0": C0,
                                                   "labels": Y, "dial": dc, "dial0": dc0, "named": named, "loo": loo, "reach": reach}, allow_pickle=True)
        print("named dials:", named, "of", Q.shape[1])
        for j in range(named):
            x = rep[j]
            print(j + 1, f"{x['label']} r={x['r']:.2f} out-of-sample {x['loo']:.2f} variance {100 * x['var'] / C.var(0).sum():.1f}% dial {dc[j]}")
        k_ = [v for v in dc[:named] if v is not None]; k0 = [v for v in dc0 if v is not None]
        print("shape dials that do what they say: anchored", sum(v > 0.8 for v in k_), "of", len(k_), "| PCA", sum(v > 0.8 for v in k0), "of", len(k0))
    elif cmd == "search":
        gs = np.load(os.path.join(WORK, "matched.npy"), allow_pickle=True).item()
        names = sorted(gs)
        recs = G.bodies(("fauna",), base_only=False)
        Y = labels(names, recs, gs)
        X = np.array([vec(gs[n]) for n in names])
        mu, Q, C, lam, rep, rep0, V0, C0 = search(X, Y, owners(), iters=int(os.environ.get("ITERS", 3000)))
        np.save(os.path.join(WORK, "basis.npy"), {"names": names, "mu": mu, "Q": Q, "C": C, "lam": lam, "rep": rep, "rep0": rep0,
                                                   "V0": V0, "C0": C0, "labels": {k: v for k, v in Y.items()}}, allow_pickle=True)
        for tag, rp in (("PCA as it comes", rep0), ("chosen basis", rep)):
            print(tag, "median |r| of each component with its best label:", round(float(np.median([x["r"] for x in rp])), 3),
                  "components with |r| > 0.6:", sum(x["r"] > 0.6 for x in rp), "of", len(rp))
        dc = dial_check(mu, Q, C, rep)
        dc0 = dial_check(mu, V0, C0, rep0)
        bz = np.load(os.path.join(WORK, "basis.npy"), allow_pickle=True).item()
        bz.update(dial=dc, dial0=dc0)
        np.save(os.path.join(WORK, "basis.npy"), bz, allow_pickle=True)
        for tag, d_ in (("PCA as it comes", dc0), ("chosen basis", dc)):
            k_ = [v for v in d_ if v is not None]
            print(tag, "shape dials that do what they say (rho > 0.8):", sum(v > 0.8 for v in k_), "of", len(k_))
        for j, x in enumerate(rep[:20]):
            print(j + 1, f"{x['label']} ({'+' if x['sign'] > 0 else '-'}) r={x['r']:.2f} next {x['second']:.2f} dial {dc[j]}")
    elif cmd == "export":
        export(sys.argv[2])
