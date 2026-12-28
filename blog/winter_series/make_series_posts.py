"""블로그 글 초안 12개와 글에 넣을 그림을 만든다.
방학특강 수학 미션편 4개 (예비 3~6학년), 사자성어 50 5개, 세계 나라와 수도 3개.

python3 blog/winter_series/make_series_sheets.py   # 학습지 PDF와 미리 보기 먼저
python3 blog/winter_series/make_series_posts.py    # 글과 그림
python3 blog/winter_series/make_series_posts.py --zip <폴더>   # 블로그 올리기 묶음 zip 4개

글: blog/winter_series/posts/<글 폴더>/글_초안.md, 그림: 같은 폴더 img/
영상 장면: 완성 영상이 있으면 그 영상에서, 없으면 render.py --still 로 뽑는다 (FORCE=1 이면 다시 뽑음).
"""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from series_data import IDIOM_EP, CAP_EP, MISSION, OX, V, idioms, capitals, quiz, timing  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
PREV = os.path.join(OUT, "preview")
POSTS = os.path.join(HERE, "posts")
COURSE = os.path.join(ROOT, "blog", "winter_course")
FORCE = os.environ.get("FORCE") == "1"

# ───────────────────────── 글 목록 ─────────────────────────
M_SONG = {g: (f"pre{g}m_full", f"방학특강_예비{g}수학_1080p.mp4") for g in (5, 6, 4, 3)}
I_SONG = {1: ("idioms_1", "사자성어1숫자_1080p.mp4"), 2: ("idioms_2", "사자성어2동물_1080p.mp4"),
          3: ("idioms_3", "사자성어3공부_1080p.mp4"), 4: ("idioms_4", "사자성어4마음_1080p.mp4"), 5: ("idioms_5", "사자성어5교훈_1080p.mp4")}
C_SONG = {1: ("capitals_1", "세계수도1아시아_1080p.mp4"), 2: ("capitals_2", "세계수도2유럽_1080p.mp4"), 3: ("capitals_3", "세계수도3아메리카아프리카오세아니아_1080p.mp4")}

M_DIR = {g: f"미션편_예비{g}학년" for g in MISSION}
I_DIR = {ep: f"사자성어_{ep}편{IDIOM_EP[ep]['short']}" for ep in IDIOM_EP}
C_NAME = {1: "아시아", 2: "유럽", 3: "아메리카아프리카오세아니아"}
C_DIR = {ep: f"세계수도_{ep}편{C_NAME[ep]}" for ep in CAP_EP}

M_NEXT = {5: "5학년 1학기", 6: "6학년 1학기", 4: "4학년 1학기", 3: "3학년 1학기"}
M_NOW = {5: "4학년", 6: "5학년", 4: "3학년", 3: "2학년"}
# 12/27 유튜브 예약 확인본 (방학특강_예약점검과_검색노출_20261227.md): 12/29, 12/31, 1/3, 1/5 모두 18:00
M_LONG = {5: "12월 29일(화)", 6: "12월 31일(목)", 4: "1월 3일(일)", 3: "1월 5일(화)"}
M_PUBLISH_ORDER = [5, 6, 4, 3]
M_VID = {5: "uC14tZhtbek", 6: "7mqJ_WiTorM", 4: "tl_Tt_Czdms", 3: "VmN2UoAlGJs"}
BLOG = "https://blog.naver.com/bhdasul002/"
COURSE_A_POST = {3: BLOG + "224529291987", 4: BLOG + "224529300762", 5: BLOG + "224529302925", 6: BLOG + "224529304597"}
DIAG_POST = {3: BLOG + "224529305889"}  # 4~6학년 진단지는 공개(12/27 18시) 뒤에 주소를 넣는다
# 영상 속 뭉치의 실수 4개 (단원 순서): (질문, 뭉치의 답, 왜 틀렸나, 바른 풀이). 장면 시간은 timing.csv 의 「뭉치:」 줄에서 읽는다.
MISTAKE = {
    5: [("10 + 2 × 3은 36일까요?", "36", "앞에서부터 10 + 2 = 12를 하고 × 3을 했어요.",
         "곱셈이 덧셈보다 먼저예요. 2 × 3 = 6, 10 + 6 = **16**"),
        ("24는 12의 약수일까요?", "약수다", "12를 2배 한 수라서 약수라고 생각했어요.",
         "약수는 12를 나누어떨어지게 하는 수라서 12보다 클 수 없어요. 12의 약수는 **1, 2, 3, 4, 6, 12**이고, 24는 12의 **배수**예요"),
        ("1/2 + 1/3은 2/5일까요?", "2/5", "분자끼리, 분모끼리 그냥 더했어요.",
         "분모가 다르면 통분부터 해요. 1/2 + 1/3 = 3/6 + 2/6 = **5/6**"),
        ("밑변 6, 높이 4인 삼각형의 넓이는 24일까요?", "24", "밑변 × 높이에서 멈췄어요.",
         "삼각형은 꼭 ÷ 2를 해요. 6 × 4 ÷ 2 = **12**")],
    6: [("2/5 ÷ 3은 6/5일까요?", "6/5", "나누기인데 분자에 3을 곱했어요.",
         "나누면 작아져야 해요. ÷ 3은 × 1/3이라서 2/5 × 1/3 = **2/15**"),
        ("6.4 ÷ 2는 32일까요?", "32", "소수점을 잊었어요.",
         "자연수처럼 64 ÷ 2 = 32를 하고, 몫의 소수점은 나누어지는 수 바로 위에 찍어요. 답은 **3.2**"),
        ("3 : 5와 5 : 3은 같을까요?", "같다", "같은 두 수가 들어 있으니 같은 비라고 생각했어요.",
         "비는 순서가 바뀌면 다른 비예요. 3 : 5는 기준량이 5라서 비율이 3/5 = **0.6**, 5 : 3은 기준량이 3이에요"),
        ("가로 2, 세로 3, 높이 4인 직육면체의 부피는 9일까요?", "9", "세 길이를 더했어요.",
         "부피는 곱하기예요. 2 × 3 × 4 = **24 cm³**")],
    4: [("만은 0이 3개일까요?", "0이 3개", "1000(천)과 헷갈렸어요.",
         "1000이 10개면 만, **10000**이라서 0이 **4개**예요. 0이 8개면 억이에요"),
        ("100°는 예각일까요?", "예각", "직각(90°)과 비교하지 않았어요.",
         "직각 90°보다 작으면 예각, 90°보다 크고 180°보다 작으면 **둔각**이에요. 100°는 둔각"),
        ("47 ÷ 5는 몫 8, 나머지 7일까요?", "8, 나머지 7", "나머지 7이 나누는 수 5보다 커요.",
         "5 × 9 = 45, 47 − 45 = 2라서 몫 **9**, 나머지 **2**예요. 나머지는 나누는 수보다 꼭 작아야 해요"),
        ("도형을 밀면 모양이 바뀔까요?", "바뀐다", "밀기와 뒤집기를 헷갈렸어요.",
         "밀기는 모양 그대로 **자리만** 옮겨요. 왼쪽과 오른쪽이 바뀌는 것은 뒤집기예요")],
    3: [("247 + 135는 372일까요?", "372", "일의 자리 7 + 5 = 12에서 1을 받아올리지 않았어요.",
         "7 + 5 = 12, 2를 쓰고 1을 받아올려요. 십의 자리 4 + 3 + 1 = 8, 백의 자리 2 + 1 = 3, 답은 **382**"),
        ("정사각형은 직사각형이 아닐까요?", "아니다", "모양이 달라 보여서 다른 도형이라고 생각했어요.",
         "정사각형도 네 각이 모두 직각이라 **직사각형이에요**. 네 변의 길이까지 같은 특별한 직사각형이에요"),
        ("12 ÷ 3은 9일까요?", "9", "12 − 3처럼 빼기를 했어요.",
         "나눗셈은 똑같이 나누기예요. 12개를 셋으로 똑같이 나누면 넷씩, 12 ÷ 3 = **4** (확인: 3 × 4 = 12)"),
        ("1/4이 1/2보다 클까요?", "1/4이 크다", "분모 4가 2보다 크니까 분수도 크다고 생각했어요.",
         "넷으로 나눈 한 조각이 둘로 나눈 한 조각보다 작아요. 분모가 클수록 한 조각은 작아서 **1/2이 더 커요**")],
}
MAIN = {5: 0, 6: 0, 4: 0, 3: 2}  # 글 맨 앞 「오늘의 질문」으로 쓸 실수 (제목 앞 단원과 같게)
M_TOPIC = {5: "혼합 계산 순서", 6: "분수의 나눗셈", 4: "큰 수와 각도", 3: "나눗셈 처음 배우기"}

I_PICK = {1: "일석이조, 작심삼일, 칠전팔기", 2: "용두사미, 화룡점정, 새옹지마", 3: "대기만성, 형설지공, 유비무환",
          4: "역지사지, 이심전심, 죽마고우", 5: "자업자득, 전화위복, 고진감래"}
I_LONG = {1: "1월 6일(수)", 2: "1월 13일(수)", 3: "1월 20일(수)", 4: "1월 27일(수)", 5: "2월 3일(수)"}
C_PICK = {1: "서울, 베이징, 앙카라", 2: "런던, 파리, 로마", 3: "워싱턴 D.C., 브라질리아, 캔버라"}
C_LONG = {1: "1월 8일(금)", 2: "1월 15일(금)", 3: "1월 22일(금)"}
C_TAGS = {1: "#아시아수도", 2: "#유럽수도", 3: "#아메리카수도 #아프리카수도 #오세아니아수도"}


# ───────────────────────── 그림 ─────────────────────────
def rows(d):
    rs = [dict(r, start=float(r["start"]), end=float(r["end"])) for r in timing(d)]
    return sorted(rs, key=lambda r: r["start"])


def mistake_rows(d):
    """미션편 timing.csv 의 「뭉치:」 줄 4개 (단원 순서)"""
    ms = [r for r in rows(d) if r["text"].startswith("뭉치:")]
    assert len(ms) == 4, d
    return ms


def recap_window(d):
    """render.py recap_pages() 와 같은 방법 (song.json 에 start 가 없으면 퀴즈 뒤 가장 긴 빈 곳)."""
    s = json.load(open(os.path.join(V, d, "song.json")))
    rc = s.get("recap") or {}
    if rc.get("start"):
        return rc["start"], rc.get("end", s["duration"])
    rs = rows(d)
    qi = max([i for i, r in enumerate(rs) if r["kind"] in ("quiz", "quizr")] or [0])
    gaps = [(rs[i + 1]["start"] - rs[i]["end"], rs[i]["end"] + .2, rs[i + 1]["start"] - .2) for i in range(qi, len(rs) - 1)]
    end = max(r["end"] for r in rs)
    gaps.append((s["duration"] - end, end + .2, s["duration"]))
    return max(gaps)[1:]


def recap_start(d):
    return recap_window(d)[0]


def frame_times(d, mission):
    rs = rows(d)
    q1 = next(r for r in rs if r["kind"] == "quiz")
    if mission:
        k1 = next(r for r in rs if (r["event"] or "").startswith("K:1"))
        boss = next(r for r in rs if r["text"].startswith("보스 문제! 5개"))
        g = int(re.match(r"pre(\d)m", d).group(1))
        oops = mistake_rows(d)[MAIN[g]]
        t = {"장면_열쇠": (k1["start"] + k1["end"]) / 2, "장면_보스": boss["start"] + 1.0,
             "장면_퀴즈": q1["start"] + 3.0, "장면_정리": recap_start(d) + 2.5, "장면_오답": oops["start"] + 1.5}
    else:
        c1 = next(r for r in rs if re.match(r"[IW]:01", r["event"] or ""))
        t = {"장면_카드": (c1["start"] + c1["end"]) / 2, "장면_퀴즈": q1["start"] + 1.5, "장면_정리": recap_start(d) + 2.0}
    return {k: round(v, 1) for k, v in t.items()}


def save_jpg(src, dst, width):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=86, optimize=True)


def video_frames(d, mp4, img, mission):
    times = frame_times(d, mission)
    todo = {k: t for k, t in times.items() if FORCE or not os.path.exists(os.path.join(img, k + ".jpg"))}
    if not todo:
        return
    sd = os.path.join(V, d)
    if mp4:
        for k, t in todo.items():
            png = os.path.join(img, f"_{k}.png")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(sd, "out", mp4),
                            "-frames:v", "1", png], check=True)
            save_jpg(png, os.path.join(img, k + ".jpg"), 1280)
            os.remove(png)
    else:
        # 아직 완성 영상이 없는 편: 지금 timing.csv 로 정지 화면을 그린다
        t0, t1 = recap_window(d)
        forced = {}
        if t1 - t0 < 3 and "장면_정리" in todo:
            # 싱크 전 timing.csv 는 끝에 빈 곳이 없어 정리 화면이 안 나온다: 마지막 11초에 정리 화면을 띄운 복사본으로 그림
            forced["장면_정리"] = todo.pop("장면_정리")
        render = os.path.join(V, "modern_history_rap", "render.py")
        if todo:
            subprocess.run([sys.executable, render, "--still", ",".join(str(t) for t in todo.values())],
                           cwd=sd, env=dict(os.environ, SONG_DIR=sd), check=True, stdout=subprocess.DEVNULL)
            for k, t in todo.items():
                png = os.path.join(sd, "out", f"still_{t:06.1f}.png")
                save_jpg(png, os.path.join(img, k + ".jpg"), 1280)
                os.remove(png)
        if forced:
            tmp = tempfile.mkdtemp(prefix="recap_")
            for f in ("timing.csv", "shots.csv"):
                shutil.copy(os.path.join(sd, f), tmp)
            for f in ("images", "assets"):
                os.symlink(os.path.join(sd, f), os.path.join(tmp, f))
            cfg = json.load(open(os.path.join(sd, "song.json")))
            cfg["recap"].update(start=cfg["duration"] - 11, end=cfg["duration"])
            json.dump(cfg, open(os.path.join(tmp, "song.json"), "w"), ensure_ascii=False)
            t = round(cfg["duration"] - 11 + 2.0, 1)
            subprocess.run([sys.executable, render, "--still", str(t)], cwd=tmp, env=dict(os.environ, SONG_DIR=tmp),
                           check=True, stdout=subprocess.DEVNULL)
            save_jpg(os.path.join(tmp, "out", f"still_{t:06.1f}.png"), os.path.join(img, "장면_정리.jpg"), 1280)
            shutil.rmtree(tmp)


def images(folder, d, mp4, mission, sheets):
    """sheets: [(미리 보기 png 이름, 글에 넣을 jpg 이름)]"""
    img = os.path.join(POSTS, folder, "img")
    os.makedirs(img, exist_ok=True)
    save_jpg(os.path.join(V, d, "out", "썸네일.jpg"), os.path.join(img, "썸네일.jpg"), 1280)
    for src, dst in sheets:
        save_jpg(os.path.join(PREV, src + ".png"), os.path.join(img, dst + ".jpg"), 1100)
    video_frames(d, mp4, img, mission)


# ───────────────────────── 공통 ─────────────────────────
def mmss(sec):
    sec = int(round(sec / 10.0) * 10)
    m, s = divmod(sec, 60)
    return f"{m}분 {s}초" if s else f"{m}분"


def duration(d, mp4):
    if mp4:
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            os.path.join(V, d, "out", mp4)], capture_output=True, text=True, check=True)
        return float(p.stdout)
    return json.load(open(os.path.join(V, d, "song.json")))["duration"]


def chapters(g):
    s = open(os.path.join(V, f"youtube_upload_pre{g}m.md")).read()
    return re.findall(r"^(\d+:\d\d) (.+)$", s, re.M)


def attach_table(items):
    return "\n".join(["| 파일 | 내용 |", "|---|---|"] + [f"| {f}.pdf | {t} |" for f, t in items])


def first_shout(line):
    """가사 첫 줄에서 처음 느낌표까지 ("돌 1개로 새 2마리, 일석이조! 일석이조!" → "...일석이조!")"""
    return line[: line.index("!") + 1] if "!" in line else line


HOW_PRINT = "- 인쇄는 A4 한 면 인쇄를 추천해요. 정답 쪽(3쪽)은 따로 보관해 주세요."


# ───────────────────────── 방학특강 수학 미션편 ─────────────────────────
def mmss_t(sec):
    m, s_ = divmod(int(sec), 60)
    return f"{m}:{s_:02d}"


def yt(g, sec=None):
    return f"https://youtu.be/{M_VID[g]}" + (f"?t={int(sec)}" if sec else "")


def mission_post(g):
    m, d, mp4 = MISSION[g], *M_SONG[g]
    dur = duration(d, mp4)
    units = m["units"]
    unit_rows = "\n".join(f"| 열쇠 {'①②③④'[u]} | {units[u]} | {b[0][0].format(b[0][1])} |"
                          for u, b in enumerate(m["blanks"]))
    ch = []
    for t, c in chapters(g):
        mm, ss = t.split(":")
        sec = int(mm) * 60 + int(ss)
        ch.append(f"| [{t}]({yt(g, sec) if sec else yt(g)}) | {c} |")
    ch = "\n".join(ch)
    oops = mistake_rows(d)
    mq = MISTAKE[g]
    k = MAIN[g]
    q, wrong, why, right = mq[k]
    more = "\n".join(f"| {units[i]} | {mq[i][0]} | {mq[i][1]} | {mq[i][3]} | [{mmss_t(oops[i]['start'])}]({yt(g, oops[i]['start'])}) |"
                     for i in range(4) if i != k)
    me = M_PUBLISH_ORDER.index(g)
    others = []
    for o in (3, 4, 5, 6):
        if o == g:
            continue
        vid = f"[영상]({yt(o)})" if M_PUBLISH_ORDER.index(o) < me else "공개 예정"
        others.append(f"| 예비 {o}학년 | {M_LONG[o]} 18:00 | {', '.join(MISSION[o]['units'])} | {vid} | [글 주소 넣기] |")
    others = "\n".join(others)
    teaser = "\n".join(f"{i}. {qq}" for i, (qq, a, s_) in enumerate(m["boss"][:2], 1))
    if g == 5:
        course = (f"예비 5학년 4주 코스의 **2주차 월요일 영상**이 바로 이 미션편이에요. "
                  f"4주 계획표와 주차별 학습지는 4주 코스 글에서 받을 수 있어요.\n\n▶ 예비 5학년 겨울방학 4주 코스: {COURSE_A_POST[g]}")
    else:
        course = (f"예비 {g}학년 4주 코스를 하고 있다면 이 영상은 **보너스 영상**이에요. "
                  f"2주차에 들은 {M_NEXT[g]} 수학을 열쇠 4개와 보스 문제로 한 번 더 정리해요. 공개되면 그 주 아무 날에나 한 편 더 보세요.\n\n"
                  f"▶ 예비 {g}학년 겨울방학 4주 코스: {COURSE_A_POST[g]}")
    if g == 3:
        diag = ("## 2학년 내용부터 점검하고 싶다면\n\n"
                "예비 3학년 4주 코스의 **1주차가 2학년 2학기 점검**이에요. 길이, 시각과 시간, 곱셈 노래를 듣고 1주차 학습지를 먼저 풀어 보세요.\n\n"
                f"▶ 예비 3학년 겨울방학 4주 코스: {COURSE_A_POST[3]}")
    else:
        p = g - 1
        link = DIAG_POST.get(p, f"[{p}학년 2학기 진단지 글 주소 넣기]")
        diag = (f"## 지금 {p}학년 내용부터 점검하고 싶다면\n\n"
                f"예비 {g}학년은 지금 **{p}학년**이에요. 미리 보기 전에 「{p}학년 2학기 구멍 찾기 진단지」(10문제)로 "
                f"지난 학기에 구멍이 없는지 먼저 확인해 보세요. 틀린 문제마다 다시 볼 노래를 알려 줘요.\n\n▶ {p}학년 2학기 구멍 찾기 진단지: {link}")
    return f"""# 예비 {g}학년 수학 미리 보기 | {q.replace('일까요?', '일까?').replace('을까요?', '을까?')} {M_NEXT[g]} {M_TOPIC[g]} (학습지 무료)

겨울방학에 **{M_NEXT[g]} 수학을 노래 한 편으로 한 바퀴** 미리 돌아볼 수 있게 만들었어요.
첫 문제는 영상 속 강아지 뭉치가 실제로 틀린 문제예요. 아이와 같이 풀어 보세요.

> **영상 공개: {M_LONG[g]} 저녁 6시** (영상 {mmss(dur)} + 학습지 15분)
> 암호 상자를 여는 열쇠 4개 = {M_NEXT[g]} 수학 4단원
> 보스 문제 5개 학습지는 정답과 풀이까지 무료

---

## 오늘의 질문: {q}

![뭉치가 틀린 장면](img/장면_오답.jpg)

- **뭉치의 답**: {wrong}
- **왜 틀렸을까?** {why}
- **바른 풀이**: {right}

▶ 영상에서 이 장면 보기 ({mmss_t(oops[k]['start'])}): {yt(g, oops[k]['start'])}

이렇게 아이들이 자주 하는 실수를 뭉치가 먼저 해 보고, 솜이가 "땡!" 하고 바로잡아 줘요. 틀린 이유를 노래로 먼저 겪어 보니까 교과서에서 다시 만나도 덜 헷갈려요.

---

## 영상 바로 보기

▶ {yt(g)}

| 구간 | 내용 |
|---|---|
{ch}

구간 시간을 누르면 그 장면부터 볼 수 있어요.

---

## 영상 속 실수 3개 더

| 단원 | 질문 | 뭉치의 답 | 바른 풀이 | 장면 |
|---|---|---|---|---|
{more}

---

## 열쇠 4개, 이런 내용을 배워요

| 열쇠 | 단원 | 노래로 외우는 한 줄 |
|---|---|---|
{unit_rows}

![열쇠 장면](img/장면_열쇠.jpg)

---

## 보스 문제 5개, 5초 안에!

열쇠 4개를 다 모으면 보스가 나타나요. 문제가 나오면 **5초 타이머**가 돌아가고, 바로 뒤에 정답과 풀이가 나와요.

![보스 등장](img/장면_보스.jpg)

**보스 문제 미리 보기**
{teaser}

타이머가 돌 때 **일시 정지**하고 학습지에 먼저 풀어 보게 해 주세요. 정답은 영상과 학습지 3쪽에 있어요.

![보스 문제 장면](img/장면_퀴즈.jpg)

영상 마지막에는 오늘 모은 열쇠 4개를 한 화면에 정리해 줘요.

![오늘 모은 열쇠 4개](img/장면_정리.jpg)

---

## 무료 학습지 받기 (첨부 파일)

![학습지 1쪽 열쇠 빈칸](img/학습지_1쪽.jpg)

![학습지 2쪽 보스 문제](img/학습지_2쪽.jpg)

{attach_table([(f"학습지_예비{g}학년_보스문제", "3쪽: 1쪽 열쇠 4개 빈칸(노래 가사), 2쪽 보스 문제 5개와 도전 문제 3개(풀이 칸), 3쪽 정답과 풀이(부모님용)")])}

- 빈칸 문장은 모두 영상 속 노래 가사예요. 모르는 칸은 노래를 한 번 더 들으면 돼요.
- 도전 문제 3개는 보스 문제와 같은 유형에 숫자만 바꿨어요. 영상 없이 혼자 풀 수 있는지 확인해요.
{HOW_PRINT}

[첨부 파일 1개 올리기]

---

## 이렇게 활용해요 (하루 20분)

1. **영상 보기 ({mmss(dur)})**: 처음에는 끝까지 그냥 봐요.
2. **1쪽 열쇠 빈칸**: 노래를 떠올리며 빈칸을 채워요. 한 열쇠를 다 맞히면 열쇠 칸에 색칠!
3. **2쪽 보스 문제**: 풀이 칸에 식을 쓰며 풀어요. 맞힌 문제마다 보스 체력 칸을 하나씩 지워요.
4. **도전 문제 3개**: 숫자만 바뀐 문제예요. 다 맞히면 {M_NEXT[g]} 첫 수업 준비 끝!
5. **3쪽 정답으로 채점**: 틀린 문제는 위 표의 장면을 다시 보면 돼요.

---

{diag}

---

## 겨울방학 4주 코스와 함께 보면 좋아요

{course}

---

## 다른 학년 미션편

| 학년 | 공개 | 열쇠 4개 | 영상 | 글 |
|---|---|---|---|---|
{others}

---

## 자주 묻는 질문

**Q. 아직 {M_NOW[g]}인데 미리 해도 될까요?**
미리 보기는 "한 번 들어 본 적 있는" 정도가 목표예요. 다 이해하지 못해도 괜찮아요. 3월에 교과서에서 다시 만났을 때 "아, 그 노래!" 하고 떠올리면 성공이에요.

**Q. 보스 문제를 어려워해요.**
1쪽 빈칸만 해도 충분해요. 보스 문제는 영상의 풀이를 보고 따라 써도 괜찮아요. 며칠 뒤 도전 문제로 다시 확인해 보세요.

**Q. 어떤 교과서 기준인가요?**
2022 개정 교육과정 {M_NEXT[g]} 기준이에요. 학교와 교과서마다 단원 순서는 조금 다를 수 있어요.

#예비{g}학년 #예비{g}학년수학 #{g}학년1학기수학 #{units[k].replace(' ', '')} #방학특강 #겨울방학선행 #새학년미리보기 #초등수학학습지 #수학학습지무료 #노래로공부 #호크마차일드스터디
"""


# ───────────────────────── 사자성어 ─────────────────────────
def idiom_post(ep):
    e, d, mp4 = IDIOM_EP[ep], *I_SONG[ep]
    items = idioms(ep)
    words = [x["word"] for x in items]
    assert all(w in words for w in I_PICK[ep].split(", ")), ep
    dur = duration(d, mp4)
    table = "\n".join(f"| {i} | **{x['word']}** | {x['hanja']} | {x['mean']} |" for i, x in enumerate(items, 1))
    ex = "\n".join(f"- **{x['word']}**: {x['ex']}" for x in items)
    lines = "\n".join(f"- {first_shout(x['line'])}" for x in items[:3])
    qs = "\n".join(f"{i}. {q}" for i, (q, a) in enumerate(quiz(d), 1))
    series = "\n".join(f"| {k}편 | {v['theme']} | {I_LONG[k]} | {'**지금 보는 글**' if k == ep else '[글 주소 넣기]'} |"
                       for k, v in IDIOM_EP.items())
    files = [(f"사자성어카드_{ep}편", "1쪽: 자르는 카드 10장 (사자성어, 한자, 뜻, 예문)"),
             (f"학습지_사자성어_{ep}편", "3쪽: 1쪽 가사 빈칸, 뜻 잇기 / 2쪽 예문 빈칸, 영상 퀴즈, 한자 따라 쓰기, 내 문장 만들기 / 3쪽 정답(부모님용)")]
    extra = ""
    if ep == 5:
        files.append(("정리표_사자성어50", "1쪽: 1~5편 사자성어 50개를 한 장에 정리 (한자와 뜻)"))
        extra = """
### 5편까지 다 했다면: 사자성어 50개 정리표

1편부터 5편까지 배운 **사자성어 50개를 한 장**에 모았어요. 벽에 붙여 두고 하루에 한 줄씩 소리 내어 읽어 보세요.

![사자성어 50개 정리표](img/정리표.jpg)
"""
    nxt = (f"▶ 다음 편: {IDIOM_EP[ep + 1]['theme']}, {I_LONG[ep + 1]} 공개" if ep < 5
           else "▶ 「사자성어 50」 마지막 편이에요. 1편부터 다시 들으며 50개를 모두 외워 보세요.")
    return f"""# 초등 사자성어 {ep}편 {e['short']} 사자성어 10개 | {I_PICK[ep]} | 카드, 학습지 무료

사자 선생님이 노래로 알려 주는 「사자성어 50」 {ep}편, **{e['theme']}**예요.
{I_PICK[ep]}처럼 초등학생이 꼭 알아야 할 사자성어 10개를 노래 한 편으로 외워요.
영상은 **{I_LONG[ep]} 저녁 6시**에 공개돼요.

> **영상 {mmss(dur)} + 카드 놀이 + 학습지 10분**
> "{first_shout(items[0]['line'])}"처럼 뜻이 그림처럼 떠오르는 한 줄로 불러요
> 1편부터 5편까지 모으면 초등 필수 사자성어 50개!

![{e['theme']}](img/썸네일.jpg)

---

## 영상 바로 보기

▶ [영상 주소 넣기]

- 노래 1~5번 사자성어 → 후렴 → 6~10번 사자성어 → 퀴즈 3개 → 오늘 배운 사자성어 정리
- 화면에 사자성어 카드(한자와 뜻)가 함께 나와요.

![사자성어 카드 장면](img/장면_카드.jpg)

---

## 오늘 배우는 사자성어 10개

| 번호 | 사자성어 | 한자 | 뜻 |
|---|---|---|---|
{table}

### 노래로 외우는 한 줄 (미리 듣기)

{lines}

### 예문으로 익혀요

{ex}

---

## 영상 퀴즈 3개

{qs}

정답은 영상에서 "3, 2, 1!" 뒤에 나와요. 학습지 3쪽에도 있어요.

![퀴즈 장면](img/장면_퀴즈.jpg)

영상 마지막에는 오늘 배운 10개를 한 화면에 정리해 줘요.

![오늘 배운 사자성어](img/장면_정리.jpg)

---

## 무료 자료 받기 (첨부 파일)

![사자성어 카드 10장](img/카드.jpg)

![빈칸 학습지 1쪽](img/학습지_1쪽.jpg)

{attach_table(files)}

{HOW_PRINT}

[첨부 파일 {len(files)}개 올리기]
{extra}
---

## 카드로 이렇게 놀아요

1. **뜻 듣고 맞히기**: 한 사람이 카드의 뜻을 읽으면, 다른 사람이 사자성어를 말해요.
2. **노래 이어 부르기**: 가사 앞부분을 부르면 사자성어로 끝내기. ("{first_shout(items[1]['line']).replace(items[1]['word'] + '!', '').rstrip(', ')}" → "{items[1]['word']}!")
3. **오늘의 사자성어**: 하루 한 장 냉장고에 붙여 두고, 저녁에 그 사자성어를 넣어 한 문장 말하기.

---

## 「사자성어 50」 전체 일정

| 편 | 주제 | 공개 | 글 |
|---|---|---|---|
{series}

{nxt}

---

## 부모님께

- **한자는 외우지 않아도 괜찮아요.** 뜻과 쓰임을 아는 것이 먼저예요. 학습지의 한자 따라 쓰기는 1개만 해요.
- **대화에 한 번 써 주세요.** 아이가 배운 사자성어를 부모님이 생활 속에서 써 주면 가장 오래 기억해요.
- 한 편 {mmss(dur)}, 하루 한 편이면 충분해요.

#사자성어 #초등사자성어 #사자성어노래 #사자성어학습지 #사자성어카드 {' '.join('#' + w for w in I_PICK[ep].split(', '))} #어휘력 #겨울방학 #호크마차일드스터디
"""


# ───────────────────────── 세계 나라와 수도 ─────────────────────────
def cap_post(ep):
    e, d, mp4 = CAP_EP[ep], *C_SONG[ep]
    items = capitals(ep)
    dur = duration(d, mp4)
    if ep == 3:
        table = "\n".join(["| 번호 | 대륙 | 나라 | 수도 | 볼거리 |", "|---|---|---|---|---|"] +
                          [f"| {i} | {x['cont']} | {x['nation']} | **{x['cap']}** | {x['sight']} |" for i, x in enumerate(items, 1)])
    else:
        table = "\n".join(["| 번호 | 나라 | 수도 | 볼거리 |", "|---|---|---|---|"] +
                          [f"| {i} | {x['nation']} | **{x['cap']}** | {x['sight']} |" for i, x in enumerate(items, 1)])
    traps = [x for x in items if x["trap"]]
    if traps:
        trap = (f"## 함정 수도 {len(traps)}개, 조심!\n\n가장 큰 도시나 가장 유명한 도시가 꼭 수도는 아니에요. 아이들이 가장 많이 틀리는 곳이에요.\n\n" +
                "\n".join(f"- **{x['nation']}**: {trap_note(x)}, 수도는 **{x['cap']}**" for x in traps))
    else:
        trap = ("## 헷갈리기 쉬운 짝\n\n유럽은 나라가 가깝게 붙어 있어서 이웃 나라 수도와 자주 헷갈려요.\n\n" +
                "\n".join(f"- {t[0]}의 수도는 {t[1]}? 땡! {t[3]}" for t in OX[ep] if not t[2]))
    trick = (traps[0]["nation"], traps[0]["trap"]) if traps else next((t[0], t[1]) for t in OX[ep] if not t[2])
    qs = "\n".join(f"{i}. {q}" for i, (q, a) in enumerate(quiz(d), 1))
    series = "\n".join(f"| {k}편 | {v['region']} | {C_LONG[k]} | {'**지금 보는 글**' if k == ep else '[글 주소 넣기]'} |"
                       for k, v in CAP_EP.items())
    files = [(f"수도카드_{ep}편", "1쪽: 수도 도장 카드 10장 (대륙, 나라, 수도, 볼거리" + (", 함정 수도)" if traps else ")")),
             (f"학습지_세계수도_{ep}편", "3쪽: 1쪽 가사 빈칸, 나라와 수도 잇기 / 2쪽 함정 수도 OX, 영상 퀴즈, 여권 도장판 / 3쪽 정답(부모님용)")]
    extra = ""
    if ep == 3:
        files.append(("정리표_세계수도30", "1쪽: 1~3편 30개 나라와 수도를 한 장에 정리 (볼거리, 함정 수도 표시)"))
        extra = """
### 3편까지 다 했다면: 30개 나라와 수도 정리표

아시아, 유럽, 아메리카, 아프리카, 오세아니아까지 **30개 나라와 수도를 한 장**에 모았어요. 세계 지도 옆에 붙여 두면 좋아요.

![세계 30개 나라와 수도 정리표](img/정리표.jpg)
"""
    nxt = (f"▶ 다음 편: {CAP_EP[ep + 1]['region']} 나라와 수도, {C_LONG[ep + 1]} 공개" if ep < 3
           else "▶ 냥냥 여행 마지막 편이에요. 1편부터 다시 들으며 30개 수도 도장을 모두 모아 보세요.")
    return f"""# 세계 나라와 수도 {ep}편 {e['region']} 10개 | {C_PICK[ep]} | 수도 카드, 학습지 무료

냥냥 항공 기장 고양이와 함께 떠나는 「지구 한 바퀴 냥냥 여행」 {ep}편, **{e['region']}** 10개 나라예요.
나라 이름을 들으면 수도를 외치고 "쾅!" 하고 수도 도장을 찍어요.
영상은 **{C_LONG[ep]} 저녁 6시**에 공개돼요.

> **영상 {mmss(dur)} + 수도 카드 놀이 + 학습지 10분**
> "{items[0]['line']}"
> 1편부터 3편까지 모으면 세계 30개 나라와 수도!

![{e['region']} 나라와 수도](img/썸네일.jpg)

---

## 영상 바로 보기

▶ [영상 주소 넣기]

- 냥냥 항공 출발 → 1~5번 나라 → 6~10번 나라 → 퀴즈 3개 → 오늘 모은 수도 도장 정리
- 나라마다 수도와 함께 그 나라의 볼거리를 한 줄로 불러요.

![수도 도장 장면](img/장면_카드.jpg)

---

## 오늘 찍는 수도 도장 10개

{table}

{trap}

---

## 영상 퀴즈 3개

{qs}

정답은 영상에서 바로 나와요. 학습지 3쪽에도 있어요.

![퀴즈 장면](img/장면_퀴즈.jpg)

영상 마지막에는 오늘 모은 수도 도장 10개를 한 화면에 정리해 줘요.

![오늘 모은 수도 도장](img/장면_정리.jpg)

---

## 무료 자료 받기 (첨부 파일)

![수도 도장 카드 10장](img/카드.jpg)

![빈칸 학습지 1쪽](img/학습지_1쪽.jpg)

{attach_table(files)}

{HOW_PRINT}

[첨부 파일 {len(files)}개 올리기]
{extra}
---

## 수도 카드로 이렇게 놀아요

1. **수도 외치기**: 한 사람이 나라 이름을 말하면, 다른 사람이 수도를 외치고 카드의 "쾅!" 칸에 도장이나 스티커를 붙여요.
2. **함정 피하기**: 부모님이 일부러 함정 수도를 말해 보세요. ("{trick[0]}의 수도는 {trick[1]}?") 아이가 "땡!" 하고 바로잡으면 성공!
3. **지도에서 찾기**: 세계 지도나 지구본에서 카드 속 나라를 찾아 붙여 보세요.

---

## 「지구 한 바퀴 냥냥 여행」 전체 일정

| 편 | 지역 | 공개 | 글 |
|---|---|---|---|
{series}

{nxt}

---

## 부모님께

- 6학년 2학기 사회 「세계의 여러 나라」와 이어지는 교양 노래예요. 저학년은 노래로 먼저 듣고, 고학년은 지도와 함께 보면 좋아요.
- 한 편 {mmss(dur)}, 하루 한 편이면 충분해요.
- 여행 이야기, 뉴스, 운동 경기에서 나라 이름이 나오면 "그 나라 수도는?" 하고 한 번 물어봐 주세요.

#세계수도 #나라와수도 #세계나라와수도 {C_TAGS[ep]} #수도카드 #수도학습지 #초등사회 #6학년사회 #겨울방학 #호크마차일드스터디
"""


# 함정 도시 설명. 따로 적지 않은 도시는 "가장 큰 도시" (브라질에서 가장 큰 도시는 상파울루라서 리우는 따로 적음)
TRAP_NOTE = {"브라질": "리우데자네이루는 예전 수도였던 유명한 도시", "나이지리아": "라고스는 가장 큰 도시이자 예전 수도"}


def trap_note(x):
    return TRAP_NOTE.get(x["nation"]) or f"{x['trap']}{'은' if has_batchim(x['trap']) else '는'} 가장 큰 도시"


def has_batchim(word):
    c = word[-1]
    return "가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 != 0


# ───────────────────────── 블로그 올리는 순서 ─────────────────────────
ORDER = [
    ("12/25~12/27", "방학특강 코스 A 4주 코스 4개, 코스 B 구멍 찾기 진단지 4개", "블로그업로드_방학특강코스AB", "공개 또는 예약 완료 (12/27 확인)"),
    ("12/29(화)", "방학특강 예비 5학년 수학 미션편", "블로그업로드_방학특강수학미션편/예비5학년", "영상 18:00 공개"),
    ("12/31(목)", "방학특강 예비 6학년 수학 미션편", "블로그업로드_방학특강수학미션편/예비6학년", "영상 18:00 공개"),
    ("1/3(일)", "방학특강 예비 4학년 수학 미션편", "블로그업로드_방학특강수학미션편/예비4학년", "영상 18:00 공개"),
    ("1/5(화)", "방학특강 예비 3학년 수학 미션편", "블로그업로드_방학특강수학미션편/예비3학년", "영상 18:00 공개"),
    ("1/6(수)", "사자성어 1편 숫자", "블로그업로드_사자성어/1편숫자", "영상 18:00 공개"),
    ("1/8(금)", "세계 수도 1편 아시아", "블로그업로드_세계수도/1편아시아", "영상 18:00 공개"),
    ("1/13(수)", "사자성어 2편 동물", "블로그업로드_사자성어/2편동물", "영상 18:00 공개"),
    ("1/15(금)", "세계 수도 2편 유럽", "블로그업로드_세계수도/2편유럽", "영상 18:00 공개"),
    ("1/20(수)", "사자성어 3편 공부", "블로그업로드_사자성어/3편공부", "영상 18:00 공개"),
    ("1/22(금)", "세계 수도 3편 아메리카, 아프리카, 오세아니아 (+ 30개 정리표)", "블로그업로드_세계수도/3편아메리카아프리카오세아니아", "영상 18:00 공개"),
    ("1/27(수)", "사자성어 4편 마음", "블로그업로드_사자성어/4편마음", "영상 18:00 공개"),
    ("2/3(수)", "사자성어 5편 교훈 (+ 50개 정리표)", "블로그업로드_사자성어/5편교훈", "영상 18:00 공개"),
]


def order_md():
    rows = "\n".join(f"| {a} | {b} | `{c}` | {d} |" for a, b, c, d in ORDER)
    return f"""# 블로그 올리는 순서 (겨울방학 자료 20개 글)

> 블로그: https://blog.naver.com/bhdasul002
> 영상과 같은 날 **18:00**에 맞춰 올리면 영상 설명란의 블로그 주소와 바로 이어져요. 네이버 블로그 **예약 발행**을 쓰면 편해요.

## 날짜별 순서

| 날짜 | 글 | 폴더 | 비고 |
|---|---|---|---|
{rows}

## 글 하나 올리는 방법

1. 폴더의 `글_초안.md`를 열어 제목(맨 위 `#` 줄)과 본문을 복사해요.
2. `![...](img/...)` 자리에 같은 이름의 그림을 `img/` 폴더에서 넣어요.
3. `[첨부 파일 ○개 올리기]` 자리에 `첨부파일/` 폴더의 PDF를 모두 올려요.
4. `[영상 주소 넣기]`에는 유튜브 영상 주소를 넣어요. 예약 공개 영상도 올리는 순간 주소가 정해져 있어서 미리 넣을 수 있어요.
5. `[글 주소 넣기]`는 아직 없는 글이면 비워 두고, 그 글을 올린 뒤에 돌아와서 고쳐요.
6. 맨 아래 `#` 태그 줄은 네이버 태그 칸에 넣어요.

## 올린 뒤 고칠 곳

- 미션편 글을 올리면 코스 A 그 학년 글의 `[미션편 글 주소 넣기]`를 바꿔 주세요.
- 사자성어, 세계 수도 글은 다음 편을 올릴 때 앞 편 글의 「전체 일정」 표에 새 글 주소를 넣어 주세요.
- 모든 글의 장면 그림은 완성 영상에서 뽑았어요 (12/28 사자성어 3~5편, 세계 수도 3편 완성).
- 유튜브 영상 주소를 알려 주시면 코스 A 예비 5학년 2주차 학습지(PDF)에 미션편 영상 링크를 넣어 다시 만들어 드려요.
"""


# ───────────────────────── 묶음 zip ─────────────────────────
def add_dir(z, src, arc):
    for base, _, files in os.walk(src):
        for f in sorted(files):
            if f.startswith("_"):
                continue
            p = os.path.join(base, f)
            z.write(p, os.path.join(arc, os.path.relpath(p, src)))


def pack(dest):
    made = []
    order = order_md()
    groups = {
        "블로그업로드_방학특강수학미션편": [(f"예비{g}학년", M_DIR[g], [f"학습지_예비{g}학년_보스문제"]) for g in (5, 6, 4, 3)],
        "블로그업로드_사자성어": [(f"{ep}편{IDIOM_EP[ep]['short']}", I_DIR[ep],
                              [f"사자성어카드_{ep}편", f"학습지_사자성어_{ep}편"] + (["정리표_사자성어50"] if ep == 5 else []))
                             for ep in IDIOM_EP],
        "블로그업로드_세계수도": [(f"{ep}편{C_NAME[ep]}", C_DIR[ep],
                              [f"수도카드_{ep}편", f"학습지_세계수도_{ep}편"] + (["정리표_세계수도30"] if ep == 3 else []))
                             for ep in CAP_EP],
    }
    for name, posts in groups.items():
        zp = os.path.join(dest, name + ".zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{name}/블로그_올리는_순서.md", order)
            for sub, folder, pdfs in posts:
                add_dir(z, os.path.join(POSTS, folder), f"{name}/{sub}")
                for p in pdfs:
                    z.write(os.path.join(OUT, p + ".pdf"), f"{name}/{sub}/첨부파일/{p}.pdf")
        made.append(zp)
    # 코스 A, B (blog/winter_course)
    name = "블로그업로드_방학특강코스AB"
    bp, co = os.path.join(COURSE, "blog_posts"), os.path.join(COURSE, "out")
    zp = os.path.join(dest, name + ".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{name}/블로그_올리는_순서.md", order)
        for g in (3, 4, 5, 6):
            a = f"{name}/코스A_예비{g}학년"
            z.write(os.path.join(bp, f"블로그_예비{g}학년_겨울방학4주코스.md"), f"{a}/글_초안.md")
            for im in (f"계획표_예비{g}학년.png", f"학습지_예비{g}학년_1주차.png"):
                z.write(os.path.join(bp, "img", im), f"{a}/img/{im}")
            for p in [f"계획표_예비{g}학년_겨울방학4주코스"] + [f"학습지_예비{g}학년_{w}주차" for w in (1, 2, 3, 4)]:
                z.write(os.path.join(co, p + ".pdf"), f"{a}/첨부파일/{p}.pdf")
            b = f"{name}/코스B_{g}학년2학기"
            z.write(os.path.join(bp, f"블로그_{g}학년2학기_구멍찾기진단지.md"), f"{b}/글_초안.md")
            z.write(os.path.join(bp, "img", f"진단지_{g}학년.png"), f"{b}/img/진단지_{g}학년.png")
            z.write(os.path.join(co, f"진단지_{g}학년2학기_구멍찾기.pdf"), f"{b}/첨부파일/진단지_{g}학년2학기_구멍찾기.pdf")
    made.append(zp)
    for zp in made:
        print(f"{os.path.getsize(zp) / 1e6:5.1f}MB {zp}")


if __name__ == "__main__":
    if "--zip" in sys.argv:
        pack(sys.argv[sys.argv.index("--zip") + 1])
        sys.exit()
    os.makedirs(POSTS, exist_ok=True)
    jobs = []
    for g in (5, 6, 4, 3):
        b = f"학습지_예비{g}학년_보스문제"
        images(M_DIR[g], *M_SONG[g], True, [(b, "학습지_1쪽"), (b + "_2쪽", "학습지_2쪽")])
        jobs.append((M_DIR[g], mission_post(g)))
    for ep in IDIOM_EP:
        sh = [(f"사자성어카드_{ep}편", "카드"), (f"학습지_사자성어_{ep}편", "학습지_1쪽")]
        images(I_DIR[ep], *I_SONG[ep], False, sh + ([("정리표_사자성어50", "정리표")] if ep == 5 else []))
        jobs.append((I_DIR[ep], idiom_post(ep)))
    for ep in CAP_EP:
        sh = [(f"수도카드_{ep}편", "카드"), (f"학습지_세계수도_{ep}편", "학습지_1쪽")]
        images(C_DIR[ep], *C_SONG[ep], False, sh + ([("정리표_세계수도30", "정리표")] if ep == 3 else []))
        jobs.append((C_DIR[ep], cap_post(ep)))
    for folder, md in jobs:
        p = os.path.join(POSTS, folder, "글_초안.md")
        open(p, "w").write(md)
        print(p)
    open(os.path.join(HERE, "블로그_올리는_순서.md"), "w").write(order_md())
