"""3D Growing-NCA for bioluminescent fungi. Adapted from nca_ecology_lab/nca3d_trainer.py:
- spore seed at the ground (bottom-center) instead of volume center -> upward growth
- fungi targets from fungi_targets.py, RGB = body vs glow color
- glow renderer (side view, front-to-back alpha compositing + additive bloom) + turntable GIF"""
import json, math, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
import imageio.v2 as imageio
from fungi_targets import SPECIES

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def kernels():
    I = np.zeros((3,3,3), np.float32); I[1,1,1] = 1
    sx = np.zeros_like(I); sx[1,1,0] = -1; sx[1,1,2] = 1
    sy = np.zeros_like(I); sy[1,0,1] = -1; sy[1,2,1] = 1
    sz = np.zeros_like(I); sz[0,1,1] = -1; sz[2,1,1] = 1
    lap = -6 * I.copy(); lap[1,1,0]=lap[1,1,2]=lap[1,0,1]=lap[1,2,1]=lap[0,1,1]=lap[2,1,1]=1
    return torch.tensor(np.stack([I,sx,sy,sz,lap]))

class NCA(nn.Module):
    def __init__(s, C=16, H=96, fire=0.5):
        super().__init__(); s.C=C; s.fire=fire
        s.register_buffer("pw", kernels()[:,None].repeat(C,1,1,1,1))
        s.w1 = nn.Conv3d(5*C, H, 1); s.w2 = nn.Conv3d(H, C, 1)
        nn.init.zeros_(s.w2.weight); nn.init.zeros_(s.w2.bias)
    def alive(s, x): return F.max_pool3d(x[:,3:4], 3, 1, 1) > 0.1
    def forward(s, x):
        pre = s.alive(x)
        y = s.w2(F.relu(s.w1(F.conv3d(x, s.pw, padding=1, groups=s.C))))
        y = y * (torch.rand_like(x[:,:1]) <= s.fire).float()
        x = x + y
        return x * (pre & s.alive(x)).float()

SEED = None
def seed(B, C, S):
    x = torch.zeros(B, C, S, S, S, device=DEV)
    z0, y0, x0 = SEED if SEED else (round((-0.9 + 1) / 2 * (S - 1)), S//2, S//2)
    x[:, 3:, z0, y0, x0] = 1.0; return x

def pick_seed(tgt):
    """lowest occupied voxel nearest the vertical axis: the spore lands on the target"""
    occ = (tgt[3] > 0.5).nonzero().float(); S = tgt.shape[-1]
    score = occ[:, 0] * 4 + ((occ[:, 1] - S/2)**2 + (occ[:, 2] - S/2)**2).sqrt()
    return tuple(int(v) for v in occ[score.argmin()])

def damage(x, rng):
    S = x.shape[-1]; lin = torch.linspace(-1,1,S,device=x.device); z,y,xx = torch.meshgrid(lin,lin,lin,indexing="ij")
    c = rng.uniform(-0.5,0.5,3); r = rng.uniform(0.2,0.4)
    return x * (((xx-c[0])**2+(y-c[1])**2+(z-c[2])**2) > r*r).float()[None,None]

def iou(x, t):
    a = x[:,3] > 0.1; b = (t[3] > 0.5)[None]
    u = (a|b).sum().item(); return (a&b).sum().item()/u if u else 0.0

def rotate(vol, ang):
    """rotate (C,D,H,W) about vertical (D) axis"""
    c, s = math.cos(ang), math.sin(ang)
    th = torch.tensor([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]], dtype=torch.float32)[None]
    g = F.affine_grid(th, (1,) + tuple(vol.shape), align_corners=False)
    return F.grid_sample(vol[None], g, align_corners=False)[0]

def render(vol, scale=10, ang=0.0, tilt=0.35):
    """vol (C,D,H,W). Front-to-back composite looking along H (y) with slight tilt; glow bloom."""
    v = vol[:4].detach().float().cpu().clamp(0, 1)
    if ang: v = rotate(v, ang)
    rgb, a = v[:3], v[3:4] * 0.85
    D, H, W = a.shape[1:]
    if tilt:  # shear so we look slightly down onto caps
        sh = torch.cat([torch.roll(v[:, :, j:j+1], shifts=int(round(-tilt * (j - H/2) * 0.5)), dims=1) for j in range(H)], 2)
        rgb, a = sh[:3], sh[3:4] * 0.85
    T = torch.cumprod(torch.cat([torch.ones_like(a[:, :, :1]), 1 - a[:, :, :-1]], 2), 2)
    img = (rgb * a * T).sum(2)  # (3,D,W)
    lum = rgb.max(0, keepdim=True).values
    glow = (rgb * (lum > 0.6).float() * a).sum(2) * 0.5
    img = img + glow
    img = img.flip(1)  # z-up
    img = F.interpolate(img[None], scale_factor=scale, mode="bilinear", align_corners=False)[0]
    bloom = F.avg_pool2d(img[None], 9, 1, 4)[0]; bloom = F.avg_pool2d(bloom[None], 9, 1, 4)[0]
    img = img + 0.9 * bloom
    bg = torch.tensor([0.02, 0.02, 0.05])[:, None, None]
    out = (bg + img).clamp(0, 1).permute(1, 2, 0).numpy()
    return (out * 255).astype(np.uint8)

def train(name, S=20, C=12, H=48, iters=400, batch=2, pool=48, smin=36, smax=48, lr=2e-3, dmg=0.3, out="runs", seed_=0, threads=1):
    torch.set_num_threads(threads); torch.manual_seed(seed_); rng = np.random.default_rng(seed_)
    od = os.path.join(out, name); os.makedirs(od, exist_ok=True)
    global SEED
    tgt = torch.tensor(SPECIES[name](S), device=DEV); SEED = pick_seed(tgt); m = NCA(C, H).to(DEV)
    opt = torch.optim.Adam(m.parameters(), lr=lr)
    sch = torch.optim.lr_scheduler.MultiStepLR(opt, [int(iters*0.6), int(iters*0.85)], 0.3)
    P = seed(pool, C, S); t0 = time.time(); best = 0; hist = []
    for it in range(iters):
        idx = rng.choice(pool, batch, replace=False); x = P[idx].clone()
        with torch.no_grad():
            l0 = ((x[:, :4] - tgt[None])**2).mean((1,2,3,4)); x[int(l0.argmax())] = seed(1, C, S)[0]
            if dmg and it > iters * 0.4:
                for b in range(batch):
                    if b != int(l0.argmax()) and rng.random() < dmg: x[b:b+1] = damage(x[b:b+1], rng)
        for _ in range(int(rng.integers(smin, smax+1))): x = m(x)
        loss = ((x[:, :4] - tgt[None])**2).mean()
        opt.zero_grad(); loss.backward()
        for p in m.parameters(): p.grad /= p.grad.norm() + 1e-8
        opt.step(); sch.step()
        with torch.no_grad(): P[idx] = x.detach()
        if it % 50 == 0 or it == iters - 1:
            cur = iou(x.detach(), tgt); best = max(best, cur)
            r = dict(it=it, loss=round(loss.item(), 5), iou=round(cur, 3), secs=round(time.time()-t0)); hist.append(r)
            print(name, json.dumps(r), flush=True)
    m.eval(); frames = []
    with torch.no_grad():
        x = seed(1, C, S)
        for i in range(smax):
            x = m(x)
            if i % 2 == 0: frames.append(render(x[0]))
        grown_iou = iou(x, tgt); mid = x.clone()
        for _ in range(smax * 2): x = m(x)
        drift = ((x[:, :4] - mid[:, :4])**2).mean().item(); stab = iou(x, tgt)
        for k in range(24): frames.append(render(mid[0], ang=2*math.pi*k/24))
        # regeneration demo: cut a chunk, regrow
        y = damage(mid.clone(), np.random.default_rng(3)); regen = [render(y[0])]
        for i in range(smax):
            y = m(y)
            if i % 3 == 0: regen.append(render(y[0]))
        regen_iou = iou(y, tgt)
    imageio.mimsave(os.path.join(od, "growth.gif"), frames, duration=0.07, loop=0)
    imageio.mimsave(os.path.join(od, "regen.gif"), regen, duration=0.08, loop=0)
    imageio.imwrite(os.path.join(od, "final.png"), render(mid[0]))
    imageio.imwrite(os.path.join(od, "target.png"), render(tgt))
    torch.save({"state_dict": m.state_dict(), "cfg": dict(S=S, C=C, H=H)}, os.path.join(od, "model.pt"))
    met = dict(species=name, size=S, channels=C, hidden=H, iters=iters, params=sum(p.numel() for p in m.parameters()),
               best_iou=round(best, 3), grown_iou=round(grown_iou, 3), stability_iou=round(stab, 3),
               stability_drift=round(drift, 6), regen_iou=round(regen_iou, 3), wall_secs=round(time.time()-t0))
    json.dump(dict(metrics=met, history=hist), open(os.path.join(od, "result.json"), "w"), indent=1)
    print("RESULT", json.dumps(met), flush=True); return met

if __name__ == "__main__":
    # usage: python3 fungi_nca.py <species> [iters=800] [out_dir=runs] [size=20] [hidden=48]
    a = sys.argv; train(a[1], iters=int(a[2]) if len(a) > 2 else 800, out=a[3] if len(a) > 3 else "runs",
                        S=int(a[4]) if len(a) > 4 else 20, H=int(a[5]) if len(a) > 5 else 48)
