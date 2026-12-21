"""sync_tool_template.html에 세 곡의 timing.csv를 넣어 sync_tool.html을 만듭니다.

    python3 build_sync_tool.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SONGS = [("prehistory_song", "⓪ 선사 시대 (구석기~철기)", "선사시대"),
         ("samguk_rise_song", "① 고조선과 삼국 (기원전 2333~553)", "고조선삼국"),
         ("samguk_war_song", "② 삼국 통일 전쟁 (562~676)", "삼국통일"),
         ("nambukguk_song", "③ 남북국 시대 (685~935)", "남북국"),
         ("goryeo_early_rap", "④ 고려 전기 (918~1145)", "고려전기"),
         ("goryeo_late_rap", "⑤ 고려 후기 (1170~1392)", "고려후기"),
         ("joseon_early_rap", "⑥ 조선 전기 (1388~1592)", "조선전기"),
         ("joseon_late_rap", "⑦ 조선 후기 (1608~1863)", "조선후기"),
         ("modern_history_rap", "⑧ 근현대사 (1866~1953)", "근현대사"),
         ("contemporary_history_rap", "⑨ 현대사 (1960~2002)", "현대사"),
         ("science_3_1a_song", "과학 3학년 1학기 상", "과학3-1상"),
         ("science_3_1b_song", "과학 3학년 1학기 하", "과학3-1하"),
         ("science_3_2a_song", "과학 3학년 2학기 상", "과학3-2상"),
         ("science_3_2b_song", "과학 3학년 2학기 하", "과학3-2하"),
         ("science_4_1a_song", "과학 4학년 1학기 상", "과학4-1상"),
         ("science_4_1b_song", "과학 4학년 1학기 하", "과학4-1하"),
         ("science_4_2a_song", "과학 4학년 2학기 상", "과학4-2상"),
         ("science_4_2b_song", "과학 4학년 2학기 하", "과학4-2하"),
         ("science_5_1a_song", "과학 5학년 1학기 상", "과학5-1상"),
         ("science_5_1b_song", "과학 5학년 1학기 하", "과학5-1하"),
         ("science_5_2a_song", "과학 5학년 2학기 상", "과학5-2상"),
         ("science_5_2b_song", "과학 5학년 2학기 하", "과학5-2하"),
         ("science_6_1a_song", "과학 6학년 1학기 상", "과학6-1상"),
         ("science_6_1b_song", "과학 6학년 1학기 하", "과학6-1하"),
         ("science_6_2a_song", "과학 6학년 2학기 상", "과학6-2상"),
         ("science_6_2b_song", "과학 6학년 2학기 하", "과학6-2하"),
         ("short_0_prehistory", "간략 ⓪ 폴카 선사 시대", "폴카선사"),
         ("short_1_samguk_rise", "간략 ① 윙윙 고조선과 삼국", "윙윙삼국"),
         ("short_2_samguk_war", "간략 ② 런던 브리지 삼국 통일", "런던통일"),
         ("short_3_nambukguk", "간략 ③ 쿵쾅 남북국 시대", "쿵쾅남북국"),
         ("short_4_goryeo_early", "간략 ④ 짝짝 고려 전기", "짝짝고려전기"),
         ("short_5_goryeo_late", "간략 ⑤ 양키 두들 고려 후기", "양키고려후기"),
         ("short_6_joseon_early", "간략 ⑥ 반짝반짝 조선 전기", "반짝조선전기"),
         ("short_7_joseon_late", "간략 ⑦ 주먹 쥐고 조선 후기", "주먹조선후기"),
         ("short_8_modern", "간략 ⑧ 캉캉 근대사", "캉캉근대사"),
         ("short_9_contemporary", "간략 ⑨ 다그닥 현대사", "다그닥현대사"),
         ("geo_1_chase", "지리 1부 전국 시도 추격송", "지리1추격송"),
         ("geo_2_pass", "지리 2부 옛 지도 고개 넘기송", "지리2고개송"),
         ("math_4_formula", "수학 4학년 사각형 공식송", "수학4사각형"),
         ("math_5_formula", "수학 5학년 6·12·8 공식송", "수학5육십이팔"),
         ("math_6_formula", "수학 6학년 3.14 공식송", "수학6삼점일사"),
         ("math_2b_formula", "수학 2학년 2학기 100·60·24 공식송", "수학2백육십스물넷"),
         ("math_3a_formula", "수학 3학년 1학기 10·1000·60 공식송", "수학3-1십천육십"),
         ("math_3b_formula", "수학 3학년 2학기 천·천·천 공식송", "수학3-2천천천"),
         ("math_2a_formula", "수학 2학년 1학기 삼·사·백 공식송", "수학2-1삼사백"),
         ("math_4a_formula", "수학 4학년 1학기 90·180·360 공식송", "수학4-1구십백팔십"),
         ("math_5a_formula", "수학 5학년 1학기 나누기 2 넓이 공식송", "수학5-1넓이"),
         ("math_6a_formula", "수학 6학년 1학기 ×2·+2·×3 공식송", "수학6-1각기둥"),
         ("math_2d_formula", "수학 2학년 심화 더하기 1! 정각 먼저!", "수학2-심화"),
         ("math_2c_formula", "수학 2학년 심화 ① 달력 짚어서 세자!", "수학2-심화1달력"),
         ("math_2t_formula", "수학 2학년 심화 ② 시간 정각까지 깡충!", "수학2-심화2시간"),
         ("math_3d_formula", "수학 3학년 심화 분수", "수학3-심화분수"),
         ("math_4n_formula", "수학 4학년 심화 ① 나눗셈", "수학4-심화1나눗셈"),
         ("math_4f_formula", "수학 4학년 심화 ② 분수의 덧셈과 뺄셈", "수학4-심화2분수"),
         ("social_4a_cat", "사회송 4-2 (상) 우리가 주인이냥!", "사회4-상"),
         ("social_4b_cat", "사회송 4-2 (하) 세상이 바뀐다냥!", "사회4-하"),
         ("social_5a_cat", "사회송 5-1 (상) 우리 국토 보물찾기냥!", "사회5-상"),
         ("social_5b_cat", "사회송 5-1 (하) 산 넘고 물 건너 냥냥 국토", "사회5-하"),
         ("social_6a_cat", "사회송 6-2 (상) 지구 한 바퀴 냥냥 여행", "사회6-상"),
         ("social_6b_cat", "사회송 6-2 (하) 평화 지킴이 냥냥단", "사회6-하"),
         ("final_3k", "기말평가송 3학년 국어 · 국어사전 탐정냥", "기말-3국어"),
         ("final_3m", "기말평가송 3학년 수학 · 3학년 수학 한 바퀴", "기말-3수학"),
         ("final_3s", "기말평가송 3학년 과학 · 3학년 과학 한 바퀴", "기말-3과학"),
         ("final_3h", "기말평가송 3학년 사회 · 3학년 사회 한 바퀴", "기말-3사회"),
         ("final_4k", "기말평가송 4학년 국어 · 사실이냥 의견이냥", "기말-4국어"),
         ("final_4m", "기말평가송 4학년 수학 · 4학년 수학 한 바퀴", "기말-4수학"),
         ("final_4s", "기말평가송 4학년 과학 · 4학년 과학 한 바퀴", "기말-4과학"),
         ("final_4h", "기말평가송 4학년 사회 · 4학년 사회 한 바퀴", "기말-4사회"),
         ("final_5k", "기말평가송 5학년 국어 · 근거 탐정냥", "기말-5국어"),
         ("final_5m", "기말평가송 5학년 수학 · 5학년 수학 한 바퀴", "기말-5수학"),
         ("final_5s", "기말평가송 5학년 과학 · 5학년 과학 한 바퀴", "기말-5과학"),
         ("final_5h", "기말평가송 5학년 사회 · 5학년 역사 한 바퀴", "기말-5사회"),
         ("final_6k", "기말평가송 6학년 국어 · 논설문 탐정냥", "기말-6국어"),
         ("final_6m", "기말평가송 6학년 수학 · 6학년 수학 한 바퀴", "기말-6수학"),
         ("final_6s", "기말평가송 6학년 과학 · 6학년 과학 한 바퀴", "기말-6과학"),
         ("final_6h", "기말평가송 6학년 사회 · 6학년 사회 한 바퀴", "기말-6사회"),
         ("pre5m_jingle", "방학특강 새 학년 미리 보기 · 징글", "특강-징글"),
         ("pre6m_mission", "방학특강 예비 6학년 수학 미션 (열쇠 4개)", "특강-6수학-미션"),
         ("pre6m_quiz", "방학특강 예비 6학년 수학 보스 문제", "특강-6수학-문제"),
         ("pre4m_mission", "방학특강 예비 4학년 수학 미션 (열쇠 4개)", "특강-4수학-미션"),
         ("pre4m_quiz", "방학특강 예비 4학년 수학 보스 문제", "특강-4수학-문제"),
         ("pre3m_mission", "방학특강 예비 3학년 수학 미션 (열쇠 4개)", "특강-3수학-미션"),
         ("pre3m_quiz", "방학특강 예비 3학년 수학 보스 문제", "특강-3수학-문제"),
         ("pre5m_mission", "방학특강 예비 5학년 수학 · 미션 (열쇠 4개)", "특강-5수학-미션"),
         ("pre5m_quiz", "방학특강 예비 5학년 수학 · 보스 문제", "특강-5수학-문제"),
         ("heroes_song", "한국사 · 나라를 되찾은 영웅들", "나라를되찾은영웅들"),
         ("idioms_1", "사자성어 1편 숫자", "사자성어1숫자"),
         ("idioms_2", "사자성어 2편 동물", "사자성어2동물"),
         ("capitals_1", "세계 수도 1편 아시아", "세계수도1아시아"),
         ("capitals_2", "세계 수도 2편 유럽", "세계수도2유럽"),
         ("idioms_3", "사자성어 3편 공부", "사자성어3공부"),
         ("idioms_4", "사자성어 4편 마음", "사자성어4마음"),
         ("idioms_5", "사자성어 5편 교훈", "사자성어5교훈"),
         ("capitals_3", "세계 수도 3편 아메리카 아프리카 오세아니아", "세계수도3아메리카아프리카오세아니아")]
# 링크(Artifact) 버전에 올린 싱크용 영상 주소
WEB_VIDEO = {"joseon_early_rap": "/_blob/61bdc5240ff2935162e047be45eb4fbb",
             "joseon_late_rap": "/_blob/ba6d2b107b74ba103604804bea64768b",
             "modern_history_rap": "/_blob/367452f58037b0823d2629cc86349b8c"}


# 목록은 최근에 추가한 곡이 위로: 같은 묶음(이름 앞부분이 같은 곡들) 안의 순서는 그대로, 묶음은 최신부터
def _group(k):
    return k.split("_")[0] if not k.startswith("math_") else "math_" + ("deep" if k[6:7].isalpha() and k[6:7] in "dctnf" or k[7:8] in "dntcf" else "f")


_runs = []
for _s in SONGS:
    if _runs and _group(_runs[-1][-1][0]) == _group(_s[0]):
        _runs[-1].append(_s)
    else:
        _runs.append([_s])
SONGS = [s for run in reversed(_runs) for s in run]


def build(web):
    data = {k: {"name": n, "file": f,
                # 내려받아 쓰는 버전: 같은 폴더의 싱크용 영상을 자동으로 엶
                "video": WEB_VIDEO.get(k, "") if web else [f"싱크용_{f}.webm", f"싱크용_{f}_720p.mp4"],
                "csv": open(os.path.join(HERE, k, "timing.csv"), encoding="utf-8-sig").read(),
                "layout": json.load(open(os.path.join(HERE, k, "song.json"), encoding="utf-8")).get("layout", "history"),
                # 음원을 다시 만든 곡: 옛 음원으로 저장한 싱크 작업을 불러오지 않도록
                "ver": json.load(open(os.path.join(HERE, k, "song.json"), encoding="utf-8")).get("audio_ver", 0)}
            for k, n, f in SONGS if os.path.exists(os.path.join(HERE, k, "timing.csv"))}   # 자막 초안이 아직 없는 곡은 빼기
    tpl = open(os.path.join(HERE, "sync_tool_template.html"), encoding="utf-8").read()
    html = tpl.replace("/*DATA*/", json.dumps(data, ensure_ascii=False))
    if web:  # Artifact는 문서 골격을 직접 씌우므로 <title>·<style>과 본문만
        html = html[html.index("<title>"):html.index("</head>")] + html[html.index("<body>") + 6:html.index("</body>")]
    return html


open(os.path.join(HERE, "sync_tool.html"), "w", encoding="utf-8").write(build(False))
web_out = os.environ.get("WEB_OUT")
if web_out:
    open(web_out, "w", encoding="utf-8").write(build(True))
print("ok")
