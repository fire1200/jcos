"""방학특강 미션편 그림 2차(가사 한 줄에 그림 한 장)를 timing.csv의 shots 칸에 넣기.
python3 apply_pre_images_v2.py <학년> <그림 폴더>
- 그림을 pre{g}m_mission/images, pre{g}m_quiz/images 에 복사
- 미션 곡: 시작 2줄(pre5m_01, i2) → 단원마다 [가사 3줄, 뭉치 오답 g1, 솜이 땡 g2, 열쇠 k] → 마지막 줄(pre5m_03)
- 문제 곡: 시작(pre5m_03) → 문제 q○, 답 q○a → 마지막 e
- 3, 4, 6학년은 이미 받은 단원 그림 k○가 가사 한 줄을 맡음 (4학년 3단원만 둘째 줄)
줄 순서가 다르면 멈춤 (손으로 확인)."""
import csv, glob, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
g, src = int(sys.argv[1]), sys.argv[2]
P = f"pre{g}m_"


def unit_lines(u):
    """단원 u(1~4)의 가사 3줄 그림"""
    if g == 5:
        return [f"{P}u{u}a", f"{P}u{u}b", f"{P}u{u}c"]
    if g == 4 and u == 3:
        return [f"{P}u3a", f"{P}k3", f"{P}u3c"]
    return [f"{P}k{u}", f"{P}u{u}b", f"{P}u{u}c"]


def tag(r):
    t = r["text"]
    if t.startswith("뭉치:"):
        return "G1"
    if t.startswith("솜이:"):
        return "G2"
    return {"intro": "i", "line": "l", "hook": "H", "outro": "o", "quiz": "q", "quizr": "a"}[r["kind"]]


def load(d):
    with open(os.path.join(HERE, d, "timing.csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(d, rows):
    with open(os.path.join(HERE, d, "timing.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


new = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(src, "*.png"))}
for d in (f"{P}mission", f"{P}quiz"):
    os.makedirs(os.path.join(HERE, d, "images"), exist_ok=True)
    for p in glob.glob(os.path.join(src, "*.png")):
        shutil.copy(p, os.path.join(HERE, d, "images"))

# 미션 곡
M = load(f"{P}mission")
pat = "".join(tag(r) for r in M)
assert pat == "ii" + "lllG1G2H" * 4 + "o", pat
want = ["pre5m_01", f"{P}i2"]
for u in range(1, 5):
    want += unit_lines(u) + [f"{P}u{u}g1", f"{P}u{u}g2", f"{P}u{u}k"]
want.append("pre5m_03")
assert len(want) == len(M)
for r, s in zip(M, want):
    r["shots"] = s
save(f"{P}mission", M)

# 문제 곡
Q = load(f"{P}quiz")
pat = "".join(tag(r) for r in Q)
assert pat == "i" + "qa" * 5 + "o", pat
want = ["pre5m_03"] + sum([[f"{P}q{n}", f"{P}q{n}a"] for n in range(1, 6)], []) + [f"{P}e"]
for r, s in zip(Q, want):
    r["shots"] = s
save(f"{P}quiz", Q)

# 빠진 그림 확인 (새 그림이거나 이미 폴더에 있는 그림이어야 함)
have = new | {os.path.splitext(x)[0] for x in os.listdir(os.path.join(HERE, f"{P}mission", "images"))}
miss = sorted({r["shots"] for r in M + Q} - have)
print(f"{g}학년: 미션 {len(M)}줄, 문제 {len(Q)}줄, 새 그림 {len(new)}장, 빠진 그림 {miss or '없음'}")
