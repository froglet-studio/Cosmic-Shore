import math
from scipy.optimize import fsolve, brentq
G=6.674e-11; g0=9.80665; w=2*math.pi/3600; RE=6371e3; AE=4*math.pi*RE**2
def F(x):
    GM,a,c=x[0]*1e17,x[1]*1e7,x[2]*1e7
    return [GM/c**2/g0-10, (GM/a**2-w*w*a)/g0-0.1, (-GM/a-0.5*w*w*a*a)-(-GM/c)]
s=fsolve(F,[3,2.6,1.7]); GM,a,c=s[0]*1e17,s[1]*1e7,s[2]*1e7
M=GM/G
print("GM",GM,"M earth",M/5.972e24,"a km",a/1e3,"c km",c/1e3,"a/c",a/c)
# critical: GM/a^2 = w^2 a
acrit=(GM/w/w)**(1/3); print("a_crit km",acrit/1e3)
# surface r(theta), theta colatitude
Phi0=-GM/c
def r_of(th):
    f=lambda r: -GM/r-0.5*w*w*r*r*math.sin(th)**2-Phi0
    return brentq(f,c*0.999,a*1.0001) if th>1e-6 else c
N=4000; A=0; V=0; prev=None
pts=[]
for i in range(N+1):
    th=math.pi/2*i/N; r=r_of(th); pts.append((th,r))
for i in range(N):
    th0,r0=pts[i]; th1,r1=pts[i+1]
    rm=(r0+r1)/2; thm=(th0+th1)/2; dr=r1-r0; dth=th1-th0
    ds=math.hypot(dr,rm*dth)
    A+=2*math.pi*rm*math.sin(thm)*ds
    V+=2*math.pi/3*rm**3*math.sin(thm)*dth
A*=2; V*=2
print("area / earth",A/AE,"volume / earth",V/(4/3*math.pi*RE**3),"mean density g/cc",M/V/1000)
print("lat  r_km  g_eff  axisdist  speed_kms  height_above_eqplane")
for lat in [90,80,70,60,50,40,30,20,10,5,2,0]:
    th=math.radians(90-lat); r=r_of(th)
    R=r*math.sin(th)
    gr=-GM/r**2 + w*w*R*math.sin(th); gt=w*w*R*math.cos(th)
    print(lat, round(r/1e3), round(math.hypot(gr,gt)/g0,3), round(R/1e3), round(w*R/1e3,1), round(r*math.cos(th)/1e3))
print("vesc pole",math.sqrt(2*GM/c)/1e3,"vesc eq (rotating, extra dv to escape) ",(math.sqrt(2*GM/a)-w*a)/1e3,"orbit speed at eq",math.sqrt(GM/a)/1e3,"surface speed",w*a/1e3)
# sound/air: scale height at pole vs equator for T=288 N2
for gg in [10,1,0.1]:
    print("scale height km at",gg,"g:",8.314*288/0.029/(gg*g0)/1e3)
