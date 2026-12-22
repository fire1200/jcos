"""각 곡의 timing.csv로 유튜브 자막 파일(.srt)을 만듭니다.

    python3 make_srt.py      # out/<곡>.srt
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", os.path.join(HERE, "out"))
SONGS = ["prehistory_song", "samguk_rise_song", "samguk_war_song", "nambukguk_song", "goryeo_early_rap", "goryeo_late_rap", "joseon_early_rap", "joseon_late_rap", "modern_history_rap", "contemporary_history_rap", "science_3_1a_song", "science_3_1b_song", "science_3_2a_song", "science_3_2b_song", "science_4_1a_song", "science_4_1b_song", "science_4_2a_song", "science_4_2b_song", "science_5_1a_song", "science_5_1b_song", "science_5_2a_song", "science_5_2b_song", "science_6_1a_song", "science_6_1b_song", "science_6_2a_song", "science_6_2b_song", "short_6_joseon_early", "short_7_joseon_late", "short_8_modern", "short_9_contemporary", "short_0_prehistory", "short_1_samguk_rise", "short_2_samguk_war", "short_3_nambukguk", "short_4_goryeo_early", "short_5_goryeo_late", "geo_1_chase", "geo_2_pass", "math_4_formula", "math_5_formula", "math_6_formula", "math_2b_formula", "math_3a_formula", "math_3b_formula", "math_2a_formula", "math_4a_formula", "math_5a_formula", "math_6a_formula", "math_2d_formula", "math_2c_formula", "math_2t_formula", "math_3d_formula", "math_4n_formula", "math_4f_formula", "social_4a_cat", "social_4b_cat", "social_5a_cat", "social_5b_cat", "social_6a_cat", "social_6b_cat"] + [f"final_{g}{c}" for g in "3456" for c in "kmsh"] + ["heroes_song", "idioms_1", "idioms_2", "capitals_1", "capitals_2", "idioms_3", "idioms_4", "idioms_5", "capitals_3", "pre5m_full", "pre6m_full", "pre4m_full", "pre3m_full"]


import re

# 유튜브 자막은 분수를 위아래로 쓸 수 없어서 위 첨자 / 분수 빗금 / 아래 첨자로 숫자 분수처럼 씀 (1/5 → ¹⁄₅)
# 예전처럼 "5분의 1"로 쓰려면 SRT_FRAC=word
FRAC_RE = re.compile(r"(\d+)/(\d+)")
_SUP, _SUB = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"), str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def frac_text(text):
    if os.environ.get("SRT_FRAC") == "word":
        return FRAC_RE.sub(lambda m: f"{m.group(2)}분의 {m.group(1)}", text)
    return FRAC_RE.sub(lambda m: m.group(1).translate(_SUP) + "\u2044" + m.group(2).translate(_SUB), text)


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


os.makedirs(OUT, exist_ok=True)
for song in SONGS:
    if not os.path.exists(os.path.join(HERE, song, "timing.csv")):
        continue
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, song, "timing.csv"), encoding="utf-8-sig")) if r["text"].strip()]
    from final_cards import preroll
    off = preroll(song)   # 기말평가송: 맨 앞 핵심 미리보기만큼 뒤로
    path = os.path.join(OUT, song + ".srt")
    with open(path, "w", encoding="utf-8") as f:
        for i, r in enumerate(rows, 1):
            f.write(f"{i}\n{ts(float(r['start']) + off)} --> {ts(float(r['end']) + off)}\n{frac_text(r['text'])}\n\n")
    print(path, len(rows))
