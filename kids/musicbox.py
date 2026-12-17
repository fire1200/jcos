"""생성형 AI 없이 코드로 오르골 소리를 합성 (공개 선율: 반짝반짝 작은별=프랑스 민요, 브람스 자장가=1868)"""
import numpy as np, sys, wave
SR = 44100
def hz(n):  # n: MIDI
    return 440.0 * 2 ** ((n - 69) / 12)
N = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s):  # 'E4' -> midi
    return 12 * (int(s[-1]) + 1) + N[s[0]] + (1 if '#' in s else 0)
def tine(f, dur, vel=1.0):
    t = np.arange(int(SR * dur)) / SR
    parts = [(1.0, 1.0, 1.6), (2.0, 0.28, 0.9), (4.0, 0.12, 0.45), (5.93, 0.07, 0.25), (8.9, 0.03, 0.12)]
    y = sum(a * np.exp(-t / tau) * np.sin(2 * np.pi * f * r * t) for r, a, tau in parts)
    y += 0.006 * np.exp(-t / 0.003) * np.random.default_rng(int(f)).standard_normal(len(t))  # 튕기는 소리
    return vel * y
def bass(f, dur, vel=0.25):
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / 0.08) * np.exp(-t / 2.5)
    return vel * env * (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t))
def render(seq, bpm, chords):
    beat = 60 / bpm; total = sum(d for _, d in seq) * beat + 4
    out = np.zeros(int(SR * total))
    t0 = 0.0
    for note, d in seq:
        if note != 'R':
            y = tine(hz(m(note)), 3.5); i = int(t0 * SR); out[i:i + len(y)] += y[:len(out) - i]
        t0 += d * beat
    bt = 0.0
    for root, d in chords:
        y = bass(hz(m(root)), d * beat + 1.5); i = int(bt * SR); out[i:i + len(y)] += y[:len(out) - i]
        bt += d * beat
    return out
def reverb(x):
    ir_t = np.arange(int(SR * 1.8)) / SR
    ir = np.random.default_rng(1).standard_normal(len(ir_t)) * np.exp(-ir_t / 0.45) * 0.035
    ir = np.convolve(ir, np.ones(24) / 24, "same"); ir[0] = 1.0
    return np.convolve(x, ir)[:len(x) + len(ir) - 1]
# 반짝반짝 작은별 (C장조, 4/4)
tw = "C4 C4 G4 G4 A4 A4 G4- F4 F4 E4 E4 D4 D4 C4- G4 G4 F4 F4 E4 E4 D4- G4 G4 F4 F4 E4 E4 D4- C4 C4 G4 G4 A4 A4 G4- F4 F4 E4 E4 D4 D4 C4-".split()
tw = [(x.rstrip('-').replace('4', '5'), 2 if x.endswith('-') else 1) for x in tw]
twc = [(r, 2) for r in ("C3 C3 F3 C3 F3 C3 G2 C3 C3 F3 C3 G2 C3 F3 C3 G2 C3 C3 F3 C3 F3 C3 G2 C3").split()]
# 브람스 자장가 (C장조, 3/4) — 못갖춘마디 2박
br = [('E4',.5),('E4',.5),('G4',2),('E4',.5),('E4',.5),('G4',2),('E4',.5),('G4',.5),('C5',1),('B4',1.5),('A4',.5),('A4',1),('G4',1),('D4',.5),('E4',.5),('F4',1),('D4',1),('D4',.5),('E4',.5),('F4',2),('D4',.5),('F4',.5),('B4',.5),('A4',.5),('G4',1),('B4',1),('C5',2),('C4',.5),('C4',.5),('C5',2),('A4',.5),('F4',.5),('G4',2),('E4',.5),('C4',.5),('F4',1),('G4',1),('A4',1),('G4',2),('C4',.5),('C4',.5),('C5',2),('A4',.5),('F4',.5),('G4',2),('E4',.5),('C4',.5),('F4',1),('E4',1),('D4',1),('C4',3)]
br = [(n[:-1] + str(int(n[-1]) + 1), d) for n, d in br]
brc = [('C3',1)] + [(r, 3) for r in "C3 C3 G2 G2 G2 G2 G2 C3 F2 C3 F2 C3 F2 C3 G2 C3".split()]
a = render(tw, 76, twc); b = render(br, 72, brc)
y = np.concatenate([a, np.zeros(SR), b]); y = reverb(y)
y = y / np.max(np.abs(y)) * 0.8
st = np.stack([y, np.roll(y, 300)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print(len(y) / SR)
