"""The swarm's learned automaton: one goal-conditioned Growing NCA (Mordvintsev et al. 2020, the model class the ladder
calibrated on the textbook lizard) whose living cells are tadpoles. From one tadpole it grows a giant's outline, holds
it, regrows it when tadpoles are killed, and re-forms into another giant's outline when its goal changes.

  python3 swarm_nca.py train [--iters 3000] [--until HH:MM] [--resume]     checkpoints in /tmp/ss/swarm
  python3 swarm_nca.py eval                                                the bars below, three fresh seeds
  python3 swarm_nca.py export /tmp/ss/out/swarm.json                       weights and targets for the page
  python3 swarm_nca.py parity                                              the page's runtime against PyTorch

Bars, set before the first run. A tadpole cell is a cell with alpha over 0.5; IoU is over tadpole cells.
  grown    96 steps from one cell                         floor 0.85, stretch 0.92
  held     480 steps                                      floor 0.85
  regrown  half the body cut away, 96 steps               floor 0.80
  reformed the other giant's grown body, goal switched, 144 steps   floor 0.80
  count    tadpole cells against the target's             within 10%
  parity   page runtime against PyTorch, 20 steps         max difference 1e-4
"""
import argparse
import base64
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time

os.environ.setdefault("NCA_THREADS", "1")
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(KIT, "ladder", "nca"))
sys.path.insert(0, HERE)
import nca as N                      # noqa: E402  (the ladder's model class)
import swarm_target as ST            # noqa: E402

OUT = os.environ.get("SWARM_OUT", "/tmp/ss/swarm")
GOALS = list(ST.GIANTS)              # goal id = index
H, W = ST.H, ST.W
HORIZON = 96
BARS = {"grown": 0.85, "held": 0.85, "regrown": 0.80, "reformed": 0.80, "count": 0.10}


def targets():
    p = f"{OUT}/targets.npz"
    if not os.path.exists(p):
        ims, mems, infos = [], [], []
        for k in GOALS:
            a, m, info = ST.target(k)
            ims.append(ST.rgba(a, m, info["members"])); mems.append(m); infos.append(info)
        np.savez(p, imgs=np.stack(ims), members=np.stack(mems), info=json.dumps(infos))
    z = np.load(p)
    return z["imgs"], z["members"], json.loads(str(z["info"]))


def seed(n):
    x = torch.zeros(n, N.CH, H, W)
    x[:, 3:, H // 2, W // 2] = 1.0
    return x


def cells_iou(x, t):
    a, b = x[:, 3] > 0.5, t[:, 3] > 0.5
    return (a & b).sum((1, 2)).float() / ((a | b).sum((1, 2)).float() + 1e-9)


def cut_half(x, rng):
    """Kill every tadpole on one side of a line through a point near the seed (the seed's own side is kept)."""
    ang = rng.uniform(0, 2 * np.pi)
    off = rng.uniform(1.0, 4.0)
    rr, cc = np.mgrid[0:H, 0:W]
    side = (rr - H // 2) * np.sin(ang) + (cc - W // 2) * np.cos(ang) > off
    x = x.clone()
    x[..., torch.tensor(side)] = 0
    return x


def evaluate(model, tg, gen_seed=0):
    torch.manual_seed(gen_seed)
    rng = np.random.default_rng(gen_seed)
    G = len(GOALS)
    gi = torch.arange(G)
    with torch.no_grad():
        x = model.run(seed(G), gi, HORIZON)
        grown = cells_iou(x, tg)
        count = (x[:, 3] > 0.5).sum((1, 2)).float()
        late = cells_iou(model.run(x, gi, HORIZON), tg)                 # reported: a ring takes longer to close than a body to fill
        held = cells_iou(model.run(x, gi, 480 - HORIZON), tg)
        xc = torch.cat([cut_half(x[i:i + 1], rng) for i in range(G)])
        left = (xc[:, 3] > 0.5).sum((1, 2)).float() / count
        regrown = cells_iou(model.run(xc, gi, HORIZON), tg)
        other = x[(gi + 1) % G].clone()
        reformed = cells_iou(model.run(other, gi, 144), tg)
    want = (tg[:, 3] > 0.5).sum((1, 2)).float()
    return {GOALS[i]: dict(grown=float(grown[i]), held=float(held[i]), regrown=float(regrown[i]), cut_left=float(left[i]),
                           reformed=float(reformed[i]), cells=int(count[i]), want=int(want[i]), grown_192=float(late[i])) for i in range(G)}


def score(r):
    return float(np.mean([min(v["grown"], v["held"], v["regrown"], v["reformed"]) for v in r.values()]))


def load(path=None):
    ck = torch.load(path or f"{OUT}/swarm_best.pt", weights_only=False)
    m = N.NCA(hid=ck["hid"])
    m.load_state_dict(ck["model"])
    m.eval()
    return m, ck


def train(a):
    os.makedirs(OUT, exist_ok=True)
    imgs, _, _ = targets()
    tg = torch.tensor(imgs).permute(0, 3, 1, 2)
    G = len(GOALS)
    model = N.NCA(hid=a.hid)
    opt = torch.optim.Adam(model.parameters(), a.lr)
    sched = torch.optim.lr_scheduler.MultiStepLR(opt, [int(a.iters * 0.6), int(a.iters * 0.85)], 0.3)
    it0, best = 0, -1.0
    if a.resume and os.path.exists(f"{OUT}/swarm_last.pt"):
        ck = torch.load(f"{OUT}/swarm_last.pt", weights_only=False)
        model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); it0, best = ck["iter"], ck["best"]
        for _ in range(it0):
            sched.step()
    if a.set_lr:                                                        # a resumed run keeps its old rate unless told
        for gr in opt.param_groups:
            gr["lr"] = a.set_lr
    rng = np.random.default_rng(a.seed + it0)
    torch.manual_seed(a.seed + it0)
    pool, pg = seed(a.pool), torch.tensor(rng.integers(G, size=a.pool))
    if it0:
        with torch.no_grad():
            for i in range(0, a.pool, 64):
                pool[i:i + 64] = model.run(pool[i:i + 64], pg[i:i + 64], HORIZON)
    stop = N.until_ts(a.until)
    log = open(f"{OUT}/swarm.log", "a")
    t0 = time.time()
    for it in range(it0, a.iters):
        idx = torch.tensor(rng.choice(a.pool, a.batch, replace=False))
        x, g = pool[idx].clone(), pg[idx].clone()
        with torch.no_grad():
            order = torch.argsort(((x[:, :4] - tg[g]) ** 2).mean((1, 2, 3)), descending=True)
        x, g, idx = x[order], g[order], idx[order]
        # one starts again from one tadpole. Not the worst: with two giants the harder one is always the worst and never
        # grows old. --reset_every 2 restarts one every second batch, so older bodies stay in the pool
        j0 = int(rng.integers(a.batch - a.damage)) if it % a.reset_every == 0 else -1
        if j0 >= 0:
            x[j0:j0 + 1] = seed(1); g[j0] = int(rng.integers(G))
        for j in range(a.batch - a.damage):                             # some are told to become the other giant
            if j != j0 and rng.random() < a.switch_p:
                g[j] = (g[j] + 1 + int(rng.integers(G - 1))) % G if G > 1 else g[j]
        for j in range(a.batch - a.damage, a.batch):                    # the best lose half their tadpoles
            x[j:j + 1] = cut_half(x[j:j + 1], rng)
        y = model.run(x, g, int(rng.integers(a.steps_lo, a.steps_hi + 1)))
        loss = ((y[:, :4] - tg[g]) ** 2).mean()
        ya, ta = y[:, 3].clamp(0, 1), (tg[g][:, 3] > 0.5).float()
        loss = loss + a.dice * (1 - (ya * ta).sum((1, 2)) / ((ya + ta - ya * ta).sum((1, 2)) + 1e-6)).mean()
        loss = loss + a.halo * (y[:, 3].clamp(min=0) * (tg[g][:, 3] <= 0.02).float()).mean()
        opt.zero_grad(); loss.backward()
        for p in model.parameters():
            if p.grad is not None:
                p.grad /= (p.grad.norm() + 1e-8)
        opt.step(); sched.step()
        pool[idx] = y.detach(); pg[idx] = g
        last = it == a.iters - 1 or (stop and time.time() > stop)
        if it % a.eval_every == 0 or last:
            r = evaluate(model, tg, gen_seed=1)
            sc = score(r)
            msg = (f"{datetime.datetime.now(datetime.timezone.utc):%H:%M} it {it} loss {loss.item():.5f} score {sc:.3f} "
                   + " ".join(f"{k}: g {v['grown']:.2f} h {v['held']:.2f} r {v['regrown']:.2f} f {v['reformed']:.2f} n {v['cells']}/{v['want']}" for k, v in r.items())
                   + f" step {(time.time() - t0) / max(1, it + 1 - it0):.2f}s")
            print(msg, flush=True); log.write(msg + "\n"); log.flush()
            ck = dict(model=model.state_dict(), opt=opt.state_dict(), iter=it + 1, hid=a.hid, best=max(best, sc), goals=GOALS, args=vars(a))
            torch.save(ck, f"{OUT}/swarm_last.pt")
            if sc > best:
                best = sc
                torch.save(ck, f"{OUT}/swarm_best.pt")
        if last:
            break
    print("done", it, "best", round(best, 3), flush=True)


def cmd_eval(seeds=(1, 2, 3)):
    imgs, _, _ = targets()
    tg = torch.tensor(imgs).permute(0, 3, 1, 2)
    m, ck = load()
    rs = [evaluate(m, tg, s) for s in seeds]
    out, ok = {}, True
    for k in GOALS:
        row = {q: min(r[k][q] for r in rs) for q in ("grown", "held", "regrown", "reformed")}
        row["cut_left"] = float(np.mean([r[k]["cut_left"] for r in rs]))
        row["grown_192"] = min(r[k]["grown_192"] for r in rs)       # reported, not a bar
        row["cells"] = [r[k]["cells"] for r in rs]
        row["want"] = rs[0][k]["want"]
        row["count_off"] = max(abs(c - row["want"]) / row["want"] for c in row["cells"])
        row["pass"] = bool(all(row[q] >= BARS[q] for q in ("grown", "held", "regrown", "reformed")) and row["count_off"] <= BARS["count"])
        ok &= row["pass"]
        out[k] = row
        print(k, {q: (round(v, 3) if isinstance(v, float) else v) for q, v in row.items()})
    print("trained", ck.get("total_iters", ck["iter"]), "iterations;", "every bar PASS" if ok else "not every bar passes")
    return out, ck


def weights(m):
    return {k: dict(shape=list(v.shape), b64=base64.b64encode(v.detach().numpy().astype(np.float32).tobytes()).decode())
            for k, v in m.state_dict().items() if k != "kern"}


def cmd_export(dest):
    bars, ck = cmd_eval()
    m, _ = load()
    imgs, mems, infos = targets()
    J = dict(h=H, w=W, channels=N.CH, hidden=ck["hid"], emb=N.EMB, fire_rate=N.FIRE, alive_threshold=0.1, cell_threshold=0.5,
             horizon=HORIZON, goals=GOALS, seed=[H // 2, W // 2], weights=weights(m), bars=bars, bar_floors=BARS,
             trained_iters=ck.get("total_iters", ck["iter"]),      # total_iters: set by hand on a checkpoint that was resumed with its count reset
             targets=[dict(info, alpha=base64.b64encode((imgs[i][..., 3] * 255).round().astype(np.uint8).tobytes()).decode(),
                           member=base64.b64encode(mems[i].astype(np.uint8).tobytes()).decode()) for i, info in enumerate(infos)])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    json.dump(J, open(dest, "w"), separators=(",", ":"))
    print("wrote", dest, os.path.getsize(dest) // 1024, "KB")


def cmd_parity(steps=20):
    torch.manual_seed(7)
    if os.path.exists(f"{OUT}/swarm_best.pt"):
        m, ck = load(); hid = ck["hid"]
    else:
        m = N.NCA(); torch.nn.init.normal_(m.w2.weight, 0, 0.05); m.eval(); hid = N.HID
    worst = 0.0
    for goal in range(len(GOALS)):
        rng = np.random.default_rng(3 + goal)
        masks = (rng.random((steps, H, W)) < 0.5).astype(np.float32)
        with torch.no_grad():
            x = seed(1)
            for s in range(steps):
                x = m.step(x, torch.tensor([goal]), torch.tensor(masks[s])[None, None])
        ref = x[0].numpy()
        d = tempfile.mkdtemp()
        J = dict(h=H, w=W, channels=N.CH, hidden=hid, emb=N.EMB, fire_rate=N.FIRE, alive_threshold=0.1, goals=GOALS, seed=[H // 2, W // 2], weights=weights(m))
        json.dump(J, open(f"{d}/m.json", "w")); masks.tofile(f"{d}/masks.f32")
        js = f"""const {{ makeSwarmNCA }} = require({json.dumps(os.path.join(HERE, 'swarm_runtime.js'))});
const fs = require('fs'), J = JSON.parse(fs.readFileSync('{d}/m.json')), mb = fs.readFileSync('{d}/masks.f32');
const M = new Float32Array(mb.buffer, mb.byteOffset, mb.length / 4), n = makeSwarmNCA(J); n.setGoal({goal}); n.reset();
const masks = []; for (let s = 0; s < {steps}; s++) masks.push(M.subarray(s * {H * W}, (s + 1) * {H * W}));
n.step({steps}, masks); fs.writeFileSync('{d}/out.f32', Buffer.from(n.state.buffer, n.state.byteOffset, n.state.byteLength));"""
        open(f"{d}/t.js", "w").write(js)
        subprocess.run(["node", f"{d}/t.js"], check=True)
        out = np.fromfile(f"{d}/out.f32", np.float32).reshape(ref.shape)
        diff = float(np.abs(out - ref).max())
        worst = max(worst, diff)
        print(f"goal {GOALS[goal]}: max |page - torch| over {steps} steps = {diff:.3g} (alive cells {int((ref[3] > 0.1).sum())})")
    print("parity", "PASS" if worst <= 1e-4 else "FAIL")
    return worst


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("dest", nargs="?")
    ap.add_argument("--iters", type=int, default=3000); ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--hid", type=int, default=96); ap.add_argument("--pool", type=int, default=256)
    ap.add_argument("--lr", type=float, default=2e-3); ap.add_argument("--damage", type=int, default=2)
    ap.add_argument("--switch_p", type=float, default=0.25); ap.add_argument("--steps_lo", type=int, default=56)
    ap.add_argument("--steps_hi", type=int, default=96); ap.add_argument("--dice", type=float, default=0.2)
    ap.add_argument("--halo", type=float, default=0.2); ap.add_argument("--eval_every", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--resume", action="store_true"); ap.add_argument("--set_lr", type=float, default=0.0); ap.add_argument("--reset_every", type=int, default=1); ap.add_argument("--until")
    a = ap.parse_args()
    if a.cmd == "train":
        train(a)
    elif a.cmd == "eval":
        cmd_eval()
    elif a.cmd == "export":
        cmd_export(a.dest or "/tmp/ss/out/swarm.json")
    elif a.cmd == "parity":
        sys.exit(0 if cmd_parity() <= 1e-4 else 1)
