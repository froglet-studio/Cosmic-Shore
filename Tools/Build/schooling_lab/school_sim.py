"""school_sim.py — schooling-swimmer fauna harness for the NCA Ecology Lab (Fauna prong).

A vectorised 3D boids-style swimmer model (numpy only, CPU-friendly; ports 1:1 to
torch for the GPU runner) with a *genome* of continuous parameters, collective
metrics that describe a school's shape, a fitter that searches the genome to
hit a target metric signature, and a GIF renderer.

A species = a target metric signature + a genome seed + a palette/glyph.
Fitting = search genome so the simulated school reproduces the signature.

Usage:
    from school_sim import Genome, simulate, metrics, fit, render_gif
"""
from __future__ import annotations
import json, math, time
from dataclasses import dataclass, asdict, field
import numpy as np
from PIL import Image, ImageDraw

# ----------------------------------------------------------------------------- genome
# name: (default, lo, hi)
PARAMS = {
    "r_sep":      (1.0, 0.3, 3.0),    # separation radius
    "r_ali":      (3.0, 0.5, 8.0),    # alignment radius
    "r_coh":      (5.0, 1.0, 14.0),   # cohesion radius
    "w_sep":      (1.5, 0.0, 6.0),
    "w_ali":      (1.0, 0.0, 4.0),
    "w_coh":      (0.6, 0.0, 4.0),
    "v_min":      (0.6, 0.0, 2.0),
    "v_max":      (1.6, 0.4, 4.0),
    "turn":       (0.25, 0.02, 1.0),  # max steering accel per step
    "blind":      (0.3, 0.0, 0.95),   # rear blind cone: 0 = sees all round, 0.95 = blind behind ~+-80deg
    "level":      (0.3, 0.0, 2.0),    # vertical damping (fish swim level, jellies don't)
    "mill":       (0.0, -1.5, 1.5),   # tangential swirl about school centre (torus/milling)
    "pulse_amp":  (0.0, 0.0, 2.0),    # periodic thrust pulses (jelly-like)
    "pulse_hz":   (0.1, 0.01, 0.5),
    "pulse_sync": (0.0, 0.0, 1.0),    # 1 = whole school pulses in phase
    "noise":      (0.05, 0.0, 0.6),
    "home":       (0.05, 0.0, 0.6),   # pull toward arena centre
    "leader_frac":(0.0, 0.0, 0.5),    # fraction with a private heading
    "leader_w":   (0.0, 0.0, 2.0),
    "pred_w":     (0.0, 0.0, 6.0),    # flee strength from a circling predator
    "pred_r":     (6.0, 2.0, 16.0),
    "split":      (0.0, 0.0, 1.0),    # 0 = one school; 1 = two tagged sub-schools ignore each other (smooth)
    "vert_osc":   (0.0, 0.0, 1.5),    # vertical bobbing / diel migration amplitude
}
KEYS = list(PARAMS)


@dataclass
class Genome:
    p: dict = field(default_factory=lambda: {k: v[0] for k, v in PARAMS.items()})
    n: int = 160

    def vec(self):  # normalised [0,1]
        return np.array([(self.p[k] - PARAMS[k][1]) / (PARAMS[k][2] - PARAMS[k][1]) for k in KEYS])

    @staticmethod
    def from_vec(x, n=160):
        x = np.clip(x, 0, 1)
        return Genome({k: PARAMS[k][1] + float(xi) * (PARAMS[k][2] - PARAMS[k][1]) for k, xi in zip(KEYS, x)}, n)

    def with_(self, **kw):
        q = dict(self.p); q.update(kw); return Genome(q, self.n)


def _limit(v, m):
    n = np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9
    return np.where(n > m, v / n * m, v)


# ----------------------------------------------------------------------------- simulate
def simulate(g: Genome, steps=300, seed=0, record_every=0, dt=0.25, arena=20.0):
    """Run a school. Returns (pos, vel, frames) where frames is a list of (pos, vel) if recording."""
    rng = np.random.default_rng(seed)
    p = g.p; N = g.n
    pos = rng.normal(0, 4.0, (N, 3))
    vel = rng.normal(0, 1, (N, 3)); vel[:, 2] *= 0.3
    vel = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9) * (p["v_min"] + p["v_max"]) / 2
    tag = (np.arange(N) % 2).astype(float) * 2 - 1      # for split behaviour
    n_lead = int(p["leader_frac"] * N)
    lead_dir = np.zeros((N, 3)); lead_dir[:n_lead] = [1, 0, 0]
    phase = rng.uniform(0, 2 * math.pi, N) * (1 - p["pulse_sync"])
    frames = []
    for t in range(steps):
        d = pos[None, :, :] - pos[:, None, :]           # d[i,j] = pos_j - pos_i
        dist = np.linalg.norm(d, axis=-1) + np.eye(N) * 1e6
        vhat = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9)
        cosv = np.einsum("ik,ijk->ij", vhat, d) / dist
        seen = cosv > -1 + p["blind"] * 2 * 0.5           # rear blind cone
        same = tag[:, None] * tag[None, :] > 0
        affin = np.where(same, 1.0, 1.0 - p["split"])   # smooth: was a step at 0.5, which the fitter could not tune

        m_sep = (dist < p["r_sep"]) & seen
        m_ali = (dist < p["r_ali"]) & seen
        m_coh = (dist < p["r_coh"]) & seen
        sep = -(d / (dist[..., None] ** 2) * m_sep[..., None]).sum(1)
        cnt_a = (m_ali * affin).sum(1, keepdims=True) + 1e-9
        ali = ((vel[None] * (m_ali * affin)[..., None]).sum(1) / cnt_a) - vel
        cnt_c = (m_coh * affin).sum(1, keepdims=True) + 1e-9
        coh = ((d * (m_coh * affin)[..., None]).sum(1) / cnt_c)
        acc = p["w_sep"] * sep + p["w_ali"] * ali * (cnt_a > 1e-6) + p["w_coh"] * coh * 0.2

        c = pos.mean(0)
        rel = pos - c
        swirl = np.cross(np.array([0, 0, 1.0]), rel)
        swirl /= (np.linalg.norm(swirl, axis=1, keepdims=True) + 1e-9)
        acc += p["mill"] * swirl * 0.5
        acc += -p["home"] * pos * 0.05
        acc[:, 2] += -p["level"] * vel[:, 2]
        acc[:, 2] += p["vert_osc"] * 0.15 * math.sin(2 * math.pi * t / 120)
        acc += p["leader_w"] * (lead_dir - vhat * (n_lead > 0)) * (np.arange(N) < n_lead)[:, None] * 0.5
        if p["pred_w"] > 0:
            ang = t * 0.03
            pred = np.array([math.cos(ang) * 9, math.sin(ang) * 9, 0.0])
            dp = pos - pred; dn = np.linalg.norm(dp, axis=1, keepdims=True) + 1e-9
            acc += p["pred_w"] * dp / dn ** 2 * (dn < p["pred_r"]) * 2.0
        if p["pulse_amp"] > 0:
            s = np.sin(2 * math.pi * p["pulse_hz"] * t * dt + phase)
            acc += vhat * (np.maximum(s, 0) ** 4 * p["pulse_amp"] - 0.15 * p["pulse_amp"])[:, None]
        acc += rng.normal(0, p["noise"], (N, 3))

        acc = _limit(acc, p["turn"] / dt)
        vel = vel + acc * dt
        sp = np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9
        vmin = 0.0 if p["pulse_amp"] > 0 else p["v_min"]
        vel = vel / sp * np.clip(sp, vmin, max(p["v_max"], vmin + 1e-3))
        pos = pos + vel * dt
        if record_every and t % record_every == 0:
            frames.append((pos.copy(), vel.copy()))
    return pos, vel, frames


# ----------------------------------------------------------------------------- metrics
METRIC_KEYS = ["polar", "mill", "nnd", "extent", "flatness", "speed_cv", "groups"]


def metrics(pos, vel):
    """Collective signature of a school snapshot."""
    N = len(pos)
    sp = np.linalg.norm(vel, axis=1) + 1e-9
    vhat = vel / sp[:, None]
    polar = float(np.linalg.norm(vhat.mean(0)))
    c = pos.mean(0); rel = pos - c
    rhat = rel / (np.linalg.norm(rel, axis=1, keepdims=True) + 1e-9)
    mill = float(abs(np.cross(rhat, vhat)[:, 2].mean()))
    d = np.linalg.norm(pos[:, None] - pos[None], axis=-1) + np.eye(N) * 1e9
    nnd = float(np.median(d.min(1)))
    ev = np.sort(np.linalg.eigvalsh(np.cov(rel.T)))
    extent = float(math.sqrt(ev[-1]))
    flatness = float(1 - math.sqrt(ev[0] / (ev[-1] + 1e-9)))
    speed_cv = float(sp.std() / sp.mean())
    # crude group count: connected components at 2.5x nnd
    adj = d < max(2.5 * nnd, 0.5)
    seen = np.zeros(N, bool); groups = 0
    for i in range(N):
        if seen[i]: continue
        groups += 1; stack = [i]; seen[i] = True
        while stack:
            j = stack.pop()
            nb = np.where(adj[j] & ~seen)[0]
            seen[nb] = True; stack.extend(nb.tolist())
    big = groups
    return dict(polar=polar, mill=mill, nnd=nnd, extent=extent, flatness=flatness,
                speed_cv=speed_cv, groups=float(big))


def avg_metrics(g, seeds=(0, 1), steps=260, tail=4):
    acc = {k: 0.0 for k in METRIC_KEYS}; n = 0
    for s in seeds:
        _, _, fr = simulate(g, steps=steps, seed=s, record_every=steps // 8)
        for pos, vel in fr[-tail:]:
            m = metrics(pos, vel)
            for k in METRIC_KEYS: acc[k] += m[k]
            n += 1
    return {k: v / n for k, v in acc.items()}


# metric scales for a normalised distance
SCALE = dict(polar=0.25, mill=0.25, nnd=0.5, extent=3.0, flatness=0.25, speed_cv=0.15, groups=2.0)


def score(m, target, weights=None):
    """Higher is better; 0 = perfect match. Only metrics present in target count."""
    w = weights or {}
    err = [w.get(k, 1.0) * ((m[k] - v) / SCALE[k]) ** 2 for k, v in target.items()]
    return -float(math.sqrt(sum(err) / max(len(err), 1)))


# ----------------------------------------------------------------------------- fitter
def fit(target, seed_genome: Genome, budget=48, pop=8, sigma=0.12, steps=220, rng_seed=0,
        free=None, log=print, weights=None, seeds=(0, 1)):
    """Separable (mu,lambda)-ES with elitism over the normalised genome.
    Same Problem shape as pareto_complexity.ParetoSearch (params/with_params),
    so the GPU runner can swap this for the lab's engine. Returns (best_genome, best_score, history)."""
    rng = np.random.default_rng(rng_seed)
    idx = np.array([KEYS.index(k) for k in (free or KEYS)])
    mean = seed_genome.vec(); sig = np.full(len(KEYS), sigma)
    best_g = seed_genome; best_s = score(avg_metrics(seed_genome, seeds=seeds, steps=steps), target, weights)
    hist = [best_s]; evals = 1
    while evals < budget:
        cands = []
        for _ in range(pop):
            x = mean.copy(); x[idx] += rng.normal(0, 1, len(idx)) * sig[idx]
            g = Genome.from_vec(x, seed_genome.n)
            s = score(avg_metrics(g, seeds=seeds, steps=steps), target, weights); evals += 1
            cands.append((s, x, g))
            if s > best_s: best_s, best_g = s, g
        cands.sort(key=lambda c: -c[0])
        elite = np.array([c[1] for c in cands[: max(2, pop // 4)]])
        new_mean = 0.5 * mean + 0.5 * elite.mean(0)
        sig = np.clip(0.7 * sig + 0.3 * np.abs(elite - mean).mean(0) * 1.2, 0.02, 0.3)
        mean = 0.5 * new_mean + 0.5 * best_g.vec()
        hist.append(best_s)
        log(f"  evals {evals:3d}  best {best_s:+.3f}")
    return best_g, best_s, hist


# ----------------------------------------------------------------------------- render
def _proj(pos, view, cam_t):
    """simple orbit camera: rotate about z by cam_t, tilt by view (rad)."""
    c, s = math.cos(cam_t), math.sin(cam_t)
    x = pos[:, 0] * c - pos[:, 1] * s
    y = pos[:, 0] * s + pos[:, 1] * c
    z = pos[:, 2]
    ct, st = math.cos(view), math.sin(view)
    yy = y * ct - z * st
    depth = y * st + z * ct
    return np.stack([x, yy], 1), depth


def render_gif(g: Genome, path, style=None, steps=360, every=3, size=360, seed=0, title=""):
    """style: dict(bg=(r,g,b), body=(r,g,b), accent=(r,g,b), glyph='fish'|'jelly'|'eel'|'dart'|'orb',
                   scale=float, view=float tilt, orbit=float rad/frame)"""
    st = dict(bg=(6, 18, 34), body=(120, 210, 255), accent=(255, 255, 255), glyph="fish",
              scale=1.0, view=0.9, orbit=0.004)
    st.update(style or {})
    st = {k: tuple(v) if isinstance(v, list) else v for k, v in st.items()}   # JSON stores colours as lists
    _, _, fr = simulate(g, steps=steps, seed=seed, record_every=every)
    hunter = g.p["pred_w"] > 0 or st.get("fixed")
    if hunter:   # fixed arena camera, so the hunter and the school's reaction to it stay in frame
        allp = np.concatenate([f[0] for f in fr[len(fr) // 3:]])
        half = max(np.percentile(np.abs(allp), 97), 10.5) * 1.1
    else:        # centre each frame on the median agent; size from per-frame spread (stragglers don't zoom out)
        half = max(np.percentile(np.concatenate([np.abs(f_[0] - np.median(f_[0], 0)) for f_ in fr]), 95), 6.0) * 1.15
    imgs = []
    for fi, (pos, vel) in enumerate(fr):
        cam = fi * st["orbit"]
        ctr = np.zeros(3) if hunter else np.median(pos, 0)
        P, depth = _proj(pos - ctr, st["view"], cam)
        Vp, _ = _proj(vel, st["view"], cam)
        sc = size / (2 * half)
        P = P * sc + size / 2
        im = Image.new("RGB", (size, size), st["bg"])
        dr = ImageDraw.Draw(im)
        # caustic-ish background gradient lines
        for k in range(0, size, 24):
            a = int(8 + 6 * math.sin(fi * 0.05 + k * 0.1))
            dr.line([(0, k), (size, k + 12)], fill=tuple(min(255, c_ + a) for c_ in st["bg"]))
        order = np.argsort(depth)
        dmin, dmax = depth.min(), depth.max() + 1e-6
        for i in order:
            x, y = P[i]
            v = Vp[i]; vn = np.linalg.norm(v) + 1e-9; u = v / vn; nrm = np.array([-u[1], u[0]])
            f = 0.55 + 0.45 * (depth[i] - dmin) / (dmax - dmin)
            col = tuple(int(c_ * f) for c_ in st["body"])
            L = 5.0 * st["scale"] * sc / 9
            L = max(2.5, min(L, 10)) * st["scale"]
            gph = st["glyph"]
            if gph == "fish" or gph == "dart":
                w = L * (0.35 if gph == "fish" else 0.18)
                wig = math.sin(fi * 0.9 + i) * w * 0.6
                head = (x + u[0] * L, y + u[1] * L)
                tail = np.array([x - u[0] * L, y - u[1] * L]) + nrm * wig
                dr.polygon([head, (x + nrm[0] * w, y + nrm[1] * w), tuple(tail),
                            (x - nrm[0] * w, y - nrm[1] * w)], fill=col)
                if gph == "fish":
                    t2 = tail - u * L * 0.5
                    dr.polygon([tuple(tail), tuple(t2 + nrm * w), tuple(t2 - nrm * w)], fill=col)
            elif gph == "jelly":
                r = L * 0.8
                pul = 1 + 0.25 * math.sin(fi * 0.4 + i * (1 - g.p["pulse_sync"]))
                dr.chord([x - r * pul, y - r, x + r * pul, y + r], 180, 360, fill=col)
                for k in range(3):
                    ox = (k - 1) * r * 0.6
                    dr.line([(x + ox, y), (x + ox + math.sin(fi * 0.3 + k) * 2, y + r * 1.8)],
                            fill=st["accent"], width=1)
            elif gph == "eel":
                pts = []
                for k in range(6):
                    o = math.sin(fi * 0.7 + i + k * 0.9) * L * 0.25
                    pts.append((x - u[0] * L * k * 0.4 + nrm[0] * o, y - u[1] * L * k * 0.4 + nrm[1] * o))
                dr.line(pts, fill=col, width=max(1, int(L * 0.25)))
            else:  # orb
                r = L * 0.45
                dr.ellipse([x - r, y - r, x + r, y + r], fill=col)
                dr.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.1, y + r * 0.1], fill=st["accent"])
        if g.p["pred_w"] > 0:   # the hunter simulate() circles (same path), drawn as a red diamond
            ang = fi * every * 0.03
            pp = np.array([[math.cos(ang) * 9, math.sin(ang) * 9, 0.0]]); pv = np.array([[-math.sin(ang), math.cos(ang), 0.0]])
            Q, _ = _proj(pp - ctr, st["view"], cam); Qv, _ = _proj(pv, st["view"], cam)
            qx, qy = Q[0] * sc + size / 2; qu = Qv[0] / (np.linalg.norm(Qv[0]) + 1e-9); qn = np.array([-qu[1], qu[0]])
            Lp = 16
            dr.polygon([(qx + qu[0] * Lp, qy + qu[1] * Lp), (qx + qn[0] * Lp * 0.4, qy + qn[1] * Lp * 0.4),
                        (qx - qu[0] * Lp, qy - qu[1] * Lp), (qx - qn[0] * Lp * 0.4, qy - qn[1] * Lp * 0.4)],
                       fill=tuple(st.get("pred_col", (255, 60, 50))))
        if title:
            dr.text((8, 8), title, fill=(230, 240, 255))
        imgs.append(im)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=50, loop=0, optimize=True)
    return path


def save_species(path, name, genome, target, achieved, sc, style, notes=""):
    with open(path, "w") as f:
        json.dump(dict(name=name, n=genome.n, genome=genome.p, target=target, achieved=achieved,
                       score=sc, style=style, notes=notes), f, indent=2)


if __name__ == "__main__":
    t0 = time.time()
    g = Genome()
    m = avg_metrics(g)
    print({k: round(v, 3) for k, v in m.items()}, f"{time.time() - t0:.1f}s")
