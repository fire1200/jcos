"""사자성어, 세계 수도 시리즈 썸네일 (1280×720).
왼쪽 색 판에 시리즈 띠 + 큰 제목 + 예시 칩, 오른쪽에 장면 그림.

    python3 make_fun_thumbs.py idioms_1 [idioms_2 ...]
결과: <곡 폴더>/out/썸네일.jpg
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "short_0_prehistory", "assets", "fonts")
W, H = 1280, 720

# 곡 폴더: (그림, 시리즈 띠, 제목 1줄, 제목 2줄(강조), 칩들, 아래 작은 글, 판 색, 강조 색)
SPEC = {
    "idioms_1": ("I1_03", "초등 필수 사자성어", "숫자 사자성어", "10개 한 번에!", ["一石二鳥 일석이조", "七顚八起 칠전팔기"],
                 "사자가 알려 주는 사자성어 1편", (24, 58, 40), (255, 214, 64)),
    "idioms_2": ("I2_09", "초등 필수 사자성어", "동물 사자성어", "10개 한 번에!", ["龍頭蛇尾 용두사미", "畫龍點睛 화룡점정"],
                 "사자가 알려 주는 사자성어 2편", (70, 34, 20), (255, 196, 70)),
    "capitals_1": ("W1_04", "세계 나라와 수도", "아시아 수도", "10개 나라 도장 쾅!", ["베트남 수도는 호찌민?", "튀르키예는 이스탄불?"],
                   "지구 한 바퀴 냥냥 여행 1편", (16, 44, 88), (255, 214, 64)),
    "capitals_2": ("W2_04", "세계 나라와 수도", "유럽 수도", "10개 나라 도장 쾅!", ["파리 · 로마 · 런던", "포르투갈 수도는?"],
                   "지구 한 바퀴 냥냥 여행 2편", (60, 24, 70), (255, 206, 90)),
    "idioms_3": ("I3_06", "초등 필수 사자성어", "공부 사자성어", "10개 한 번에!", ["大器晩成 대기만성", "有備無患 유비무환"],
                 "사자가 알려 주는 사자성어 3편", (24, 50, 96), (255, 214, 64)),
    "idioms_4": ("I4_06", "초등 필수 사자성어", "마음 사자성어", "10개 한 번에!", ["易地思之 역지사지", "竹馬故友 죽마고우"],
                 "사자가 알려 주는 사자성어 4편", (96, 30, 62), (255, 206, 90)),
    "idioms_5": ("I5_07", "초등 필수 사자성어", "교훈 사자성어", "10개 한 번에!", ["苦盡甘來 고진감래", "靑出於藍 청출어람"],
                 "사자가 알려 주는 사자성어 5편", (28, 72, 72), (255, 214, 64)),
    "capitals_3": ("W3_12", "세계 나라와 수도", "세 대륙 수도", "함정 수도 6개!", ["미국 수도는 뉴욕?", "오스트레일리아는 시드니?"],
                   "지구 한 바퀴 냥냥 여행 3편", (20, 72, 52), (255, 214, 64)),
    "pre5m_full": ("pre5m_01", "방학특강 선행학습", "새 학년 미리 보기", "예비 5학년 수학", ["혼합 계산 · 약수 · 약분", "보스 문제 5개 풀이"],
                   "암호 상자를 열어라! 열쇠 4개 미션", (24, 52, 110), (255, 214, 64)),
    "pre6m_full": ("pre5m_01", "방학특강 선행학습", "새 학년 미리 보기", "예비 6학년 수학", ["분수 나눗셈 · 비와 비율", "보스 문제 5개 풀이"],
                   "암호 상자를 열어라! 열쇠 4개 미션", (40, 90, 60), (255, 214, 64)),
    "pre4m_full": ("pre5m_01", "방학특강 선행학습", "새 학년 미리 보기", "예비 4학년 수학", ["큰 수 · 각도 · 나머지", "보스 문제 5개 풀이"],
                   "암호 상자를 열어라! 열쇠 4개 미션", (110, 40, 80), (255, 214, 64)),
    "pre3m_full": ("pre5m_01", "방학특강 선행학습", "새 학년 미리 보기", "예비 3학년 수학", ["받아올림 · 직사각형 · 분수", "보스 문제 5개 풀이"],
                   "암호 상자를 열어라! 열쇠 4개 미션", (30, 90, 120), (255, 214, 64)),
}


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight:
        f.set_variation_by_name(weight)
    return f


def fit(draw, text, fname, size, maxw, weight=None):
    while size > 20:
        f = font(fname, size, weight)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return font(fname, size, weight)


def make(song):
    img_name, band, t1, t2, chips, sub, base, accent = SPEC[song]
    src = Image.open(os.path.join(HERE, song, "images", img_name + ".png")).convert("RGB")
    # 오른쪽 그림: 높이에 맞추고 오른쪽 62%를 보여 줌
    s = H / src.height
    pic = src.resize((int(src.width * s), H), Image.LANCZOS)
    x0 = pic.width - int(W * .64)
    pic = pic.crop((x0, 0, x0 + int(W * .64), H))
    cv = Image.new("RGB", (W, H), base)
    cv.paste(pic, (W - pic.width, 0))
    # 판과 그림 사이를 부드럽게
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for x in range(W):
        a = 255 if x < W * .40 else max(0, int(255 * (1 - (x - W * .40) / (W * .16))))
        d.line([(x, 0), (x, H)], fill=a)
    cv.paste(Image.new("RGB", (W, H), base), (0, 0), m)
    d = ImageDraw.Draw(cv)
    L, maxw = 56, int(W * .52)
    # 시리즈 띠
    fb = font("NotoSansKR.ttf", 40, "Black")
    bw = d.textlength(band, font=fb) + 56
    d.rounded_rectangle([L, 62, L + bw, 128], 33, fill=accent)
    d.text((L + 28, 95), band, font=fb, fill=base, anchor="lm")
    # 큰 제목
    f1 = fit(d, t1, "BlackHanSans-Regular.ttf", 132, maxw)
    d.text((L, 150), t1, font=f1, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    f2 = fit(d, t2, "BlackHanSans-Regular.ttf", 92, maxw)
    d.text((L, 300), t2, font=f2, fill=accent, stroke_width=5, stroke_fill=(0, 0, 0))
    # 예시 칩
    y = 440
    fc = font("NotoSansKR.ttf", 40, "Bold")
    for c in chips:
        cw = d.textlength(c, font=fc) + 44
        d.rounded_rectangle([L, y, L + cw, y + 66], 18, fill=(255, 255, 255))
        d.text((L + 22, y + 33), c, font=fc, fill=base, anchor="lm")
        y += 80
    # 아래 작은 글
    fs = font("NotoSansKR.ttf", 30, "Medium")
    d.text((L, H - 46), sub, font=fs, fill=(235, 235, 235), anchor="lm")
    out = os.path.join(HERE, song, "out")
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "썸네일.jpg")
    cv.save(p, quality=92)
    print(p)


if __name__ == "__main__":
    for s in sys.argv[1:] or list(SPEC):
        make(s)
