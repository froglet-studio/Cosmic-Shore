"""JS runtime == PyTorch: same seed, goal and fire masks for 20 steps; max |difference| <= 1e-4.
python3 test_runtime.py [checkpoint.pt]   (no checkpoint: a random model with a non-zero last layer)"""
import sys, os, json, base64, subprocess, tempfile
import numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nca

torch.manual_seed(7)
if len(sys.argv) > 1:
    m, ck = nca.load(sys.argv[1]); goal = ck['goals'][-1]; hid = ck.get('hid', nca.HID)
else:
    m = nca.NCA(); torch.nn.init.normal_(m.w2.weight, 0, 0.05); m.eval(); goal = 5; hid = nca.HID
S, STEPS = nca.GRID, 20
W = {k: dict(shape=list(v.shape), b64=base64.b64encode(v.detach().numpy().astype(np.float32).tobytes()).decode())
     for k, v in m.state_dict().items() if k != 'kern'}
J = dict(size=S, channels=nca.CH, hidden=hid, emb=nca.EMB, fire_rate=nca.FIRE, alive_threshold=0.1, goals=[goal], seed=list(nca.seed_cell(S)), weights=W)
rng = np.random.default_rng(3)
masks = (rng.random((STEPS, S, S)) < 0.5).astype(np.float32)
with torch.no_grad():
    x = nca.seed(1, S)
    for s in range(STEPS):
        x = m.step(x, torch.tensor([goal]), torch.tensor(masks[s])[None, None])
ref = x[0].numpy()
d = tempfile.mkdtemp()
json.dump(J, open(f'{d}/m.json', 'w')); masks.tofile(f'{d}/masks.f32')
js = f"""
const {{makeLadderNCA}} = require({json.dumps(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nca_runtime.js'))});
const fs = require('fs'); const J = JSON.parse(fs.readFileSync('{d}/m.json'));
const mb = fs.readFileSync('{d}/masks.f32'); const M = new Float32Array(mb.buffer, mb.byteOffset, mb.length / 4);
const n = makeLadderNCA(J, null); n.setGoal({goal}); n.reset();
const masks = []; for (let s = 0; s < {STEPS}; s++) masks.push(M.subarray(s * {S * S}, (s + 1) * {S * S}));
n.step({STEPS}, masks); fs.writeFileSync('{d}/out.f32', Buffer.from(n.state.buffer));
"""
open(f'{d}/t.js', 'w').write(js)
subprocess.run(['node', f'{d}/t.js'], check=True)
out = np.fromfile(f'{d}/out.f32', np.float32).reshape(ref.shape)
diff = float(np.abs(out - ref).max())
alive = int((ref[3] > 0.1).sum())
print(f'max |JS - torch| over {STEPS} steps = {diff:.3g} (alive cells {alive}) ->', 'PASS' if diff <= 1e-4 else 'FAIL')
sys.exit(0 if diff <= 1e-4 else 1)
