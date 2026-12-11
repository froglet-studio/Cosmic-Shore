#!/usr/bin/env python3
"""reef_species.py -- kelp / coral / reef flora targets for the 3D Growing-NCA lab.

Each species is a procedural RGBA voxel target with its own palette, grown from a
holdfast seed at the base (not the centre). Coordinates: volume (4, D, H, W) with
H = vertical axis; "up" is -y so side projections show the plant upright.

Commands (README.md has the whole lab):
  python3 reef_species.py train <species> [--iters N] [--size S] [--fast] [--out DIR]
  python3 reef_species.py targets            # render every target to targets.png
  python3 reef_species.py sheet              # contact sheet + bestiary.json from results/
  python3 reef_species.py --check            # targets still match bestiary.json (drift gate)
"""
from __future__ import annotations
import json, math, os, sys, time
import numpy as np
import torch, torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nca3d_core import NCA3D  # noqa: E402

try:
    import imageio.v2 as imageio
except Exception:
    imageio = None


# ----------------------------------------------------------------------------- geometry
class Vol:
    def __init__(self, s):
        self.s = s
        lin = np.linspace(-1, 1, s)
        self.z, self.y, self.x = np.meshgrid(lin, lin, lin, indexing="ij")
        self.occ = np.zeros((s, s, s), np.float32)
        self.rgb = np.zeros((3, s, s, s), np.float32)

    def paint(self, mask, color):
        m = mask
        self.occ[m] = 1.0
        for c in range(3):
            self.rgb[c][m] = color[c]

    def capsule(self, p0, p1, r, color):
        r = max(r, 1.7 / self.s)  # keep thin parts >= ~1 voxel thick
        p0, p1 = np.array(p0, float), np.array(p1, float)
        d = p1 - p0
        L2 = max(d @ d, 1e-9)
        px, py, pz = self.x - p0[0], self.y - p0[1], self.z - p0[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L2, 0, 1)
        dx, dy, dz = px - t * d[0], py - t * d[1], pz - t * d[2]
        self.paint(dx * dx + dy * dy + dz * dz < r * r, color)

    def ball(self, c, r, color):
        r = max(r, 1.7 / self.s)
        self.paint((self.x - c[0]) ** 2 + (self.y - c[1]) ** 2 + (self.z - c[2]) ** 2 < r * r, color)

    def target(self):
        return np.concatenate([self.rgb * self.occ, self.occ[None]], 0).astype(np.float32)


BASE = 0.85  # y of seabed (bottom of image)


def lerp(a, b, t):
    return tuple(np.array(a) * (1 - t) + np.array(b) * t)


def polyline(v, pts, r0, r1, c0, c1):
    n = len(pts) - 1
    for i in range(n):
        t = i / max(n - 1, 1)
        v.capsule(pts[i], pts[i + 1], r0 + (r1 - r0) * t, lerp(c0, c1, t))


def branch(v, p, direction, length, r, depth, rng, c0, c1, spread=0.6, kids=2, shrink=0.72, planar=False):
    d = np.array(direction, float); d /= np.linalg.norm(d)
    q = np.array(p) + d * length
    t = 1 - depth / 5
    v.capsule(p, q, r, lerp(c0, c1, max(0, min(1, t))))
    if depth <= 0:
        v.ball(q, r * 1.3, c1)
        return
    for k in range(kids):
        nd = d + rng.normal(0, spread, 3)
        if planar:
            nd[2] = 0.0
        nd[1] = min(nd[1], -0.15)  # keep growing upward
        branch(v, q, nd, length * shrink, max(r * 0.8, 0.045), depth - 1, rng, c0, c1, spread, kids, shrink, planar)


def make_species(name: str, s: int) -> np.ndarray:
    v = Vol(s)
    rng = np.random.default_rng(sum(ord(ch) * 31 ** i for i, ch in enumerate(name)) % (2**31))
    if name == "giant_kelp":
        stem = [(0.03 * math.sin(i), BASE - i * 0.17, 0) for i in range(11)]
        polyline(v, stem, 0.06, 0.05, (0.35, 0.22, 0.08), (0.55, 0.42, 0.1))
        for i in range(2, 10):
            sgn = 1 if i % 2 else -1
            p = stem[i]
            v.ball((p[0] + sgn * 0.1, p[1], 0), 0.07, (0.8, 0.65, 0.15))  # pneumatocyst
            v.capsule((p[0] + sgn * 0.12, p[1], 0), (p[0] + sgn * 0.55, p[1] - 0.18, sgn * 0.15), 0.06, (0.6, 0.5, 0.1))
    elif name == "bull_kelp":
        stem = [(0.12 * math.sin(i * 0.5), BASE - i * 0.12, 0) for i in range(10)]
        polyline(v, stem, 0.045, 0.045, (0.4, 0.3, 0.1), (0.5, 0.35, 0.1))
        top = stem[-1]
        v.ball(top, 0.14, (0.75, 0.55, 0.12))
        for k in range(8):
            a = 2 * math.pi * k / 8
            end = (top[0] + 0.6 * math.cos(a), top[1] + 0.25 + 0.1 * math.sin(3 * a), 0.6 * math.sin(a))
            mid = lerp(top, end, 0.5); mid = (mid[0], mid[1] - 0.12, mid[2])
            polyline(v, [top, mid, end], 0.05, 0.035, (0.7, 0.5, 0.1), (0.4, 0.55, 0.15))
    elif name == "ribbon_kelp":
        v.ball((0, BASE, 0), 0.14, (0.3, 0.22, 0.08))  # holdfast: the seed cell must be inside the target
        for ox in (-0.35, 0.0, 0.35):
            v.capsule((0, BASE, 0), (ox + 0.15 * math.sin(5 * (BASE - 0.2)), BASE - 0.2, 0), 0.06, (0.3, 0.3, 0.08))
        for k, ox in enumerate((-0.35, 0.0, 0.35)):
            yy = v.y
            h = (yy < BASE) & (yy > -0.85 + 0.15 * k)
            wav = ox + 0.15 * np.sin(5 * yy + k)
            sheet = (np.abs(v.x - wav) < 0.07) & (np.abs(v.z - 0.12 * np.sin(4 * yy + 2 * k)) < 0.28) & h
            v.paint(sheet, lerp((0.25, 0.45, 0.1), (0.6, 0.7, 0.2), k / 2))
    elif name == "staghorn_coral":
        for k in range(3):
            a = 2 * math.pi * k / 3
            branch(v, (0.25 * math.cos(a), BASE, 0.25 * math.sin(a)), (0.4 * math.cos(a), -1, 0.4 * math.sin(a)),
                   0.4, 0.08, 3, rng, (0.85, 0.55, 0.35), (0.98, 0.85, 0.7), spread=0.55, kids=2)
    elif name == "brain_coral":
        cy = BASE
        r = np.sqrt(v.x ** 2 + (v.y - cy) ** 2 + v.z ** 2)
        th = np.arctan2(v.z, v.x); ph = np.arccos(np.clip(-(v.y - cy) / (r + 1e-6), -1, 1))
        groove = np.sin(9 * th + 6 * np.sin(5 * ph)) * np.sin(8 * ph)
        dome = (r < 0.85) & (v.y < cy) & ~((r > 0.68) & (groove > 0.35))
        v.paint(dome, (0.55, 0.65, 0.3))
        v.paint(dome & (groove < -0.3) & (r > 0.6), (0.85, 0.8, 0.4))
    elif name == "table_coral":
        v.capsule((0, BASE, 0), (0, 0.15, 0), 0.12, (0.5, 0.4, 0.35))
        rr = np.sqrt(v.x ** 2 + v.z ** 2)
        ang = np.arctan2(v.z, v.x)
        plate = (rr < 0.85) & (np.abs(v.y - (0.1 - 0.15 * rr ** 2)) < 0.06 + 0.03 * (np.sin(16 * ang) > 0.5))
        v.paint(plate, (0.4, 0.6, 0.7))
        v.paint(plate & (rr > 0.72), (0.75, 0.9, 0.95))
    elif name == "sea_fan":
        branch(v, (0, BASE, 0), (0, -1, 0), 0.32, 0.06, 4, rng, (0.6, 0.15, 0.4), (0.95, 0.35, 0.6),
               spread=0.9, kids=2, shrink=0.78, planar=True)
    elif name == "pillar_coral":
        for k in range(7):
            a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0, 0.55)
            px, pz = d * math.cos(a), d * math.sin(a)
            h = rng.uniform(0.6, 1.6)
            v.capsule((px, BASE, pz), (px, BASE - h, pz), 0.1, (0.7, 0.6, 0.45))
            v.ball((px, BASE - h, pz), 0.12, (0.95, 0.9, 0.7))
    elif name == "barrel_sponge":
        for (px, pz, h, rad) in ((0, 0, 1.4, 0.32), (-0.5, 0.3, 0.9, 0.22), (0.5, -0.25, 1.1, 0.25)):
            rr = np.sqrt((v.x - px) ** 2 + (v.z - pz) ** 2)
            wall = (rr < rad + 0.06 * (1 - (v.y - BASE + h) / h)) & (rr > rad - 0.1) & (v.y < BASE) & (v.y > BASE - h)
            v.paint(wall, (0.75, 0.35, 0.15))
            v.paint((rr < rad) & (v.y < BASE) & (v.y > BASE - 0.12), (0.6, 0.25, 0.1))
    elif name == "anemone":
        v.capsule((0, BASE, 0), (0, 0.25, 0), 0.22, (0.85, 0.3, 0.2))
        for k in range(12):
            a = 2 * math.pi * k / 12
            p0 = (0.15 * math.cos(a), 0.2, 0.15 * math.sin(a))
            p1 = (0.45 * math.cos(a), -0.2, 0.45 * math.sin(a))
            p2 = (0.7 * math.cos(a), -0.35, 0.7 * math.sin(a))
            polyline(v, [p0, p1, p2], 0.06, 0.05, (0.95, 0.5, 0.6), (0.95, 0.85, 0.9))
    elif name == "sea_whip":
        for k in range(5):
            a = 2 * math.pi * k / 5
            pts = [(0.25 * math.cos(a) + 0.15 * math.sin(i * 0.9 + k), BASE - i * 0.18,
                    0.25 * math.sin(a) + 0.15 * math.cos(i * 0.7 + k)) for i in range(10)]
            polyline(v, pts, 0.05, 0.04, (0.95, 0.65, 0.1), (0.95, 0.9, 0.3))
    elif name == "lettuce_coral":
        r = np.sqrt(v.x ** 2 + (v.y - BASE) ** 2 + v.z ** 2)
        k = 3.2 * math.pi
        g = np.sin(k * v.x) * np.cos(k * v.y) + np.sin(k * v.y) * np.cos(k * v.z) + np.sin(k * v.z) * np.cos(k * v.x)
        v.paint((np.abs(g) < 0.45) & (r < 0.95) & (v.y < BASE), (0.45, 0.75, 0.45))
        v.ball((0, BASE, 0), 0.22, (0.35, 0.55, 0.35))  # attachment base: the seed cell must be inside the target
    elif name == "seagrass_meadow":
        for k in range(14):
            px, pz = rng.uniform(-0.7, 0.7, 2)
            h = rng.uniform(0.8, 1.5); lean = rng.uniform(-0.3, 0.3)
            pts = [(px + lean * (i / 6) ** 2, BASE - h * i / 6, pz) for i in range(7)]
            polyline(v, pts, 0.045, 0.035, (0.2, 0.5, 0.15), (0.55, 0.8, 0.3))
    elif name == "kelp_holdfast_forest":
        for k in range(4):
            a = 2 * math.pi * k / 4 + 0.4
            px, pz = 0.35 * math.cos(a), 0.35 * math.sin(a)
            for j in range(5):  # haptera roots
                b = 2 * math.pi * j / 5
                v.capsule((px, BASE - 0.1, pz), (px + 0.2 * math.cos(b), BASE + 0.05, pz + 0.2 * math.sin(b)), 0.05, (0.3, 0.2, 0.08))
            stem = [(px + 0.1 * math.sin(i * 0.8 + k), BASE - 0.1 - i * 0.19, pz) for i in range(9)]
            polyline(v, stem, 0.05, 0.04, (0.4, 0.28, 0.1), (0.6, 0.5, 0.15))
            v.capsule(stem[-1], (stem[-1][0] + 0.3 * math.cos(a), stem[-1][1] + 0.1, stem[-1][2] + 0.3 * math.sin(a)), 0.07, (0.65, 0.55, 0.15))
    elif name == "bubble_coral":
        v.ball((0, BASE, 0), 0.4, (0.6, 0.55, 0.45))
        for k in range(22):
            d = rng.normal(0, 1, 3); d[1] = -abs(d[1]); d /= np.linalg.norm(d)
            c = (0.55 * d[0], BASE + 0.6 * d[1], 0.55 * d[2])
            v.ball(c, rng.uniform(0.13, 0.2), (0.85, 0.9, 0.8))
    else:
        raise ValueError(name)
    # Every species keeps a holdfast at the seed cell, at every size (seed_inside, cmd_check). Painted only where the
    # shape left the seabed empty, so a species that already covers it keeps its own colour.
    hold = ((v.x ** 2 + (v.y - BASE) ** 2 + v.z ** 2) < (1.7 / s) ** 2) & (v.occ == 0)
    v.paint(hold, (0.3, 0.22, 0.12))
    return v.target()


SPECIES = ["giant_kelp", "bull_kelp", "ribbon_kelp", "staghorn_coral", "brain_coral", "table_coral",
           "sea_fan", "pillar_coral", "barrel_sponge", "anemone", "sea_whip", "lettuce_coral",
           "seagrass_meadow", "kelp_holdfast_forest", "bubble_coral"]


# ----------------------------------------------------------------------------- seeding + render
def seed_state(b, C, s, dev):
    x = torch.zeros(b, C, s, s, s, device=dev)
    c = s // 2
    yb = int(round((BASE + 1) / 2 * (s - 1)))
    x[:, 3:, c, yb, c] = 1.0  # holdfast seed at the seabed
    return x


def render(vol: np.ndarray, angle: float, elev: float = 0.35) -> np.ndarray:
    """Alpha-composited turntable render. vol: (4,D,H,W)."""
    t = torch.tensor(vol)[None]
    s = vol.shape[1]
    ca, sa = math.cos(angle), math.sin(angle)
    ce, se = math.cos(elev), math.sin(elev)
    Ry = torch.tensor([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]], dtype=torch.float32)
    Rx = torch.tensor([[1, 0, 0], [0, ce, -se], [0, se, ce]], dtype=torch.float32)
    R = Ry @ Rx
    theta = torch.cat([R, torch.zeros(3, 1)], 1)[None]  # grid coords (x,y,z) order
    grid = F.affine_grid(theta, (1, 4, s, s, s), align_corners=False)
    r = F.grid_sample(t, grid, align_corners=False)[0]  # (4,D,H,W) -> D is view depth
    rgb, a = r[:3].clamp(0, 1), (r[3:4] > 0.3).float()
    out = torch.zeros(3, s, s); T = torch.ones(1, s, s)
    for d in range(s):  # front-to-back along D
        shade = 0.55 + 0.45 * (1 - d / s)
        ad = a[:, d]
        out += T * ad * rgb[:, d] * shade
        T = T * (1 - ad)
    bg = torch.tensor([0.02, 0.08, 0.16])[:, None, None]
    out = out + T * bg
    img = (out.permute(1, 2, 0).numpy() * 255).astype(np.uint8)
    return np.kron(img, np.ones((6, 6, 1), np.uint8))  # upscale


# ----------------------------------------------------------------------------- train
def train(species, out_dir, iters=600, size=24, channels=16, hidden=96, batch=4, pool=64, lr=2e-3, seed=0, smin=40, smax=60):
    os.makedirs(out_dir, exist_ok=True)
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tgt_np = make_species(species, size)
    target = torch.tensor(tgt_np, device=dev)
    if imageio:
        imageio.imwrite(os.path.join(out_dir, "target.png"), render(tgt_np, 0.6))
    model = NCA3D(channels, hidden, 0.5).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.MultiStepLR(opt, [int(iters * 0.6), int(iters * 0.85)], 0.3)
    P = seed_state(pool, channels, size, dev)
    t0 = time.time(); hist = []; best = 0.0; best_iter = 0

    def iou(x):
        a = x[:, 3] > 0.1; tt = (target[3] > 0.5)[None]
        u = (a | tt).sum().item()
        return (a & tt).sum().item() / u if u else 0.0

    for it in range(iters):
        idx = rng.choice(pool, batch, replace=False)
        x = P[idx].clone()
        with torch.no_grad():
            l0 = ((x[:, :4] - target[None]) ** 2).mean(dim=(1, 2, 3, 4))
            x[int(l0.argmax())] = seed_state(1, channels, size, dev)[0]
        for _ in range(int(rng.integers(smin, smax + 1))):
            x = model(x)
        loss = ((x[:, :4] - target[None]) ** 2).mean()
        opt.zero_grad(); loss.backward()
        for p in model.parameters():
            if p.grad is not None:
                p.grad /= p.grad.norm() + 1e-8
        opt.step(); sched.step()
        with torch.no_grad():
            P[idx] = x.detach()
        if it % 25 == 0 or it == iters - 1:
            cur = iou(x)
            with torch.no_grad():  # keep the checkpoint that grows best from a FRESH seed (training can collapse late)
                g = seed_state(1, channels, size, dev)
                for _ in range(smax):
                    g = model(g)
                seed_iou = iou(g)
            rec = dict(iter=it, loss=round(loss.item(), 5), iou=round(cur, 4), seed_iou=round(seed_iou, 4),
                       secs=round(time.time() - t0, 1))
            hist.append(rec); print(json.dumps(rec), flush=True)
            if seed_iou >= best:
                best, best_iter = seed_iou, it
                torch.save({"state_dict": model.state_dict(), "species": species, "size": size, "iter": it,
                            "channels": channels, "hidden": hidden, "seed": "holdfast"}, os.path.join(out_dir, "model.pt"))

    model.load_state_dict(torch.load(os.path.join(out_dir, "model.pt"), weights_only=True)["state_dict"])
    model.eval()
    frames = []
    with torch.no_grad():
        x = seed_state(1, channels, size, dev)
        for i in range(smax):
            x = model(x)
            if i % 3 == 0 and imageio:
                frames.append(render(x[0, :4].cpu().numpy(), 0.6 + i * 0.03))
        mid = x.clone(); grown_iou = iou(x)
        for i in range(smax * 2):
            x = model(x)
            if i % 4 == 0 and imageio:
                frames.append(render(x[0, :4].cpu().numpy(), 0.6 + (smax + i) * 0.03))
        drift = float(((x[:, :4] - mid[:, :4]) ** 2).mean()); stab = iou(x)
    if imageio and frames:
        imageio.mimsave(os.path.join(out_dir, "growth.gif"), frames, duration=0.08, loop=0)
        imageio.imwrite(os.path.join(out_dir, "grown.png"), render(mid[0, :4].cpu().numpy(), 0.6))
    m = dict(species=species, size=size, channels=channels, hidden=hidden,
             params=sum(p.numel() for p in model.parameters()), iters=iters,
             final_loss=hist[-1]["loss"], best_seed_iou=round(best, 4), best_iter=best_iter, grown_iou=round(grown_iou, 4),
             stability_iou=round(stab, 4), stability_drift=round(drift, 6), wall_secs=round(time.time() - t0, 1))
    json.dump(dict(metrics=m, history=hist), open(os.path.join(out_dir, "result.json"), "w"), indent=2)
    print("RESULT", json.dumps(m), flush=True)
    return m


HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
BESTIARY = os.path.join(HERE, "bestiary.json")
FAST = dict(channels=12, hidden=64, batch=2, pool=32)  # CPU preview settings (the shipped results)


def target_digest(species, size):
    import hashlib
    t = make_species(species, size)
    occ = (t[3] > 0.5).astype(np.uint8)
    return hashlib.sha256(occ.tobytes()).hexdigest()[:16], int(occ.sum())


def cmd_targets(size=24):
    imgs = [render(make_species(sp, size), 0.6) for sp in SPECIES]
    rows = [np.concatenate(imgs[i:i + 5], 1) for i in range(0, len(imgs), 5)]
    imageio.imwrite(os.path.join(HERE, "targets.png"), np.concatenate(rows, 0))


def cmd_sheet():
    from PIL import Image, ImageDraw
    tiles, entries = [], []
    for sp in SPECIES:
        d = os.path.join(RESULTS, sp)
        m = json.load(open(os.path.join(d, "result.json")))["metrics"]
        digest, voxels = target_digest(sp, m["size"])
        entries.append(dict(m, target_digest=digest, target_voxels=voxels))
        t, g = imageio.imread(os.path.join(d, "target.png")), imageio.imread(os.path.join(d, "grown.png"))
        im = Image.fromarray(np.concatenate([t, g], 1)); dr = ImageDraw.Draw(im)
        dr.text((4, 4), f"{sp}  IoU {m['grown_iou']:.2f}, held {m['stability_iou']:.2f}", fill=(255, 255, 255))
        tiles.append(np.array(im))
    while len(tiles) % 3:
        tiles.append(np.zeros_like(tiles[0]))
    grid = np.concatenate([np.concatenate(tiles[i:i + 3], 1) for i in range(0, len(tiles), 3)], 0)
    imageio.imwrite(os.path.join(HERE, "contact_sheet.png"), grid)
    json.dump({"schema": "reef-nca-lab/bestiary/1", "species": entries}, open(BESTIARY, "w"), indent=1)
    print(f"wrote contact_sheet.png and bestiary.json ({len(entries)} species)")


def seed_inside(species, size):
    """The holdfast seed cell is part of the target. If it is not, training kills the seed at step 0 and the model
    never grows (ribbon_kelp and lettuce_coral did exactly that, 2026-12-06)."""
    c = size // 2
    yb = int(round((BASE + 1) / 2 * (size - 1)))
    return make_species(species, size)[3][c, yb, c] > 0.5


def cmd_check():
    """Fails when a procedural target no longer matches the shape its committed model was trained on, or when a
    target does not contain its seed cell (at 16, 24, 32 and 40)."""
    data = json.load(open(BESTIARY))
    bad = [f"{sp}: the seed cell is outside the target at {n}^3" for sp in SPECIES for n in (16, 24, 32, 40)
           if not seed_inside(sp, n)]
    names = [e["species"] for e in data["species"]]
    if sorted(names) != sorted(SPECIES):
        bad.append(f"bestiary lists {sorted(set(names) ^ set(SPECIES))} differently from SPECIES")
    for e in data["species"]:
        if e["species"] not in SPECIES:
            continue
        digest, _ = target_digest(e["species"], e["size"])
        if digest != e["target_digest"]:
            bad.append(f"{e['species']}: target changed ({digest} != {e['target_digest']}); retrain it and run sheet")
        if not os.path.exists(os.path.join(RESULTS, e["species"], "model.pt")):
            bad.append(f"{e['species']}: results/{e['species']}/model.pt is missing")
    for b in bad:
        print("FAIL", b)
    print("reef_nca_lab check:", "FAIL" if bad else f"ok ({len(names)} species)")
    return 1 if bad else 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    tr = sub.add_parser("train"); tr.add_argument("species", choices=SPECIES)
    tr.add_argument("--iters", type=int, default=3000); tr.add_argument("--size", type=int, default=32)
    tr.add_argument("--fast", action="store_true", help="CPU preview: 12 channels, hidden 64, batch 2")
    tr.add_argument("--seed", type=int, default=0); tr.add_argument("--out")
    sub.add_parser("targets"); sub.add_parser("sheet")
    a = ap.parse_args()
    if a.check:
        sys.exit(cmd_check())
    if a.cmd == "train":
        torch.set_num_threads(1 if a.fast else max(1, os.cpu_count() or 1))
        out = a.out or os.path.join(RESULTS, a.species)
        kw = dict(FAST) if a.fast else {}
        train(a.species, out, a.iters, a.size, seed=a.seed,
              smin=int(a.size * 1.4) if a.fast else 40, smax=int(a.size * 1.8) if a.fast else 60, **kw)
    elif a.cmd == "targets":
        cmd_targets()
    elif a.cmd == "sheet":
        cmd_sheet()
    else:
        ap.print_help()
