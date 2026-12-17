"""겨울방학 코스 A 계획표 3장 + 코스 B 진단지 3장(정답 포함)을 HTML로 만들고 PDF로 뽑는다.

python3 blog/winter_course/make_sheets.py
"""
import base64, io, json, os, subprocess, sys
import qrcode

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "video", "short_0_prehistory", "assets", "fonts")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
BLOG = "https://blog.naver.com/bhdasul002"
YT = "https://youtu.be/"


def qr_data(url):
    img = qrcode.make(url, box_size=6, border=1)
    b = io.BytesIO(); img.save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def frac(n, d):
    return f'<span class="frac"><span>{n}</span><span>{d}</span></span>'


CSS = f"""
@font-face {{ font-family: Body; src: url('file://{os.path.abspath(FONTS)}/GowunDodum.ttf'); }}
@font-face {{ font-family: Head; src: url('file://{os.path.abspath(FONTS)}/BlackHanSans-Regular.ttf'); }}
@font-face {{ font-family: Noto; src: url('file://{os.path.abspath(FONTS)}/NotoSansKR.ttf'); }}
:root {{ --ink:#1f2933; --sub:#52606d; --line:#d9e2ec; --accent:#2f6fde; --soft:#eef4ff; --warm:#fff6e5; --warmline:#f0c36d; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family: Body, Noto, sans-serif; color: var(--ink); background:#fff; }}
.page {{ width:210mm; height:297mm; padding:14mm 14mm 12mm; position:relative; page-break-after: always; overflow:hidden; }}
.band {{ font-family: Noto, sans-serif; font-size:11pt; color:var(--accent); font-weight:700; letter-spacing:.5px; }}
h1 {{ font-family: Head, Noto, sans-serif; font-weight:400; font-size:30pt; margin:2mm 0 1mm; line-height:1.15; }}
h1 em {{ font-style:normal; color: var(--accent); }}
.lead {{ font-size:12pt; color:var(--sub); margin:0 0 5mm; }}
.parent {{ background: var(--warm); border:1.2px solid var(--warmline); border-radius:4mm; padding:3mm 5mm; font-size:10.5pt; line-height:1.55; margin-bottom:4mm; }}
.parent b {{ font-family: Noto, sans-serif; }}
table {{ width:100%; border-collapse:collapse; font-size:10pt; }}
a {{ color: inherit; text-decoration: none; }}
th {{ white-space:nowrap; font-family: Noto, sans-serif; font-weight:700; background: var(--soft); color: var(--accent); padding:2mm; border-bottom:1.5px solid var(--accent); text-align:left; }}
td {{ padding:1.5mm 2mm; border-bottom:1px solid var(--line); vertical-align:middle; }}
.wk {{ font-family: Noto, sans-serif; font-weight:700; background:#f7f9fc; color:var(--sub); font-size:10pt; }}
.box {{ display:inline-block; width:4.2mm; height:4.2mm; border:1.3px solid #9aa5b1; border-radius:1mm; margin-right:1.2mm; vertical-align:-0.8mm; }}
.chk {{ white-space:nowrap; font-size:9.5pt; color:var(--sub); }}
.tag {{ font-family: Noto, sans-serif; font-size:8.5pt; padding:0.4mm 1.6mm; border-radius:2mm; background:#e3ecfb; color:var(--accent); margin-right:1.5mm; white-space:nowrap; }}
.tag.new {{ background:#fde8e8; color:#c0392b; }}
.foot {{ position:absolute; left:14mm; right:14mm; bottom:10mm; display:flex; align-items:center; gap:4mm; font-size:9.5pt; color:var(--sub); border-top:1px solid var(--line); padding-top:3mm; }}
.foot img {{ width:18mm; height:18mm; }}
.q {{ display:flex; gap:3mm; padding:3.2mm 0; border-bottom:1px solid var(--line); align-items:flex-start; }}
.qn {{ font-family: Noto, sans-serif; font-weight:700; color:#fff; background:var(--accent); border-radius:50%; width:7mm; height:7mm; display:flex; align-items:center; justify-content:center; font-size:10pt; flex:none; }}
.qt {{ flex:1; font-size:12pt; line-height:1.55; }}
.qs {{ font-family: Noto, sans-serif; font-size:8.5pt; color:var(--sub); }}
.ans {{ width:46mm; border-bottom:1.3px solid #9aa5b1; height:8mm; flex:none; }}
.frac {{ display:inline-flex; flex-direction:column; align-items:center; vertical-align:middle; font-size:0.9em; line-height:1.05; margin:0 0.5mm; }}
.frac span:first-child {{ border-bottom:1.2px solid currentColor; padding:0 0.8mm; }}
.score {{ display:flex; gap:4mm; margin-top:4mm; font-size:11pt; }}
.score div {{ flex:1; border:1.2px solid var(--line); border-radius:3mm; padding:3mm 4mm; }}
.key td {{ font-size:10.5pt; }}
"""


def foot(text):
    return f'<div class="foot"><img src="{qr_data(BLOG)}"><div>{text}<br>호크마 차일드 스터디 · 학습지와 정답 {BLOG}</div></div>'


# ---------------- 코스 A: 4주 계획표 ----------------
# (요일, 태그, 제목, 영상 ID 또는 None, 메모)
COURSE_A = {
    "예비 3학년": {
        "lead": "2학년 마무리 1주 + 3학년 1학기 미리 보기 3주",
        "weeks": [
            ("1주차 · 2학년 마무리 점검", [
                ("월", "수학", "2학년 2학기 길이, 시각과 시간, 곱셈 공식송", "QMQlmwxUA3Q", ""),
                ("수", "수학", "2학년 시각과 시간 심화 (몇 분 전, 오전 오후)", "L5f3mYs7EEg", ""),
                ("금", "수학", "2학년 달력으로 날짜 세기 심화", "m5ylwZU2jiQ", ""),
            ]),
            ("2주차 · 3학년 1학기 수학", [
                ("월", "수학", "3학년 1학기 공식송 (평면도형, 나눗셈, 분수와 소수, 길이와 시간)", "_tcYvDyK1tw", "1회차: 듣기"),
                ("수", "수학", "3학년 1학기 공식송 다시 듣기", "_tcYvDyK1tw", "2회차: 따라 부르기"),
                ("금", "수학", "3학년 분수 심화 (단위분수 크기 비교)", "Vy8B_8E50fU", ""),
            ]),
            ("3주차 · 3학년 1학기 과학", [
                ("월", "과학", "3학년 1학기 과학송 (상) 물질의 성질, 동물의 한살이", "r-R2Hq4SWaQ", "1회차: 듣기"),
                ("수", "과학", "과학송 (상) 다시 듣기", "r-R2Hq4SWaQ", "2회차: 따라 부르기"),
                ("금", "과학", "3학년 1학기 과학송 (하) 자석의 이용, 지구의 모습", "al7ZhHIQVF0", "1회차: 듣기"),
            ]),
            ("4주차 · 정리", [
                ("월", "과학", "과학송 (하) 다시 듣기", "al7ZhHIQVF0", "2회차: 따라 부르기"),
                ("수", "수학", "3학년 1학기 공식송 마지막 듣기", "_tcYvDyK1tw", "3회차: 혼자 불러 보기"),
                ("금", "정리", "4주 총정리 테스트 (학습지)", None, "블로그 학습지"),
            ]),
        ],
    },
    "예비 4학년": {
        "lead": "3학년 2학기 점검 1주 + 4학년 1학기 미리 보기 3주",
        "weeks": [
            ("1주차 · 3학년 2학기 점검", [
                ("월", "수학", "3학년 2학기 수학 기말평가 노래 (핵심 정리와 퀴즈)", "vsCCeUefj7c", ""),
                ("수", "수학", "3학년 2학기 공식송 (들이와 무게, 분수, 원, 나눗셈)", "J7YxfwKdf6o", ""),
                ("금", "과학", "3학년 2학기 과학 기말평가 노래", "wOag-VHWPL4", ""),
            ]),
            ("2주차 · 4학년 1학기 수학", [
                ("월", "수학", "4학년 1학기 공식송 (각도, 큰 수, 평면도형의 이동, 막대그래프)", "hTgwqHE0Moc", "1회차: 듣기"),
                ("수", "수학", "4학년 1학기 공식송 다시 듣기", "hTgwqHE0Moc", "2회차: 따라 부르기"),
                ("금", "수학", "4학년 나눗셈 심화 (몇십으로 어림하기)", "EQDcUQ9TjG4", ""),
            ]),
            ("3주차 · 4학년 1학기 과학", [
                ("월", "과학", "4학년 1학기 과학송 (상) 지층과 화석, 식물의 한살이", "XUoeez97Bu0", "1회차: 듣기"),
                ("수", "과학", "과학송 (상) 다시 듣기", "XUoeez97Bu0", "2회차: 따라 부르기"),
                ("금", "과학", "4학년 1학기 과학송 (하) 물체의 무게, 혼합물의 분리", "X55h1q-DjZo", "1회차: 듣기"),
            ]),
            ("4주차 · 정리", [
                ("월", "과학", "과학송 (하) 다시 듣기", "X55h1q-DjZo", "2회차: 따라 부르기"),
                ("수", "수학", "4학년 1학기 공식송 마지막 듣기", "hTgwqHE0Moc", "3회차: 혼자 불러 보기"),
                ("금", "정리", "4주 총정리 테스트 (학습지)", None, "블로그 학습지"),
            ]),
        ],
    },
    "예비 5학년": {
        "lead": "4학년 2학기 점검 1주 + 5학년 1학기 미리 보기 3주",
        "weeks": [
            ("1주차 · 4학년 2학기 점검", [
                ("월", "수학", "4학년 2학기 수학 기말평가 노래 (핵심 정리와 퀴즈)", "GFiYN_G7Jng", ""),
                ("수", "수학", "4학년 2학기 공식송 (사각형, 꺾은선그래프, 다각형)", "06vKhnJ6GgE", ""),
                ("금", "수학", "4학년 분수의 덧셈과 뺄셈 심화", "TW67h309qpE", ""),
            ]),
            ("2주차 · 5학년 1학기 수학", [
                ("월", "수학", "방학특강 새 학년 미리 보기: 예비 5학년 수학 (미션편)", "NEW", "새 영상 (12/29 공개 예정)"),
                ("수", "수학", "5학년 1학기 공식송 (다각형의 넓이, 혼합 계산, 약수와 배수, 약분과 통분)", "8grg_vK9zUo", "1회차: 듣기"),
                ("금", "수학", "5학년 1학기 공식송 다시 듣기", "8grg_vK9zUo", "2회차: 따라 부르기"),
            ]),
            ("3주차 · 5학년 1학기 과학", [
                ("월", "과학", "5학년 1학기 과학송 (상) 온도와 열, 태양계와 별", "zFBmnvEEQ5U", "1회차: 듣기"),
                ("수", "과학", "과학송 (상) 다시 듣기", "zFBmnvEEQ5U", "2회차: 따라 부르기"),
                ("금", "과학", "5학년 1학기 과학송 (하) 용해와 용액, 다양한 생물", "kl8KwsMmCkQ", "1회차: 듣기"),
            ]),
            ("4주차 · 5학년 1학기 사회 (국토)", [
                ("월", "사회", "전국 시도와 도청 위치 노래 (지도 탐정단 1부)", "D8k2KmYPv14", ""),
                ("수", "사회", "옛 지방 이름 노래 (지도 탐정단 2부)", "0rPnxMem3oQ", ""),
                ("금", "정리", "4주 총정리 테스트 (학습지)", None, "블로그 학습지"),
            ]),
        ],
    },
    "예비 6학년": {
        "lead": "5학년 2학기 점검 1주 + 6학년 1학기 미리 보기 3주",
        "weeks": [
            ("1주차 · 5학년 2학기 점검", [
                ("월", "수학", "5학년 2학기 수학 기말평가 노래 (핵심 정리와 퀴즈)", "yjElvpsIVRM", ""),
                ("수", "수학", "5학년 2학기 공식송 (직육면체, 소수의 곱셈, 평균과 가능성)", "VwCYJW9TRlA", ""),
                ("금", "과학", "5학년 2학기 과학 기말평가 노래", "j6ZplGUgqoM", ""),
            ]),
            ("2주차 · 6학년 1학기 수학", [
                ("월", "수학", "6학년 1학기 공식송 (각기둥과 각뿔, 비와 비율, 부피와 겉넓이)", "F5MDC6n9DhE", "1회차: 듣기"),
                ("수", "수학", "6학년 1학기 공식송 다시 듣기", "F5MDC6n9DhE", "2회차: 따라 부르기"),
                ("금", "수학", "6학년 1학기 공식송 마지막 듣기", "F5MDC6n9DhE", "3회차: 혼자 불러 보기"),
            ]),
            ("3주차 · 6학년 1학기 과학", [
                ("월", "과학", "6학년 1학기 과학송 (상) 지구와 달의 운동, 여러 가지 기체", "Pb5cuNfmHBU", "1회차: 듣기"),
                ("수", "과학", "과학송 (상) 다시 듣기", "Pb5cuNfmHBU", "2회차: 따라 부르기"),
                ("금", "과학", "6학년 1학기 과학송 (하) 식물의 구조와 기능, 빛과 렌즈", "qaKM7I9qsJs", "1회차: 듣기"),
            ]),
            ("4주차 · 6학년 사회와 정리", [
                ("월", "과학", "과학송 (하) 다시 듣기", "qaKM7I9qsJs", "2회차: 따라 부르기"),
                ("수", "사회", "현대사 연도 암기송 (6학년 사회)", "3tPGhalirfw", ""),
                ("금", "정리", "4주 총정리 테스트 (학습지)", None, "블로그 학습지"),
            ]),
        ],
    },
}


def plan_page(grade, d):
    rows = []
    for wk, days in d["weeks"]:
        rows.append(f'<tr><td class="wk" colspan="4">{wk}</td></tr>')
        for day, tag, title, vid, memo in days:
            cls = "tag new" if vid == "NEW" else "tag"
            t = title if vid in (None, "NEW") else f'<a href="{YT}{vid}">{title}</a>'
            memo_html = f' <span class="qs">· {memo}</span>' if memo else ""
            rows.append(
                f'<tr><td style="width:12mm;font-family:Noto;font-weight:700;white-space:nowrap">{day}</td>'
                f'<td><span class="{cls}">{tag}</span>{t}{memo_html}</td>'
                f'<td class="chk" style="width:52mm"><span class="box"></span>봤어요 <span class="box"></span>불렀어요 <span class="box"></span>풀었어요</td>'
                f'<td style="width:14mm"><span class="box" style="width:10mm;height:7mm;border-style:dashed"></span></td></tr>')
    return f"""<section class="page">
<div class="band">겨울방학 4주 코스 · 하루 15분 · 월 수 금</div>
<h1><em>{grade}</em> 겨울방학 4주 코스</h1>
<p class="lead">{d['lead']}. 영상은 순서대로 재생목록에 있어요. (PDF에서 제목을 누르면 영상이 열려요)</p>
<div class="parent"><b>부모님께</b> 하루 15분이면 그날 공부가 끝나요.
① 영상 한 편 보기 (3~5분) → ② 노래 한 번 따라 부르기 (3분) → ③ 블로그 학습지 1장 (5분).
끝나면 칸에 체크하고 스티커를 붙여 주세요. 영상이 끝나면 화면을 끄는 것까지가 오늘 공부예요.</div>
<table><tr><th>요일</th><th>오늘 볼 영상</th><th>오늘 한 일</th><th>스티커</th></tr>
{''.join(rows)}</table>
{foot('2022 개정 교육과정 기준 · 영상 순서는 유튜브 재생목록 「' + grade + ' 겨울방학 4주 코스」와 같아요.')}
</section>"""


# ---------------- 코스 B: 2학기 구멍 찾기 진단지 ----------------
# (과목, 문제 HTML, 정답 HTML, 다시 볼 영상 제목, 영상 ID)
COURSE_B = {
    "3학년": [
        ("수학", "반지름이 5 cm인 원의 지름은 몇 cm일까요?", "10 cm", "3학년 2학기 수학 기말평가 노래", "vsCCeUefj7c"),
        ("수학", "17 ÷ 5의 몫과 나머지를 쓰세요.", "몫 3, 나머지 2", "3학년 2학기 수학 기말평가 노래", "vsCCeUefj7c"),
        ("수학", "2 L 300 mL는 몇 mL일까요?", "2300 mL", "3학년 2학기 공식송 (들이와 무게)", "J7YxfwKdf6o"),
        ("수학", f"12의 {frac(1,3)}은 얼마일까요?", "4", "3학년 2학기 공식송 (분수)", "J7YxfwKdf6o"),
        ("과학", "그릇에 따라 모양이 바뀌고 부피는 그대로인 것은 무엇일까요?", "액체", "3학년 2학기 과학 기말평가 노래", "wOag-VHWPL4"),
        ("과학", "흐르는 물이 흙이나 돌을 쌓는 작용을 무엇이라고 할까요?", "퇴적", "3학년 2학기 과학 기말평가 노래", "wOag-VHWPL4"),
        ("과학", "소리가 나는 물체를 손으로 만지면 어떤 느낌이 날까요?", "떨린다", "3학년 2학기 과학송 (물질의 상태, 소리의 성질)", "8D507juEuXg"),
        ("국어", "'먹었다'를 국어사전에서 찾을 때는 어떤 말로 찾을까요?", "먹다 (기본형)", "3학년 2학기 국어 기말평가 노래", "NShvwAdEtug"),
        ("국어", "'깡충깡충'은 소리를 흉내 내는 말일까요, 모양을 흉내 내는 말일까요?", "모양을 흉내 내는 말", "3학년 2학기 국어 기말평가 노래", "NShvwAdEtug"),
        ("사회", "정월 대보름에 깨무는 땅콩, 호두 같은 것을 무엇이라고 할까요?", "부럼", "3학년 2학기 사회 기말평가 노래", "CB-7ukqJyc8"),
    ],
    "4학년": [
        ("수학", "정삼각형의 한 각의 크기는 몇 도일까요?", "60°", "4학년 2학기 수학 기말평가 노래", "GFiYN_G7Jng"),
        ("수학", f"{frac(2,7)} + {frac(3,7)} = ?", frac(5, 7), "4학년 분수의 덧셈과 뺄셈 심화", "TW67h309qpE"),
        ("수학", "0.5 + 0.7 = ?", "1.2", "4학년 2학기 수학 기말평가 노래", "GFiYN_G7Jng"),
        ("수학", "네 변의 길이가 모두 같은 사각형의 이름은?", "마름모", "4학년 2학기 공식송 (사각형)", "06vKhnJ6GgE"),
        ("수학", "시간에 따라 변하는 모습을 한눈에 보기 좋은 그래프는?", "꺾은선그래프", "4학년 2학기 공식송 (꺾은선그래프)", "06vKhnJ6GgE"),
        ("과학", "차가운 컵 겉에 물방울이 맺히는 현상을 무엇이라고 할까요?", "응결", "4학년 2학기 과학 기말평가 노래", "fZ7mnEfo-uM"),
        ("과학", "색이 검고 구멍이 많은 암석은 무엇일까요?", "현무암", "4학년 2학기 과학 기말평가 노래", "fZ7mnEfo-uM"),
        ("국어", "'고양이는 귀엽다'는 사실일까요, 의견일까요?", "의견", "4학년 2학기 국어 기말평가 노래", "5oxNU8i8hys"),
        ("국어", "'밥'의 높임말은 무엇일까요?", "진지", "4학년 2학기 국어 기말평가 노래", "5oxNU8i8hys"),
        ("사회", "의견이 모이지 않을 때 많은 쪽 의견을 따르는 방법은?", "다수결", "4학년 2학기 사회 기말평가 노래", "VyfDaTTXQBo"),
    ],
    "5학년": [
        ("수학", "10 이상 15 미만인 수에 15가 들어갈까요?", "들어가지 않아요 (미만은 그 수를 포함하지 않음)", "5학년 2학기 수학 기말평가 노래", "yjElvpsIVRM"),
        ("수학", "0.3 × 0.4 = ?", "0.12", "5학년 2학기 수학 기말평가 노래", "yjElvpsIVRM"),
        ("수학", "직육면체의 꼭짓점은 모두 몇 개일까요?", "8개", "5학년 2학기 공식송 (직육면체)", "VwCYJW9TRlA"),
        ("수학", "4, 6, 8의 평균은 얼마일까요?", "6", "5학년 2학기 공식송 (평균)", "VwCYJW9TRlA"),
        ("과학", "죽은 생물을 분해하는 곰팡이와 세균을 무엇이라고 할까요?", "분해자", "5학년 2학기 과학 기말평가 노래", "j6ZplGUgqoM"),
        ("과학", "100 m를 20초에 달렸다면 속력은 얼마일까요?", "초속 5 m", "5학년 2학기 과학 기말평가 노래", "j6ZplGUgqoM"),
        ("과학", "붉은 리트머스 종이를 푸르게 바꾸는 용액은 산성일까요, 염기성일까요?", "염기성", "5학년 2학기 과학송 (물체의 운동, 산과 염기)", "iC5iMZq6Xlg"),
        ("사회", "훈민정음을 만든 왕은 누구일까요?", "세종 대왕", "5학년 2학기 사회 기말평가 노래", "wVPx1a8G3nQ"),
        ("사회", "고려를 세운 사람은 누구일까요?", "왕건", "5학년 2학기 사회 기말평가 노래", "wVPx1a8G3nQ"),
        ("국어", "'발이 넓다'는 무슨 뜻일까요?", "아는 사람이 많다", "5학년 2학기 국어 기말평가 노래", "SR0713OKwaI"),
    ],
    "6학년": [
        ("수학", "4 : 5 = 12 : □ 에서 □에 알맞은 수는?", "15", "6학년 2학기 수학 기말평가 노래", "ot6KEVX0Gy8"),
        ("수학", "지름이 10 cm인 원의 원주는 몇 cm일까요? (원주율 3.14)", "31.4 cm", "6학년 2학기 공식송 (원주율 3.14)", "xzttSK66EUw"),
        ("수학", f"{frac(3,4)} ÷ {frac(1,4)} = ?", "3", "6학년 2학기 수학 기말평가 노래", "ot6KEVX0Gy8"),
        ("수학", "원의 넓이를 구하는 식을 쓰세요.", "반지름 × 반지름 × 3.14", "6학년 2학기 공식송 (원의 넓이)", "xzttSK66EUw"),
        ("과학", "물질이 타려면 필요한 세 가지 조건은 무엇일까요?", "탈 물질, 산소, 발화점 이상의 온도", "6학년 2학기 과학송 (연소와 소화, 우리 몸)", "KDgeTf38NeQ"),
        ("과학", "전기가 흐를 때만 자석이 되는 것은 무엇일까요?", "전자석", "6학년 2학기 과학송 (전기의 이용, 계절의 변화)", "mU2yKdjTptM"),
        ("과학", "혈액을 온몸으로 보내는 기관은 무엇일까요?", "심장", "6학년 2학기 과학 기말평가 노래", "AYPV39ZiAiQ"),
        ("사회", "위도 0°를 지나는 선을 무엇이라고 할까요?", "적도", "6학년 2학기 사회 노래 (세계의 자연환경과 기후)", "o0_92grh7GY"),
        ("사회", "우리나라의 가장 동쪽에 있는 섬은 어디일까요?", "독도", "6학년 2학기 사회 기말평가 노래", "OlhbI2oejcM"),
        ("국어", "논설문을 이루는 세 부분은 무엇일까요?", "서론, 본론, 결론", "6학년 2학기 국어 기말평가 노래", "sK0ovgXh-EY"),
    ],
}


def diag_pages(grade, qs):
    items = "".join(
        f'<div class="q"><div class="qn">{i}</div><div class="qt"><span class="tag">{s}</span>{q}</div><div class="ans"></div></div>'
        for i, (s, q, a, t, v) in enumerate(qs, 1))
    keys = "".join(
        f'<tr><td style="width:8mm;font-family:Noto;font-weight:700">{i}</td><td style="width:42mm"><b>{a}</b></td>'
        f'<td><span class="box"></span>틀렸다면 다시 보기: {t}<div class="qs">{YT}{v}</div></td></tr>'
        for i, (s, q, a, t, v) in enumerate(qs, 1))
    p1 = f"""<section class="page">
<div class="band">겨울방학 구멍 메우기 · 10문제 10분</div>
<h1><em>{grade} 2학기</em> 구멍 찾기 진단지</h1>
<p class="lead">새 학년에 올라가기 전, 2학기에 배운 것을 다 알고 있는지 확인해요.</p>
<div class="parent"><b>부모님께</b> 아이가 혼자 10분 동안 풀게 해 주세요. 채점은 뒷장 정답으로 1분이면 끝나요.
틀린 문제 옆에 적힌 노래 영상을 한 번 보고 다시 풀면, 그 칸의 구멍이 메워져요.</div>
{items}
<div class="score"><div>맞힌 개수 <b>&nbsp;&nbsp;&nbsp;&nbsp;/ 10</b></div><div>다시 볼 영상 <b>&nbsp;&nbsp;&nbsp;&nbsp;편</b></div><div>다시 풀어서 맞힌 개수 <b>&nbsp;&nbsp;&nbsp;&nbsp;/ 10</b></div></div>
{foot('2022 개정 교육과정 기준 · 「' + grade + ' 2학기 총복습」 재생목록에서 노래를 이어 볼 수 있어요.')}
</section>"""
    p2 = f"""<section class="page key">
<div class="band">정답과 다시 볼 영상 (부모님용)</div>
<h1><em>{grade} 2학기</em> 진단지 정답</h1>
<p class="lead">틀린 문제만 골라 영상을 보면 돼요. 같은 영상이 여러 번 나오면 그 단원이 가장 큰 구멍이에요.</p>
<table><tr><th>번호</th><th>정답</th><th>틀렸다면</th></tr>{keys}</table>
{foot('문제는 호크마 차일드 스터디 기말평가 노래와 공식송 가사에서 냈어요.')}
</section>"""
    return p1 + p2


def html(body, title):
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'


jobs = []
for grade, d in COURSE_A.items():
    name = f"계획표_{grade.replace(' ', '')}_겨울방학4주코스"
    p = os.path.join(OUT, name + ".html")
    open(p, "w").write(html(plan_page(grade, d), name)); jobs.append(p)
for grade, qs in COURSE_B.items():
    name = f"진단지_{grade}2학기_구멍찾기"
    p = os.path.join(OUT, name + ".html")
    open(p, "w").write(html(diag_pages(grade, qs), name)); jobs.append(p)

js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  for (const f of JSON.parse(process.argv[2])) {
    await pg.goto('file://' + f); await pg.waitForTimeout(400);
    await pg.pdf({ path: f.replace(/\\.html$/, '.pdf'), format: 'A4', printBackground: true, margin: {top:0,bottom:0,left:0,right:0} });
    await pg.setViewportSize({ width: 794, height: 1123 });
    await pg.screenshot({ path: f.replace(/\\.html$/, '.png'), fullPage: false });
  }
  await b.close();
})();
"""
jsp = os.path.join(OUT, "_print.js"); open(jsp, "w").write(js)
subprocess.run(["node", jsp, json.dumps(jobs)], check=True)
os.remove(jsp)
print("\n".join(j.replace(".html", ".pdf") for j in jobs))
