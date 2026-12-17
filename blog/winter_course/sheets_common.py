"""겨울방학 코스 PDF 공통 (글꼴, 스타일, QR, 분수, PDF 출력)."""
import base64, io, json, os, subprocess, sys
import qrcode

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "video", "short_0_prehistory", "assets", "fonts")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
BLOG = "https://blog.naver.com/bhdasul002"
YT = "https://youtu.be/"


def qr_data(url):
    img = qrcode.make(url, box_size=6, border=1)
    b = io.BytesIO(); img.save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def frac(n, d):
    return f'<span class="frac"><span>{n}</span><span>{d}</span></span>'


CSS = f"""
@font-face {{ font-family: Body; src: url('file://{os.path.abspath(FONTS)}/GowunDodum.ttf'); }}
@font-face {{ font-family: Head; src: url('file://{os.path.abspath(FONTS)}/BlackHanSans-Regular.ttf'); }}
@font-face {{ font-family: Noto; src: url('file://{os.path.abspath(FONTS)}/NotoSansKR.ttf'); }}
:root {{ --ink:#1f2933; --sub:#52606d; --line:#d9e2ec; --accent:#2f6fde; --soft:#eef4ff; --warm:#fff6e5; --warmline:#f0c36d; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family: Body, Noto, sans-serif; color: var(--ink); background:#fff; }}
.page {{ width:210mm; height:297mm; padding:14mm 14mm 12mm; position:relative; page-break-after: always; overflow:hidden; }}
.band {{ font-family: Noto, sans-serif; font-size:11pt; color:var(--accent); font-weight:700; letter-spacing:.5px; }}
h1 {{ font-family: Head, Noto, sans-serif; font-weight:400; font-size:30pt; margin:2mm 0 1mm; line-height:1.15; }}
h1 em {{ font-style:normal; color: var(--accent); }}
.lead {{ font-size:12pt; color:var(--sub); margin:0 0 5mm; }}
.parent {{ background: var(--warm); border:1.2px solid var(--warmline); border-radius:4mm; padding:3mm 5mm; font-size:10.5pt; line-height:1.55; margin-bottom:4mm; }}
.parent b {{ font-family: Noto, sans-serif; }}
table {{ width:100%; border-collapse:collapse; font-size:10pt; }}
a {{ color: inherit; text-decoration: none; }}
th {{ white-space:nowrap; font-family: Noto, sans-serif; font-weight:700; background: var(--soft); color: var(--accent); padding:2mm; border-bottom:1.5px solid var(--accent); text-align:left; }}
td {{ padding:1.5mm 2mm; border-bottom:1px solid var(--line); vertical-align:middle; }}
.wk {{ font-family: Noto, sans-serif; font-weight:700; background:#f7f9fc; color:var(--sub); font-size:10pt; }}
.box {{ display:inline-block; width:4.2mm; height:4.2mm; border:1.3px solid #9aa5b1; border-radius:1mm; margin-right:1.2mm; vertical-align:-0.8mm; }}
.chk {{ white-space:nowrap; font-size:9.5pt; color:var(--sub); }}
.tag {{ font-family: Noto, sans-serif; font-size:8.5pt; padding:0.4mm 1.6mm; border-radius:2mm; background:#e3ecfb; color:var(--accent); margin-right:1.5mm; white-space:nowrap; }}
.tag.new {{ background:#fde8e8; color:#c0392b; }}
.foot {{ position:absolute; left:14mm; right:14mm; bottom:10mm; display:flex; align-items:center; gap:4mm; font-size:9.5pt; color:var(--sub); border-top:1px solid var(--line); padding-top:3mm; }}
.foot img {{ width:18mm; height:18mm; }}
.q {{ display:flex; gap:3mm; padding:3.2mm 0; border-bottom:1px solid var(--line); align-items:flex-start; }}
.qn {{ font-family: Noto, sans-serif; font-weight:700; color:#fff; background:var(--accent); border-radius:50%; width:7mm; height:7mm; display:flex; align-items:center; justify-content:center; font-size:10pt; flex:none; }}
.qt {{ flex:1; font-size:12pt; line-height:1.55; }}
.qs {{ font-family: Noto, sans-serif; font-size:8.5pt; color:var(--sub); }}
.ans {{ width:46mm; border-bottom:1.3px solid #9aa5b1; height:8mm; flex:none; }}
.frac {{ display:inline-flex; flex-direction:column; align-items:center; vertical-align:middle; font-size:0.9em; line-height:1.05; margin:0 0.5mm; }}
.frac span:first-child {{ border-bottom:1.2px solid currentColor; padding:0 0.8mm; }}
.score {{ display:flex; gap:4mm; margin-top:4mm; font-size:11pt; }}
.score div {{ flex:1; border:1.2px solid var(--line); border-radius:3mm; padding:3mm 4mm; }}
.key td {{ font-size:10.5pt; }}
"""


def foot(text):
    return f'<div class="foot"><img src="{qr_data(BLOG)}"><div>{text}<br>호크마 차일드 스터디 · 학습지와 정답 {BLOG}</div></div>'


def html(body, title):
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'



def print_pdfs(jobs, png=True):
    js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  for (const f of JSON.parse(process.argv[2])) {
    await pg.goto('file://' + f); await pg.waitForTimeout(400);
    await pg.pdf({ path: f.replace(/\\.html$/, '.pdf'), format: 'A4', printBackground: true, margin: {top:0,bottom:0,left:0,right:0} });
    await pg.setViewportSize({ width: 794, height: 1123 });
    await pg.screenshot({ path: f.replace(/\\.html$/, '.png'), fullPage: true });
  }
  await b.close();
})();
"""
    jsp = os.path.join(OUT, "_print.js"); open(jsp, "w").write(js)
    subprocess.run(["node", jsp, json.dumps(jobs)], check=True)
    os.remove(jsp)
