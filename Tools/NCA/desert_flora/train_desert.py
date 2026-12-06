"""3D Growing NCA for desert succulents. Adapted from nca_ecology_lab/nca3d_trainer.py:
same NCA3D (identity/sobel/laplacian perception, zero-init update, fire-rate, alive mask),
plus: seed at soil level (plants grow upward from a base cell), species targets, side+top render."""
import sys, json, os, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
import imageio.v2 as imageio
torch.set_num_threads(1)
from species import SPECIES

def kernels():
    I=np.zeros((3,3,3),np.float32); I[1,1,1]=1
    sx=np.zeros_like(I); sx[1,1,0]=-1; sx[1,1,2]=1
    sy=np.zeros_like(I); sy[1,0,1]=-1; sy[1,2,1]=1
    sz=np.zeros_like(I); sz[0,1,1]=-1; sz[2,1,1]=1
    L=-6*I.copy(); L[1,1,0]=L[1,1,2]=L[1,0,1]=L[1,2,1]=L[0,1,1]=L[2,1,1]=1
    return torch.tensor(np.stack([I,sx,sy,sz,L]))

class NCA3D(nn.Module):
    def __init__(s,C=16,H=96,fire=0.5):
        super().__init__(); s.C=C; s.fire=fire
        s.register_buffer("pw",kernels()[:,None].repeat(C,1,1,1,1))
        s.w1=nn.Conv3d(5*C,H,1); s.w2=nn.Conv3d(H,C,1); nn.init.zeros_(s.w2.weight); nn.init.zeros_(s.w2.bias)
    def alive(s,x): return F.max_pool3d(x[:,3:4],3,1,1)>0.1
    def forward(s,x):
        pre=s.alive(x); y=s.w2(F.relu(s.w1(F.conv3d(x,s.pw,padding=1,groups=s.C))))
        y=y*(torch.rand_like(x[:,:1])<=s.fire).float(); x=x+y
        return x*(pre&s.alive(x)).float()

def seed(B,C,S,base_y):
    x=torch.zeros(B,C,S,S,S); c=S//2; x[:,3:,c,base_y,c]=1; return x

def damage(x,rng):
    S=x.shape[-1]; lin=torch.linspace(-1,1,S); z,y,xx=torch.meshgrid(lin,lin,lin,indexing="ij")
    cx,cy,cz=rng.uniform(-0.5,0.5,3); r=rng.uniform(0.2,0.35)
    return x*(((xx-cx)**2+(y-cy)**2+(z-cz)**2)>r*r).float()[None,None]

def iou(x,t):
    a=x[:,3]>0.1; b=(t[3]>0.5)[None]; return ((a&b).sum()/(a|b).sum().clamp(min=1)).item()

def render(v):
    """v: (4,S,S,S) tensor/np. Front view (project along z), side view (along x), top view (along y). y up."""
    v=np.asarray(v); rgb=np.clip(v[:3],0,1); a=np.clip(v[3],0,1)
    def proj(axis):
        # front-to-back alpha compositing along axis
        r=np.moveaxis(rgb,axis+1,1); al=np.moveaxis(a,axis,0)
        out=np.zeros(r.shape[:1]+r.shape[2:]); T=np.ones(al.shape[1:])
        for k in range(al.shape[0]):
            out+=r[:,k]*al[k]*T; T*=(1-al[k])
        bg=np.array([0.93,0.85,0.7])[:,None,None]  # sand
        return out+bg*T
    f=proj(0)[:, ::-1, :]            # (3,y,x) flip y up
    sd=np.transpose(proj(2),(0,2,1))[:, ::-1, :]  # (3,y,z)
    tp=proj(1)                        # looking down along y: (3,z,x)
    img=np.concatenate([f,np.ones((3,f.shape[1],1)),sd,np.ones((3,f.shape[1],1)),tp],2)
    img=np.transpose(img,(1,2,0)); img=np.repeat(np.repeat(img,6,0),6,1)
    return (np.clip(img,0,1)*255).astype(np.uint8)

def run(name,S=20,C=16,H=64,iters=250,batch=3,pool=32,smin=22,smax=30,lr=2e-3,dmg=0.0,seed_=0,out="runs"):
    torch.manual_seed(seed_); rng=np.random.default_rng(seed_)
    od=os.path.join(out,name); os.makedirs(od,exist_ok=True)
    tgt=torch.tensor(SPECIES[name](S)); base_y=int(np.argwhere(tgt[3].numpy()>0.5)[:,1].min())
    m=NCA3D(C,H); opt=torch.optim.Adam(m.parameters(),lr)
    sch=torch.optim.lr_scheduler.MultiStepLR(opt,[int(iters*0.6),int(iters*0.85)],0.3)
    P=seed(pool,C,S,base_y); t0=time.time(); hist=[]; best=0
    for it in range(iters):
        idx=rng.choice(pool,batch,replace=False); x=P[idx].clone()
        with torch.no_grad():
            l0=((x[:,:4]-tgt)**2).mean((1,2,3,4)); x[int(l0.argmax())]=seed(1,C,S,base_y)[0]
            if dmg>0 and it>iters//2:
                for b in range(batch):
                    if rng.random()<dmg and b!=int(l0.argmax()): x[b:b+1]=damage(x[b:b+1],rng)
        for _ in range(int(rng.integers(smin,smax+1))): x=m(x)
        loss=((x[:,:4]-tgt)**2).mean(); opt.zero_grad(); loss.backward()
        for p in m.parameters(): p.grad/=(p.grad.norm()+1e-8)
        opt.step(); sch.step()
        with torch.no_grad(): P[idx]=x.detach()
        if it%25==0 or it==iters-1:
            ci=iou(x,tgt); best=max(best,ci)
            rec=dict(it=it,loss=round(loss.item(),5),iou=round(ci,3),secs=round(time.time()-t0)); hist.append(rec); print(name,json.dumps(rec),flush=True)
    m.eval(); frames=[]
    with torch.no_grad():
        x=seed(1,C,S,base_y)
        for i in range(smax*3):
            x=m(x)
            if i%3==0: frames.append(np.concatenate([render(x[0]),render(tgt)],0))
            if i==smax-1: mid=x.clone(); grown_iou=iou(x,tgt)
        drift=((x[:,:4]-mid[:,:4])**2).mean().item(); stab=iou(x,tgt)
        # regeneration test: cut the grown plant, regrow
        xr=damage(mid,np.random.default_rng(7)); 
        for i in range(smax): xr=m(xr)
        regen=iou(xr,tgt)
    frames+= [frames[-1]]*8
    imageio.mimsave(os.path.join(od,"growth.gif"),frames,duration=0.08,loop=0)
    imageio.imwrite(os.path.join(od,"final.png"),np.concatenate([render(mid[0]),render(tgt)],0))
    torch.save({"state_dict":m.state_dict(),"cfg":dict(S=S,C=C,H=H,base_y=base_y)},os.path.join(od,"model.pt"))
    met=dict(species=name,params=sum(p.numel() for p in m.parameters()),grown_iou=round(grown_iou,3),best_train_iou=round(best,3),
             stab_iou_3x=round(stab,3),drift=round(drift,5),regen_iou=round(regen,3),final_loss=hist[-1]["loss"],wall_secs=round(time.time()-t0),
             cfg=dict(S=S,C=C,H=H,iters=iters,batch=batch,pool=pool,steps=[smin,smax],lr=lr,damage=dmg))
    json.dump(dict(metrics=met,history=hist),open(os.path.join(od,"result.json"),"w"),indent=1)
    print("RESULT",json.dumps(met),flush=True); return met

if __name__=="__main__":
    a=sys.argv; run(a[1],iters=int(a[2]) if len(a)>2 else 600,dmg=float(a[3]) if len(a)>3 else 0.0,out=a[4] if len(a)>4 else "runs")
