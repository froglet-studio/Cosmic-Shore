# ram.py NAME "MODE P I CLASS" SEC CAMCMD [SPEED] [BACK] [SLOW] [FRAMES] [EXTRA;..]
# PvP staging: stage A starts the match, slows ai0 to a crawl and reads where it is and which way it goes; stage B
# drives the local hull (kinematic `drive`) straight up ai0's tail from BACK behind at SPEED, so the overtake must land.
import sys, re, time, os, math
name, arc, sec, cam = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].replace("_", " ")
speed = sys.argv[5] if len(sys.argv) > 5 else "110"; back = float(sys.argv[6]) if len(sys.argv) > 6 else 70
slow = sys.argv[7] if len(sys.argv) > 7 else "2"; frames = sys.argv[8] if len(sys.argv) > 8 else "480"
EXTRA = sys.argv[9].split(";") if len(sys.argv) > 9 else []
D = "D:/FootageLoop/trailer-e019"; LOG = D + "/director.log"; IN = D + "/inbox/"
HDR = "menu\nlook reset\nhud off\nshields off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\narcade %s\nhud off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\nsky _CoreBrightness 0.3\nsky _GalacticBrightness 0.25\n" % arc
def drop(n, body):
    open(IN + n + ".txt", "w").write(body); t0 = time.time()
    while time.time() - t0 < 400:
        if os.path.exists(LOG) and ("=== end %s.txt" % n) in open(LOG, encoding="utf-8", errors="ignore").read(): break
        time.sleep(0.3)
    txt = open(LOG, encoding="utf-8", errors="ignore").read(); return txt[txt.rfind("=== script %s.txt" % n):]
a = drop(name + "-a", HDR + "sec %g\npace ai0 0.08\nwait 30\nstatus\nwait 20\nstatus\n" % sec)
def ai(b):
    m = re.search(r"local False speed (\d+) at \(([-\d.]+), ([-\d.]+), ([-\d.]+)\)", b); return [float(m.group(i)) for i in (2, 3, 4)]
bl = a.split("status: scene")[1:]; A1, A2 = ai(bl[-2]), ai(bl[-1])
d = [A2[i] - A1[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in d))
if n < 0.5: d = [0, 0, 1]; n = 1
d = [x / n for x in d]
lead = 1.5  # where ai0 will be ~ when we arrive
P = [A2[i] + d[i] * lead for i in range(3)]
S = [P[i] - d[i] * back for i in range(3)]; E = [P[i] + d[i] * 200 for i in range(3)]
f = lambda v: "%.1f,%.1f,%.1f" % tuple(v)
cmds = ["drive local %s %s %s" % (f(S), f(E), speed), cam, "slowmo %s" % slow] + EXTRA + ["record %s %s" % (name, frames), "drive off", "status", "menu"]
print("ai0", f(A2), "dir", f(d), "start", f(S))
b = drop(name, "\n".join(cmds) + "\n")
print("\n".join(l for l in b.splitlines() if "/" + frames not in l))
