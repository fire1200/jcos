"""22. 슝슝 눈썰매 — 눈 덮인 비탈. 0초에 언덕 꼭대기 썰매 위의 몽글이와 아기 몽이가 보이고, 첫 줄의 "슝!"에 바로 미끄러져 내려간다.
1절은 썰매를 끌고 영차영차 다시 올라가기, 후렴은 내려가며 왼쪽·오른쪽으로 기울기, 2절에 펭귄이 함께 탄다.
브리지에서 눈더미에 펑! 부딪혀 둘이 눈사람처럼 하얘지고, 마지막은 다시 "하나 둘 셋, 슝~"."""
import math, random
from kids.engine import *
from kids.fw_chars import baby
from kids.s2_chars import penguin
from kids.songs._dec import cur, count, since
TITLE = "슝슝 눈썰매"
INK = (70, 130, 210)
RND = random.Random(22)
FLAKES = [(RND.uniform(0, W), RND.uniform(0, H), RND.uniform(5, 11), RND.uniform(40, 90)) for _ in range(70)]
X0, Y0, X1, Y1 = 330, 470, 1650, 900        # 비탈 꼭대기 → 아래
BG = None
def setup(lines, total): return base_setup(lines, total)

def _bg():
    f = vgrad((190, 215, 245), (235, 245, 255)); g = ImageDraw.Draw(f)
    paste(f, sun(70, "smile"), 1650, 150)
    for x, s in ((1500, 120), (1750, 90), (300, 80)): paste(f, tree(s, (110, 160, 140)), x, 520 if x > 1000 else 300)
    g.polygon([(0, Y0 + 40), (X0, Y0 + 40), (X1 + 220, Y1 + 40), (W, Y1 + 40), (W, H), (0, H)], fill=(255, 255, 255, 255))
    g.polygon([(0, Y0 + 40), (X0, Y0 + 40), (X0, Y0 + 70), (0, Y0 + 70)], fill=(240, 246, 255, 255))
    return f

def _pos(p):
    return X0 + (X1 - X0) * p, Y0 + (Y1 - Y0) * p

def _sled(f, x, y, tilt, riders, snowy):
    ang = math.degrees(math.atan2(Y1 - Y0, X1 - X0)) * -1 + tilt
    paste(f, cloud_char(80, "laugh"), x + 70, y - 90, rot=ang)                      # 앞: 몽글이
    paste(f, baby(70, "hands_up" if abs(tilt) > 1 or riders == "yaho" else "clap", None, "laugh", (255, 120, 120)), x - 60, y - 130, rot=ang)
    if riders == "penguin": paste(f, penguin(48, "laugh", flap=0.6), x - 170, y - 70, rot=ang)
    g = ImageDraw.Draw(f)
    L = new_layer(360, 80, (230, 70, 80)); gl = ImageDraw.Draw(L)
    gl.rounded_rectangle([10, 10, 330, 50], 20, fill=(230, 70, 80, 255)); gl.arc([290, 0, 360, 70], 270, 90, fill=(200, 60, 70, 255), width=12)
    gl.line([30, 60, 320, 60], fill=(150, 150, 160, 255), width=8)
    paste(f, L, x, y - 10, rot=ang)
    if snowy:
        for k in range(14):
            paste(f, plain_cloud(18, (255, 255, 255), shadow=False), x - 120 + (k * 37) % 260, y - 200 + (k * 53) % 150)

def draw(t, ctx):
    global BG
    if BG is None: BG = _bg()
    f = BG.copy()
    sec, s0, idx, dt, line = cur(ctx, t)
    L = ctx["lines"]
    for x, y, r, sp in FLAKES:
        yy = (y + t * sp) % (H + 40) - 20
        paste(f, plain_cloud(int(r), (255, 255, 255), shadow=False), x + 20 * math.sin(t * 0.7 + x), yy, alpha=0.9)
    # 썰매 위치 p (0=꼭대기, 1=아래)
    first = L[0]["start"] if L else 2.0
    shoo = first + 1.2                                            # 첫 줄의 '슝'
    p, riders, tilt = 0.0, "two", 0.0
    if sec in ("Intro",) or t < (L[1]["start"] if len(L) > 1 else 10):
        p = 0.0 if t < shoo else min(1.0, ease((t - shoo) / 5.0))
    elif sec == "Verse 1":
        st = since(ctx, t, "하얀 언덕") or 0
        p = max(0.0, 1.0 - (since(ctx, t, "하얀 언덕") or 0) / 12.0) if "다 왔다" not in line else 0.0
    elif sec == "Verse 2":
        p = 0.0; riders = "penguin" if since(ctx, t, "펭귄") is not None else "two"
    elif sec == "Bridge":
        hit = since(ctx, t, "펑")
        p = 0.78 if hit is None else 0.8
    elif sec == "Outro":
        go = since(ctx, t, "슝~") ; p = 0.0 if go is None else min(1.0, ease(go / 4.0))
        riders = "penguin"
    else:   # Chorus: 내려가기를 되풀이
        p = ((t - s0) / 7.0) % 1.0; riders = "penguin" if since(ctx, t, "펭귄") is not None else "two"
        if "왼쪽" in line: tilt = 12 * math.sin(min(1, dt / 0.4) * math.pi / 2)
        if "오른쪽" in line: tilt = -12 * math.sin(min(1, dt / 0.4) * math.pi / 2)
        if "야호" in line: riders = "yaho" if riders == "two" else riders
    x, y = _pos(p)
    snowy = sec == "Bridge" and since(ctx, t, "펑") is not None
    if sec == "Bridge":
        g = ImageDraw.Draw(f); hx, hy = _pos(0.9)
        for k in range(5): paste(f, plain_cloud(70 - k * 8, (255, 255, 255)), hx + k * 30 - 60, hy - 40 - k * 10)
        hit = since(ctx, t, "펑")
        if hit is not None and hit < 1.0:
            for k in range(16):
                a = k * 0.39; r = 60 + 320 * ease(hit)
                paste(f, plain_cloud(26, (255, 255, 255)), hx + r * math.cos(a), hy - 80 + 0.6 * r * math.sin(a), alpha=1 - hit)
            paste(f, big_text("펑!", 130, (255, 255, 255), INK), hx, hy - 330)
    if sec == "Verse 1" and "다 왔다" not in line:                    # 썰매 끌고 걸어 올라가기
        bob = 10 * abs(math.sin(t * 6))
        paste(f, baby(70, "stand", None, "laugh", (255, 120, 120)), x + 160, y - 140 - bob)
        paste(f, cloud_char(70, "smile"), x + 280, y - 200 - bob)
        _sled(f, x, y, 0, "none", False) if False else None
        g = ImageDraw.Draw(f); g.rounded_rectangle([x - 160, y - 30, x + 160, y + 10], 20, fill=(230, 70, 80, 255))
        g.line([x + 160, y - 10, x + 230, y - 70], fill=(120, 90, 60, 255), width=6)
    else:
        _sled(f, x, y, tilt, riders, snowy)
        if 0.02 < p < 0.98 and sec != "Bridge":
            for k in range(6):
                paste(f, plain_cloud(14, (255, 255, 255), shadow=False), x - 200 - k * 40, y - 10 - k * 18 + 6 * math.sin(t * 9 + k), alpha=0.8 - k * 0.12)
    if ctx["sched"]:
        for w, act in (("슝", "두 팔 앞으로 슝!"), ("왼쪽", "왼쪽으로 기울~"), ("오른쪽", "오른쪽으로 기울~"), ("야호", "두 팔 번쩍!"), ("영차", "팔 흔들기"), ("하나 둘 셋", "하나 둘 셋!")):
            if w in line: follow_badge(f, dt, act, INK); break
    quick_title(f, t, TITLE, INK)
    draw_caption(f, ctx["sched"], t, fg=INK)
    return f

def thumb_t(ctx):   # 표지: 언덕을 슝 내려가는 순간 (첫 후렴 3초)
    return next((l["start"] + 3.0 for l in ctx["lines"] if "슝슝 눈썰매" in l["text"]), 29)
