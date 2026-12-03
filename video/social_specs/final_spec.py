"""기말평가송: 음원에 든 가사(lyrics.txt)로 가사 스펙(fXX.txt)을 자동으로 만듭니다.
    python3 final_spec.py 3k   → social_specs/f3k.txt
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
song = os.path.join(HERE, "..", f"final_{tag}")
# 그림 쓰임: 내용(차례대로), 웃음, 퀴즈, 끝
IMG = {"3k": ([2, 3], 4, 5, 6), "4k": ([1, 2, 3], 4, 5, 6), "3m": ([2, 3, 5], 4, 1, 6), "4m": ([2, 3, 5], 4, 1, 6),
       "3s": ([2, 3, 4], 5, 1, 6), "4s": ([2, 4, 5], 3, 1, 6), "3h": ([2, 3, 5], 4, 1, 6), "4h": ([1, 2, 4, 3], 5, 1, 6),
       "5k": ([1, 2, 4], 3, 5, 6), "6k": ([1, 2, 4], 3, 5, 6), "5m": ([1, 2, 3, 5], 4, 1, 6), "6m": ([1, 2, 3, 5], 4, 1, 6),
       "5s": ([1, 3, 4, 5], 2, 1, 6), "6s": ([1, 2, 4, 5], 3, 1, 6), "5h": ([2, 3, 5], 4, 1, 6), "6h": ([1, 3, 4, 5], 2, 1, 6)}
# 자막은 숫자로 (긴 것부터)
NUM = [("삼, 이, 일", "3, 2, 1"), ("삼학년 이학기", "3학년 2학기"), ("사학년 이학기", "4학년 2학기"), ("오학년 이학기", "5학년 2학기"),
       ("육학년 이학기", "6학년 2학기"), ("영 점 오 더하기 영 점 칠은 영 점 일이다멍", "0.5 + 0.7은 0.12다멍"), ("일 점 이", "1.2"),
       ("칠분의 이 더하기 칠분의 삼", "2/7 + 3/7"), ("칠분의 오", "5/7"), ("육십 도", "60도"),
       ("반지름이 오 센티미터", "반지름이 5 cm"), ("지름도 오 센티미터", "지름도 5 cm"), ("십 센티미터", "10 cm"),
       ("십칠 나누기 오는", "17 ÷ 5는"), ("삼, 나머지 이", "3, 나머지 2"), ("이 리터 삼백 밀리리터", "2 L 300 mL"), ("이천삼백", "2300"), ("몇 밀리리터", "몇 mL"),
       ("십이의 삼분의 일은", "12의 1/3은"), ("나눠 사! (사!)", "나눠 4! (4!)"), ("일 리터는 천 밀리리터", "1 L는 1000 mL"),
       ("일 킬로그램은 천 그램", "1 kg은 1000 g"), ("(천!)", "(1000!)"), ("큰 그림 십, 작은 그림 일", "큰 그림 10, 작은 그림 1"), ("(십, 일!)", "(10, 1!)"),
       ("영 점 삼 곱하기 영 점 사는 영 점 일 이다멍", "0.3 × 0.4는 0.12다멍"), ("영 점 일이", "0.12"),
       ("면 여섯, 모서리 열둘, 꼭짓점 여덟", "면 6, 모서리 12, 꼭짓점 8"), ("(육, 십이, 팔!)", "(6, 12, 8!)"),
       ("십 이상 십오 미만에 십오가", "10 이상 15 미만에 15가"), ("여덟 개", "8개"), ("사, 육, 팔의 평균은", "4, 6, 8의 평균은"),
       ("3, 2, 1! 육!", "3, 2, 1! 6!"), ("오부터", "5부터"), ("삼 점 일사", "3.14"), ("사 대 오는 십이 대 몇", "4 : 5는 12 : 몇"),
       ("3, 2, 1! 십오!", "3, 2, 1! 15!"), ("지름이 십 센티미터", "지름이 10 cm"), ("삼십일 점 사 센티미터", "31.4 cm"),
       ("사분의 삼 나누기 사분의 일은", "3/4 ÷ 1/4은"), ("3, 2, 1! 삼!", "3, 2, 1! 3!"), ("백 미터를 이십 초에", "100 m를 20초에"),
       ("초속 오 미터", "초속 5 m"), ("천구백십구 년 삼일 운동", "1919년 3 · 1 운동"), ("천구백사십오 년", "1945년"), ("영 도", "0°")]
YEARS = ["핵심 정리", "한 번 더", "퀴즈"]


def sub(t):
    for a, b in NUM:
        t = t.replace(a, b)
    t = re.sub(r"\s*\(([^)]*)\)", r" \1", t)   # (메아리) → 뒤에 이어서
    return t.strip()


cont, joke, quiz, end = IMG[tag]
pre = tag.replace("k", "k").join(["f", ""])
name = lambda n: f"f{tag}_{n:02d}"
lines = []   # (kind, year, text, role)
sec = ""
for ln in open(os.path.join(song, "assets", "lyrics.txt"), encoding="utf-8"):
    ln = ln.strip()
    if not ln:
        continue
    m = re.match(r"\[([^\]]+)\]", ln)
    if m:
        h = m.group(1).lower()
        if h.startswith(("intro", "verse", "chorus", "quiz", "outro", "bridge")):
            sec = h
        elif h.startswith("spoken") and sec.startswith("verse 2") or h.startswith("spoken") and sec in ("chorus",):
            pass
        if h.startswith("spoken") and not sec.startswith("intro"):
            sec = "joke" if not sec.startswith("quiz") else sec
        continue
    lines.append((sec, ln))
rows = []
nverse = sum(1 for s, _ in lines if s.startswith("verse"))
vi = 0
for s, ln in lines:
    t = sub(ln)
    if s.startswith("intro"):
        rows.append(("intro", "", name(1), t))
    elif s.startswith("chorus"):
        rows.append(("hook", YEARS[0], name(cont[0]), t))
    elif s.startswith("verse"):
        img = cont[min(len(cont) - 1, vi * len(cont) // max(1, nverse))]
        rows.append(("line", YEARS[0] if s == "verse" else YEARS[1], name(img), t))
        vi += 1
    elif s == "joke":
        rows.append(("line", YEARS[1], name(joke), t))
    elif s.startswith("quiz"):
        if "3, 2, 1!" in t:
            q, a = t.split("3, 2, 1!", 1)
            rows.append(("quiz", YEARS[2], name(quiz), (q + "3, 2, 1!").strip()))
            if a.strip():
                rows.append(("quizr", YEARS[2], name(quiz), a.strip()))
        else:
            rows.append(("quizr", YEARS[2], name(quiz), t))
    elif s.startswith("outro"):
        rows.append(("outro", "", name(end), t))
    else:
        rows.append(("line", YEARS[1], name(cont[-1]), t))
with open(os.path.join(HERE, f"f{tag}.txt"), "w", encoding="utf-8") as f:
    f.write("# years: " + " | ".join(YEARS) + "\n")
    for kind, year, shot, text in rows:
        f.write(f"{kind}|{year}||{shot}|{text}\n")
print(tag, len(rows))
