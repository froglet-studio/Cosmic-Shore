"""The learned ladder, round 2: ONE goal-conditioned 2D Growing NCA that grows, holds, regrows and morphs between rungs.

Textbook Growing NCA (Mordvintsev et al. 2020: 16 channels, identity+Sobel perception, 1x1 MLP, fire 0.5, alive mask,
pool 1024, sort-by-loss + reseed the worst + damage the best, per-parameter gradient normalisation) + a goal embedding
(indexed by the prism count) fed to the update MLP (Sudhakaran et al. 2022). Targets: targets2.py (emoji-like side
views, 48 px grid, body inside the central 40 px, the crystal on the seed cell (row 24, col 31)). Goal 0 = the lizard.

  python3 nca.py train --goals 0 --nomorph --tag calib --iters 3000 --until 10:25         calibration (the lizard)
  python3 nca.py train --goals 5,6,7 --tag three --iters 4000 --until 10:50
  python3 nca.py train --goals all --tag full --iters 12000 --until 12:55 --resume /tmp/ladder/nca/three_best.pt
  python3 nca.py eval   /tmp/ladder/nca/full_best.pt [--seeds 1,2,3]       the bars per rung, mean of 3 fresh seeds
  python3 nca.py export /tmp/ladder/nca/full_best.pt                       -> /tmp/ladder/out/nca.json
  python3 nca.py sheet  /tmp/ladder/nca/full_best.pt /tmp/ladder/nca/sheet_final.png
Checkpoints: /tmp/ladder/nca/<tag>_best.pt (best fresh-seed score so far), <tag>_last.pt (+ optimiser; --resume it
with the same --goals for a true resume). Log: /tmp/ladder/nca/<tag>.log.
"""
import os, sys, time, json, argparse, base64, io, datetime
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(int(os.environ.get('NCA_THREADS', '1')))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = '/tmp/ladder/nca'
ALL = list(range(1, 21))
CH, HID, FIRE, EMB = 16, 128, 0.5, 8
GRID, BODY = 48, 40
HORIZON = 96          # grown is measured after HORIZON steps from the seed (training rollouts: 64-96 steps)
NGOAL = 21            # embedding slot = the prism count (slot 0 = the calibration lizard)


def seed_cell(size=GRID):
    import targets2
    return targets2.seed_cell(size)


def load_targets(size=GRID, goals=None):
    p = f'{OUT}/targets2_{size}.npz'
    if not os.path.exists(p):
        import targets2 as TG
        T = TG.build(size, BODY)
        cs = [0] + list(T); ims = [TG.lizard(size, BODY)] + [t['img'] for t in T.values()]
        ks = ['lizard'] + [t['key'] for t in T.values()]
        np.savez(p, counts=np.array(cs), imgs=np.stack(ims), keys=np.array(ks))
    z = np.load(p)
    d = {int(c): (im, str(k)) for c, im, k in zip(z['counts'], z['imgs'], z['keys'])}
    if goals is not None:
        d = {g: d[g] for g in goals}
    return d


class NCA(nn.Module):
    def __init__(self, ch=CH, hid=HID, emb=EMB, fire=FIRE):
        super().__init__()
        self.ch, self.fire = ch, fire
        ident = torch.tensor([[0, 0, 0], [0, 1, 0], [0, 0, 0]], dtype=torch.float32)
        sx = torch.tensor([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=torch.float32) / 8
        k = torch.stack([ident, sx, sx.T])[:, None].repeat(ch, 1, 1, 1)   # (3ch,1,3,3): ch0 id, ch0 dx, ch0 dy, ch1 id...
        self.register_buffer('kern', k)
        self.emb = nn.Embedding(NGOAL, emb)
        self.w1 = nn.Conv2d(3 * ch + emb, hid, 1)
        self.w2 = nn.Conv2d(hid, ch, 1, bias=False)
        nn.init.zeros_(self.w2.weight)

    def alive(self, x):
        return F.max_pool2d(x[:, 3:4], 3, 1, 1) > 0.1

    def step(self, x, goal, mask=None):
        """Exactly the textbook update, but the MLP runs only on the cells that matter: fired AND pre-alive (an update
        anywhere else is multiplied by 0 by the fire mask or the life mask). 3-6x faster on a CPU; same numbers."""
        B, C, H, W = x.shape
        pre = self.alive(x)
        if mask is None:
            mask = (torch.rand(B, 1, H, W) < self.fire).float()
        sel = ((mask > 0) & pre).reshape(-1).nonzero()[:, 0]            # rows of (B*H*W)
        y = F.conv2d(x, self.kern, padding=1, groups=self.ch)           # (B, 3C, H, W)
        yr = y.permute(0, 2, 3, 1).reshape(-1, 3 * C)[sel]
        W1 = self.w1.weight[:, :, 0, 0]                                 # (hid, 3C+E)
        gb = self.emb(goal) @ W1[:, 3 * C:].T + self.w1.bias            # (B, hid)
        h = F.relu(yr @ W1[:, :3 * C].T + gb[sel // (H * W)])
        d = h @ self.w2.weight[:, :, 0, 0].T                            # (n, C)
        dx = torch.zeros(B * H * W, C, dtype=x.dtype).index_add(0, sel, d)
        x = x + dx.reshape(B, H, W, C).permute(0, 3, 1, 2)
        return x * (pre & self.alive(x)).float()

    def step_dense(self, x, goal, mask):
        pre = self.alive(x)
        y = F.conv2d(x, self.kern, padding=1, groups=self.ch)
        g = self.emb(goal)[:, :, None, None].expand(-1, -1, x.shape[2], x.shape[3])
        dx = self.w2(F.relu(self.w1(torch.cat([y, g], 1))))
        x = x + dx * mask
        return x * (pre & self.alive(x)).float()

    def run(self, x, goal, n):
        for _ in range(n):
            x = self.step(x, goal)
        return x


def seed(n, size=GRID, ch=CH):
    x = torch.zeros(n, ch, size, size)
    r, c = seed_cell(size)
    x[:, 3:, r, c] = 1.0
    return x


def iou(x, t):
    a = (x[:, 3] > 0.1); b = (t[:, 3] > 0.1)
    return ((a & b).sum((1, 2)).float() / ((a | b).sum((1, 2)).float() + 1e-9))


def blob_count(x):
    """x (ch, H, W) state -> number of bright 4-connected blobs (the prisms)."""
    import targets2
    from scipy import ndimage
    im = x[:4].permute(1, 2, 0).numpy()
    return int(ndimage.label(targets2.bright_mask(im))[1])


def cut_disc(x, cx, cy, r):
    H = x.shape[-1]
    yy, xx = torch.meshgrid(torch.arange(H), torch.arange(H), indexing='ij')
    m = ((xx - cx) ** 2 + (yy - cy) ** 2) < r * r
    x = x.clone(); x[..., m] = 0
    return x


def disc_on_body(t_np, rng, size):
    a = t_np[..., 3] > 0.1
    r0, c0 = seed_cell(size)
    ys, xs = np.nonzero(a)
    far = (np.abs(xs - c0) + np.abs(ys - r0)) > 6        # never the crystal itself
    i = rng.choice(np.nonzero(far)[0]) if far.any() else rng.integers(len(xs))
    return int(xs[i]), int(ys[i]), max(4, size // 10)


def evaluate(model, goals, T, size, gen_seed=0, horizon=HORIZON, long=False):
    """Bars per rung from FRESH seeds (never pool samples). Deterministic under gen_seed."""
    torch.manual_seed(gen_seed); rng = np.random.default_rng(gen_seed)
    G = len(goals)
    tg = torch.tensor(np.stack([T[g][0] for g in goals])).permute(0, 3, 1, 2)
    gi = torch.tensor(goals)
    res = {}
    with torch.no_grad():
        x = model.run(seed(G, size), gi, horizon)
        grown = iou(x, tg)
        x2 = model.run(x, gi, horizon)
        held = iou(x2, tg)
        held4 = iou(model.run(x2, gi, 2 * horizon), tg) if long else None
        xc = torch.stack([cut_disc(x[i:i + 1], *disc_on_body(T[g][0], rng, size))[0] for i, g in enumerate(goals)])
        cutv = iou(xc, tg)
        regrow = iou(model.run(xc, gi, horizon), tg)
        up_idx = torch.tensor([min(i + 1, G - 1) for i in range(G)])
        dn_idx = torch.tensor([max(i - 1, 0) for i in range(G)])
        m_down = iou(model.run(x[up_idx].clone(), gi, horizon), tg)   # from the bigger neighbour down to this rung
        m_up = iou(model.run(x[dn_idx].clone(), gi, horizon), tg)     # from the smaller neighbour up
    for i, g in enumerate(goals):
        res[g] = dict(grown=float(grown[i]), held=float(held[i]), cut=float(cutv[i]), regrow=float(regrow[i]),
                      morph_down=float(m_down[i]) if i < G - 1 else None,
                      morph_up=float(m_up[i]) if i > 0 else None,
                      blobs=blob_count(x[i]), blobs_ok=float(blob_count(x[i]) == g) if g > 0 else None)
        if long:
            res[g]['held4'] = float(held4[i])
    return res


def until_ts(s):
    if not s:
        return None
    h, m = map(int, s.split(':'))
    now = datetime.datetime.now(datetime.timezone.utc)
    t = now.replace(hour=h, minute=m, second=0, microsecond=0)
    return t.timestamp()


def train(a):
    goals = ALL if a.goals == 'all' else [int(g) for g in a.goals.split(',')]
    T = load_targets(GRID, goals)
    G = len(goals)
    tgt = torch.tensor(np.stack([T[g][0] for g in goals])).permute(0, 3, 1, 2)
    import targets2
    pmask = torch.tensor(np.stack([targets2.bright_mask(T[g][0]) for g in goals])).float()
    model = NCA(hid=a.hid)
    opt = torch.optim.Adam(model.parameters(), a.lr)
    sched = torch.optim.lr_scheduler.MultiStepLR(opt, [int(a.iters * 0.6), int(a.iters * 0.85)], 0.3)
    it0, best, warm = 0, -1, 0
    if a.resume:
        ck = torch.load(a.resume, weights_only=False)
        model.load_state_dict(ck['model'])
        if ck['goals'] == goals and ck['args'].get('tag') == a.tag:   # same run: true resume
            it0 = ck.get('iter', 0); best = ck.get('best', -1); opt.load_state_dict(ck['opt'])
        else:
            warm = a.warmup   # warm start: a fresh Adam at full lr knocks a trained NCA off its attractor (measured:
                              # grown 0.77 -> 0.15 after ONE step); ramp the lr up linearly over `warm` iterations
    import warnings; warnings.filterwarnings('ignore')
    for _ in range(it0):
        sched.step()
    rng = np.random.default_rng(a.seed + it0); torch.manual_seed(a.seed + it0)
    P = a.pool
    pool = seed(P); pg = torch.tensor(rng.integers(G, size=P))
    if a.resume:                      # resume or warm start: fill the pool with grown bodies (morphs trained at once)
        with torch.no_grad():
            for i in range(0, P, 64):
                pool[i:i + 64] = model.run(pool[i:i + 64], torch.tensor(goals)[pg[i:i + 64]], HORIZON)
    gc = torch.tensor(goals)
    log = open(f'{OUT}/{a.tag}.log', 'a')
    log.write(f'# {datetime.datetime.utcnow():%H:%M} start it {it0} args {vars(a)}\n'); log.flush()
    stop = until_ts(a.until)
    t0 = time.time()
    for it in range(it0, a.iters):
        idx = torch.tensor(rng.choice(P, a.batch, replace=False))
        x, g = pool[idx].clone(), pg[idx].clone()
        with torch.no_grad():
            l = ((x[:, :4] - tgt[g]) ** 2).mean((1, 2, 3))
        order = torch.argsort(l, descending=True)
        x, g, idx = x[order], g[order], idx[order]
        x[:1] = seed(1); g[0] = int(rng.integers(G))                 # reseed the worst
        if G > 1 and not a.nomorph:                                   # morph: goal -> a neighbouring rung
            for j in range(1, a.batch):
                if rng.random() < a.morph_p:
                    g[j] = int(np.clip(g[j] + rng.choice([-1, 1]), 0, G - 1))
        for j in range(a.batch - a.damage, a.batch):                  # damage the best few
            cx, cy, r = disc_on_body(T[goals[int(g[j])]][0], rng, GRID)
            x[j:j + 1] = cut_disc(x[j:j + 1], cx, cy, r)
        n = int(rng.integers(a.steps_lo, a.steps_hi + 1))
        y = model.run(x, gc[g], n)
        if a.prism > 1:     # round 3: weight the bright prism pixels (target bright mask) x a.prism in the MSE
            wpx = 1 + (a.prism - 1) * pmask[g]
            loss = (((y[:, :4] - tgt[g]) ** 2) * wpx[:, None]).mean()
        else:
            loss = ((y[:, :4] - tgt[g]) ** 2).mean()
        if a.dice > 0:      # round 3: soft IoU on alpha (the bar's own measure; helps thin strokes the MSE under-weights)
            ya = y[:, 3].clamp(0, 1); ta = (tgt[g][:, 3] > 0.1).float()
            inter = (ya * ta).sum((1, 2)); uni = (ya + ta - ya * ta).sum((1, 2))
            loss = loss + a.dice * (1 - inter / (uni + 1e-6)).mean()
        if a.halo > 0:      # L1 on alpha where the target is empty: the faint halo (alpha 0.1-0.4) the MSE barely sees
            loss = loss + a.halo * (y[:, 3].clamp(min=0) * (tgt[g][:, 3] <= 0.1).float()).mean()
        opt.zero_grad(); loss.backward()
        for p in model.parameters():
            if p.grad is not None:
                p.grad /= (p.grad.norm() + 1e-8)
        if warm and it - it0 < warm:
            f = (it - it0 + 1) / warm
            for pg_ in opt.param_groups: pg_['lr'] *= f
            opt.step()
            for pg_ in opt.param_groups: pg_['lr'] /= f
        else:
            opt.step()
        sched.step()
        pool[idx] = y.detach(); pg[idx] = g
        last = it == a.iters - 1 or (stop and time.time() > stop)
        if it % a.eval_every == 0 or last:
            model.eval()
            r = evaluate(model, goals, T, GRID, gen_seed=1)
            gr = [v['grown'] for v in r.values()]; hd = [v['held'] for v in r.values()]
            bl = [v['blobs_ok'] for v in r.values() if v['blobs_ok'] is not None]
            score = 0.4 * np.mean(gr) + 0.3 * np.min(gr) + 0.3 * np.min(hd)
            dt = (time.time() - t0) / max(1, it + 1 - it0)
            msg = (f'{datetime.datetime.utcnow():%H:%M} it {it} loss {loss.item():.5f} grown mean {np.mean(gr):.3f} '
                   f'min {np.min(gr):.3f} held min {np.min(hd):.3f} blobs_ok {np.mean(bl) if bl else -1:.2f} '
                   f'score {score:.3f} step {dt:.2f}s')
            print(msg, flush=True); log.write(msg + '\n'); log.flush()
            ck = dict(model=model.state_dict(), opt=opt.state_dict(), iter=it + 1, goals=goals, size=GRID, hid=a.hid,
                      best=max(best, score), args=vars(a))
            torch.save(ck, f'{OUT}/{a.tag}_last.pt')
            if score > best:
                best = score; ck['best'] = best
                torch.save(ck, f'{OUT}/{a.tag}_best.pt')
            model.train()
        if last:
            break
    msg = f'# {datetime.datetime.utcnow():%H:%M} done it {it} best {best:.3f}'
    print(msg); log.write(msg + '\n'); log.close()


def load(path):
    ck = torch.load(path, weights_only=False)
    m = NCA(hid=ck.get('hid', HID)); m.load_state_dict(ck['model']); m.eval()
    return m, ck


def cmd_eval(path, seeds=(1, 2, 3), goals=None):
    m, ck = load(path)
    goals = goals or ck['goals']
    T = load_targets(ck['size'], goals)
    long = goals == [0]
    acc = {}
    for s in seeds:
        r = evaluate(m, goals, T, ck['size'], gen_seed=100 + s, long=long)
        for g, v in r.items():
            for k, x in v.items():
                acc.setdefault(g, {}).setdefault(k, []).append(x)
    out = {g: {k: (float(np.mean(xs)) if xs[0] is not None else None) for k, xs in v.items()} for g, v in acc.items()}
    f = lambda z: '  n/a ' if z is None else f'{z:6.3f}'
    print(f'{path}  iter {ck["iter"]}  seeds {list(seeds)} (fresh: gen_seed 100+s)')
    print(f'{"rung":>4} {"key":>11} {"grown":>6} {"held":>6} {"m_down":>6} {"m_up":>6} {"cut":>6} {"regrow":>6} {"blobs":>6} ok' + (' held4x' if long else ''))
    for g, v in out.items():
        print(f'{g:4d} {T[g][1]:>11} {f(v["grown"])} {f(v["held"])} {f(v["morph_down"])} {f(v["morph_up"])} {f(v["cut"])} '
              f'{f(v["regrow"])} {v["blobs"]:6.1f} {f(v["blobs_ok"])}' + (f' {v["held4"]:.3f}' if long else ''))
    keys = ['grown', 'held', 'morph_down', 'morph_up', 'regrow']
    bars = dict(grown=0.85, held=0.80, morph_down=0.80, morph_up=0.80, regrow=0.80)
    for k in keys:
        vals = [(v[k], g) for g, v in out.items() if v[k] is not None]
        if vals:
            mn = min(vals)
            print(f'  {k:10s} mean {np.mean([a for a, _ in vals]):.3f}  worst {mn[0]:.3f} (rung {mn[1]})  '
                  f'pass {sum(a >= bars[k] for a, _ in vals)}/{len(vals)} (bar {bars[k]})')
    bo = [v['blobs_ok'] for v in out.values() if v['blobs_ok'] is not None]
    if bo:
        print(f'  blobs: exact count on {np.mean(bo):.2f} of seed-rungs; rungs with a majority exact: '
              f'{sum(b > 0.5 for b in bo)}/{len(bo)} (bar 80%)')
    return out, ck, T


def cmd_sheet(path, dest, gen_seed=101):
    """One row per rung: target | grown | held (2x) | morph from above | morph from below | regrown after a cut."""
    from PIL import Image
    m, ck = load(path); goals = ck['goals']; T = load_targets(ck['size'], goals); S = ck['size']
    torch.manual_seed(gen_seed); rng = np.random.default_rng(gen_seed)
    bg = lambda im: np.clip(im[..., :3] + (1 - im[..., 3:4]) * 0.12, 0, 1)
    st = lambda x: bg(x[:4].permute(1, 2, 0).numpy())
    rows = []; G = len(goals); gi = torch.tensor(goals)
    with torch.no_grad():
        x = m.run(seed(G, S), gi, HORIZON); x2 = m.run(x, gi, HORIZON)
        for i, g in enumerate(goals):
            up = m.run(x[min(i + 1, G - 1)][None].clone(), gi[i:i + 1], HORIZON)
            dn = m.run(x[max(i - 1, 0)][None].clone(), gi[i:i + 1], HORIZON)
            xc = cut_disc(x[i:i + 1], *disc_on_body(T[g][0], rng, S)); xr = m.run(xc, gi[i:i + 1], HORIZON)
            sep = np.ones((S, 1, 3)) * 0.5
            rows.append(np.concatenate([bg(T[g][0]), sep, st(x[i]), sep, st(x2[i]), sep, st(up[0]), sep, st(dn[0]), sep,
                                        st(xr[0])], 1))
            rows.append(np.ones((1, rows[-1].shape[1], 3)) * 0.5)
    im = (np.concatenate(rows, 0) * 255).astype(np.uint8)
    Image.fromarray(im).resize((im.shape[1] * 3, im.shape[0] * 3), Image.NEAREST).save(dest)
    print('wrote', dest)


def cmd_export(path, dest='/tmp/ladder/out/nca.json'):
    from PIL import Image
    out, ck, T = cmd_eval(path)
    m, _ = load(path)
    sd = {k: v.detach().numpy().astype(np.float32) for k, v in m.state_dict().items() if k != 'kern'}
    W = {k: dict(shape=list(v.shape), b64=base64.b64encode(v.tobytes()).decode()) for k, v in sd.items()}
    tg = {}
    for g in ck['goals']:
        im = T[g][0]; a = np.clip(im[..., 3:4], 1e-6, 1)
        rgba = np.concatenate([np.clip(im[..., :3] / a, 0, 1), im[..., 3:4]], -1)
        buf = io.BytesIO(); Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').save(buf, 'PNG')
        tg[str(g)] = dict(key=T[g][1], png='data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
    r, c = seed_cell(ck['size'])
    J = dict(size=ck['size'], channels=CH, hidden=ck.get('hid', HID), emb=EMB, fire_rate=FIRE, alive_threshold=0.1,
             horizon=HORIZON, goals=ck['goals'], seed=[r, c],
             perception='identity, sobel_x/8, sobel_y/8 per channel, zero pad',
             layout='w1.weight (hid, 3*ch+emb, 1, 1) over [ch0 id, ch0 dx, ch0 dy, ch1 id, ...] + emb; w2 (ch, hid)',
             weights=W, targets=tg,
             bars=[dict(count=g, **{k: (round(x, 4) if x is not None else None) for k, x in v.items()}) for g, v in out.items()],
             trained_iters=ck['iter'], checkpoint=path)
    json.dump(J, open(dest, 'w'))
    print('wrote', dest, os.path.getsize(dest), 'bytes')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('path', nargs='?'); ap.add_argument('dest', nargs='?')
    ap.add_argument('--goals', default='all'); ap.add_argument('--iters', type=int, default=4000)
    ap.add_argument('--batch', type=int, default=8); ap.add_argument('--hid', type=int, default=HID)
    ap.add_argument('--pool', type=int, default=1024); ap.add_argument('--lr', type=float, default=2e-3)
    ap.add_argument('--damage', type=int, default=2); ap.add_argument('--morph_p', type=float, default=0.3)
    ap.add_argument('--steps_lo', type=int, default=64); ap.add_argument('--steps_hi', type=int, default=96)
    ap.add_argument('--nomorph', action='store_true')
    ap.add_argument('--warmup', type=int, default=200, help='lr warm-up iterations after a warm start')
    ap.add_argument('--halo', type=float, default=0.0, help='weight of the L1 alpha penalty outside the target (0 = textbook)')
    ap.add_argument('--prism', type=float, default=1.0, help='MSE weight of the bright prism pixels (1 = textbook)')
    ap.add_argument('--dice', type=float, default=0.0, help='weight of a soft-IoU loss on alpha (0 = off)')
    ap.add_argument('--eval_every', type=int, default=100); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--tag', default='run'); ap.add_argument('--resume')
    ap.add_argument('--until', help='HH:MM UTC: stop (after a final eval + checkpoint) at this time')
    ap.add_argument('--seeds', default='1,2,3')
    a = ap.parse_args()
    if a.cmd == 'targets':
        load_targets(GRID); print('ok')
    elif a.cmd == 'train':
        train(a)
    elif a.cmd == 'eval':
        cmd_eval(a.path, tuple(int(s) for s in a.seeds.split(',')))
    elif a.cmd == 'export':
        cmd_export(a.path, a.dest or '/tmp/ladder/out/nca.json')
    elif a.cmd == 'sheet':
        cmd_sheet(a.path, a.dest or '/tmp/ladder/nca/sheet_final.png')
