"""Contact sheet: per rung, target | grown 60 | held 120 | cut | regrow 45 | morph from the rung above.
python3 sheet.py ckpt.pt out.png"""
import sys, numpy as np, torch
from PIL import Image
import nca
m, ck = nca.load(sys.argv[1]); T = nca.load_targets(ck['size'], ck['goals']); S = ck['size']; goals = ck['goals']
torch.manual_seed(1); rng = np.random.default_rng(1)
rgb = lambda x: np.clip(x[:3].permute(1, 2, 0).numpy() if torch.is_tensor(x) else x[..., :3], 0, 1)
rows = []
with torch.no_grad():
    gi = torch.tensor(goals)
    x = m.run(nca.seed(len(goals), S), gi, nca.HORIZON); x2 = m.run(x, gi, nca.HORIZON)
    for i, g in enumerate(goals):
        xc = nca.cut_disc(x[i:i+1], *nca.disc_on_body(T[g][0], rng, S)); xr = m.run(xc, gi[i:i+1], 45)
        xm = m.run(x[min(i+1, len(goals)-1)][None].clone(), gi[i:i+1], nca.HORIZON)
        rows.append(np.concatenate([rgb(T[g][0]), rgb(x[i]), rgb(x2[i]), rgb(xc[0]), rgb(xr[0]), rgb(xm[0])], 1))
im = (np.concatenate(rows, 0) * 255).astype(np.uint8)
Image.fromarray(im).resize((im.shape[1] * 4, im.shape[0] * 4), Image.NEAREST).save(sys.argv[2])
