"""The kit's own posed colonies (colony.posed, MOTION_FORMULA) at a few moments, for the page's motion to be held to."""
import os as _os
_WORK = _os.environ.get('LADDER_WORK', '/tmp/ladder')
_LAD = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, sys
sys.path.insert(0, (_LAD))
import colony as CO
import os
d = json.load(open(os.environ.get('COLONY', (_WORK + '/out/colony.json'))))
out = {}
for key, sp in d['species'].items():
    hi = sp['crystals'][1]
    try:
        out[key] = {'c': hi, 'frames': [{'t': t, 'st': [{'id': s['id'], 'p': s['p'], 'q': s['q'], 'x': s.get('across', 1.0)} for s in CO.posed(key, hi, t)]} for t in (0.37, 1.9, 4.45)]}
    except Exception as e:
        print('  ', key, 'not posed by the kit:', repr(e)[:120])
# the roll rule (motion.roll_hz), held on every colony whether or not its own data rolls today: a trial roll on the kit's side, the same on the page's
ROLL = 0.11
for key, sp in d['species'].items():
    if key not in out: continue
    col = CO.load_colony(key); mo = col.COLONY['motion']; had = mo.get('roll_hz', None); mo['roll_hz'] = ROLL
    try:
        hi = sp['crystals'][1]
        out[key + ' with a trial roll'] = {'key': key, 'roll': ROLL, 'c': hi, 'frames': [{'t': t, 'st': [{'id': s['id'], 'p': s['p'], 'q': s['q'], 'x': s.get('across', 1.0)} for s in CO.posed(key, hi, t)]} for t in (0.37, 1.9, 4.45)]}
    finally:
        if had is None: del mo['roll_hz']
        else: mo['roll_hz'] = had
print('roll_hz in the data:', ', '.join(f"{k} {sp['motion'].get('roll_hz', 0)}" for k, sp in d['species'].items()))
json.dump(out, open((_WORK + '/test/colony_motion.json'), 'w'))
print('wrote colony_motion.json:', ', '.join(out))
