# ref.py NAME "MODE P I CLASS" SEC ANCHOR OFF BACK SPEED CAM SLOW FRAMES [EXTRA;..]
# Reference shot: something that holds still streams past the moving hull. Stage A starts the match and logs where
# ANCHOR (crystal / flora / fauna / aiN / name:TEXT, resolved near the local vessel) and the local vessel are.
# Stage B drives the local vessel LEVEL (constant height) past the anchor, OFF units to its side, from BACK before it,
# on the flat line from where the vessel was toward the anchor, at SPEED; CAM is a director camera line with _ for
# spaces (default chase), so the fixed mass passes 5-20 u from the hull with a level camera.
import sys, re, time, os, math
name, arc, sec, anchor = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
off, back, speed = float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
cam, slow, frames = sys.argv[8], sys.argv[9], sys.argv[10]
EXTRA = sys.argv[11].replace("_", " ").split(";") if len(sys.argv) > 11 and sys.argv[11] else []
UP = float(os.environ.get("UPOFF", "0"))
D = "D:/FootageLoop/trailer-e019"; LOG = D + "/director.log"; IN = D + "/inbox/"
HDR = ("menu\nlook reset\nhud off\nshields off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\narcade %s\n"
       "hud off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\nsky _CoreBrightness 0.3\nsky _GalacticBrightness 0.25\n") % arc


def drop(n, body):
    k0 = open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) if os.path.exists(LOG) else 0
    open(IN + n + ".txt", "w").write(body)
    t0 = time.time()
    while time.time() - t0 < 400:
        if os.path.exists(LOG) and open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) > k0:
            break
        time.sleep(0.3)
    txt = open(LOG, encoding="utf-8", errors="ignore").read()
    return txt[txt.rfind("=== script %s.txt" % n):]


if arc.startswith("MENU:"):   # E019: the menu cell, the local hull swapped to CLASS and N AI companions of it
    cls, cnt = (arc[5:].split(",") + ["5"])[:2]
    HDR = ("menu\nlook reset\nhud off\nshields off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\n"
           "sky _CoreBrightness 0.3\nsky _GalacticBrightness 0.25\nvessel %s\nclearfleet\nspawn vessel %s %s\nshields off\nhud off\n" % (cls, cls, cnt))
V = r"\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)"
a = drop(name + "-a", HDR + "sec %g\nchase local 30 5 0\nchase %s 30 5 0\nrelease\n" % (sec, anchor))
subs = re.findall(r"subject (\S+) -> (.+?) at " + V, a)
if len(subs) < 2:
    print("NOANCHOR", subs); drop(name + "-x", "menu\n"); sys.exit(3)
L = tuple(float(x) for x in subs[0][2:5]); A = tuple(float(x) for x in subs[1][2:5])
d = [A[0] - L[0], 0.0, A[2] - L[2]]
n = math.hypot(d[0], d[2])
if n < 1:
    d = [1.0, 0.0, 0.0]; n = 1.0
d = [d[0] / n, 0.0, d[2] / n]
perp = [d[2], 0.0, -d[0]]
S = [A[0] - d[0] * back + perp[0] * off, A[1] + UP, A[2] - d[2] * back + perp[2] * off]
Far = [S[0] + d[0] * 3000, S[1], S[2] + d[2] * 3000]
f = lambda v: "%.1f,%.1f,%.1f" % tuple(v)
cmds = (["drive local %s %s %s" % (f(S), f(Far), speed), cam.replace("_", " "), "slowmo %s" % slow]
        + EXTRA + ["record %s %s" % (name, frames), "drive off", "status", "menu"])
print("anchor %s %s at %s, local was %s, drive from %s" % (anchor, subs[1][1], f(A), f(L), f(S)))
b = drop(name, "\n".join(cmds) + "\n")
print("\n".join(l for l in b.splitlines() if "/" + frames not in l and "volume" not in l))
