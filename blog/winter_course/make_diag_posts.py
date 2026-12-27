"""코스 B 진단지 블로그 글 초안 4개 (3~6학년 2학기)와 미리 보기 그림.

python3 blog/winter_course/make_diag_posts.py
글: blog/winter_course/blog_posts/블로그_○학년2학기_구멍찾기진단지.md
그림: blog/winter_course/blog_posts/img/진단지_○학년.png (문제 쪽만, 정답 쪽은 넣지 않음)
"""
import os, subprocess, json
from collections import Counter, OrderedDict
from make_sheets import COURSE_B, OUT, YT

HERE = os.path.dirname(os.path.abspath(__file__))
POSTS = os.path.join(HERE, "blog_posts")
IMG = os.path.join(POSTS, "img")
os.makedirs(IMG, exist_ok=True)

# 12/25 공개된 코스 A 글 주소
COURSE_A_URL = {"예비 4학년": "https://blog.naver.com/bhdasul002/224529300762",
                "예비 5학년": "https://blog.naver.com/bhdasul002/224529302925",
                "예비 6학년": "https://blog.naver.com/bhdasul002/224529304597"}
NEXT = {"3학년": "예비 4학년", "4학년": "예비 5학년", "5학년": "예비 6학년", "6학년": None}
HOOK = {
    "3학년": "3학년 2학기에는 들이와 무게, 분수, 물질의 상태처럼 4학년에서 다시 쓰는 내용이 많아요.",
    "4학년": "4학년 2학기의 분수, 소수, 사각형은 5학년 수학의 바탕이 돼요.",
    "5학년": "5학년 2학기에는 수의 범위, 분수와 소수의 곱셈, 우리 역사가 한꺼번에 나와요.",
    "6학년": "6학년 2학기는 초등 마지막 학기예요. 비례식, 원의 넓이, 연소는 중학교에서 바로 이어져요.",
}


def post(grade):
    qs = COURSE_B[grade]
    cnt = Counter(s for s, *_ in qs)
    scope = ", ".join(f"{k} {v}문제" for k, v in cnt.items())
    vids = OrderedDict()
    for s, q, a, t, v in qs:
        vids.setdefault(v, (s, t))
    vrows = "\n".join(f"| {s} | [{t}]({YT}{v}) |" for v, (s, t) in vids.items())
    g = grade
    nxt = NEXT[grade]
    if nxt:
        next_block = f"""## 진단이 끝났다면: {nxt} 겨울방학 4주 코스

진단지로 구멍을 찾았다면, 이제 새 학년을 미리 볼 차례예요.
「{nxt} 겨울방학 4주 코스」는 **하루 15분, 월 수 금**으로 4주 동안 진행해요. 1주차에 {grade} 2학기를 한 번 더 점검하고, 2~4주차에 새 학년 1학기를 노래로 미리 들어요.
계획표와 학습지 4장도 모두 무료예요. ▶ {nxt} 4주 코스: {COURSE_A_URL[nxt]}"""
        faq_next = f"**Q. 진단지 다음에는 뭘 하면 좋을까요?**\n「{nxt} 겨울방학 4주 코스」로 이어 가세요. 1주차가 바로 {grade} 2학기 점검이에요."
        tags_next = f"#{nxt.replace(' ', '')}겨울방학 "
    else:
        next_block = """## 진단이 끝났다면: 중학교 가기 전 마지막 점검

6학년 2학기는 중학교 1학년 수학, 과학과 바로 이어져요.
틀린 문제가 있던 단원은 「6학년 2학기 총복습」 재생목록에서 노래를 한 번 더 들어 보세요. [재생목록 주소 넣기]"""
        faq_next = "**Q. 진단지 다음에는 뭘 하면 좋을까요?**\n틀린 단원의 노래를 「6학년 2학기 총복습」 재생목록에서 다시 듣고, 진단지를 한 번 더 풀어 보세요."
        tags_next = "#예비중1겨울방학 #예비중1 "
    return f"""# {g} 2학기 총정리 진단지 무료 | 10문제 10분, 새 학년 전에 구멍 찾기

새 학년에 올라가기 전, 이런 생각 해 보신 적 있으세요?
**"우리 아이, 2학기에 배운 거 다 알고 올라가는 걸까?"**
{HOOK[grade]} 지금 모르는 부분을 찾아 두면, 새 학년 첫 수업이 훨씬 편해요.

그래서 **10문제, 10분이면 끝나는 구멍 찾기 진단지**를 만들었어요. 정답과 "틀리면 다시 볼 영상"까지 함께 들어 있어요. 무료예요.

> **10문제 · 10분 · 채점 1분**
> {scope}
> 틀린 문제마다 다시 볼 노래 영상이 연결되어 있어요

![{g} 2학기 구멍 찾기 진단지](img/진단지_{g}.png)

---

## 이렇게 써 보세요

1. **아이 혼자 10분 동안 풀기**: 부모님은 옆에서 보지 않아도 돼요.
2. **채점 1분**: 2쪽 정답(부모님용)으로 채점해요.
3. **틀린 문제는 노래로**: 정답 옆에 "틀렸다면 다시 볼 영상"이 적혀 있어요. 그 영상을 한 번 봐요.
4. **다시 풀기**: 같은 문제를 다시 풀어요. 1쪽 아래 "다시 풀어서 맞힌 개수" 칸에 적어요.

**같은 영상이 여러 번 나오면, 그 단원이 가장 큰 구멍이에요.** 방학 동안 그 노래부터 들으면 돼요.

---

## 문제 범위와 다시 볼 영상

| 과목 | 영상 |
|---|---|
{vrows}

- 모든 문제는 이 영상들의 노래 가사와 퀴즈에서 냈어요. 노래를 들으면 답이 나와요.
- 2022 개정 교육과정 기준이에요.

---

## 무료 자료 받기 (첨부 파일)

| 파일 | 내용 |
|---|---|
| 진단지_{g}2학기_구멍찾기.pdf | 1쪽 문제 10개 / 2쪽 정답과 다시 볼 영상 (부모님용) |

- A4로 인쇄해서 쓰세요. **2쪽(정답)은 따로 보관**해 주세요.
- PDF에서 영상 주소를 누르면 바로 열려요.

[첨부 파일 올리기: 진단지 1개]

---

## 영상 바로 보기

- 재생목록 「{g} 2학기 총복습」: [재생목록 주소 넣기]

---

{next_block}

---

## 자주 묻는 질문

**Q. 몇 문제 맞히면 괜찮은 건가요?**
8개 이상이면 잘 알고 있는 거예요. 틀린 문제는 노래를 듣고 다시 풀어서 모두 맞히면 끝이에요.

**Q. 아이가 어려워하면 어떻게 하죠?**
먼저 노래 영상을 보고 풀어도 괜찮아요. 진단지는 시험이 아니라 구멍을 찾는 지도예요.

**Q. 교과서와 단원 순서가 달라요.**
학교와 출판사마다 단원 순서가 조금 다를 수 있어요. 문제는 2학기 핵심 내용만 골랐어요.

{faq_next}

#{g}2학기총정리 #{g}2학기복습 #{g}진단평가 #겨울방학복습 #초등진단지무료 #초등학습지무료 {tags_next}#노래로공부 #호크마차일드스터디
"""


# 미리 보기 그림: 진단지 1쪽(문제)만
targets = [(os.path.join(OUT, f"진단지_{g}2학기_구멍찾기.html"), os.path.join(IMG, f"진단지_{g}.png")) for g in COURSE_B]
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

for g in COURSE_B:
    p = os.path.join(POSTS, f"블로그_{g}2학기_구멍찾기진단지.md")
    open(p, "w").write(post(g))
    print(p)
