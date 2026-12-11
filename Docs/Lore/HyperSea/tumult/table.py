import math,json
G=6.674e-11; g0=9.80665; w=2*math.pi/3600
a=26783.22e3; c=6646.776e3; rho=24943.46
e=math.sqrt(1-c*c/a/a); s=math.sqrt(1-e*e)
A1=s/e**3*math.asin(e)-(1-e*e)/e**2; A3=2/e**2-2*s/e**3*math.asin(e)
out=[]
for lat in range(0,91):
    phi=math.radians(lat)
    N=math.sqrt(a*a*math.cos(phi)**2+c*c*math.sin(phi)**2)
    x=a*a*math.cos(phi)/N; z=c*c*math.sin(phi)/N
    gx=-2*math.pi*G*rho*A1*x + w*w*x; gz=-2*math.pi*G*rho*A3*z
    out.append([lat,round(math.hypot(gx,gz)/g0,3),round(x/1e3),round(z/1e3),round(w*x/1e3,2)])
print(json.dumps(out,separators=(',',':')))
for r in out:
    if r[1]>=1: print("1g at",r); break
