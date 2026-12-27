"""생활 노래 ⑤ 쉬야 응가 변기에 쏙 — 노란 화장실. 0초부터 아기 몽이가 서 있고, 첫 가사 "쉬야 마려워!"에 작은 변기로 뛰어간다.
"작은 변기에 쏙"에 앉고, "응가 응가 쏙!"에 웃는 작은 응가 구름이 퐁 나왔다 변기로 쏙. 변기도 "고마워"에 웃는다.
"물 내리자 쏴아~"에 응가 구름이 손 흔들며 빙글빙글 사라지고, 바지 올리고 손 씻기로 끝. 지저분한 표현 없음."""
import math
from functools import lru_cache
from kids.engine import *
from kids.fw_chars import baby
from kids.songs._dec import cur, count, since
TITLE = "쉬야 응가 변기에 쏙"
INK = (200, 140, 60)
BG = None
PX, PY = 1000, 760          # 변기 위치
def setup(lines, total): return base_setup(lines, total)

def _bg():
    f = vgrad((255, 244, 205), (255, 250, 230)); g = ImageDraw.Draw(f)
    for x in range(0, W, 110):
        for y in range(0, 640, 110): g.rounded_rectangle([x + 5, y + 5, x + 105, y + 105], 14, fill=(255, 238, 190, 255))
    g.rectangle([0, 640, W, H], fill=(190, 225, 235, 255))
    g.rounded_rectangle([1460, 360, 1760, 640], 30, fill=(255, 255, 255, 255), outline=(180, 220, 230, 255), width=10)   # 세면대
    g.rounded_rectangle([1590, 300, 1630, 380], 12, fill=(190, 200, 210, 255))
    g.rounded_rectangle([200, 180, 420, 400], 30, fill=(200, 235, 255, 255), outline=(240, 200, 120, 255), width=12)    # 창
    return f

@lru_cache(maxsize=None)
def potty(kind=None):
    L = new_layer(420, 300, (255, 255, 255)); g = ImageDraw.Draw(L)
    g.rounded_rectangle([60, 110, 360, 290], 60, fill=(170, 225, 210, 255))
    g.ellipse([30, 60, 390, 170], fill=(255, 255, 255, 255), outline=(150, 210, 195, 255), width=10)
    g.ellipse([110, 85, 310, 145], fill=(215, 240, 235, 255))
    if kind: face(L, 210, 215, 90, kind)
    return soft_shadow(L, alpha=40)

@lru_cache(maxsize=None)
def poo_cloud(s):   # 웃는 작은 응가 구름 (부드러운 갈색 구름 + 웃는 얼굴)
    return cloud_char(s, "laugh", (215, 170, 120))

def draw(t, ctx):
    global BG
    if BG is None: BG = _bg()
    f = BG.copy()
    sec, s0, idx, dt, line = cur(ctx, t)
    first = ctx["lines"][0]["start"] if ctx["lines"] else 1.0
    seated = since(ctx, t, "변기에 쏙") is not None and since(ctx, t, "바지 올리고") is None
    thanked = since(ctx, t, "고마워") is not None
    paste(f, potty("laugh" if thanked and ("고마워" in line or "짝짝" in line or sec == "Outro") else ("smile" if thanked else None)), PX, PY)
    # 응가 구름: '응가 응가 쏙!'에 퐁 → 변기로 쏙, '물 내리자'에 손 흔들며 빙글빙글 사라짐
    pooed = since(ctx, t, "응가 응가 쏙")
    flush = since(ctx, t, "물 내리자")
    if pooed is not None and (flush is None):
        if "응가 응가" in line and dt < 1.6:
            q = dt / 1.6; paste(f, poo_cloud(46), PX + 160, PY - 220 + 180 * ease(q), scale=1.0 - 0.3 * q)
    if flush is not None and flush < 4.0:
        q = flush / 4.0
        for k in range(10):
            a = k * 0.63 + flush * 5; r = 120 * (1 - q)
            paste(f, plain_cloud(10, (150, 210, 240), shadow=False), PX + r * math.cos(a), PY - 60 + 0.4 * r * math.sin(a), alpha=1 - q)
        paste(f, poo_cloud(40), PX + 90 * math.cos(flush * 4) * (1 - q), PY - 80 - 260 * q, scale=1 - 0.6 * q, rot=360 * q)
        if "안녕" in line: paste(f, big_text("안녕~", 70, (255, 255, 255), INK), PX + 220, PY - 330)
    # 아기 몽이: 0초엔 왼쪽에 서 있다가, 첫 가사에 변기로 뛰어감
    run = min(1.0, max(0.0, (t - first) / 1.6))
    bx = 420 + (PX - 230 - 420) * ease(run)
    hop = 22 * abs(math.sin(t * 9)) if 0 < run < 1 else 0
    if seated:
        sq = ("끙" in line) and dt < 1.2
        paste(f, baby(95, "clap" if "짝짝" in line else "stand", None, "squint" if sq else "laugh", (255, 200, 150)), PX, PY - 170 + (6 * math.sin(t * 30) if sq else 0))
        paste(f, potty(None) if False else new_layer(1, 1), 0, 0)
        g = ImageDraw.Draw(f); g.rounded_rectangle([PX - 190, PY - 30, PX + 190, PY + 130], 60, fill=(170, 225, 210, 255))   # 변기 앞면이 다리를 가림
    else:
        washing = "손 씻자" in line
        x = 1610 if washing else (bx if since(ctx, t, "바지 올리고") is None else PX - 260)
        paste(f, baby(95, "clap" if ("짝짝" in line or washing) else ("wave" if "안녕" in line else "stand"), None, "laugh", (255, 200, 150)), x, 560 - hop)
        if washing:
            for k in range(8):
                q = (t * 0.5 + k / 8) % 1
                paste(f, bubble(16 + 4 * (k % 3)), 1610 + 60 * math.sin(k * 2 + t), 520 - 220 * q, alpha=1 - q)
    # 몽글이: 박수·토닥
    pat = "괜찮아" in line or "또 하자" in line
    paste(f, cloud_char(90, "laugh"), 620 if seated else 1250, 380 + 12 * math.sin(t * 2), rot=(12 * math.sin(t * 10) if "짝" in line or pat else 3 * math.sin(t * 2)))
    if "짝" in line and dt < 1.2:
        for k in range(10):
            a = k * 0.63; r = 80 + 200 * ease(dt / 1.2)
            paste(f, sparkle(22, (255, 220, 110)), PX + r * math.cos(a), PY - 260 + 0.6 * r * math.sin(a), alpha=1 - dt / 1.2)
    if pat:
        paste(f, big_text("♥", 60, (255, 140, 170), (255, 255, 255)), 700, 260 + 10 * math.sin(t * 3))
    if ctx["sched"]:
        for w, act in (("변기에 쏙", "엉덩이 쏙!"), ("쏙!", "쏙!"), ("짝짝", "짝짝!"), ("안녕", "손 흔들기"), ("뽀득뽀득", "손 비비기"), ("마려워", "콩콩 뛰기")):
            if w in line: follow_badge(f, dt, act, INK); break
    quick_title(f, t, TITLE, INK)
    draw_caption(f, ctx["sched"], t, fg=INK)
    return f

def thumb_t(ctx):   # 표지: 변기에 '쏙' 앉는 순간
    return next((l["start"] + 0.4 for l in ctx["lines"] if "변기에 쏙" in l["text"]), 9)
