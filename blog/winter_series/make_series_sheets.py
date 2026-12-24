"""블로그 첨부용 학습지 PDF: 방학특강 수학 미션편(보스 문제 학습지), 사자성어(카드, 빈칸 학습지, 50개 정리표),
세계 나라와 수도(수도 카드, 빈칸 학습지, 30개 정리표).

python3 blog/winter_series/make_series_sheets.py
결과: blog/winter_series/out/*.pdf, *.html, 미리보기 out/preview/*.png (첫 쪽, 2배)
문제와 빈칸은 영상 가사(video/*/timing.csv, songs/*_copy_*.md)에서만 냈다. 도전 문제만 같은 개념의 새 수.
"""
import json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "winter_course"))
from sheets_common import html, foot, frac, print_pdfs   # noqa: E402
from make_week1 import EXTRA_CSS                          # noqa: E402
from series_data import IDIOM_EP, CAP_EP, MISSION, OX, idioms, capitals, quiz   # noqa: E402

OUT = os.path.join(HERE, "out")
PREV = os.path.join(OUT, "preview")
os.makedirs(PREV, exist_ok=True)
B = '<span class="blank"></span>'
BW = '<span class="blank" style="min-width:34mm"></span>'
NUM = "①②③④⑤⑥⑦⑧⑨⑩"


def has_batchim(word):
    ch = word.rstrip(".")[-1]
    return "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 != 0


def josa(word, a, b):
    """받침 있으면 a, 없으면 b (은/는, 이다/다)"""
    return word + (a if has_batchim(word) else b)


def F(s):
    """'3/4' → 위아래로 쌓은 분수 (D.C. 같은 글은 그대로)"""
    return re.sub(r"(\d+)/(\d+)", lambda m: frac(m.group(1), m.group(2)), s)


CSS = EXTRA_CSS + """
.sec { border:1.3px solid var(--line); border-radius:4mm; padding:3.2mm 4.5mm; margin-bottom:3.5mm; }
.sech { font-family: Noto, sans-serif; font-weight:700; font-size:11.5pt; color:var(--accent); margin-bottom:1.5mm; }
.unit { border:1.3px solid var(--line); border-radius:4mm; padding:2.6mm 4mm; margin-bottom:3mm; display:flex; gap:4mm; align-items:center; }
.unit .body { flex:1; }
.unith { font-family: Noto, sans-serif; font-weight:700; font-size:11.5pt; }
.unith b { color:#fff; background:var(--accent); border-radius:2mm; padding:0.3mm 2.2mm; margin-right:2mm; }
.keybox { width:19mm; height:19mm; border:2px dashed var(--warmline); border-radius:3mm; display:flex; align-items:center; justify-content:center;
  font-family: Noto, sans-serif; font-size:8.5pt; color:#b7791f; text-align:center; line-height:1.3; flex:none; background:var(--warm); }
.lyric2 { font-size:12pt; line-height:1.95; }
.hp { display:flex; align-items:center; gap:2mm; font-family: Noto, sans-serif; font-size:10pt; color:#7b3fbf; margin:1mm 0 3mm; }
.hp span { width:13mm; height:6.5mm; border:1.6px solid #9b5de5; border-radius:1.6mm; background:#f6efff; }
.pq { border-bottom:1px solid var(--line); padding:2.2mm 0; display:flex; gap:3mm; }
.pq .n { font-family: Noto, sans-serif; font-weight:700; color:#fff; background:#9b5de5; border-radius:50%; width:6.5mm; height:6.5mm;
  display:flex; align-items:center; justify-content:center; font-size:9.5pt; flex:none; }
.pq.ch .n { background:var(--accent); }
.pq .t { flex:1; font-size:12pt; line-height:1.5; }
.pq .work { height:11mm; border:1px dashed #c9d2dc; border-radius:2mm; margin-top:1.5mm; font-size:8.5pt; color:#9aa5b1; padding:0.8mm 2mm; }
.pq .a { width:40mm; border-bottom:1.3px solid #9aa5b1; height:7mm; flex:none; align-self:flex-end; }
.match { display:flex; justify-content:space-between; font-size:12pt; padding:0 4mm; }
.match .col div { height:9.5mm; display:flex; align-items:center; gap:2.5mm; }
.match .col.r div { justify-content:flex-start; }
.dot { width:3mm; height:3mm; border-radius:50%; background:#52606d; display:inline-block; flex:none; }
.ex { font-size:11.5pt; line-height:1.6; padding:1.6mm 0; display:flex; gap:2mm; }
.ex .n { font-family: Noto, sans-serif; font-weight:700; color:var(--accent); width:5mm; flex:none; }
.trace { display:flex; gap:2.5mm; margin:2mm 0 1mm; }
.trace > span { width:17mm; height:17mm; border:1.2px solid #c9d2dc; display:flex; align-items:center; justify-content:center;
  font-family: Noto, sans-serif; font-size:30pt; color:#d5dde6;
  background: linear-gradient(#eef1f4,#eef1f4) center/1px 100% no-repeat, linear-gradient(#eef1f4,#eef1f4) center/100% 1px no-repeat; }
.trace .k { width:auto; height:auto; border:0; background:none; font-size:12pt; color:var(--ink); padding:0 2mm; display:block; line-height:1.4; font-family: Body, Noto, sans-serif; }
.ox { display:flex; align-items:center; gap:3mm; font-size:12pt; padding:2.1mm 0; border-bottom:1px solid var(--line); }
.ox .n { font-family: Noto, sans-serif; font-weight:700; color:var(--accent); width:5mm; }
.ox .t { flex:1; }
.ox .c { width:9mm; height:9mm; border:1.4px solid #9aa5b1; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-family: Noto, sans-serif; color:#9aa5b1; font-size:11pt; }
.stamps { display:grid; grid-template-columns:repeat(5, 1fr); gap:2.5mm 3mm; margin-top:2mm; }
.stamps div { text-align:center; font-size:9.5pt; }
.stamps div span { display:flex; width:21mm; height:21mm; margin:0 auto 1mm; border:2px dashed #e0a3a3; border-radius:50%; align-items:center; justify-content:center;
  font-family: Noto, sans-serif; font-size:8pt; color:#d99; }
.cards { display:grid; grid-template-columns:1fr 1fr; border-top:1px dashed #9aa5b1; border-left:1px dashed #9aa5b1; margin-top:2mm; }
.card { border-right:1px dashed #9aa5b1; border-bottom:1px dashed #9aa5b1; height:49mm; padding:3mm 4mm; position:relative; overflow:hidden; }
.card .no { position:absolute; right:3.5mm; top:2.5mm; font-family: Noto, sans-serif; font-weight:700; color:var(--accent); font-size:10pt; }
.card .w { font-family: Head, Noto, sans-serif; font-size:23pt; line-height:1.1; }
.card .h { font-family: Noto, sans-serif; font-size:14pt; color:var(--sub); letter-spacing:2px; margin:0.5mm 0 1.2mm; }
.card .m { font-size:10.8pt; line-height:1.35; }
.card .e { font-size:9.3pt; color:var(--sub); line-height:1.35; margin-top:1.2mm; }
.card .e b { color:var(--ink); }
.card .cont { font-family: Noto, sans-serif; font-size:8.5pt; color:var(--accent); background:var(--soft); border-radius:2mm; padding:0.3mm 2mm; }
.card .cap { font-family: Head, Noto, sans-serif; font-size:19pt; color:var(--accent); margin:1mm 0; }
.card .trap { font-size:9.5pt; color:#c0392b; margin-top:1mm; padding-right:22mm; }
.card .m.cm { padding-right:22mm; }
.card .stamp { position:absolute; right:4mm; bottom:4mm; width:19mm; height:19mm; border:2px solid #e57373; border-radius:50%; color:#e57373;
  display:flex; align-items:center; justify-content:center; font-family: Head, Noto, sans-serif; font-size:13pt; transform:rotate(-12deg); opacity:.75; }
.g50 { width:100%; border-collapse:collapse; table-layout:fixed; }
.g50 th { font-size:9.5pt; text-align:center; padding:1.6mm 1mm; }
.g50 td { vertical-align:top; padding:1.1mm 1.4mm; border:1px solid var(--line); height:19.5mm; }
.g50 .w { font-family: Noto, sans-serif; font-weight:700; font-size:10pt; }
.g50 .h { font-family: Noto, sans-serif; font-size:8.5pt; color:var(--sub); letter-spacing:1px; }
.g50 .m { font-size:8.6pt; line-height:1.25; margin-top:0.4mm; }
.t30 td { font-size:9.2pt; padding:0.7mm 2mm; line-height:1.25; }
.t30 th { padding:1.2mm 2mm; }
.t30 .sh td { font-family: Noto, sans-serif; font-weight:700; background:#f7f9fc; color:var(--sub); }
.small { font-size:9.5pt; color:var(--sub); }
"""


def page(inner, cls=""):
    return f'<section class="page {cls}">{inner}</section>'


def write(name, body):
    p = os.path.join(OUT, name + ".html")
    open(p, "w").write(html(body, name).replace("</style>", CSS + "</style>"))
    return p


def shuffled(items, seed):
    r = random.Random(seed)
    out = items[:]
    while True:
        r.shuffle(out)
        if all(a != b for a, b in zip(out, items)):
            return out


# ───────────────────────── 방학특강 수학 미션편: 보스 문제 학습지 ─────────────────────────
def mission_sheet(g):
    d = MISSION[g]
    band = f'<div class="band">방학특강 선행학습 · 새 학년 미리 보기 · 보스 문제 학습지</div>'
    units = ""
    for i, (u, bl) in enumerate(zip(d["units"], d["blanks"])):
        bank = " · ".join(F(a) for a in shuffled([a for _, a in bl], g * 10 + i))
        lines = "".join(f"<div>♪ {F(t).replace('{}', B)}</div>" for t, _ in bl)
        units += f"""<div class="unit"><div class="body"><div class="unith"><b>열쇠 {NUM[i]}</b>{u} <span class="bank">보기 {bank}</span></div>
<div class="lyric2">{lines}</div></div><div class="keybox">다 맞히면<br>열쇠 색칠</div></div>"""
    p1 = page(f"""{band}<h1><em>예비 {g}학년</em> 수학 미션</h1>
<p class="lead">「새 학년 미리 보기」 영상을 본 뒤 풀어요. 열쇠 4개를 다 모으면 다음 쪽 보스 문제에 도전!</p>
<div class="step">① 노래를 떠올리며 빈칸을 채워요</div>{units}
{foot('정답과 풀이는 3쪽(부모님용)에 있어요 · 영상은 블로그 글에서 바로 볼 수 있어요.')}""")
    boss = "".join(f"""<div class="pq"><span class="n">{i}</span><div class="t">{F(q)}<div class="work">풀이</div></div><span class="a"></span></div>"""
                   for i, (q, a, s) in enumerate(d["boss"], 1))
    ch = "".join(f"""<div class="pq ch"><span class="n">{i}</span><div class="t">{F(q)}<div class="work">풀이</div></div><span class="a"></span></div>"""
                 for i, (q, a, s) in enumerate(d["challenge"], 1))
    p2 = page(f"""{band}
<div class="step">② 보스 문제 5개 (영상 속 문제예요. 5초 생각하고 풀어요)</div>
<div class="hp">보스 체력 <span></span><span></span><span></span><span></span><span></span> 맞힌 만큼 칸에 ✕ 표시</div>{boss}
<div class="step" style="margin-top:4mm">③ 도전 문제 3개 (같은 방법, 새 수)</div>{ch}
{foot('2022 개정 교육과정 기준 · 교과서는 출판사마다 단원 이름과 순서가 달라요.')}""")
    rows = []
    for i, (u, bl) in enumerate(zip(d["units"], d["blanks"])):
        rows.append(f'<tr><td style="width:46mm">열쇠 {NUM[i]} {u}</td><td><b>{", ".join(F(a) for _, a in bl)}</b></td></tr>')
    rows.append('<tr><td class="wk" colspan="2">② 보스 문제</td></tr>')
    for i, (q, a, s) in enumerate(d["boss"], 1):
        rows.append(f'<tr><td>보스 {i}</td><td><b>{F(a)}</b> &nbsp;<span class="small">{F(s)}</span></td></tr>')
    rows.append('<tr><td class="wk" colspan="2">③ 도전 문제</td></tr>')
    for i, (q, a, s) in enumerate(d["challenge"], 1):
        rows.append(f'<tr><td>도전 {i}</td><td><b>{F(a)}</b> &nbsp;<span class="small">{F(s)}</span></td></tr>')
    p3 = page(f"""<div class="band">정답과 풀이 (부모님용)</div><h1><em>예비 {g}학년</em> 보스 문제 정답</h1>
<p class="lead">틀린 문제는 영상의 그 열쇠 장면을 한 번 더 보고 다시 풀게 해 주세요.</p>
<table><tr><td class="wk" colspan="2">① 열쇠 4개 빈칸</td></tr>{''.join(rows)}</table>
{foot('방학특강 선행학습 「새 학년 미리 보기」 · 보스 문제 학습지 정답')}""", "key")
    return write(f"학습지_예비{g}학년_보스문제", p1 + p2 + p3)


# ───────────────────────── 사자성어 ─────────────────────────
def idiom_cards(ep):
    L = idioms(ep)
    cards = "".join(f"""<div class="card"><span class="no">{i}</span><div class="w">{x['word']}</div><div class="h">{x['hanja']}</div>
<div class="m">{x['mean']}</div><div class="e">예) {x['ex'].replace(x['word'], '<b>' + x['word'] + '</b>')}</div></div>"""
                    for i, x in enumerate(L, 1))
    body = page(f"""<div class="band">사자가 알려 주는 사자성어 {ep}편 · 카드 10장</div>
<h1 style="font-size:24pt"><em>{ep}편</em> {IDIOM_EP[ep]['theme']} 카드</h1>
<p class="lead" style="margin-bottom:1mm">점선을 따라 잘라요. 한 사람이 뜻을 읽으면 다른 사람이 사자성어를 맞혀요.</p>
<div class="cards">{cards}</div>""")
    return write(f"사자성어카드_{ep}편", body)


def idiom_sheet(ep):
    L = idioms(ep)
    band = f'<div class="band">사자가 알려 주는 사자성어 {ep}편 · 빈칸 학습지 · {IDIOM_EP[ep]["theme"]}</div>'
    first5, last5 = L[:5], L[5:]
    lyr = "".join(f"<div>♪ {x['line'][:x['line'].index(x['word'])].rstrip()} {BW}!</div>" for x in first5)
    bank1 = " · ".join(shuffled([x["word"] for x in first5], ep * 7))
    right = shuffled([x["short"] for x in last5], ep)
    match = (f'<div class="match"><div class="col">' + "".join(f'<div>{x["word"]} <span class="dot"></span></div>' for x in last5)
             + '</div><div class="col r">' + "".join(f'<div><span class="dot"></span> {m}</div>' for m in right) + "</div></div>")
    p1 = page(f"""{band}<h1><em>{ep}편</em> {IDIOM_EP[ep]['theme']}</h1>
<p class="lead">영상을 본 뒤 풀어요. 막히면 노래를 한 번 더 들어 봐요.</p>
<div class="sec"><div class="sech">① 노래 가사의 빈칸을 채워요 <span class="bank">보기 {bank1}</span></div><div class="lyric">{lyr}</div></div>
<div class="sec"><div class="sech">② 사자성어와 뜻을 선으로 이어요</div>{match}</div>
{foot('정답은 3쪽(부모님용)에 있어요 · 사자성어 카드 10장도 블로그에서 받을 수 있어요.')}""")
    pick = [L[i] for i in (1, 3, 5, 7, 9)]
    bank3 = " · ".join(shuffled([x["word"] for x in pick], ep * 13))
    exs = "".join(f'<div class="ex"><span class="n">{i}</span><span>{x["ex"].replace(x["word"], BW)}</span></div>' for i, x in enumerate(pick, 1))
    qz = quiz(f"idioms_{ep}")
    qh = "".join(f'<div class="qq"><span class="n">{i}</span><span class="t">{q}</span><span class="a"></span></div>' for i, (q, a) in enumerate(qz, 1))
    tw = next(x for x in L if x["word"] == qz[0][1])
    trace = "".join(f'<span>{c}</span>' for c in tw["hanja"]) + f'<span class="k">{tw["word"]}<br><span class="small">{tw["short"]}</span></span>'
    p2 = page(f"""{band}
<div class="sec"><div class="sech">③ 문장에 알맞은 사자성어를 써요 <span class="bank">보기 {bank3}</span></div>{exs}</div>
<div class="sec"><div class="sech">④ 영상 퀴즈를 다시 풀어요</div>{qh}</div>
<div class="sec"><div class="sech">⑤ 한자를 따라 써 봐요</div><div class="trace">{trace}</div></div>
<div class="sec"><div class="sech">⑥ 오늘 배운 사자성어 하나로 내 문장을 만들어요</div>
<div class="lyric">사자성어: {BW}<br>내 문장: <span class="blank" style="min-width:140mm"></span></div></div>
{foot('사자성어 한자와 뜻은 표준국어대사전을 따랐어요.')}""")
    rows = ['<tr><td class="wk" colspan="2">① 노래 가사 빈칸</td></tr>']
    rows += [f'<tr><td style="width:30mm">{i}</td><td><b>{x["word"]}</b></td></tr>' for i, x in enumerate(first5, 1)]
    rows.append('<tr><td class="wk" colspan="2">② 뜻 잇기</td></tr>')
    rows += [f'<tr><td>{x["word"]}</td><td><b>{x["short"]}</b></td></tr>' for x in last5]
    rows.append('<tr><td class="wk" colspan="2">③ 문장 빈칸</td></tr>')
    rows += [f'<tr><td>{i}</td><td><b>{x["word"]}</b></td></tr>' for i, x in enumerate(pick, 1)]
    rows.append('<tr><td class="wk" colspan="2">④ 영상 퀴즈</td></tr>')
    rows += [f'<tr><td>{i}</td><td><b>{a}</b></td></tr>' for i, (q, a) in enumerate(qz, 1)]
    p3 = page(f"""<div class="band">정답 (부모님용)</div><h1><em>{ep}편</em> 빈칸 학습지 정답</h1>
<p class="lead">틀린 사자성어는 카드로 한 번 더 놀이해 보세요.</p><table>{''.join(rows)}</table>
{foot(f'사자가 알려 주는 사자성어 {ep}편 · 빈칸 학습지 정답')}""", "key")
    return write(f"학습지_사자성어_{ep}편", p1 + p2 + p3)


def idiom_table50():
    cols = [idioms(ep) for ep in range(1, 6)]
    head = "".join(f'<th>{ep}편 {IDIOM_EP[ep]["short"]}</th>' for ep in range(1, 6))
    rows = ""
    for r in range(10):
        rows += "<tr>" + "".join(f'<td><div class="w">{c[r]["word"]}</div><div class="h">{c[r]["hanja"]}</div><div class="m">{c[r]["short"]}</div></td>'
                                 for c in cols) + "</tr>"
    body = page(f"""<div class="band">사자가 알려 주는 사자성어 · 5편 50개 한 장 정리</div>
<h1 style="font-size:24pt">초등 필수 <em>사자성어 50개</em></h1>
<p class="lead" style="margin-bottom:2mm">냉장고나 책상 앞에 붙여 두고, 하루에 한 줄씩 소리 내어 읽어요.</p>
<table class="g50"><tr>{head}</tr>{rows}</table>
{foot('사자가 알려 주는 사자성어 1~5편 · 영상은 블로그와 유튜브 재생목록에서')}""")
    return write("정리표_사자성어50", body)


# ───────────────────────── 세계 나라와 수도 ─────────────────────────
def cap_cards(ep):
    C = capitals(ep)
    cards = ""
    for i, c in enumerate(C, 1):
        trap = f'<div class="trap">★ 함정: {josa(c["trap"], "은", "는")} 수도가 아니에요</div>' if c["trap"] else ""
        cards += f"""<div class="card"><span class="no">{i}</span><span class="cont">{c['cont']}</span>
<div class="w" style="margin-top:1.5mm">{c['nation']}</div><div class="cap">수도 {c['cap']}</div>
<div class="m cm">볼거리: {c['sight']}</div>{trap}<div class="stamp">쾅!</div></div>"""
    body = page(f"""<div class="band">지구 한 바퀴 냥냥 여행 · 수도 편 {ep} · 수도 도장 카드 10장</div>
<h1 style="font-size:24pt"><em>{CAP_EP[ep]['region']}</em> 수도 카드</h1>
<p class="lead" style="margin-bottom:1mm">점선을 따라 잘라요. 나라 이름을 말하면 수도를 맞히고, 맞히면 "쾅!" 도장!</p>
<div class="cards">{cards}</div>""")
    return write(f"수도카드_{ep}편", body)


def cap_sheet(ep):
    C = capitals(ep)
    band = f'<div class="band">지구 한 바퀴 냥냥 여행 · 수도 편 {ep} · 빈칸 학습지</div>'
    first5, last5 = C[:5], C[5:]
    lyr = "".join(f"<div>♪ {c['nation']}의 수도는? {BW}! 쾅! {c['sight']}!</div>" for c in first5)
    bank1 = " · ".join(shuffled([c["cap"] for c in first5], ep * 17))
    right = shuffled([c["cap"] for c in last5], ep + 10)
    match = (f'<div class="match"><div class="col">' + "".join(f'<div>{c["nation"]} <span class="dot"></span></div>' for c in last5)
             + '</div><div class="col r">' + "".join(f'<div><span class="dot"></span> {m}</div>' for m in right) + "</div></div>")
    p1 = page(f"""{band}<h1><em>{CAP_EP[ep]['region']}</em> 나라와 수도</h1>
<p class="lead">영상을 본 뒤 풀어요. 막히면 "수도는? 쾅!" 노래를 한 번 더 들어 봐요.</p>
<div class="sec"><div class="sech">① 노래 가사의 빈칸에 수도를 써요 <span class="bank">보기 {bank1}</span></div><div class="lyric">{lyr}</div></div>
<div class="sec"><div class="sech">② 나라와 수도를 선으로 이어요</div>{match}</div>
{foot('정답은 3쪽(부모님용)에 있어요 · 수도 도장 카드 10장도 블로그에서 받을 수 있어요.')}""")
    ox = "".join(f'<div class="ox"><span class="n">{i}</span><span class="t">{n}의 수도는 {josa(c, "이다", "다")}.</span><span class="c">O</span><span class="c">✕</span></div>'
                 for i, (n, c, ok, why) in enumerate(OX[ep], 1))
    qz = quiz(f"capitals_{ep}")
    qh = "".join(f'<div class="qq"><span class="n">{i}</span><span class="t">{q}</span><span class="a"></span></div>' for i, (q, a) in enumerate(qz, 1))
    stamps = "".join(f'<div><span>수도를 말하면<br>색칠</span>{c["nation"]}</div>' for c in C)
    p2 = page(f"""{band}
<div class="sec"><div class="sech">③ 함정 수도를 조심! 맞으면 O, 틀리면 ✕</div>{ox}</div>
<div class="sec"><div class="sech">④ 영상 퀴즈를 다시 풀어요</div>{qh}</div>
<div class="sec"><div class="sech">⑤ 내 여권 도장판: 수도를 말할 수 있는 나라에 색칠해요</div><div class="stamps">{stamps}</div></div>
{foot('6학년 2학기 사회 「세계의 여러 나라」와 이어져요 · 수도가 둘이거나 논란이 있는 나라는 넣지 않았어요.')}""")
    rows = ['<tr><td class="wk" colspan="2">① 노래 가사 빈칸</td></tr>']
    rows += [f'<tr><td style="width:36mm">{c["nation"]}</td><td><b>{c["cap"]}</b></td></tr>' for c in first5]
    rows.append('<tr><td class="wk" colspan="2">② 나라와 수도 잇기</td></tr>')
    rows += [f'<tr><td>{c["nation"]}</td><td><b>{c["cap"]}</b></td></tr>' for c in last5]
    rows.append('<tr><td class="wk" colspan="2">③ 함정 수도 OX</td></tr>')
    rows += [f'<tr><td>{i}</td><td><b>{"O" if ok else "✕"}</b> &nbsp;<span class="small">{why}</span></td></tr>' for i, (n, c, ok, why) in enumerate(OX[ep], 1)]
    rows.append('<tr><td class="wk" colspan="2">④ 영상 퀴즈</td></tr>')
    rows += [f'<tr><td>{i}</td><td><b>{a}</b></td></tr>' for i, (q, a) in enumerate(qz, 1)]
    p3 = page(f"""<div class="band">정답 (부모님용)</div><h1><em>수도 편 {ep}</em> 빈칸 학습지 정답</h1>
<p class="lead">틀린 나라는 수도 카드로 한 번 더 "쾅!" 놀이를 해 보세요.</p><table>{''.join(rows)}</table>
{foot(f'지구 한 바퀴 냥냥 여행 · 수도 편 {ep} · 빈칸 학습지 정답')}""", "key")
    return write(f"학습지_세계수도_{ep}편", p1 + p2 + p3)


def cap_table30():
    rows = ""
    for ep in (1, 2, 3):
        rows += f'<tr class="sh"><td colspan="4">수도 편 {ep} · {CAP_EP[ep]["region"]}</td></tr>'
        for c in capitals(ep):
            rows += f'<tr><td>{c["nation"]}</td><td><b>{c["cap"]}</b></td><td>{c["sight"]}</td><td style="color:#c0392b">{("★ " + c["trap"] + " 아님") if c["trap"] else ""}</td></tr>'
    body = page(f"""<div class="band">지구 한 바퀴 냥냥 여행 · 수도 편 1~3 · 30개 나라 한 장 정리</div>
<h1 style="font-size:24pt">세계 <em>30개 나라와 수도</em></h1>
<p class="lead" style="margin-bottom:2mm">★는 함정 수도예요. 가장 큰 도시와 수도가 달라요.</p>
<table class="t30"><tr><th>나라</th><th>수도</th><th>볼거리</th><th>함정 수도</th></tr>{rows}</table>
{foot('지구 한 바퀴 냥냥 여행 · 수도 편 1~3 · 영상은 블로그와 유튜브 재생목록에서')}""")
    return write("정리표_세계수도30", body)


def previews(jobs):
    """첫 쪽을 2배 크기 PNG로 (블로그 글에 넣는 미리 보기)"""
    js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
  for (const [src, dst, n] of JSON.parse(process.argv[2])) {
    await pg.goto('file://' + src); await pg.waitForTimeout(400);
    await pg.screenshot({ path: dst, fullPage: true, clip: { x: 0, y: 1123 * n, width: 794, height: 1123 } });
  }
  await b.close();
})();
"""
    jsp = os.path.join(PREV, "_shot.js"); open(jsp, "w").write(js)
    subprocess.run(["node", jsp, json.dumps(jobs)], check=True)
    os.remove(jsp)


if __name__ == "__main__":
    jobs = [mission_sheet(g) for g in (5, 6, 4, 3)]
    jobs += [f(ep) for ep in range(1, 6) for f in (idiom_cards, idiom_sheet)] + [idiom_table50()]
    jobs += [f(ep) for ep in (1, 2, 3) for f in (cap_cards, cap_sheet)] + [cap_table30()]
    print_pdfs(jobs, png=False)
    shots = []
    for j in jobs:
        base = os.path.splitext(os.path.basename(j))[0]
        shots.append([j, os.path.join(PREV, base + ".png"), 0])
        if base.startswith("학습지_예비"):
            shots.append([j, os.path.join(PREV, base + "_2쪽.png"), 1])
    previews(shots)
    for j in jobs:
        print(j.replace(".html", ".pdf"))
