"""방학특강 수학 미션편 (GRADE=3, 4, 5, 6): 징글 + 미션 + 보스 문제(5초 생각 타이머) + 정리 + 징글 끝 구호 → pre5m_full/
python3 build_pre5m_full.py   (pre5m_jingle, pre5m_mission, pre5m_quiz 의 timing.csv 와 assets/song.mp3 를 씀)"""
import csv, json, os, re, shutil, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = int(os.environ.get("GRADE", "5"))   # GRADE=3, 4, 6 이면 pre{G}m_mission, pre{G}m_quiz 로 (대본 글은 pre_lyrics.py)
MS, QS = f"pre{G}m_mission", f"pre{G}m_quiz"
OUT = os.path.join(HERE, f"pre{G}m_full")
SR = 44100
TIMER = 5.0


def rows(d):
    return list(csv.DictReader(open(os.path.join(HERE, d, "timing.csv"), encoding="utf-8-sig")))


def load(d, a, b):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-t", f"{b - a}", "-i", os.path.join(HERE, d, "assets/song.mp3"),
                        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.float32).reshape(-1, 2).copy()


def fade(x, fi=.03, fo=.03):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[n - b:] *= np.linspace(1, 0, b)[:, None]
    return x


def tone(freq, dur, decay, vol):
    t = np.arange(int(dur * SR)) / SR
    w = (np.sin(2 * np.pi * freq * t) + .35 * np.sin(2 * np.pi * freq * 2 * t)) * np.exp(-t / decay) * vol
    return np.stack([w, w], 1).astype(np.float32)


def boss_fx():
    """보스 등장: 1.5초 동안 올라가는 쉭 소리 → 쿵! → 반짝 (모두 3.2초). 쿵은 BOOM초."""
    n = int(3.2 * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(5)
    noise = rng.standard_normal(n).astype(np.float32)
    hiss = noise   # 쉭 소리 (밝은 잡음)
    rise = np.clip(t / BOOM, 0, 1) ** 2.2 * (t < BOOM)
    sweep = np.sin(2 * np.pi * np.cumsum(220 + 900 * np.clip(t / BOOM, 0, 1) ** 2) / SR) * rise * .18
    w = hiss * rise * .06 + sweep
    tb = np.clip(t - BOOM, 0, None) * (t >= BOOM)
    w += (np.sin(2 * np.pi * 52 * tb) * .9 + np.sin(2 * np.pi * 78 * tb) * .4) * np.exp(-tb / .45) * (t >= BOOM) * .55
    w += noise * np.exp(-tb / .06) * (t >= BOOM) * .25
    x = np.stack([w, w], 1).astype(np.float32)
    for j, fq in enumerate((1568, 2093, 2637)):
        c = tone(fq, 1.0, .25, .10)
        i = int((BOOM + .15 + j * .12) * SR)
        x[i:i + len(c)] += c[:n - i]
    x[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR))[:, None]
    return x


BOOM = 1.5


def tick_bed():
    x = np.zeros((int(TIMER * SR), 2), np.float32)
    for k in range(int(TIMER * 2)):
        s = tone(1400 if k % 2 == 0 else 1050, .08, .018, .32)
        i = int(k * .5 * SR)
        x[i:i + len(s)] += s
    return x


J, M, Q = rows("pre5m_jingle"), rows(MS), rows(QS)
f = lambda r, k: float(r[k])

# ── 구간: (곡, 시작, 끝) 또는 ("timer",)
j_in = (max(0, f(J[0], "start") - .5), f(J[0], "end") + .45)
m_cut = (max(0, f(M[0], "start") - .5), f(M[-1], "end") + 1.4)
q_out = f(Q[-1], "end")
BAR = 60 / 105 * 4   # 징글 구호 뒤 한 마디 쉬었다가 미션으로 (징글 끝 구호 뒤 반주에서 한 마디)
bar = (f(J[1], "end") + .3, f(J[1], "end") + .3 + BAR)
segs = [("pre5m_jingle",) + j_in, ("pre5m_jingle",) + bar, (MS,) + m_cut, ("boss",)]
qs = [r for r in Q if r["kind"] == "quiz"]
qa = 0.15   # 문제 곡 앞 반주부터 (보스 등장 뒤 자연스럽게 이어지게)
for r in qs:
    nxt = [x for x in Q if x["kind"] == "quizr" and f(x, "start") >= f(r, "end") - .01][0]
    cut = min(f(r, "end") + .15, f(nxt, "start") - .02)
    segs.append((QS, qa, cut)); segs.append(("timer",)); qa = cut
QDUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            os.path.join(HERE, QS, "assets/song.mp3")], capture_output=True, text=True).stdout)
segs.append((QS, qa, min(q_out + (6.4 if G == 5 else 8.5), QDUR - .3)))
segs.append(("pre5m_jingle", f(J[1], "start") - .25, f(J[1], "end") + .6))

audio, place, t = [], [], 0.0   # place: (곡, src0, src1, dst0)
timers = []
boss_t = None
for s in segs:
    if s[0] == "boss":
        x = boss_fx(); boss_t = t
        # 미션 끝과 살짝 겹치게 (0.6초 앞당겨 섞기)
        ov = int(.6 * SR); prev = audio[-1]
        prev[-ov:] += x[:ov]; audio.append(x[ov:]); t += (len(x) - ov) / SR; boss_t -= .6
        continue
    if s[0] == "timer":
        audio.append(tick_bed()); timers.append((t, t + TIMER)); t += TIMER
        continue
    x = load(*s)
    last = s is segs[-1] or s[0] == MS or (s[0] == QS and s is segs[-2])
    if s is segs[1]:
        x = fade(x, .12, .7)
    else:
        x = fade(x, .25 if s is segs[0] else .02, 1.2 if last else (.12 if s is segs[0] else .02))
    audio.append(x); place.append((s[0], s[1], s[2], t)); t += len(x) / SR
y = np.concatenate(audio)
DUR = len(y) / SR


def T(song, ts):
    for sn, a, b, d in place:
        if sn == song and a - .01 <= ts <= b + .01:
            return round(d + ts - a, 2)
    raise ValueError((song, ts))


# 열쇠 획득 "딩!"
for r in M:
    if r["kind"] == "hook":
        s = tone(1568, .9, .22, .22) + tone(2093, .9, .18, .12)
        i = int(T(MS, f(r, "start")) * SR)
        y[i:i + len(s)] += s[:len(y) - i]
y = np.clip(y, -1, 1)

os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
os.makedirs(os.path.join(OUT, "images"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k",
                os.path.join(OUT, "assets/song.mp3")], input=y.tobytes(), check=True)
src = os.path.join(HERE, MS)
if not os.path.exists(os.path.join(OUT, "assets/fonts")):
    shutil.copytree(os.path.join(src, "assets/fonts"), os.path.join(OUT, "assets/fonts"))
for p in os.listdir(os.path.join(src, "images")):
    shutil.copy(os.path.join(src, "images", p), os.path.join(OUT, "images"))
open(os.path.join(OUT, ".gitignore"), "w").write("assets/\nout/\nimages/\n")

# ── 화면 글: 분수는 a/b (화면은 위아래로 쌓고, 자막 srt는 "b분의 a")
FR = re.compile(r"(\d+)분의 (\d+)")
def frac(s): return FR.sub(lambda m: f"{m.group(2)}/{m.group(1)}", s)

UNIT = [(36.2, "혼합 계산", "K:1"), (62.8, "약수와 배수", "K:2"), (93.7, "약분과 통분", "K:3"), (999, "넓이와 대응", "K:4")]
UNITS = ["혼합 계산", "약수와 배수", "약분과 통분", "넓이와 대응"]
RECAP4 = ["괄호 먼저, × ÷ 다음, + − 나중", "약수는 나누어떨어지게, 배수는 몇 배", "약분은 같은 수로 나누기, 통분은 분모 맞추기", "삼각형 넓이 = 밑변 × 높이 ÷ 2"]
CARDS_MOD = "pre5m_cards"
if G != 5:
    from pre_lyrics import T as PL
    UNITS, RECAP4, CARDS_MOD = PL[G]["units"], PL[G]["recap"], f"pre{G}m_cards"
    with open(os.path.join(HERE, CARDS_MOD + ".py"), "w") as cf:   # 왼쪽 카드 모듈 (pre_lyrics.py에서 만듦)
        cf.write(f'"""{CARDS_MOD}: build_pre5m_full.py가 pre_lyrics.py로 만든 카드 (손으로 고치지 말 것)."""\nN = "①②③④⑤⑥⑦⑧⑨⑩"\nCARDS = [\n')
        for i, (u, items) in enumerate(zip(UNITS, PL[G]["cards"])):
            cf.write(f"    ({f'K:{i + 1}'!r}, [{i + 1}], {u!r}, {items!r}),\n")
        for i, q in enumerate(PL[G]["q"]):
            cf.write(f"    ({f'Q:{i + 1}'!r}, [{i + 1}], '보스 문제', {list(q)!r}),\n")
        for i, (nm, items) in enumerate(PL[G]["a"]):
            cf.write(f"    ({f'A:{i + 1}'!r}, [{i + 1}], {nm!r}, {items!r}),\n")
        cf.write("]\n")
out = []
def add(st, en, kind, text, year="", event="", shots=""):
    out.append(dict(start=f"{st:.2f}", end=f"{en:.2f}", kind=kind, text=text, year=year, event=event, shots=shots))

add(T("pre5m_jingle", f(J[0], "start")), T("pre5m_jingle", f(J[0], "end")), "intro", J[0]["text"], shots="pre5m_01")
for r in M:
    st, en = T(MS, f(r, "start")), T(MS, f(r, "end"))
    yr = ev = ""
    if G != 5:
        if r["kind"] in ("line", "hook"):
            yr = r["year"]
            if r["kind"] == "line" and yr in UNITS:
                ev = f"K:{UNITS.index(yr) + 1}"
    elif r["kind"] == "line":
        u = next(x for x in UNIT if f(r, "start") < x[0])
        yr, ev = u[1], u[2]
    elif r["kind"] == "hook":
        yr = r["year"] or ""
        # 열쇠 획득 줄은 끝낸 단원 이름으로
        u = next(x for x in UNIT if f(r, "start") < x[0] + 3.5)
        yr = u[1]
    add(st, en, "line" if r["kind"] == "outro" else r["kind"], frac(r["text"]), yr if r["kind"] != "outro" else "보스 문제",
        ev, r["shots"])
# 보스 등장 전환: 글 없는 줄로 보스 그림을 붙잡아 둠 (자막은 비어 있어 나오지 않음)
add(round(boss_t, 2), T(QS, f(Q[0], "start")) - .02, "fx", "", "보스 문제", "", "pre5m_03")
qn = 0
tq = iter(timers)
for r in Q:
    st, en = T(QS, f(r, "start")), T(QS, f(r, "end"))
    if r["kind"] == "quiz":
        qn += 1
        a, b = next(tq)
        en = b - .05   # 문제 자막을 생각 타이머 끝까지
        add(st, en, "quiz", frac(r["text"]), "보스 문제", f"Q:{qn}", r["shots"])
    elif r["kind"] == "quizr":
        add(st, en, "quizr", frac(r["text"]), "보스 문제", f"A:{qn}", r["shots"])
    elif r["kind"] == "intro":
        add(st, en, "line", frac(r["text"]), "보스 문제", "", r["shots"])
    else:
        add(st, en, "outro", frac(r["text"]), "", "", r["shots"])
jj = J[1]
# 그림 2차(가사 한 줄에 그림 한 장)가 있으면 마지막 장면은 그 학년의 새 교실 앞 그림 e
END = f"pre{G}m_e" if os.path.exists(os.path.join(OUT, "images", f"pre{G}m_e.png")) else "pre5m_04"
add(T("pre5m_jingle", f(jj, "start")), T("pre5m_jingle", f(jj, "end")), "outro", "미리 보기 끝! 다음에 또 만나!", shots=END)
w = csv.DictWriter(open(os.path.join(OUT, "timing.csv"), "w", newline=""), fieldnames=list(out[0].keys()))
w.writeheader(); w.writerows(out)

q_end = T(QS, q_out)
cfg = {
    "duration": round(DUR, 2),
    "title": "새 학년 미리 보기",
    "subtitle": f"방학특강 선행학습 예비 {G}학년 수학",
    "timeline_years": UNITS + ["보스 문제"],
    "intro_end": round(T("pre5m_jingle", f(J[0], "end")) + .45 + BAR - .3, 2),
    "outro_start": 999,
    "scenes": [[0, "magic", 11]], "effects": {}, "fill_gaps": True, "layout": "science",
    "intro_shots": ["pre5m_01"], "outro_shots": [END],
    "gap_montage": 2.5, "split_long": 99, "promo": False,
    "card_style": "soft", "cards_module": CARDS_MOD, "soft_maxw": 620, "soft_panel": True,
    "overlay_module": "pre5m_overlay",
    "pre5m": {"timers": [[round(a, 2), round(b, 2)] for a, b in timers],
              "keys": [T(MS, f(r, "start")) for r in M if r["kind"] == "hook"],
              "hud_from": round(T(MS, f(M[0], "start")), 2),
              "boss_from": round(T(QS, f(Q[0], "start")) - .4, 2),
              "boss_fx": [round(boss_t, 2), round(boss_t + BOOM, 2), T(QS, f(Q[0], "start"))],
              "hits": [float(x["start"]) for x in out if x["kind"] == "quizr"],
              "hud_to": round(q_end + .2, 2)},
    "recap": {"start": round(q_end + .3, 2), "end": round(DUR - .2, 2), "pages": [
        {"title": "오늘 모은 열쇠 4개", "items": RECAP4, "sticker": END},
        {"title": "학습지 무료", "items": ["보스 문제 5개 학습지", "네이버 블로그 「호크마 차일드 스터디」", "방학 4주 계획표도 함께"], "sticker": "pre5m_01"}]},
}
json.dump(cfg, open(os.path.join(OUT, "song.json"), "w"), ensure_ascii=False, indent=1)
print(f"{OUT}  {DUR:.1f}s  timers={timers}")
