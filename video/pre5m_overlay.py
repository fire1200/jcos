"""pre5m_overlay: 미션편 화면 위 장치 (song.json "overlay_module": "pre5m_overlay", 설정은 "pre5m").
- 오른쪽 위 열쇠 칸 4개: 열쇠 획득 줄이 시작되면 하나씩 금빛으로 채워짐
- 보스가 나오면 보스 체력 칸 5개: 정답 줄이 시작될 때마다 한 칸씩 빠짐
- 생각 타이머 5초: 왼쪽 아래 큰 원 안에 5, 4, 3, 2, 1"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_C = {}
SS = 3


def _font(R, size):
    return ImageFont.truetype(R.FONT_DISPLAY, size)


def _np(im):
    return np.asarray(im, np.float32) / 255


def _key(d, cx, cy, s, fill, line):
    """세로로 선 열쇠: 위 고리, 아래로 몸통, 오른쪽 톱니 두 개 (s = 열쇠 높이)."""
    lw = max(2, int(s * .07))
    r = s * .2
    by = cy - s * .28
    d.ellipse([cx - r, by - r, cx + r, by + r], fill=fill, outline=line, width=lw)
    d.ellipse([cx - r * .45, by - r * .45, cx + r * .45, by + r * .45], fill=(40, 30, 60, 255))
    d.rectangle([cx - s * .055, by + r * .8, cx + s * .055, cy + s * .42], fill=fill, outline=line, width=lw)
    for k in (0, 1):
        y = cy + s * (.18 + k * .13)
        d.rectangle([cx + s * .05, y, cx + s * .18, y + s * .08], fill=fill, outline=line, width=max(1, lw // 2))


def keys_image(R, n, pop):
    k = ("keys", n, round(pop, 2))
    if k in _C:
        return _C[k]
    w, h = 560, 130
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], 36 * SS, fill=(40, 30, 60, 190))
    d.text((30 * SS, h * SS / 2), "열쇠", font=_font(R, 42 * SS), fill=(255, 226, 140, 255), anchor="lm")
    for i in range(4):
        x0, y0, b = (150 + i * 100) * SS, 21 * SS, 88 * SS
        got = i < n
        grow = (.18 * math.sin(math.pi * pop) if got and i == n - 1 else 0) * b
        d.rounded_rectangle([x0 - grow / 2, y0 - grow / 2, x0 + b + grow / 2, y0 + b + grow / 2], 20 * SS,
                            fill=(255, 196, 40, 255) if got else (70, 60, 90, 220),
                            outline=(255, 250, 220, 255) if got else (150, 140, 170, 200), width=4 * SS)
        if got:
            _key(d, x0 + b / 2, y0 + b / 2, b * .78, (255, 255, 255, 255), (150, 95, 10, 255))
        else:
            d.text((x0 + b / 2, y0 + b / 2 + 4 * SS), "?", font=_font(R, 54 * SS), fill=(170, 160, 190, 255), anchor="mm")
    out = _np(im.resize((w, h), Image.LANCZOS))
    _C[k] = out
    return out


def boss_image(R, hp):
    k = ("boss", hp)
    if k in _C:
        return _C[k]
    w, h = 560, 130
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], 36 * SS, fill=(40, 30, 60, 190))
    d.text((30 * SS, h * SS / 2), "보스", font=_font(R, 40 * SS), fill=(230, 180, 255, 255), anchor="lm")
    for i in range(5):
        x0 = (150 + i * 78) * SS
        full = i < hp
        d.rounded_rectangle([x0, 37 * SS, x0 + 64 * SS, 93 * SS], 14 * SS,
                            fill=(176, 92, 255, 255) if full else (90, 80, 110, 200),
                            outline=(255, 255, 255, 230) if full else (160, 150, 180, 160), width=4 * SS)
    out = _np(im.resize((w, h), Image.LANCZOS))
    _C[k] = out
    return out


def timer_image(R, n, frac):
    k = ("timer", n, round(frac, 2))
    if k in _C:
        return _C[k]
    D = 230
    im = Image.new("RGBA", (D * SS, D * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = 10 * SS
    d.ellipse([m, m, D * SS - m, D * SS - m], fill=(255, 253, 245, 245), outline=(255, 214, 64, 255), width=10 * SS)
    d.arc([m + 18 * SS, m + 18 * SS, D * SS - m - 18 * SS, D * SS - m - 18 * SS], -90, -90 + 360 * (1 - frac), fill=(255, 120, 60, 255), width=16 * SS)
    d.text((D * SS / 2, D * SS / 2 + 6 * SS), str(n), font=_font(R, 120 * SS), fill=(70, 45, 30, 255), anchor="mm")
    out = _np(im.resize((D, D), Image.LANCZOS))
    _C[k] = out
    return out


def draw(img, t, R, rc=False):
    P = R.CFG.get("pre5m", {})
    if rc:
        return
    boss_fx(img, t, R)
    # 열쇠 칸
    a0, a1 = P.get("hud_from", 0), (P.get("boss_fx") or [0, P.get("boss_from", 999) + .4])[1] - .4
    if a0 <= t < a1 + .4:
        keys = P.get("keys", [])
        n = sum(1 for x in keys if t >= x)
        pop = min(1, (t - keys[n - 1]) / .5) if n else 1
        a = R.ease((t - a0) / .5) * R.ease((a1 + .4 - t) / .4)
        R.over(img, keys_image(R, n, pop if pop < 1 else 1), R.W - 560 - 60, 110, a)
    # 보스 체력
    b0, b1 = P.get("boss_from", 999) + .4, P.get("hud_to", 0)
    if b0 <= t < b1:
        hp = 5 - sum(1 for x in P.get("hits", []) if t >= x)
        a = R.ease((t - b0) / .5) * R.ease((b1 - t) / .4)
        R.over(img, boss_image(R, hp), R.W - 560 - 60, 110, a)
    # 생각 타이머
    for s, e in P.get("timers", []):
        if s <= t < e:
            el = t - s
            n = max(1, 5 - int(el))
            a = R.ease(el / .25) * R.ease((e - t) / .25)
            pulse = 1 - (el % 1)
            im = timer_image(R, n, el / (e - s))
            R.over(img, im, 150, 600 - int(8 * pulse), a)


def boss_fx(img, t, R):
    """보스 등장 전환: 어두워지며 긴장 → 쿵! 번쩍 + 흔들림 → 큰 제목 「보스 등장!」과 규칙 한 줄."""
    fx = R.CFG.get("pre5m", {}).get("boss_fx")
    if not fx:
        return
    s, boom, e = fx
    if s <= t < boom:   # 점점 어두워지고 가장자리가 붉게 떨림
        p = (t - s) / (boom - s)
        img *= 1 - .45 * p ** 1.5
        if "vig" not in _C:
            yy, xx = np.mgrid[0:R.H, 0:R.W].astype(np.float32)
            d = np.sqrt(((xx - R.W / 2) / (R.W / 2)) ** 2 + ((yy - R.H / 2) / (R.H / 2)) ** 2)
            _C["vig"] = np.clip(d - .55, 0, 1)[..., None]
        img += _C["vig"] * np.array([.55, .12, .45], np.float32) * p * (.7 + .3 * math.sin(t * 40))
    if boom <= t < boom + .6:   # 흔들림
        k = (1 - (t - boom) / .6)
        dx, dy = int(26 * k * math.sin((t - boom) * 70)), int(16 * k * math.cos((t - boom) * 55))
        img[:] = np.roll(np.roll(img, dx, 1), dy, 0)
    if boom <= t < boom + .45:   # 번쩍
        a = 1 - (t - boom) / .45
        img[:] = img * (1 - .85 * a) + .85 * a
    if boom + .05 <= t < e:   # 제목
        T = R.tx()
        if "btitle" not in _C:
            _C["btitle"] = T.label("보스 등장!", R.FONT_DISPLAY, 190, None, (255, 236, 120), shadow=22, glow=((190, 90, 255), 34, .9))
            _C["brule"] = T.label("문제를 맞힐 때마다 보스 체력이 1칸씩 줄어요!", R.FONT_BODY, 52, "Bold", (255, 255, 255), shadow=14)
        a = R.ease((t - boom) / .3) * R.ease((e - t) / .4)
        ti, ru = _C["btitle"], _C["brule"]
        pop = 1 + .25 * max(0, 1 - (t - boom) / .35)
        if pop > 1.001:
            h, w = int(ti.shape[0] * pop), int(ti.shape[1] * pop)
            ti = np.asarray(Image.fromarray((ti * 255).astype(np.uint8), "RGBA").resize((w, h), Image.BILINEAR), np.float32) / 255
        img *= 1 - .25 * a
        R.over(img, ti, (R.W - ti.shape[1]) // 2, 300 - ti.shape[0] // 2, a)
        ra = R.ease((t - boom - .6) / .4) * R.ease((e - t) / .4)
        R.over(img, ru, (R.W - ru.shape[1]) // 2, 450, ra)
