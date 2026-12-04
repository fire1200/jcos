"""기말평가송: 가사 줄마다 내용에 맞는 그림을 고른다 (timing.csv의 shots 칸을 다시 씀).

규칙
- intro → 01, outro → 06, 후렴(hook) → 01
- 가사 줄: 아래 낱말 목록에서 먼저 맞는 그림 (앞에 적은 그림이 우선)
- "땡!"으로 시작하는 줄: 바로 앞 웃음 줄과 같은 그림
- 맞는 낱말이 없으면 바로 앞 줄 그림을 그대로
- 퀴즈: 국어는 퀴즈 무대 그림(05), 다른 과목은 문제 + 정답 낱말로 고름 (없으면 01)

사용: python3 final_shots.py final_4m [final_3k ...]   (인자가 없으면 timing.csv가 있는 기말 곡 모두)
"""
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# 그림 번호: 낱말들 (songs/final_exam_*_images_*.md 그림 설명에 맞춤)
KW = {
    "final_3k": [("04", ["별이", "별은"]), ("02", ["국어사전", "사전", "자음자"]), ("03", ["기본형", "먹고"]),
                 ("04", ["반짝", "깡충", "모양을 흉내"]), ("01", ["문단", "중심 문장", "뒷받침", "원인", "소리를 흉내"])],
    "final_4k": [("04", ["귀엽"]), ("02", ["인물", "사건", "배경", "이야기", "짐작"]), ("03", ["진지", "높임", "할머니"]),
                 ("06", ["마음을 전하는", "첫인사", "끝인사", "받는 사람"]), ("01", ["사실", "의견"])],
    "final_5k": [("03", ["발이 넓"]), ("04", ["기행문", "여정", "견문", "감상", "여행"]), ("02", ["주장", "근거", "타당"]),
                 ("01", ["토의", "조정", "우리말", "줄임말", "공감"])],
    "final_3m": [("04", ["지름도"]), ("03", ["지름", "원의"]), ("05", ["L는", "kg", "mL"]),
                 ("02", ["나머지", "나눠", "곱셈", "올림", "÷"]), ("01", ["그래프"])],
    "final_4m": [("04", ["소수", "0.5", "1.2"]), ("02", ["분모", "분자", "/7"]), ("03", ["삼각형", "60도", "한 각"]),
                 ("05", ["수직", "평행"]), ("06", ["다각형"]), ("01", ["마름모", "꺾은선", "사각형"])],
    "final_3s": [("05", ["공기는 안", "공기도"]), ("02", ["동물", "사막여우", "극지방"]),
                 ("03", ["풍화", "침식", "퇴적", "상류", "흙이나"]), ("04", ["고체", "액체", "기체", "부피"]),
                 ("06", ["떨리", "떨려", "소리"])],
    "final_4s": [("03", ["컵", "응결", "물방울", "증발", "끓음"]), ("02", ["선인장", "부레옥잠"]),
                 ("04", ["빛", "그림자", "거울", "반사", "좌우"]), ("05", ["현무암", "화강암", "화산", "암석"]), ("06", ["지진"])],
    "final_5s": [("02", ["곰팡이", "분해"]), ("01", ["생산자", "먹이"]), ("03", ["습도", "고기압", "바람", "수증기"]),
                 ("04", ["속력", "거리", "100 m"]), ("05", ["리트머스", "산성", "염기성", "페놀"])],
    "final_3h": [("04", ["송편을 깨문"]), ("03", ["맷돌", "등잔", "도구"]), ("05", ["가족", "집안일"]),
                 ("06", ["설날", "떡국", "단오", "추석", "송편"]), ("04", ["부럼"]),
                 ("02", ["산에서", "바닷가", "사는 곳", "의식주", "고기잡이"])],
    "final_4h": [("05", ["해바라기씨", "편견", "차별"]), ("04", ["저출산", "고령화", "정보화", "세계화"]),
                 ("02", ["공공 기관", "시청", "소방서"]), ("03", ["희소성", "자원", "생산", "소비"]),
                 ("01", ["민주주의", "다수결", "주민", "참여", "의견", "회의"])],
    "final_5h": [("01", ["고조선", "단군"]), ("04", ["한글", "세종", "훈민정음", "이성계", "조선", "이순신", "거북선", "임진왜란"]),
                 ("03", ["고려", "왕건", "팔만대장경"]), ("02", ["삼국", "고구려", "통일", "발해"]),
                 ("05", ["3 · 1", "만세", "광복", "1945", "독립"])],
}
QUIZ_STAGE = {"final_3k", "final_4k", "final_5k", "final_6k"}


def pick(song, text):
    for num, words in KW.get(song, []):
        if any(w in text for w in words):
            return num
    return None


def apply(song):
    p = os.path.join(HERE, song, "timing.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    fields = list(rows[0].keys())
    pre = song.replace("final_", "f")
    prev = "01"
    for i, r in enumerate(rows):
        k, t = r["kind"], r["text"]
        if k == "intro":
            n = "01"
        elif k == "outro":
            n = "06"
        elif k == "hook":
            n = "01"
        elif k in ("quiz", "quizr"):
            if song in QUIZ_STAGE:
                n = "05"
            else:
                q = rows[i] if k == "quiz" else rows[i - 1]
                a = rows[i + 1] if k == "quiz" and i + 1 < len(rows) else rows[i]
                n = pick(song, q["text"] + " " + a["text"]) or "01"
        elif t.startswith("땡"):
            n = prev
        else:
            n = pick(song, t) or prev
        r["shots"] = f"{pre}_{n}"
        if k == "line":
            prev = n
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    songs = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(x)) for x in glob.glob(os.path.join(HERE, "final_*/timing.csv")))
    for s in songs:
        if s not in KW:
            print("skip", s)
            continue
        for r in apply(s):
            print(s, r["kind"][:5], r["shots"][-2:], r["text"][:50])
