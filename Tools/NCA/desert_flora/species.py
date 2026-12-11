"""Desert succulent target volumes for 3D Growing NCA. Axis order (z, y, x); y is UP."""
import numpy as np, math

GREEN=(0.25,0.55,0.25); DARK=(0.12,0.35,0.15); BLUE=(0.35,0.55,0.55); SPINE=(0.95,0.9,0.7)
PINK=(0.95,0.35,0.6); YELL=(1.0,0.85,0.2); RED=(0.9,0.2,0.15); GREY=(0.65,0.6,0.55); PURP=(0.55,0.3,0.6)

def grid(s):
    lin=np.linspace(-1,1,s); z,y,x=np.meshgrid(lin,lin,lin,indexing="ij"); return x,y,z

def cyl(x,y,z,cx,cz,r,y0,y1,cap=True):
    d=(x-cx)**2+(z-cz)**2
    occ=(d<r*r)&(y>=y0)&(y<=y1)
    if cap: occ|=((x-cx)**2+(y-y1)**2+(z-cz)**2)<r*r
    return occ

def paint(vol,occ,c):
    for i in range(3): vol[i][occ]=c[i]
    vol[3][occ]=1.0

def finish(vol): return vol.astype(np.float32)

def new(s): return np.zeros((4,s,s,s),np.float32)

FLOOR=-0.9

def saguaro(s):
    x,y,z=grid(s); v=new(s)
    body=cyl(x,y,z,0,0,0.17,FLOOR,0.75)
    # ribs: darker stripes by angle
    ang=np.arctan2(z,x); rib=np.cos(8*ang)>0.5
    armL=cyl(x,y,z,-0.45,0,0.12,-0.15,0.45)|((np.abs(y+0.2)<0.11)&(x<0)&(x>-0.45)&(z*z<0.012))
    armR=cyl(x,y,z,0.42,0,0.11,0.05,0.55)|((np.abs(y-0.0)<0.10)&(x>0)&(x<0.42)&(z*z<0.01))
    occ=body|armL|armR
    paint(v,occ,GREEN); paint(v,occ&rib,DARK)
    paint(v,((x**2+(y-0.92)**2+z**2)<0.012),(0.97,0.97,0.9))  # white crown flower
    return finish(v)

def barrel(s):
    x,y,z=grid(s); v=new(s)
    r=np.sqrt(x*x+z*z); ang=np.arctan2(z,x)
    yy=(y-FLOOR)/1.2
    prof=0.55*np.sqrt(np.clip(1-((yy-0.45)/0.55)**2,0,1))*(1+0.12*np.cos(12*ang))
    occ=(r<prof)&(y>FLOOR)
    paint(v,occ,GREEN); paint(v,occ&(np.cos(12*ang)>0.7),SPINE)
    crown=occ&(y>y[occ].max()-0.15) if occ.any() else occ
    paint(v,crown&(r<0.3),YELL)
    return finish(v)

def agave(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool); tip=np.zeros_like(occ)
    n=9; base=np.array([0,FLOOR,0])
    for i in range(n):
        th=2*math.pi*i/n; el=math.radians(35+10*(i%3))
        L=0.95; d=np.array([math.cos(th)*math.cos(el),math.sin(el),math.sin(th)*math.cos(el)])
        P=np.stack([x,y,z],-1)-base; t=np.clip(P@d,0,L)
        q=P-t[...,None]*d; dist=np.linalg.norm(q,axis=-1)
        w=0.13*(1-t/L)+0.01
        o=dist<w; occ|=o; tip|=o&(t>0.8*L)
    paint(v,occ,BLUE); paint(v,tip,(0.35,0.2,0.1))
    return finish(v)

def prickly_pear(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool)
    pads=[(0,-0.55,0,0.3,0.38,0.0),(-0.3,0.05,0,0.25,0.3,0.6),(0.3,0.0,0.05,0.25,0.3,-0.5),(-0.15,0.55,0,0.2,0.24,0.3)]
    fruit=np.zeros_like(occ)
    for cx,cy,cz,a,b,rot in pads:
        X=x-cx; Y=y-cy; Z=z-cz
        xr=X*math.cos(rot)-Y*math.sin(rot); yr=X*math.sin(rot)+Y*math.cos(rot)
        o=(xr/a)**2+(yr/b)**2+(Z/0.07)**2<1; occ|=o
        fruit|=((X-0.0)**2+(Y-b*0.95)**2+Z**2)<0.008
    paint(v,occ,(0.35,0.6,0.25)); paint(v,occ&((np.sin(18*x)*np.sin(18*y))>0.85),SPINE); paint(v,fruit,RED)
    return finish(v)

def organ_pipe(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool)
    for i,(cx,cz,h) in enumerate([(0,0,0.8),(0.25,0.1,0.55),(-0.22,0.15,0.6),(0.05,-0.27,0.45),(-0.12,-0.2,0.7),(0.3,-0.2,0.3)]):
        occ|=cyl(x,y,z,cx,cz,0.1,FLOOR,h)
    ang=np.arctan2(z,x)
    paint(v,occ,(0.3,0.5,0.3)); paint(v,occ&(np.cos(30*ang)>0.8),DARK)
    return finish(v)

def lithops(s):
    x,y,z=grid(s); v=new(s)
    occ=((x/0.55)**2+((y-FLOOR)/0.7)**2+(z/0.45)**2<1)&(y>FLOOR)&(np.abs(x)>0.05)
    top=occ&(y>FLOOR+0.5)
    paint(v,occ,GREY); paint(v,top,(0.75,0.65,0.5)); paint(v,top&((np.sin(14*x+7*z)*np.cos(13*z))>0.5),(0.45,0.35,0.3))
    paint(v,(np.abs(x)<0.06)&(y>FLOOR+0.55)&(y<FLOOR+0.8)&(np.abs(z)<0.15),YELL)  # flower in fissure
    return finish(v)

def echeveria(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool); col=np.zeros(x.shape+(3,),np.float32)
    golden=math.pi*(3-math.sqrt(5)); n=26
    for i in range(n):
        f=i/n; th=i*golden; L=0.85*(1-0.6*f); el=math.radians(15+55*f)
        base=np.array([0,FLOOR+0.05+0.25*f,0])
        d=np.array([math.cos(th)*math.cos(el),math.sin(el),math.sin(th)*math.cos(el)])
        P=np.stack([x,y,z],-1)-base; t=np.clip(P@d,0,L); q=P-t[...,None]*d
        w=0.16*np.sin(np.pi*np.clip(t/L,0.05,1))**0.6*(1-0.4*f)
        o=(np.linalg.norm(q,axis=-1)<w)&~occ; occ|=o
        c=np.array([0.5+0.4*f,0.7-0.2*f,0.65-0.1*f]); col[o]=c
    for i in range(3): v[i][occ]=col[...,i][occ]
    v[3][occ]=1; return finish(v)

def ocotillo(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool); tips=np.zeros_like(occ)
    base=np.array([0,FLOOR,0])
    for i in range(7):
        th=2*math.pi*i/7+0.3; lean=math.radians(12+8*(i%2))
        d=np.array([math.sin(lean)*math.cos(th),math.cos(lean),math.sin(lean)*math.sin(th)]); L=1.75
        P=np.stack([x,y,z],-1)-base; t=np.clip(P@d,0,L); q=P-t[...,None]*d
        o=np.linalg.norm(q,axis=-1)<0.06; occ|=o; tips|=o&(t>L*0.88)
    paint(v,occ,(0.45,0.38,0.25)); paint(v,occ&(np.sin(25*y)>0.6),(0.3,0.6,0.2)); paint(v,tips,RED)
    return finish(v)

def candelabra(s):
    x,y,z=grid(s); v=new(s)
    occ=cyl(x,y,z,0,0,0.13,FLOOR,0.2,cap=False)
    for th in [0,2.1,4.2]:
        cx,cz=0.45*math.cos(th),0.45*math.sin(th)
        occ|=cyl(x,y,z,cx,cz,0.1,-0.2,0.8)
        # horizontal connector
        P=np.stack([x,y+0.2,z],-1); d=np.array([math.cos(th),0,math.sin(th)])
        t=np.clip(P@d,0,0.45); occ|=np.linalg.norm(P-t[...,None]*d,axis=-1)<0.1
    occ|=cyl(x,y,z,0,0,0.11,0.2,0.9)
    ang=np.arctan2(z,x); paint(v,occ,(0.3,0.5,0.25)); paint(v,occ&(np.abs(np.sin(2*y*10))<0.2),SPINE)
    return finish(v)

def mammillaria(s):
    x,y,z=grid(s); v=new(s); cy=FLOOR+0.5
    r=np.sqrt(x*x+(y-cy)**2+z*z); th=np.arctan2(z,x); ph=np.arccos(np.clip((y-cy)/(r+1e-6),-1,1))
    bump=0.08*(np.cos(9*th)*np.cos(9*ph)>0.3)
    occ=(r<0.5+bump)&(y>FLOOR)
    paint(v,occ,(0.3,0.55,0.35)); paint(v,occ&(r>0.52),(0.95,0.95,0.95))
    ring=occ&(np.abs((y-cy)-0.35)<0.08)&(r>0.42)
    paint(v,ring,PINK); return finish(v)

def aloe(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool)
    base=np.array([0,FLOOR,0])
    for i in range(10):
        th=2*math.pi*i/10*1.618; el=math.radians(50+15*(i%2)); L=0.75
        d=np.array([math.cos(th)*math.cos(el),math.sin(el),math.sin(th)*math.cos(el)])
        P=np.stack([x,y,z],-1)-base; t=np.clip(P@d,0,L); q=P-t[...,None]*d
        occ|=np.linalg.norm(q,axis=-1)<0.1*(1-t/L)+0.015
    paint(v,occ,(0.4,0.6,0.35)); paint(v,occ&(np.sin(30*y+10*x)>0.8),(0.85,0.9,0.75))
    stalk=cyl(x,y,z,0.05,0,0.04,FLOOR,0.55,cap=False); paint(v,stalk,(0.45,0.55,0.3))
    bloom=((x-0.05)**2/0.012+(y-0.75)**2/0.04+z**2/0.012)<1; paint(v,bloom,(1.0,0.45,0.15))
    return finish(v)

def boojum(s):
    x,y,z=grid(s); v=new(s)
    yy=(y-FLOOR)/1.85; r=np.sqrt(x*x+z*z)
    occ=(r<0.3*np.clip(1-yy,0,1)**1.2+0.03)&(y>FLOOR)&(yy<1)
    for k in range(12):
        hy=FLOOR+0.15*k+0.1; th=k*2.4
        P=np.stack([x,y-hy,z],-1); d=np.array([math.cos(th),0.3,math.sin(th)]); d/=np.linalg.norm(d)
        t=np.clip(P@d,0,0.18+0.3*(1-(k/12))); occ|=np.linalg.norm(P-t[...,None]*d,axis=-1)<0.035
    paint(v,occ,(0.55,0.6,0.4)); paint(v,occ&(y>0.75),(0.95,0.9,0.6))
    return finish(v)

def hedgehog(s):
    x,y,z=grid(s); v=new(s); occ=np.zeros_like(x,bool); fl=np.zeros_like(occ)
    for cx,cz,h,tilt in [(0,0,0.0,0),(0.32,0.1,-0.2,0.3),(-0.3,0.15,-0.15,-0.3),(0.05,-0.33,-0.25,0.2),(-0.18,-0.25,-0.3,-0.2),(0.25,-0.3,-0.4,0.4)]:
        X=x-cx-tilt*(y-FLOOR)*0.3; Z=z-cz
        o=(X**2+Z**2)/0.025+((y-FLOOR-0.25-h*0.3)**2)/0.25<1; o&=y>FLOOR; occ|=o
        top=FLOOR+0.25-h*0.3+0.5
        fl|=((X)**2+(y-top)**2+Z**2)<0.01
    paint(v,occ,(0.35,0.55,0.3)); paint(v,occ&(np.sin(22*(x+z))>0.7),SPINE); paint(v,fl,PURP)
    return finish(v)

def star(s):
    x,y,z=grid(s); v=new(s); r=np.sqrt(x*x+z*z); th=np.arctan2(z,x)
    R=0.5+0.18*np.cos(5*th)
    h=0.45*np.sqrt(np.clip(1-(r/R)**2,0,1))
    occ=(r<R)&(y>FLOOR)&(y<FLOOR+h)
    paint(v,occ,(0.35,0.5,0.35)); paint(v,occ&((np.sin(30*x)*np.sin(30*z))>0.6),(0.92,0.92,0.88))
    paint(v,occ&(np.cos(5*th)<-0.92),DARK)
    paint(v,(x*x+z*z<0.015)&(np.abs(y-(FLOOR+0.5))<0.08),YELL)
    return finish(v)

SPECIES={f.__name__:f for f in [saguaro,barrel,agave,prickly_pear,organ_pipe,lithops,echeveria,ocotillo,candelabra,mammillaria,aloe,boojum,hedgehog,star]}
