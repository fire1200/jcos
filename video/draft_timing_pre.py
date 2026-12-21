"""방학특강 미션편 timing.csv 초안: 대본(한글 읽기) + 음성 인식 tsv → pre{g}m_mission, pre{g}m_quiz
python3 draft_timing_pre.py <학년> <미션 asr.tsv> <문제 asr.tsv>"""
import csv, difflib, os, re, sys
from pre_lyrics import T

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "songs", "winter_pre346_math_suno_20261221.md")
g = int(sys.argv[1])
D = T[g]
md = open(SHEET).read()


def lyrics(fn):
    i = md.index(f"파일: `{fn}`")
    return re.search(r"\*\*Lyrics\*\*\s*```\n(.*?)\n```", md[i:], re.S).group(1)


def parse(text, song):
    rows, sec, shout = [], None, False
    unit = -1
    for raw in text.split("\n"):
        l = raw.strip()
        if not l or l == "(pause)":
            continue
        m = re.match(r"^\[(.*?)\]$", l)
        if m:
            tag = m.group(1)
            if tag.startswith("Group shout"):
                shout = True
            elif tag.startswith("Spoken"):
                shout = False
            elif tag.startswith("Instrumental"):
                pass
            else:
                sec, shout = tag.split(":")[0].strip(), False
                if sec.startswith("Verse"):
                    unit += 1
            continue
        if song == "mission":
            if sec == "Intro":
                kind = "intro"
            elif sec == "Outro":
                kind = "outro"
            else:
                kind = "hook" if shout else "line"
        else:
            if sec == "Intro":
                kind = "intro"
            elif sec == "Outro":
                kind = "outro"
            else:
                kind = "quiz" if not rows or rows[-1]["kind"] != "quiz" else "quizr"
        rows.append(dict(read=l, kind=kind, unit=unit))
    return rows


def norm(s):
    return re.sub(r"[^가-힣0-9A-Za-z]", "", s)


def align(rows, asr):
    t_prev, starts = -1.0, []
    for r in rows:
        target = norm(re.sub(r"^[^:]{1,6}:\s*", "", r["read"]))[:9]
        best, bt = -1, None
        for t, txt in asr:
            if t < t_prev + .8 or t > t_prev + 16:
                continue
            s = difflib.SequenceMatcher(None, target, norm(txt)[:11]).ratio()
            if s > best + .05:
                best, bt = s, t
        if bt is None:
            bt = t_prev + 2.5
        starts.append(max(0, bt + .3)); t_prev = bt
    return starts


for song, path in (("mission", sys.argv[2]), ("quiz", sys.argv[3])):
    asr = [(float(a), b) for a, b in (l.rstrip("\n").split("\t", 1) for l in open(path) if "\t" in l)]
    rows = parse(lyrics(f"특강-{g}수학-{'미션' if song == 'mission' else '문제'}.mp3"), song)
    disp = D[song]
    assert len(rows) == len(disp), (song, len(rows), len(disp))
    st = align(rows, asr)
    dur = asr[-1][0] + 4
    if st[-1] > dur - 6:   # 초안이 곡 길이를 넘으면 곡 안으로 고르게 줄임 (싱크 때 다시 찍음)
        k = (dur - 6 - st[0]) / max(1e-6, st[-1] - st[0])
        st = [st[0] + (x - st[0]) * k for x in st]
    out = []
    keyn = 0
    for i, (r, text) in enumerate(zip(rows, disp)):
        en = st[i + 1] if i + 1 < len(rows) else min(st[i] + 5, dur)
        if song == "mission":
            gag = text.startswith("뭉치:") or text.startswith("솜이:")
            if r["kind"] == "intro":
                shot = "pre5m_01"
            elif r["kind"] == "outro":
                shot = "pre5m_03"
            elif r["kind"] == "hook":
                keyn += 1
                shot = "pre5m_04" if keyn == 4 else "pre5m_01"
            else:
                shot = "pre5m_02" if gag else f"pre{g}m_k{r['unit'] + 1}"
            year = D["units"][r["unit"]] if r["unit"] >= 0 and r["kind"] in ("line", "hook") else ""
        else:
            shot = {"intro": "pre5m_03", "quiz": "pre5m_03", "quizr": "pre_board", "outro": "pre5m_04"}[r["kind"]]
            year = "보스 문제" if r["kind"] in ("quiz", "quizr") else ""
        out.append([f"{st[i]:.2f}", f"{en:.2f}", r["kind"], text, year, "", shot])
    d = os.path.join(HERE, f"pre{g}m_{song}")
    with open(os.path.join(d, "timing.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["start", "end", "kind", "text", "year", "event", "shots"]); w.writerows(out)
    print(d, len(out))
