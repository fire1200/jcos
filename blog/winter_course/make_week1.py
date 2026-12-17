"""코스 A 1주차 학습지 4장 (예비 3~6학년). 한 장 = 월, 수 (앞면) + 금, 주간 점검 (뒷면) + 정답 (부모용).

python3 blog/winter_course/make_week1.py
문제와 빈칸은 해당 영상의 가사(video/*/timing.csv, songs/final_exam_*_suno_*.md)에서만 냈다.
"""
import os
from sheets_common import *

B = '<span class="blank"></span>'

# (요일, 영상 제목, 영상 ID, [가사 빈칸 문장 (빈칸은 {})], [빈칸 정답], 보기, [(문제, 정답)])
WEEK1 = {
    "예비 3학년": ("2학년 마무리 점검", [
        ("월", "2학년 2학기 길이, 시각과 시간, 곱셈 공식송 (100, 60, 24)", "QMQlmwxUA3Q",
         ["1 m는 {} cm!", "한 시간은 {}분!", "하루는 {}시간!"], ["100", "60", "24"], "24 · 60 · 100",
         [("130 cm는 몇 m 몇 cm일까요?", "1 m 30 cm"),
          ("3 × 4 = 4 × □ 에서 □에 알맞은 수는?", "3"),
          ("1주일은 며칠이고, 1년은 몇 달일까요?", "7일, 12달")]),
        ("수", "2학년 시각과 시간 심화 (정각까지 깡충!)", "L5f3mYs7EEg",
         ["짧은바늘은 {}! 긴바늘은 {}!", "긴바늘 숫자 × {}는 분!", "긴바늘이 12에 오면 {}, 0분!"], ["시", "분", "5", "정각"], "5 · 시 · 분 · 정각",
         [("긴바늘이 4를 가리키면 몇 분일까요?", "20분"),
          ("2시 55분은 3시 몇 분 전일까요?", "5분 전"),
          ("3시부터 4시 20분까지는 몇 시간 몇 분일까요?", "1시간 20분")]),
        ("금", "2학년 달력으로 날짜 세기 심화 (짚어서 세자!)", "m5ylwZU2jiQ",
         ["시작한 날도 {}, 끝나는 날도 {}!", "주먹 쥐고 세어 봐! 볼록 튀어나오면 {}일!", "쏙 들어가면 {}일!"], ["하나", "하나", "31", "30"], "하나 · 30 · 31",
         [("5월 7일부터 9일까지 하루 한 번 물을 주면 모두 몇 번일까요?", "3번"),
          ("4월 29일부터 5월 2일까지 날마다 도장을 찍으면 모두 몇 개일까요?", "4개 (4월은 30일까지)"),
          ("2월에는 30일이 있을까요?", "없어요 (28일, 가끔 29일)")]),
    ]),
    "예비 4학년": ("3학년 2학기 점검", [
        ("월", "3학년 2학기 수학 기말평가 노래", "vsCCeUefj7c",
         ["원의 중심을 지나는 지름, 반지름의 {}!", "나머지는 나누는 수보다 {}!", "일 리터는 {} 밀리리터!"], ["두 배", "작아야 해", "천"], "천 · 두 배 · 작아야 해",
         [("반지름이 7 cm인 원의 지름은 몇 cm일까요?", "14 cm"),
          ("23 ÷ 4의 몫과 나머지를 쓰세요.", "몫 5, 나머지 3"),
          (f"15의 {frac(1,3)}은 얼마일까요?", "5")]),
        ("수", "3학년 2학기 공식송 (천, 천, 천)", "J7YxfwKdf6o",
         ["1 L는 {} mL!", "1 kg은 {} g!", "1 t은 {} kg!"], ["1000", "1000", "1000"], "1000",
         [(f"{frac(9,7)}은 진분수일까요, 가분수일까요?", "가분수 (분자가 분모보다 큼)"),
          ("2 kg 400 g은 몇 g일까요?", "2400 g"),
          ("나눗셈을 확인할 때: 나누는 수 × 몫 + □ = 나누어지는 수. □는?", "나머지")]),
        ("금", "3학년 2학기 과학 기말평가 노래", "wOag-VHWPL4",
         ["모양도 부피도 그대로 {}!", "모양은 바뀌고 부피는 그대로 {}!", "모양도 부피도 바뀌는 {}!"], ["고체", "액체", "기체"], "기체 · 고체 · 액체",
         [("바위가 부서져 흙이 되는 것을 무엇이라고 할까요?", "풍화"),
          ("강의 하류에 있는 돌은 어떤 모양일까요?", "작고 둥글다"),
          ("사막여우의 큰 귀는 어떤 일을 할까요?", "몸의 열을 내보낸다")]),
    ]),
    "예비 5학년": ("4학년 2학기 점검", [
        ("월", "4학년 2학기 수학 기말평가 노래", "GFiYN_G7Jng",
         ["두 변이 같으면 {}!", "세 변이 같으면 {}!", "소수의 덧셈 뺄셈은 {} 자리를 맞춰!"], ["이등변삼각형", "정삼각형", "소수점"], "소수점 · 정삼각형 · 이등변삼각형",
         [("세 각이 모두 예각인 삼각형의 이름은?", "예각삼각형"),
          ("0.8 + 0.6 = ?", "1.4"),
          (f"{frac(4,9)} + {frac(3,9)} = ?", frac(7, 9))]),
        ("수", "4학년 2학기 공식송 (사각형, 꺾은선그래프, 다각형)", "06vKhnJ6GgE",
         ["네 변이 모두 같으면 {}!", "네 각이 모두 직각이면 {}!", "한 쌍이라도 평행하면 {}!"], ["마름모", "직사각형", "사다리꼴"], "사다리꼴 · 마름모 · 직사각형",
         [("평행사변형에서 이웃한 두 각의 크기를 더하면 몇 도일까요?", "180°"),
          ("육각형의 대각선은 모두 몇 개일까요?", "9개"),
          ("꺾은선그래프에서 눈금 일부를 생략할 때 쓰는 선은?", "물결선")]),
        ("금", "4학년 분수의 덧셈과 뺄셈 심화 (피자 조각 탐정단)", "TW67h309qpE",
         ["아래 숫자는? 몇 조각으로 {}!", "위 숫자는? 몇 조각 {}!", "조각 크기는 그대로, 조각 {}만 세!"], ["잘랐나", "가졌나", "수"], "수 · 잘랐나 · 가졌나",
         [(f"{frac(2,5)} + {frac(1,5)} = ?", frac(3, 5)),
          (f"1 − {frac(2,5)} = ?", frac(3, 5)),
          (f"2{frac(1,5)} − {frac(3,5)} = ?", f"1{frac(3,5)}")]),
    ]),
    "예비 6학년": ("5학년 2학기 점검", [
        ("월", "5학년 2학기 수학 기말평가 노래", "yjElvpsIVRM",
         ["이상 이하는 그 수 {}!", "초과 미만은 포함 {}!", "포개어 꼭 맞으면 {}!"], ["포함", "안 해", "합동"], "합동 · 포함 · 안 해",
         [("3517을 반올림하여 백의 자리까지 나타내면?", "3500"),
          (f"{frac(2,5)} × {frac(1,3)} = ?", frac(2, 15)),
          ("접어서 완전히 겹치는 도형을 무엇이라고 할까요?", "선대칭도형")]),
        ("수", "5학년 2학기 공식송 (6, 12, 8)", "VwCYJW9TRlA",
         ["면은 {}!", "모서리 {}!", "꼭짓점 {}!"], ["6", "12", "8"], "8 · 6 · 12",
         [("0.2 × 0.7 = ?", "0.14"),
          ("80점, 90점, 100점의 평균은?", "90점"),
          ("공평한 동전을 던질 때 그림 면이 나올 가능성을 수로 나타내면?", frac(1, 2))]),
        ("금", "5학년 2학기 과학 기말평가 노래", "j6ZplGUgqoM",
         ["스스로 양분을 만드는 {}!", "죽은 생물을 분해하는 {}!", "바람은 {}에서 저기압으로!"], ["생산자", "분해자", "고기압"], "고기압 · 분해자 · 생산자",
         [("먹고 먹히는 관계가 그물처럼 얽힌 것을 무엇이라고 할까요?", "먹이 그물"),
          ("산성 용액은 푸른 리트머스 종이를 무슨 색으로 바꿀까요?", "붉은색"),
          ("200 m를 40초에 달렸다면 속력은?", "초속 5 m")]),
    ]),
}

EXTRA_CSS = """
.day { border:1.3px solid var(--line); border-radius:4mm; padding:3.5mm 4.5mm; margin-bottom:4mm; }
.dayh { display:flex; align-items:center; gap:3mm; margin-bottom:2mm; }
.dayn { font-family: Head, Noto, sans-serif; font-size:17pt; color:#fff; background:var(--accent); border-radius:2.5mm; padding:0.5mm 3mm; }
.dayt { font-size:11.5pt; font-family: Noto, sans-serif; font-weight:700; }
.step { font-family: Noto, sans-serif; font-weight:700; font-size:10pt; color:var(--accent); margin:2.5mm 0 1mm; }
.lyric { font-size:12.5pt; line-height:2.1; padding-left:2mm; }
.blank { display:inline-block; min-width:24mm; border-bottom:1.4px solid #52606d; margin:0 1.5mm; }
.bank { display:inline-block; font-size:10pt; background:#f7f9fc; border:1px dashed #9aa5b1; border-radius:2mm; padding:0.6mm 3mm; margin-left:2mm; color:var(--sub); }
.qq { display:flex; gap:2mm; font-size:11.5pt; line-height:1.5; padding:1.6mm 0; align-items:flex-end; }
.qq .n { font-family: Noto, sans-serif; font-weight:700; color:var(--accent); width:5mm; flex:none; }
.qq .t { flex:1; }
.qq .a { width:42mm; border-bottom:1.3px solid #9aa5b1; height:6mm; flex:none; }
.weekly { border:1.3px solid var(--warmline); background:var(--warm); border-radius:4mm; padding:4mm 5mm; font-size:11pt; line-height:1.9; }
"""


def lyric_html(lines):
    return "".join(f"<div>♪ {l.format(*[B]*l.count('{}'))}</div>" for l in lines)


def day_block(day, title, vid, lines, bank, qs):
    q = "".join(f'<div class="qq"><span class="n">{i}</span><span class="t">{t}</span><span class="a"></span></div>' for i, (t, a) in enumerate(qs, 1))
    bank_html = '<span class="bank">보기 없이 혼자 채워 봐요</span>' if not bank else f'<span class="bank">보기 {bank}</span>'
    step1 = f'<div class="step">① 노래를 듣고 빈칸을 채워요 {bank_html}</div><div class="lyric">{lyric_html(lines)}</div>' if lines else ""
    return f"""<div class="day">
<div class="dayh"><span class="dayn">{day}</span><span class="dayt">{f'<a href="{YT}{vid}">{title}</a>' if vid else (title if vid == "" else title + ' <span class="tag new">새 영상</span>')}</span></div>
{step1}
<div class="step">{'② 문제를 풀어요' if lines else '4주 동안 배운 노래로 10문제!'}</div>{q}</div>"""


def week_pages(grade, theme, days, wk=1, next_note="다음 주(2주차)부터는 새 학년 1학기 노래를 미리 들어요. 2주차 학습지는 블로그에 올라와요."):
    d1, d2, d3 = days
    head = f"""<div class="band">겨울방학 4주 코스 · {wk}주차 학습지 · {theme}</div>
<h1><em>{grade}</em> {wk}주차 학습지</h1>"""
    p1 = f"""<section class="page">{head}
<p class="lead">그날 영상을 본 뒤 그날 칸만 풀어요. 한 칸에 5분이면 충분해요.</p>
{day_block(*d1[:3], d1[3], d1[5], d1[6])}{day_block(*d2[:3], d2[3], d2[5], d2[6])}
{foot('학습지 정답은 3쪽(부모님용)에 있어요 · 영상 제목을 누르면 유튜브가 열려요.')}</section>"""
    p2 = f"""<section class="page"><div class="band">겨울방학 4주 코스 · {wk}주차 학습지 · {theme}</div>
{day_block(*d3[:3], d3[3], d3[5], d3[6])}
<div class="weekly"><b>이번 주 한 줄 점검</b><br>
가장 쉬웠던 노래: <span class="blank" style="min-width:60mm"></span><br>
다시 듣고 싶은 노래: <span class="blank" style="min-width:60mm"></span><br>
<b>부모님 확인</b> &nbsp; <span class="box"></span>월 &nbsp; <span class="box"></span>수 &nbsp; <span class="box"></span>금 &nbsp;&nbsp; 한마디: <span class="blank" style="min-width:55mm"></span></div>
<p class="lead" style="margin-top:4mm">{next_note}</p>
{foot('2022 개정 교육과정 기준 · 문제는 영상 속 노래 가사에서만 냈어요.')}</section>"""
    rows = []
    for day, title, vid, lines, blanks, bank, qs in days:
        rows.append(f'<tr><td class="wk" colspan="2">{day}요일 · {title}</td></tr>')
        if blanks:
            rows.append(f'<tr><td style="width:30mm">가사 빈칸</td><td><b>{", ".join(blanks)}</b></td></tr>')
        for i, (t, a) in enumerate(qs, 1):
            rows.append(f'<tr><td>문제 {i}</td><td><b>{a}</b></td></tr>')
    p3 = f"""<section class="page key"><div class="band">정답 (부모님용)</div>
<h1><em>{grade}</em> {wk}주차 정답</h1>
<p class="lead">틀린 칸이 있으면 그 요일 영상을 한 번 더 보고 다시 풀게 해 주세요.</p>
<table>{''.join(rows)}</table>
{foot(f'겨울방학 4주 코스 · {wk}주차 정답 · 문제는 영상 속 노래 가사에서만 냈어요.')}</section>"""
    return p1 + p2 + p3


def build(weeks, wk, next_note):
    jobs = []
    for grade, (theme, raw) in weeks.items():
        name = f"학습지_{grade.replace(' ', '')}_{wk}주차"
        p = os.path.join(OUT, name + ".html")
        open(p, "w").write(html(week_pages(grade, theme, raw, wk, next_note), name).replace("</style>", EXTRA_CSS + "</style>"))
        jobs.append(p)
    print_pdfs(jobs)
    print("\n".join(j.replace(".html", ".pdf") for j in jobs))


if __name__ == "__main__":
    build(WEEK1, 1, "다음 주(2주차)부터는 새 학년 1학기 노래를 미리 들어요. 2주차 학습지는 블로그에 올라와요.")
