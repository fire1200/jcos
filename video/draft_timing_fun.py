"""사자성어, 세계 수도 곡: 입력지 가사 + 음성 인식(asr_fine tsv)으로 timing.csv 초안.

python3 draft_timing_fun.py <곡폴더> <입력지.md> <asr.tsv> <shots-map.json>
"""
import csv, difflib, json, re, sys

song_dir, sheet, asr_path, mapping = sys.argv[1:5]
M = json.load(open(mapping))
lyr = re.search(r"### Lyrics\s*```\n(.*?)\n```", open(sheet).read(), re.S).group(1)
asr = [(float(a), b) for a, b in (l.rstrip("\n").split("\t", 1) for l in open(asr_path) if "\t" in l)]

NUM = [("삼, 이, 일", "3, 2, 1"), ("일곱 번", "7번"), ("여덟 번", "8번"), ("아홉 번", "9번"), ("한 번 살아나", "1번 살아나"),
       ("열 숟가락", "10숟가락"), ("백 번", "100번"), ("열 가운데 여덟아홉은", "10 가운데 8, 9는"), ("돌 하나로", "돌 1개로"),
       ("새 두 마리", "새 2마리"), ("두 가지", "2가지"), ("열 개", "10개"), ("오십 개", "50개"), ("셋씩 다섯씩", "3씩 5씩"),
       ("칠천 개", "7천 개"), ("열 나라", "10나라"), ("다섯 번", "5번"), ("도장 열 개", "도장 10개"),
       ("작심 세 시간", "작심 3시간"), ("십중 팔구", "십중팔구"),
       ("여섯 개", "6개"), ("워싱턴 디씨", "워싱턴 D.C."), ("서른 나라", "30개 나라")]


def digits(t):
    for a, b in NUM:
        t = t.replace(a, b)
    return t


def clean(line):
    line = re.sub(r"^[^:]{1,12}:\s*", "", line) if re.match(r"^[가-힣 ,]{1,12}:", line) else line
    echo = re.findall(r"\(([^)]*)\)\s*$", line)
    line = re.sub(r"\s*\([^)]*\)\s*$", "", line)
    if echo:
        line = f"{line} {echo[0]}"
    return line.strip()


rows, sec, spoken = [], None, False
verse_i = {"Verse 1": 0, "Verse 2": 0}
for raw in lyr.split("\n"):
    l = raw.strip()
    if not l:
        continue
    m = re.match(r"^\[(.*?)\]$", l)
    if m:
        tag = m.group(1)
        if tag.startswith("Spoken") or tag.startswith("Group"):
            spoken = True
            continue
        spoken = False
        sec = tag.split(":")[0].strip()
        continue
    text = digits(clean(l))
    if sec == "Intro":
        rows.append(dict(kind="intro", text=text, year="", event="", shots=M["intro"]))
    elif sec in ("Chorus", "Final Chorus"):
        rows.append(dict(kind="hook", text=text, year="", event="", shots=M["chorus"]))
    elif sec in ("Verse 1", "Verse 2", "Verse"):
        if spoken:
            g = M["gags"][0 if sec == "Verse 1" else 1]
            rows.append(dict(kind="line", text=text, year=M["years"][0 if sec == "Verse 1" else 1], event="", shots=g))
        else:
            k = verse_i[sec]; verse_i[sec] += 1
            n = (0 if sec == "Verse 1" else 5) + k
            rows.append(dict(kind="line", text=text, year=M["years"][0 if sec == "Verse 1" else 1],
                             event=f'{M["prefix"]}:{n + 1:02d}', shots=M["items"][n]))
    elif sec == "Quiz":
        q, a = re.split(r"(?<=3, 2, 1!)\s*", text, maxsplit=1) if "3, 2, 1!" in text else (text, "")
        rows.append(dict(kind="quiz", text=q, year=M["years"][-1], event="", shots=M["quiz"]))
        if a:
            rows.append(dict(kind="quizr", text=a, year=M["years"][-1], event="", shots=M["quiz"]))
    elif sec == "Outro":
        rows.append(dict(kind="outro", text=text, year="", event="", shots=M["outro"]))


def norm(s):
    return re.sub(r"[^가-힣0-9A-Za-z]", "", s)


# 가사 줄을 음성 인식 창에 맞추기 (창 시작 시각 = 줄 시작 근처)
t_prev = 0.0
starts = []
# 장난 장면이 그림 여러 장이면 줄마다 한 장씩
for i, r in enumerate(rows):
    sh = r["shots"].split()
    if len(sh) > 1 and r["event"] == "" and r["kind"] == "line":
        k = sum(1 for x in rows[:i] if x["shots"] == r["shots"])
        r["_shot"] = sh[min(k, len(sh) - 1)]
for r in rows:
    if "_shot" in r:
        r["shots"] = r.pop("_shot")
for r in rows:
    if r["kind"] == "quizr":   # 답은 질문 3초쯤 뒤 ("3, 2, 1!" 다음)
        starts.append(t_prev + 3.3); t_prev = t_prev + 3.0
        continue
    target = norm(r["text"].replace("3, 2, 1", "삼이일"))[:8]
    best, bt = -1, None
    for t, txt in asr:
        if t < t_prev + 1.0 or t > t_prev + 16:
            continue
        s = difflib.SequenceMatcher(None, target, norm(txt)[:10]).ratio()
        if s > best + 0.05:
            best, bt = s, t
    if bt is None:
        bt = t_prev + 2.5
    starts.append(bt + 0.3)
    t_prev = bt
dur = asr[-1][0] + 4 if asr else 0
out = []
for i, r in enumerate(rows):
    st = starts[i]
    en = starts[i + 1] if i + 1 < len(rows) else min(st + 4, dur)
    out.append([f"{st:.2f}", f"{en:.2f}", r["kind"], r["text"], r["year"], r["event"], r["shots"]])
with open(f"{song_dir}/timing.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["start", "end", "kind", "text", "year", "event", "shots"]); w.writerows(out)
print(song_dir, len(out), "rows")
