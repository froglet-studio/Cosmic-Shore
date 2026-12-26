# aud.py NAME : cut raw/NAME's audio (FMOD NRT session.wav, by the master DSP clock the director logged) into raw/NAME/audio.wav
import sys, struct, os
D = "D:/FootageLoop/trailer-e019"; n = sys.argv[1]
c0, c1, frames = map(int, open(f"{D}/raw/{n}/audio.txt").read().split())
f = open(f"{D}/session.wav", "rb"); head = f.read(4096)
i = 12; fmt = None; data = None
while i < len(head) - 8:
    cid, sz = head[i:i+4], struct.unpack("<I", head[i+4:i+8])[0]
    if cid == b"fmt ": fmt = struct.unpack("<HHIIHH", head[i+8:i+24])
    if cid == b"data": data = i + 8; break
    i += 8 + sz + (sz & 1)
tag, ch, rate, _, align, bits = fmt
want = frames * rate // 60           # exactly 1/60 s per filmed frame
f.seek(data + c0 * align); raw = f.read(want * align)
got = len(raw) // align
if got < want: raw += b"\0" * ((want - got) * align)
out = open(f"{D}/raw/{n}/audio.wav", "wb")
out.write(b"RIFF" + struct.pack("<I", 36 + len(raw)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3 if tag == 3 or (tag == 0xFFFE and bits == 32) else 1, ch, rate, rate * align, align, bits) + b"data" + struct.pack("<I", len(raw)) + raw)
print(f"aud {n}: fmt tag {tag} ch {ch} rate {rate} bits {bits}; clock {c0}..{c1} ({(c1-c0)/max(frames,1):.1f}/frame) -> {want} samples, {got} in file")
