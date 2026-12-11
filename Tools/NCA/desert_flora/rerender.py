import sys,os,json,numpy as np,torch,imageio.v2 as io
from train_desert import NCA3D,seed,render,iou
from species import SPECIES
out=sys.argv[1]; dst=sys.argv[2]; os.makedirs(dst,exist_ok=True); tiles=[]
for name in SPECIES:
    p=os.path.join(out,name,"model.pt")
    if not os.path.exists(p): continue
    ck=torch.load(p); c=ck["cfg"]; m=NCA3D(c["C"],c["H"]); m.load_state_dict(ck["state_dict"]); m.eval()
    tgt=torch.tensor(SPECIES[name](c["S"])); torch.manual_seed(0); fr=[]
    with torch.no_grad():
        x=seed(1,c["C"],c["S"],c["base_y"])
        for i in range(90):
            x=m(x)
            if i%3==0: fr.append(np.concatenate([render(x[0]),render(tgt)],0))
            if i==29: grown=x.clone()
    fr+=[fr[-1]]*8
    io.mimsave(os.path.join(dst,f"{name}_growth.gif"),fr,duration=0.08,loop=0)
    tile=np.concatenate([render(grown[0]),render(tgt)],0); io.imwrite(os.path.join(dst,f"{name}_final.png"),tile)
    tiles.append(tile)
    r=json.load(open(os.path.join(out,name,"result.json"))); json.dump(r,open(os.path.join(dst,f"{name}_result.json"),"w"),indent=1)
if tiles:
    W=max(t.shape[1] for t in tiles); rows=[np.concatenate(tiles[i:i+2]+([np.full_like(tiles[0],255)] if len(tiles[i:i+2])<2 else []),1) for i in range(0,len(tiles),2)]
    io.imwrite(os.path.join(dst,"gallery.png"),np.concatenate(rows,0))
print(len(tiles),"rendered")
