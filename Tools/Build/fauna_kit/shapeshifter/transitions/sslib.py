"""sslib.py: read the game's shapeshifter library (Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes, layout in
unity_export.py's header) and its recipe table. Geometry the game already ships: nothing here is fitted or learned."""
import struct, numpy as np

def load(path):
    b = open(path, 'rb').read(); o = [0]
    def rd(fmt):
        v = struct.unpack_from('<' + fmt, b, o[0]); o[0] += struct.calcsize('<' + fmt); return v if len(v) > 1 else v[0]
    def s():
        n = rd('B'); v = b[o[0]:o[0] + n].decode(); o[0] += n; return v
    assert b[:4] == b'SSL1'; o[0] = 4
    L = dict(version=rd('H')); ns, nc, rings, trunk = rd('4B'); L.update(ns=ns, nc=nc, rings=rings, trunk=trunk)
    L['sides'] = list(rd(f'{ns}B')); L['parent'] = list(rd(f'{ns}b')); L['u_w'], L['width_w'], L['roll_w'] = rd('3f'); L['dim'] = rd('H')
    L['D'], L['match_min'], L['heart'] = rd('3f'); nf = rd('H'); forms = []
    for _ in range(nf):
        f = dict(name=s(), key=s()); f['kind'], np_, f['shipped'] = rd('3B'); f['C'] = list(rd('3f')); f['S'] = rd('f'); f['elements'] = list(rd('4f')); f['prisms'] = []
        for _ in range(np_):
            seat = rd('H'); at = list(rd('3f')); q = list(rd('4f')); size = list(rd('3f')); kind = rd('B'); f['prisms'].append(dict(seat=seat, at=at, q=q, size=size, kind=kind))
        f['down'] = (rd('h'), rd('f')); f['up'] = (rd('h'), rd('f')); n = rd('B'); f['side'] = [(rd('h'), rd('f')) for _ in range(n)]; forms.append(f)
    G = np.frombuffer(b, '<f2', nf * L['dim'], o[0]).astype(np.float64).reshape(nf, L['dim']); o[0] += nf * L['dim'] * 2
    ncol = rd('B'); cols = []
    for _ in range(ncol):
        c = dict(key=s(), name=s()); c['tier'], c['lo'], c['hi'], c['hurt_to'], c['becomes'] = rd('4Bb'); c['frequency'], c['squeeze'], c['roll'] = rd('3f')
        nr = rd('H'); c['records'] = []
        for _ in range(nr):
            rid, form = rd('Hh'); p = list(rd('3f')); q = list(rd('4f')); sc = rd('f'); a = list(rd('3f')); lag, tilt = rd('2f'); hinge = list(rd('3f')); tilt_lag = rd('f') if L['version'] >= 4 else lag
            c['records'].append(dict(id=rid, form=form, p=p, q=q, s=sc, a=a, lag=lag, tilt=tilt, hinge=hinge, tilt_lag=tilt_lag))
        c['layouts'] = {}
        for k in range(c['hurt_to'], c['hi'] + 1):
            n = rd('B'); c['layouts'][k] = list(rd(f'{n}H')) if n > 1 else [rd('H')] if n else []
        c['serpent'] = rd('B')
        if c['serpent']:
            c['swell'] = list(rd('3f')); c['shapes'] = {k: list(rd('5f')) for k in range(c['hurt_to'], c['hi'] + 1)}
        cols.append(c)
    assert o[0] == len(b), (o[0], len(b))
    L.update(forms=forms, genomes=G, colonies=cols); return L
