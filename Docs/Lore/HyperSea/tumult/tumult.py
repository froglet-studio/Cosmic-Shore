import math
from scipy.optimize import fsolve
G=6.674e-11; g0=9.80665
w=2*math.pi/3600
AE=4*math.pi*6371e3**2
def coeffs(e):
    if e<1e-6: return 2/3,2/3
    s=math.sqrt(1-e*e); A1=s/e**3*math.asin(e)-(1-e*e)/e**2; A3=2/e**2-2*s/e**3*math.asin(e); return A1,A3
def area(a,c):
    e=math.sqrt(1-c*c/a/a)
    if e<1e-9: return 4*math.pi*a*a
    return 2*math.pi*a*a*(1+(1-e*e)/e*math.atanh(e))
def F(x):
    a,c,rho=x[0]*1e6,x[1]*1e6,x[2]*1e3
    e=math.sqrt(max(1e-12,1-c*c/a/a)); A1,A3=coeffs(e)
    geq=2*math.pi*G*rho*a*A1 - w*w*a
    gp=2*math.pi*G*rho*c*A3
    return [area(a,c)/AE-10, gp/g0-10, geq/g0-0.1]
sol=fsolve(F,[25,15,19])
a,c,rho=sol[0]*1e6,sol[1]*1e6,sol[2]*1e3
e=math.sqrt(1-c*c/a/a); A1,A3=coeffs(e)
M=4/3*math.pi*a*a*c*rho
print("a km",a/1e3,"c km",c/1e3,"flattening",1-c/a,"rho",rho/1e3)
print("M earth",M/5.972e24,"area",area(a,c)/AE)
print("geq grav", 2*math.pi*G*rho*a*A1/g0, "centrif", w*w*a/g0)
print("eq speed km/s", w*a/1e3, "orbital speed at eq km/s", math.sqrt(2*math.pi*G*rho*a*A1*a)/1e3)
print("Maclaurin limit w2/(piGrho)",w*w/(math.pi*G*rho))
# sphere check with tungsten
R=math.sqrt(10)*6371e3; rho=19300
print("sphere R",R/1e3,"g",4/3*math.pi*G*rho*R/g0,"centrif",w*w*R/g0)
# escape velocity at pole approx sqrt(2GM/c)
print("vesc pole km/s",math.sqrt(2*G*M/c)/1e3)
# latitude profile effective gravity (approx: interpolate surface; compute via geodetic param)
import numpy as np
for lat in [90,75,60,45,30,15,0]:
    th=math.radians(lat)
    # point on spheroid at parametric angle
    # use geodetic latitude approx param
    b=c
    t=math.atan(b/a*math.tan(th)) if lat<90 else math.pi/2
    x=a*math.cos(t); z=b*math.sin(t)
    gx=-2*math.pi*G*sol[2]*1e3*A1*x + w*w*x; gz=-2*math.pi*G*sol[2]*1e3*A3*z
    print(lat, round(math.hypot(gx,gz)/g0,2), "rot speed km/s", round(w*x/1e3,1), "dist from axis km", round(x/1e3))
print("---- slope (geodetic lat of surface normal)")
rho=sol[2]*1e3
for lat in [89,80,70,60,50,40,30,20,10,5,1]:
    phi=math.radians(lat) # geodetic latitude: normal direction
    # point on ellipse with normal at angle phi: x=a^2 cos/N, z=c^2 sin/N
    N=math.sqrt(a*a*math.cos(phi)**2+c*c*math.sin(phi)**2)
    x=a*a*math.cos(phi)/N; z=c*c*math.sin(phi)/N
    gx=-2*math.pi*G*rho*A1*x + w*w*x; gz=-2*math.pi*G*rho*A3*z
    nx,nz=math.cos(phi),math.sin(phi)
    gn=-(gx*nx+gz*nz); # inward normal component
    tx,tz=-math.sin(phi),math.cos(phi) # tangent pointing poleward
    gt=gx*tx+gz*tz  # >0 means pulls poleward
    ang=math.degrees(math.atan2(gt,gn))
    arc=None
    print(lat,"|g|",round(math.hypot(gx,gz)/g0,2),"normal",round(gn/g0,2),"poleward pull g",round(gt/g0,2),"tilt deg",round(ang,1),"axisdist",round(x/1e3),"z",round(z/1e3))
