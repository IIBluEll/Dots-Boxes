from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageOps
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(r"C:\Users\hmlee\.codex\visualizations\2026\09\16\01a0a80a-626d-7241-a1ec-d83f841983c9")
OUT = ROOT / "output" / "pdf"
OUT.mkdir(parents=True, exist_ok=True)
PDF_PATH = OUT / "dots-arena-portfolio-pages-02-04.pdf"

ASSET_DIR = Path(r"C:\Users\hmlee\OneDrive\바탕 화면\포폴리소스\Dots&Boxes")
GAME_LOGIC = ASSET_DIR / "게임로직플로우.png"
SERVER_FLOW = ASSET_DIR / "권위형서버플로우.png"
GAMEPLAY = Path(r"C:\Users\hmlee\AppData\Local\Temp\browser-use\assets\0b6d1758-63d4-4c01-a1b2-4b2f50e9ad3e\e6e25283a6582e49")
PROMO_ART = Path(r"D:\Fork\Dots-Boxes\ReleaseAssets\Marketing\DotsArena_PromoArt_Master.png")
LOGO = Path(r"D:\Fork\Dots-Boxes\ReleaseAssets\Marketing\DotsArena_Logo_Transparent.png")

pdfmetrics.registerFont(TTFont("KR", r"C:\Windows\Fonts\malgun.ttf"))
pdfmetrics.registerFont(TTFont("KR-Bold", r"C:\Windows\Fonts\malgunbd.ttf"))
pdfmetrics.registerFont(TTFont("KR-Serif", r"C:\Windows\Fonts\NotoSerifKR-VF.ttf"))
pdfmetrics.registerFontFamily("KR", normal="KR", bold="KR-Bold")

W, H = landscape(A4)
CREAM = "#FFF9EE"
PAPER = "#FFFFFF"
INK = "#172A45"
NAVY = "#11243F"
MUTED = "#697386"
BLUE = "#2478D4"
CORAL = "#EB5A4F"
YELLOW = "#F2C94C"
MINT = "#55C9B2"
LINE = "#DDD8CC"

c = canvas.Canvas(str(PDF_PATH), pagesize=(W, H))
c.setTitle("이현민 포트폴리오 | Dots Arena")
c.setAuthor("이현민")
c.setSubject("Dots Arena 게임 프로젝트 3페이지")


def ty(y):
    return H - y


def txt(x, y, value, size=10, color=INK, bold=False, serif=False):
    c.setFillColor(HexColor(color))
    font = "KR-Serif" if serif else ("KR-Bold" if bold else "KR")
    c.setFont(font, size)
    c.drawString(x, ty(y), value)


def box(x, y, w, h, fill, radius=0, stroke=None, width=0.7, alpha=1.0):
    c.saveState()
    if hasattr(c, "setFillAlpha"):
        c.setFillAlpha(alpha)
    c.setFillColor(HexColor(fill))
    if stroke:
        c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(width)
    else:
        c.setStrokeColor(HexColor(fill))
    if radius:
        c.roundRect(x, H - y - h, w, h, radius, fill=1, stroke=1 if stroke else 0)
    else:
        c.rect(x, H - y - h, w, h, fill=1, stroke=1 if stroke else 0)
    c.restoreState()


def line(x1, y1, x2, y2, color=LINE, width=0.7):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x1, ty(y1), x2, ty(y2))


def circle(x, y, r, fill):
    c.setFillColor(HexColor(fill))
    c.circle(x, ty(y), r, fill=1, stroke=0)


def crop_white(im):
    rgb = im.convert("RGB")
    bg = Image.new("RGB", rgb.size, "white")
    diff = ImageChops.difference(rgb, bg).convert("L")
    mask = diff.point(lambda p: 255 if p > 8 else 0)
    bbox = mask.getbbox()
    return rgb.crop(bbox) if bbox else rgb


def draw_cover(path, x, y, w, h, centering=(0.5, 0.5), quality=94):
    with Image.open(path) as source:
        fitted = ImageOps.fit(
            source.convert("RGB"),
            (max(1, int(w * 3)), max(1, int(h * 3))),
            Image.Resampling.LANCZOS,
            centering=centering,
        )
        buffer = BytesIO()
        fitted.save(buffer, "JPEG", quality=quality, optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, mask="auto")


def draw_contain(path, x, y, w, h, trim=False, bg="#FFFFFF", scale=3):
    with Image.open(path) as source:
        im = crop_white(source) if trim else source.convert("RGB")
        target = (max(1, int(w * scale)), max(1, int(h * scale)))
        contained = ImageOps.contain(im, target, Image.Resampling.LANCZOS)
        canvas_im = Image.new("RGB", target, bg)
        px = (target[0] - contained.width) // 2
        py = (target[1] - contained.height) // 2
        canvas_im.paste(contained, (px, py))
        buffer = BytesIO()
        canvas_im.save(buffer, "PNG", optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, mask="auto")


def draw_logo(path, x, y, w, h):
    with Image.open(path) as source:
        im = source.convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        target = (max(1, int(w * 3)), max(1, int(h * 3)))
        contained = ImageOps.contain(im, target, Image.Resampling.LANCZOS)
        buffer = BytesIO()
        contained.save(buffer, "PNG", optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, preserveAspectRatio=True, anchor="c", mask="auto")


def small_header(page_num, label, light=False):
    color = "#D9E3F0" if light else MUTED
    txt(42, 35, f"{page_num:02d}", 9, CORAL, True)
    txt(72, 35, label, 8.5, color, True)
    txt(W - 156, 35, "LEE HYUNMIN  /  UNITY · C#", 8.2, color)


def page_link(x, y, label, url, light=False):
    color = "#E8EEF6" if light else INK
    txt(x, y, label, 8.5, color, True)
    width = pdfmetrics.stringWidth(label, "KR-Bold", 8.5)
    c.linkURL(url, (x, ty(y + 8), x + width, ty(y - 10)), relative=0, thickness=0)
    return width


def footer(page_num, links, light=False):
    color = "#435570" if light else LINE
    line(42, 560, W - 42, 560, color, 0.55)
    x = 42
    for label, url in links:
        x += page_link(x, 580, label, url, light) + 25
    txt(W - 89, 580, f"{page_num:02d} / 10", 8.2, "#AAB6C6" if light else MUTED, True)


# ---------------------------------------------------------------------------
# PAGE 02 — Product overview
# ---------------------------------------------------------------------------
box(0, 0, W, H, CREAM)
draw_cover(PROMO_ART, 521, 0, W - 521, H, centering=(0.50, 0.46))
box(521, 0, W - 521, H, NAVY, alpha=0.16)
small_header(2, "GAME PROJECT 01  ·  OVERVIEW")

txt(43, 93, "Dots Arena", 39, INK, True)
txt(45, 127, "선을 잇고, 영역을 차지하는", 15.8, INK, serif=True)
txt(45, 151, "모바일 전략 보드게임", 15.8, INK, serif=True)
box(45, 174, 53, 5, CORAL, 2)

txt(45, 214, "점을 연결해 사각형을 완성하고 상대보다 더 많은 영역을", 10.6, INK)
txt(45, 234, "차지합니다. 단순한 규칙 안에서 선의 순서와 연속 득점을", 10.6, INK)
txt(45, 254, "고민하도록 4×4 보드와 선택 후 확정 입력을 설계했습니다.", 10.6, INK)

txt(45, 296, "2026.08 — 2026.09", 9.2, MUTED, True)
txt(184, 296, "개인 프로젝트", 9.2, MUTED, True)
txt(285, 296, "UNITY 6 · C# · ANDROID", 9.2, MUTED, True)
line(45, 315, 475, 315, LINE, 0.7)

features = [
    ("01", "LOCAL", "한 기기에서\n바로 시작하는 2인 대전", CORAL),
    ("02", "ONLINE", "서버가 판정하는\n실시간 1:1 대전", BLUE),
    ("03", "INPUT", "미리보기 후 확정해\n모바일 오입력 감소", MINT),
]
for i, (num, title, body, accent) in enumerate(features):
    x = 45 + i * 146
    txt(x, 349, num, 9.5, accent, True)
    txt(x, 375, title, 13, INK, True)
    first, second = body.split("\n")
    txt(x, 400, first, 9.2, MUTED)
    txt(x, 417, second, 9.2, MUTED)

line(45, 447, 475, 447, LINE, 0.7)
txt(45, 477, "담당", 8.5, CORAL, True)
txt(91, 477, "게임 규칙 · 모바일 입력 · 로컬/온라인 공통 세션", 9.5, INK, True)
txt(91, 498, "서버 권위형 대전 · MVP UI · Android Safe Area", 9.5, INK)
txt(45, 530, "RESULT", 8.5, BLUE, True)
txt(101, 530, "Google Play 출시", 12.2, INK, True)

# Real gameplay screen over the key art.
box(614, 132, 157, 326, "#081528", 16, "#FFFFFF", 1.0, alpha=0.35)
box(622, 140, 141, 310, "#FFFFFF", 11)
draw_cover(GAMEPLAY, 627, 145, 131, 300, centering=(0.50, 0.43))
box(666, 147, 53, 7, "#081528", 4)
box(549, 70, 254, 67, NAVY, 12, alpha=0.78)
draw_logo(LOGO, 573, 78, 205, 50)
txt(614, 480, "ACTUAL GAMEPLAY", 8.2, "#F5F8FC", True)
txt(613, 500, "로컬과 온라인이 같은 보드 경험을 공유합니다.", 8.6, "#F5F8FC")

footer(2, [
    ("Google Play", "https://play.google.com/store/apps/details?id=com.Team5DD.DotsBoxes"),
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("플레이 영상", "https://www.youtube.com/watch?v=rTWcbsqDhEA"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
])
c.showPage()


# ---------------------------------------------------------------------------
# PAGE 03 — Core rules
# ---------------------------------------------------------------------------
box(0, 0, W, H, CREAM)
small_header(3, "GAME PROJECT 01  ·  CORE GAME LOGIC")

# Quiet board motif.
for row in range(4):
    for col in range(4):
        circle(52 + col * 22, 105 + row * 22, 2.4, "#D9D4C8")

txt(43, 92, "한 번의 선 확정이", 29, INK, True)
txt(43, 127, "게임 전체를 바꿉니다", 29, INK, True)
txt(45, 163, "규칙을 화면에서 분리하고, 로컬과 온라인이 같은 판정을 공유하도록 했습니다.", 10.3, MUTED)

line(45, 196, 444, 196, LINE, 0.8)

steps = [
    ("01", "입력 검증", "현재 턴, Edge 범위, 기존 소유 상태를 확인합니다.", CORAL),
    ("02", "인접 영역 판정", "선에 연결된 최대 두 개의 Box를 검사합니다.", BLUE),
    ("03", "턴과 결과 갱신", "영역을 얻으면 턴을 유지하고, 아니면 넘깁니다.", MINT),
]
for i, (num, title, body, accent) in enumerate(steps):
    y = 232 + i * 79
    circle(57, y - 4, 10.5, accent)
    txt(50.5, y, num, 7.3, PAPER, True)
    txt(83, y - 5, title, 12.5, INK, True)
    txt(83, y + 17, body, 9.3, MUTED)
    if i < 2:
        line(57, y + 15, 57, y + 57, "#C9C2B4", 1.1)

txt(45, 482, "설계 결과", 8.5, CORAL, True)
txt(45, 511, "25 DOT", 14.2, INK, True)
txt(129, 511, "40 EDGE", 14.2, INK, True)
txt(228, 511, "16 BOX", 14.2, INK, True)
txt(45, 534, "ID 기반 인접 관계로 보드 판정을 단순화했습니다.", 9.2, MUTED)

# Chart as the main artifact, deliberately oversized.
box(474, 92, 321, 456, "#C9C1B4", 8, alpha=0.35)
box(468, 86, 321, 456, PAPER, 8)
txt(488, 111, "GAME LOGIC FLOW", 8.5, CORAL, True)
line(488, 124, 768, 124, "#E6E0D6", 0.6)
draw_contain(GAME_LOGIC, 486, 132, 285, 394, trim=True, bg=PAPER, scale=4)

footer(3, [
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
])
c.showPage()


# ---------------------------------------------------------------------------
# PAGE 04 — Server-authoritative multiplayer
# ---------------------------------------------------------------------------
box(0, 0, W, H, NAVY)
small_header(4, "GAME PROJECT 01  ·  MULTIPLAYER", light=True)

box(43, 87, 353, 453, "#07162A", 9, alpha=0.34)
box(38, 82, 353, 453, PAPER, 9)
txt(57, 108, "SERVER AUTHORITY FLOW", 8.5, CORAL, True)
line(57, 122, 370, 122, "#E3E7EC", 0.6)
draw_contain(SERVER_FLOW, 57, 131, 313, 385, trim=True, bg=PAPER, scale=4)

txt(430, 91, "서버가 판정하고,", 27.5, PAPER, True)
txt(430, 126, "클라이언트는 결과를 그립니다", 27.5, PAPER, True)
txt(432, 160, "인증 · 매치 · 턴 · 게임 규칙을 서버에서 최종 판정했습니다.", 9.8, "#B8C6D8")

# Request → validate → snapshot, visually integrated with the page.
txt(431, 205, "CLIENT REQUEST", 8.2, "#8FA3BB", True)
line(432, 218, 751, 218, "#435876", 1.0)
circle(432, 218, 4, CORAL)
circle(591, 218, 4, YELLOW)
circle(751, 218, 4, MINT)
txt(548, 205, "VALIDATE", 8.2, "#8FA3BB", True)
txt(686, 205, "SNAPSHOT", 8.2, "#8FA3BB", True)

items = [
    ("RequestId", "동일 요청이면 저장된 응답을 재사용해", "중복 실행을 막았습니다.", CORAL),
    ("Revision", "오래된 상태의 요청을 거부해", "처리 순서를 검증했습니다.", YELLOW),
    ("Snapshot", "보드·점수·턴·결과 전체를 전달해", "상태 불일치를 복구했습니다.", MINT),
]
for i, (title, body1, body2, accent) in enumerate(items):
    y = 267 + i * 84
    txt(431, y, title, 17.8, accent, True)
    txt(555, y - 1, body1, 9.4, PAPER)
    txt(555, y + 19, body2, 9.4, "#B8C6D8")
    if i < 2:
        line(431, y + 42, 791, y + 42, "#354B68", 0.65)

box(430, 510, 360, 31, "#203956", 5)
txt(445, 531, "재전송 · 오래된 Revision · 전체 40 Edge 경기 시나리오 검증", 8.8, "#E8EEF6", True)

footer(4, [
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
], light=True)
c.showPage()
c.save()


reader = PdfReader(str(PDF_PATH))
assert len(reader.pages) == 3
required = [
    ["Dots Arena", "Google Play 출시", "실시간 1:1 대전"],
    ["한 번의 선 확정이", "인접 영역 판정", "40 EDGE"],
    ["서버가 판정하고", "RequestId", "Revision", "Snapshot"],
]
for page, values in zip(reader.pages, required):
    extracted = page.extract_text()
    for value in values:
        assert value in extracted, value

annotation_counts = [len(page.get("/Annots", [])) for page in reader.pages]
assert annotation_counts == [4, 2, 2], annotation_counts
print(PDF_PATH)
print("Validated: 3 pages, Korean text extraction, 8 clickable links.")
