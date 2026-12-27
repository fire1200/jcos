"""코스 A 블로그 글 초안 4개 (예비 3~6학년)와 글에 넣을 미리 보기 그림을 만든다.

python3 blog/winter_course/make_blog_posts.py
글: blog/winter_course/blog_posts/블로그_예비○학년_겨울방학4주코스.md
그림: blog/winter_course/blog_posts/img/
"""
import os, re, subprocess, json
from make_sheets import COURSE_A, OUT, YT

HERE = os.path.dirname(os.path.abspath(__file__))
POSTS = os.path.join(HERE, "blog_posts")
IMG = os.path.join(POSTS, "img")
os.makedirs(IMG, exist_ok=True)

INFO = {
    "예비 3학년": dict(prev="2학년", new="3학년 1학기", subj="수학과 과학",
                    worry="곧 3학년이 되면 과학이 처음 시작되고, 수학도 분수와 나눗셈이 나와요."),
    "예비 4학년": dict(prev="3학년", new="4학년 1학기", subj="수학과 과학",
                    worry="4학년 수학에는 큰 수와 각도, 과학에는 지층과 화석이 나와요."),
    "예비 5학년": dict(prev="4학년", new="5학년 1학기", subj="수학, 과학, 사회",
                    worry="5학년은 약수와 배수, 약분과 통분이 나오면서 수학이 확 어려워지는 학년이에요."),
    "예비 6학년": dict(prev="5학년", new="6학년 1학기", subj="수학, 과학, 사회",
                    worry="6학년 수학에는 각기둥과 비율, 과학에는 기체와 렌즈가 나와요. 중학교 준비의 시작이기도 해요."),
}
ORDER = list(COURSE_A.keys())
# 12/25 공개된 코스 A 글, 12/26 공개된 3학년 진단지 글 (4~6학년 진단지는 공개 뒤 주소를 넣는다)
BLOG = "https://blog.naver.com/bhdasul002/"
POST_URL = {"예비 3학년": BLOG + "224529291987", "예비 4학년": BLOG + "224529300762",
            "예비 5학년": BLOG + "224529302925", "예비 6학년": BLOG + "224529304597"}
DIAG_URL = {"3학년": BLOG + "224529305889"}
# 방학특강 수학 미션편 공개일과 단원 (12/27 유튜브 예약 확인본, 모두 18:00)
MISSION_NOTE = {
    "예비 3학년": ("1월 5일(화)", "덧셈과 뺄셈, 평면도형, 나눗셈과 곱셈, 분수와 소수"),
    "예비 4학년": ("1월 3일(일)", "큰 수, 각도, 곱셈과 나눗셈, 평면도형의 이동"),
    "예비 5학년": ("12월 29일(화)", "혼합 계산, 약수와 배수, 약분과 통분, 넓이와 대응"),
    "예비 6학년": ("12월 31일(목)", "분수의 나눗셈, 소수의 나눗셈, 비와 비율, 직육면체의 부피"),
}


def course_table(d):
    rows = ["| 주 | 월 | 수 | 금 |", "|---|---|---|---|"]
    for wk, days in d["weeks"]:
        cells = []
        for day, tag, title, vid, memo in days:
            short = re.sub(r"\s*\(.*?\)", "", title)
            if vid == "NEW":
                cells.append(f"{short} (12/29 공개)")
            elif vid is None:
                cells.append("**4주 총정리 테스트**")
            else:
                cells.append(f"[{short}]({YT}{vid})")
        rows.append(f"| {wk.replace(' · ', '<br>')} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def post(grade):
    d, i = COURSE_A[grade], INFO[grade]
    g = grade.replace(" ", "")
    others = " · ".join(f"{o} 4주 코스 {POST_URL[o]}" for o in ORDER if o != grade)
    day, units = MISSION_NOTE[grade]
    if grade == "예비 3학년":
        # 2학년 진단지는 만들지 않았다: 1주차가 2학년 2학기 점검
        diag = "1주차가 바로 2학년 2학기 점검이에요. 1주차 학습지(월, 수, 금 3칸과 이번 주 점검)를 먼저 풀어 보세요."
    else:
        diag = (f"「{i['prev']} 2학기 구멍 찾기 진단지」(10문제)를 먼저 풀어 보세요. "
                + DIAG_URL.get(i["prev"], f"[{i['prev']} 진단지 글 주소 넣기]"))
    if grade == "예비 5학년":
        new_video = (f"\n> 2주차 월요일 영상 「새 학년 미리 보기: 예비 5학년 수학 (암호 상자 열기 미션)」은 **{day} 저녁 6시**에 공개돼요. "
                     f"{units}까지 4단원을 열쇠 4개로 모으고, 보스 문제 5개를 풀이까지 함께 풀어요.\n"
                     "> 보스 문제 학습지(정답, 풀이 포함)는 미션편 글에서 받을 수 있어요. [미션편 글 주소 넣기]\n")
    else:
        new_video = (f"\n> **보너스 영상** 「방학특강 새 학년 미리 보기: {grade} 수학 (미션편)」이 **{day} 저녁 6시**에 공개돼요. "
                     f"{units}까지 4단원을 열쇠 4개로 모으고, 보스 문제 5개를 풀이까지 함께 풀어요. "
                     f"공개되면 그 주 아무 날에나 한 편 더 보세요. 2주차에 들은 {i['new']} 수학을 한 번 더 정리할 수 있어요.\n"
                     "> 보스 문제 학습지(정답, 풀이 포함)는 미션편 글에서 받을 수 있어요. [미션편 글 주소 넣기]\n")
    return f"""# {grade} 겨울방학 계획표 무료 | 하루 15분 4주 코스 ({i['subj']})

방학이 시작되면 가장 먼저 드는 고민, **"이번 방학엔 뭘 얼마나 시켜야 하지?"** 예요.
{i['worry']}
그렇다고 매일 계획을 짜고, 영상을 골라 주고, 채점까지 하기는 쉽지 않지요.

그래서 **계획표, 영상, 학습지, 정답까지 한 번에 준비한 4주 코스**를 만들었어요. 모두 무료예요.

> **하루 15분 · 월 수 금 3번 · 4주면 끝**
> 1주차는 {i['prev']} 2학기 점검, 2~4주차는 {i['new']} 미리 보기
> 노래로 외우니까 아이가 거부하지 않아요

![{grade} 겨울방학 4주 계획표](img/계획표_{g}.png)

---

## 이런 부모님께 추천해요

- 방학 계획을 짜 줄 시간이 없는 부모님
- 아이가 영상을 끝없이 볼까 봐 걱정되는 부모님 (**하루 한 편, 끝이 정해져 있어요**)
- 새 학년 첫 수업 전에 자신감을 심어 주고 싶은 부모님
- 학원 특강 전에 집에서 가볍게 예습해 보고 싶은 부모님

---

## 하루 15분, 이렇게 해요

1. **영상 한 편 보기 (3~5분)**: 계획표에서 오늘 영상 제목을 눌러요. 처음 한 번만 틀어 주세요.
2. **노래 따라 부르기 (3분)**: 가사 자막을 보며 한 번 따라 불러요.
3. **학습지 1칸 (5분)**: 노래 가사 빈칸 3줄 + 문제 3개
4. **계획표에 체크 + 스티커**: 봤어요, 불렀어요, 풀었어요

**영상이 끝나면 화면을 끄는 것까지가 오늘 공부예요.**
같은 노래를 **듣기 → 따라 부르기 → 혼자 불러 보기**로 2~3번 반복해요. 노래는 반복해야 외워지거든요.

---

## {grade} 4주 코스 한눈에

{course_table(d)}

- 영상 제목을 누르면 유튜브로 바로 가요.
- 날짜 대신 "1주차 월요일"로 적었어요. **방학 시작일이 달라도 아무 때나 시작**하면 돼요.
{new_video}
![{grade} 1주차 학습지](img/학습지_{g}_1주차.png)

---

## 무료 자료 받기 (첨부 파일)

| 파일 | 내용 |
|---|---|
| 계획표_{g}_겨울방학4주코스.pdf | 4주 계획표 1장. 체크 칸과 스티커 칸이 있어요. PDF에서 영상 제목을 누르면 바로 열려요. |
| 학습지_{g}_1주차.pdf ~ 4주차.pdf | 주마다 1장(3쪽): 월, 수 / 금과 이번 주 점검 / **정답(부모님용)** |

- 4주차 금요일에는 **4주 총정리 10문제**가 있어요.
- 문제는 모두 영상 속 노래 가사에서 냈어요. 틀린 문제는 그 노래를 한 번 더 들으면 돼요.
- 인쇄는 A4 한 면 인쇄를 추천해요. 정답 쪽(3쪽)은 따로 보관해 주세요.

[첨부 파일 5개 올리기: 계획표 1 + 학습지 4]

---

## 영상 바로 보기

- 재생목록 「{grade} 겨울방학 4주 코스」: [재생목록 주소 넣기]
- 재생목록에는 계획표와 같은 순서로 영상이 들어 있어요.

---

## 부모님께 드리는 팁

- **자동 재생을 꺼 주세요.** 재생목록은 다음 영상으로 저절로 넘어가요. 유튜브 재생 화면의 자동 재생 버튼을 끄거나, 계획표에서 오늘 영상 하나만 눌러 주세요.
- **저녁에 계획표만 확인해 주세요.** 체크 칸 3개와 스티커 칸을 보면 1분이면 끝나요.
- **틀린 문제는 혼내지 말고 노래로.** 정답 쪽에 어느 요일 노래인지 적혀 있어요. 그 노래를 한 번 더 들으면 돼요.
- **4주를 다 하면 칭찬 한마디.** 마지막 학습지에 "4주 코스를 끝까지 해냈어요!"가 있어요.

---

## 자주 묻는 질문

**Q. 어떤 교과서 기준인가요?**
2022 개정 교육과정 기준이에요. 학교마다 단원 순서는 조금 다를 수 있어요.

**Q. 방학이 늦게 시작하는데 괜찮을까요?**
네. 계획표에 날짜가 없어서 어느 주에 시작해도 4주가 끝나요.

**Q. 영상은 얼마나 긴가요?**
한 편에 2~5분이에요. 하루에 한 편만 봐요.

**Q. 1주차가 너무 쉬워요.**
1주차는 지난 학년 점검이라 쉬운 편이에요. 다 맞히면 2주차로 바로 넘어가도 괜찮아요.

**Q. 지난 학년에 구멍이 있는지 먼저 알고 싶어요.**
{diag}

---

## 다른 학년 코스

{others}

#{g}겨울방학 #{g}선행 #{g}계획표 #겨울방학계획표 #겨울방학공부 #초등방학계획표 #하루15분공부 #초등학습지무료 #노래로공부 #호크마차일드스터디
"""


# 글에 넣을 미리 보기 그림 (계획표 1쪽, 1주차 학습지 1쪽)
targets = []
for grade in ORDER:
    g = grade.replace(" ", "")
    targets.append((os.path.join(OUT, f"계획표_{g}_겨울방학4주코스.html"), os.path.join(IMG, f"계획표_{g}.png")))
    targets.append((os.path.join(OUT, f"학습지_{g}_1주차.html"), os.path.join(IMG, f"학습지_{g}_1주차.png")))
js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
  for (const [src, dst] of JSON.parse(process.argv[2])) {
    await pg.goto('file://' + src); await pg.waitForTimeout(400);
    await pg.screenshot({ path: dst, clip: { x: 0, y: 0, width: 794, height: 1123 } });
  }
  await b.close();
})();
"""
jsp = os.path.join(IMG, "_shot.js"); open(jsp, "w").write(js)
subprocess.run(["node", jsp, json.dumps(targets)], check=True)
os.remove(jsp)

for grade in ORDER:
    p = os.path.join(POSTS, f"블로그_{grade.replace(' ', '')}_겨울방학4주코스.md")
    open(p, "w").write(post(grade))
    print(p)
