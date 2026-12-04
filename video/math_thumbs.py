"""수학 공식송 썸네일 (1280×720): 오른쪽 강아지 그림 + 왼쪽 공식 카드 + 큰 제목.

    python3 math_thumbs.py <폰트 폴더> <출력 폴더>
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from math_panel import MathPanel

FD, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
BODY = os.path.join(FD, "NotoSansKR.ttf")
DISP = os.path.join(FD, "BlackHanSans-Regular.ttf")
# 곡 폴더, 그림, 배지, 제목 두 줄, 카드, 파일 이름
THUMBS = [
    ("math_4_formula", "m4_06", "4학년 2학기 수학", ["사각형", "공식송!"],
     dict(title="마름모", lines=["네 변의 길이가", "모두 같다"], shape="quad", kw=dict(kind="rhom")), "썸네일_수학4_사각형공식송.jpg"),
    ("math_5_formula", "m5_03", "5학년 2학기 수학", ["6 · 12 · 8", "공식송!"],
     dict(title="직육면체", lines=["면 6 · 모서리 12", "꼭짓점 8"], shape="cuboid", kw=dict(mode="all")), "썸네일_수학5_육십이팔공식송.jpg"),
    ("math_6_formula", "m6_08", "6학년 2학기 수학", ["3.14", "공식송!"],
     dict(title="원의 넓이", lines=["반지름 × 반지름", "× 원주율"], shape="circle", kw=dict(mode="area")), "썸네일_수학6_삼점일사공식송.jpg"),
    ("math_2b_formula", "m2_03", "2학년 2학기 수학", ["100 · 60 · 24", "공식송!"],
     dict(title="시간", lines=["1시간 = 60분", "하루 = 24시간"], shape="clock", kw=dict(mode="60")), "썸네일_수학2-2_백육십스물넷공식송.jpg"),
    ("math_3b_formula", "m3b_04", "3학년 2학기 수학", ["천! 천! 천!", "공식송!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("1 L = 1000 mL", (225, 35, 45)), ("1 kg = 1000 g", (40, 110, 220)), ("1 t = 1000 kg", (40, 150, 70))])), "썸네일_수학3-2_천천천공식송.jpg"),
    ("math_3a_formula", "m3a_07", "3학년 1학기 수학", ["10 · 1000 · 60", "공식송!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("1 cm = 10 mm", (225, 35, 45)), ("1 km = 1000 m", (40, 110, 220)), ("1분 = 60초", (40, 150, 70))])), "썸네일_수학3-1_십천육십공식송.jpg"),
    ("math_2a_formula", "m21_03", "2학년 1학기 수학", ["삼! 사! 백!", "공식송!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("삼각형: 꼭짓점 3", (225, 35, 45)), ("사각형: 꼭짓점 4", (40, 110, 220)), ("10이 10개 = 100", (40, 150, 70))])), "썸네일_수학2-1_삼사백공식송.jpg"),
    ("math_5a_formula", "m51_07", "5학년 1학기 수학", ["넓이 공식", "나누기 2!"],
     dict(title="삼각형의 넓이", lines=[], shape="area", kw=dict(kind="tri")), "썸네일_수학5-1_넓이공식송.jpg"),
    ("math_4a_formula", "m41_04", "4학년 1학기 수학", ["90 · 180 · 360", "공식송!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("직각 = 90°", (225, 35, 45)), ("삼각형 = 180°", (40, 110, 220)), ("사각형 = 360°", (40, 150, 70))])), "썸네일_수학4-1_구십백팔십삼백육십공식송.jpg"),
    ("math_6a_formula", "m61_09", "6학년 1학기 수학", ["×2 · +2 · ×3", "공식송!"],
     dict(title="각기둥", lines=[], shape="prismtable", kw=dict()), "썸네일_수학6-1_각기둥공식송.jpg"),
    ("math_2d_formula", "m2d_05", "2학년 수학 심화", ["더하기 1!", "정각 먼저!"],
     dict(title="날짜 세기", lines=[], shape="days", kw=dict(mode="formula")), "썸네일_수학2-심화_더하기일정각먼저.jpg"),
    ("math_2t_formula", "m2t_02", "2학년 수학 심화 · 시간", ["정각까지", "깡충!"],
     dict(title="긴바늘 읽기", lines=[], shape="x5", kw=dict()), "썸네일_수학2-심화2_시간.jpg"),
    ("math_3d_formula", "m3d_03", "3학년 수학 심화 · 분수", ["분모 크면", "작아진다!"],
     dict(title="단위분수 비교", lines=[], shape="pizzas", kw=dict()), "썸네일_수학3-심화_분수.jpg"),
    ("math_2c_formula", "m2c_05", "2학년 수학 심화 · 달력", ["짚어서", "세자!"],
     dict(title="3월 4일 ~ 6일", lines=[], shape="cal", kw=dict(mo=3, hl=(4, 5, 6), cap="모두 3번")), "썸네일_수학2-심화1_달력.jpg"),
    ("social_4a_cat", "so4a_03", "4학년 2학기 사회", ["우리가", "주인이냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("민주주의 · 다수결", (40, 110, 220)), ("주민 참여 · 공공 기관", (225, 35, 45)), ("희소성 · 현명한 선택", (40, 150, 70))])), "썸네일_사회4-상_우리가주인이냥.jpg"),
    ("social_4b_cat", "so4b_05", "4학년 2학기 사회", ["세상이", "바뀐다냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("저출산 · 고령화", (40, 110, 220)), ("정보화 · 세계화", (225, 35, 45)), ("편견 말고 이해!", (40, 150, 70))])), "썸네일_사회4-하_세상이바뀐다냥.jpg"),
    ("social_5a_cat", "so5a_03", "5학년 1학기 사회", ["국토", "보물찾기냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("삼면이 바다 · 반도", (40, 110, 220)), ("영토 · 영해 · 영공", (225, 35, 45)), ("영동 · 영서 · 영남", (40, 150, 70))])), "썸네일_사회5-상_우리국토보물찾기냥.jpg"),
    ("social_5b_cat", "so5b_04", "5학년 1학기 사회", ["산 넘고", "물 건너냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("동고서저", (40, 110, 220)), ("사계절 · 장마 · 북서풍", (225, 35, 45)), ("도시화 · 일일 생활권", (40, 150, 70))])), "썸네일_사회5-하_산넘고물건너냥냥국토.jpg"),
    ("social_6a_cat", "so6a_04", "6학년 2학기 사회", ["지구", "한 바퀴냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("6대륙 · 5대양", (40, 110, 220)), ("위도 · 경도", (225, 35, 45)), ("기후 따라 다른 생활", (40, 150, 70))])), "썸네일_사회6-상_지구한바퀴냥냥여행.jpg"),
    ("social_6b_cat", "so6b_02", "6학년 2학기 사회", ["평화", "지킴이냥!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("독도는 우리 땅", (40, 110, 220)), ("평화 통일", (225, 35, 45)), ("지속 가능한 미래", (40, 150, 70))])), "썸네일_사회6-하_평화지킴이냥냥단.jpg"),
    ("math_4n_formula", "e4n_09", "4학년 수학 심화 · 나눗셈", ["모자라면 줄여", "남으면 늘려!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("몇십으로 어림", (40, 110, 220)), ("0을 가리고 나눠", (225, 35, 45)), ("모자라면 줄여", (40, 150, 70)), ("남으면 늘려", (150, 60, 190))])), "썸네일_수학4-심화1_사탕봉지탐정단.jpg"),
    ("math_4f_formula", "e4f_03", "4학년 수학 심화 · 분수", ["조각 수만", "세면 끝!"],
     dict(title="오늘의 암호", lines=[], shape="summary", kw=dict(items=[("2/5 + 1/5 = 3/5", (40, 110, 220)), ("분모는 그대로!", (225, 35, 45)), ("1 = 5/5", (40, 150, 70))])), "썸네일_수학4-심화2_피자조각탐정단.jpg"),
    ("final_3k", "f3k_02", "3학년 2학기 국어 기말평가", ['국어 기말', '탐정냥!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("국어사전: ㄱ·ㄴ·ㄷ", (40, 110, 220)), ("중심 문장", (225, 35, 45)), ("소리·모양 흉내", (40, 150, 70))])), "썸네일_기말-3국어.jpg"),
    ("final_3m", "f3m_03", "3학년 2학기 수학 기말평가", ['수학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("올림 잊지 마!", (40, 110, 220)), ("지름 = 반지름 × 2", (225, 35, 45)), ("1 L = 1000 mL", (40, 150, 70))])), "썸네일_기말-3수학.jpg"),
    ("final_3s", "f3s_04", "3학년 2학기 과학 기말평가", ['과학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("고체·액체·기체", (40, 110, 220)), ("침식·운반·퇴적", (225, 35, 45)), ("소리는 떨림", (40, 150, 70))])), "썸네일_기말-3과학.jpg"),
    ("final_3h", "f3h_04", "3학년 2학기 사회 기말평가", ['사회 기말', '햄햄 정리!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("환경 따라 다른 삶", (40, 110, 220)), ("옛날과 오늘날", (225, 35, 45)), ("다양한 가족", (40, 150, 70))])), "썸네일_기말-3사회.jpg"),
    ("final_4k", "f4k_04", "4학년 2학기 국어 기말평가", ['사실이냥', '의견이냥!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("사실 vs 의견", (40, 110, 220)), ("인물·사건·배경", (225, 35, 45)), ("높임: 진지, 드신다", (40, 150, 70))])), "썸네일_기말-4국어.jpg"),
    ("final_4m", "f4m_02", "4학년 2학기 수학 기말평가", ['수학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("2/7 + 3/7 = 5/7", (40, 110, 220)), ("정삼각형 60°", (225, 35, 45)), ("마름모·평행", (40, 150, 70))])), "썸네일_기말-4수학.jpg"),
    ("final_4s", "f4s_05", "4학년 2학기 과학 기말평가", ['과학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("증발·끓음·응결", (40, 110, 220)), ("그림자·거울", (225, 35, 45)), ("현무암·화강암", (40, 150, 70))])), "썸네일_기말-4과학.jpg"),
    ("final_4h", "f4h_01", "4학년 2학기 사회 기말평가", ['사회 기말', '햄햄 정리!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("민주주의·다수결", (40, 110, 220)), ("희소성·생산·소비", (225, 35, 45)), ("편견 말고 존중", (40, 150, 70))])), "썸네일_기말-4사회.jpg"),
    ("final_5k", "f5k_03", "5학년 2학기 국어 기말평가", ['근거', '탐정냥!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("주장에는 근거", (40, 110, 220)), ("발이 넓다 관용 표현", (225, 35, 45)), ("여정·견문·감상", (40, 150, 70))])), "썸네일_기말-5국어.jpg"),
    ("final_5m", "f5m_07", "5학년 2학기 수학 기말평가", ['수학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("반올림은 5부터", (40, 110, 220)), ("합동·선대칭·점대칭", (225, 35, 45)), ("평균 = 합 ÷ 개수", (40, 150, 70))])), "썸네일_기말-5수학.jpg"),
    ("final_6k", "f6k_07", "6학년 2학기 국어 기말평가", ['논설문', '탐정냥!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("서론·본론·결론", (40, 110, 220)), ("근거는 타당하게", (225, 35, 45)), ("출처 확인", (40, 150, 70))])), "썸네일_기말-6국어.jpg"),
    ("final_6m", "f6m_07", "6학년 2학기 수학 기말평가", ['수학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("3/4 ÷ 1/4 = 3", (40, 110, 220)), ("비례식·비례배분", (225, 35, 45)), ("원주 = 지름 × 3.14", (40, 150, 70))])), "썸네일_기말-6수학.jpg"),
    ("final_6s", "f6s_04", "6학년 2학기 과학 기말평가", ['과학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("병렬·전자석", (40, 110, 220)), ("계절과 태양 고도", (225, 35, 45)), ("연소의 세 조건", (40, 150, 70))])), "썸네일_기말-6과학.jpg"),
    ("final_6h", "f6h_07", "6학년 2학기 사회 기말평가", ['사회 기말', '햄햄 정리!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("6대륙 5대양", (40, 110, 220)), ("독도·평화 통일", (225, 35, 45)), ("비정부 기구", (40, 150, 70))])), "썸네일_기말-6사회.jpg"),
    ("final_5s", "f5s_05", "5학년 2학기 과학 기말평가", ['과학 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("생산자·분해자", (40, 110, 220)), ("속력 = 거리 ÷ 시간", (225, 35, 45)), ("산성·염기성", (40, 150, 70))])), "썸네일_기말-5과학.jpg"),
    ("final_5h", "f5h_04", "5학년 2학기 사회 기말평가", ['역사 기말', '한 바퀴!'],
     dict(title="꼭 알아야 할 핵심", lines=[], shape="summary", kw=dict(items=[("고조선 → 조선", (40, 110, 220)), ("세종 대왕 훈민정음", (225, 35, 45)), ("1945년 광복", (40, 150, 70))])), "썸네일_기말-5사회.jpg"),
]


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        f.set_variation_by_name(weight)
    return f


for song, img, badge, lines, card, name in THUMBS:
    if os.environ.get("ONLY") and os.environ["ONLY"] not in song:
        continue
    W, H = 1280, 720
    bg = Image.open(os.path.join(HERE, song, "images", img + ".png")).convert("RGB")
    k = max(W / bg.width, H / bg.height) * 1.12   # 조금 키워서 강아지를 크게
    bg = bg.resize((int(bg.width * k), int(bg.height * k)))
    im = bg.crop((bg.width - W, (bg.height - H) // 2 - 20, bg.width, (bg.height - H) // 2 - 20 + H)).convert("RGBA")
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle((0, 0, 470, H), fill=(255, 244, 214, 235))
    im.alpha_composite(shade)
    im.alpha_composite(MathPanel(BODY, 600, 760).draw(**card).resize((306, 388), Image.LANCZOS), (82, 322))
    d = ImageDraw.Draw(im)
    bf = font(BODY, 38, "Black")
    bw = d.textlength(badge, font=bf)
    d.rounded_rectangle((36, 22, 36 + bw + 48, 82), 30, fill=(225, 35, 45), outline=(255, 255, 255), width=5)
    d.text((60, 52), badge, font=bf, fill=(255, 255, 255), anchor="lm")
    y = 88
    for i, ln in enumerate(lines):
        size = 100
        f = font(BODY, size, "Black")
        while d.textlength(ln, font=f) > 410:
            size -= 4
            f = font(BODY, size, "Black")
        d.text((40, y), ln, font=f, fill=(255, 255, 255) if i == 0 else (255, 226, 80), stroke_width=11, stroke_fill=(40, 25, 20))
        y += size + 14
    im.convert("RGB").save(os.path.join(OUT, name), quality=92)
    print(name)
