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
FEATURE = ASSET_DIR / "DotsArena_FeatureGraphic_1024x500.png"
GAME_LOGIC = ASSET_DIR / "게임로직플로우.png"
SERVER_FLOW = ASSET_DIR / "권위형서버플로우.png"
GAMEPLAY = Path(r"C:\Users\hmlee\AppData\Local\Temp\browser-use\assets\0b6d1758-63d4-4c01-a1b2-4b2f50e9ad3e\e6e25283a6582e49")

pdfmetrics.registerFont(TTFont("KR", r"C:\Windows\Fonts\malgun.ttf"))
pdfmetrics.registerFont(TTFont("KR-Bold", r"C:\Windows\Fonts\malgunbd.ttf"))
pdfmetrics.registerFontFamily("KR", normal="KR", bold="KR-Bold")

W, H = landscape(A4)
INK = "#172638"
MUTED = "#687587"
BLUE = "#2464C6"
GREEN = "#16836B"
RED = "#D84A35"
PALE_BLUE = "#EDF3FC"
PALE_GREEN = "#EAF7F3"
PALE = "#F5F7FA"
LINE = "#DDE3EA"

c = canvas.Canvas(str(PDF_PATH), pagesize=(W, H))
c.setTitle("이현민 포트폴리오 | Dots Arena")
c.setAuthor("이현민")
c.setSubject("Dots Arena 게임 프로젝트 3페이지")


def ty(y):
    return H - y


def text(x, y, value, size=11, color=INK, bold=False):
    c.setFillColor(HexColor(color))
    c.setFont("KR-Bold" if bold else "KR", size)
    c.drawString(x, ty(y), value)


def center_text(x, y, w, value, size=11, color=INK, bold=False):
    font = "KR-Bold" if bold else "KR"
    tw = pdfmetrics.stringWidth(value, font, size)
    text(x + (w - tw) / 2, y, value, size, color, bold)


def box(x, y, w, h, fill, radius=0, stroke=None, width=0.7):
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


def rule(x1, y, x2, color=LINE, width=0.65):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x1, ty(y), x2, ty(y))


def crop_white(im):
    rgb = im.convert("RGB")
    bg = Image.new("RGB", rgb.size, "white")
    diff = ImageChops.difference(rgb, bg).convert("L")
    mask = diff.point(lambda p: 255 if p > 8 else 0)
    bbox = mask.getbbox()
    return rgb.crop(bbox) if bbox else rgb


def draw_contain(path, x, y, w, h, trim=False, bg="white"):
    with Image.open(path) as source:
        im = crop_white(source) if trim else source.convert("RGB")
        target_w = max(1, int(w * 4))
        target_h = max(1, int(h * 4))
        contained = ImageOps.contain(im, (target_w, target_h), Image.Resampling.LANCZOS)
        canvas_im = Image.new("RGB", (target_w, target_h), bg)
        px = (target_w - contained.width) // 2
        py = (target_h - contained.height) // 2
        canvas_im.paste(contained, (px, py))
        buffer = BytesIO()
        canvas_im.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, mask="auto")


def draw_cover(path, x, y, w, h, centering=(0.5, 0.5)):
    with Image.open(path) as source:
        im = ImageOps.fit(
            source.convert("RGB"),
            (max(1, int(w * 3)), max(1, int(h * 3))),
            Image.Resampling.LANCZOS,
            centering=centering,
        )
        buffer = BytesIO()
        im.save(buffer, format="JPEG", quality=93, optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, mask="auto")


def header(section, page_num):
    box(44, 31, 23, 3, BLUE)
    text(77, 36, section, 9.2, BLUE, True)
    text(662, 36, f"이현민  /  Unity · C#   {page_num:02d}", 9.1, MUTED)


def link(x, y, label, url):
    text(x, y, label, 9.6, BLUE, True)
    width = pdfmetrics.stringWidth(label, "KR-Bold", 9.6)
    rule(x, y + 4, x + width, "#AEC5E8", 0.7)
    c.linkURL(url, (x, ty(y + 7), x + width, ty(y - 12)), relative=0, thickness=0)


def footer(page_num, links):
    rule(44, 557, W - 44)
    x = 44
    for label, url in links:
        link(x, 581, label, url)
        x += pdfmetrics.stringWidth(label, "KR-Bold", 9.6) + 30
    text(W - 139, 581, f"PORTFOLIO  /  {page_num:02d}", 8.5, MUTED)


def bullet(x, y, title, body, accent=BLUE):
    box(x, y - 8, 4, 4, accent, 2)
    text(x + 13, y, title, 10.7, INK, True)
    text(x + 13, y + 20, body, 9.4, MUTED)


# PAGE 02 - Overview
box(0, 0, W, H, "#FFFFFF")
header("GAME PROJECT 01 · OVERVIEW", 2)
text(44, 88, "Dots Arena", 33, INK, True)
text(46, 121, "선을 연결해 영역을 차지하는 모바일 전략 보드게임", 14.0, INK)
text(46, 153, "2026.08 - 2026.09", 10.0, MUTED)
text(177, 153, "개인 프로젝트", 10.0, MUTED)
text(272, 153, "Unity 6 · C# · Android", 10.0, MUTED)
rule(44, 174, W - 44)

box(44, 195, 398, 194, PALE, 10)
draw_cover(FEATURE, 50, 201, 386, 182)
text(45, 411, "점을 연결해 사각형을 완성하고, 상대보다 더 많은 영역을 차지합니다.", 10.7, INK, True)
text(45, 432, "선의 순서와 연속 득점 가능성을 판단하는 4×4 전략 플레이에 집중했습니다.", 9.9, MUTED)

box(44, 454, 398, 79, PALE_BLUE, 8)
text(61, 477, "담당 범위", 9.6, BLUE, True)
text(61, 498, "게임 규칙 · 모바일 입력 · 로컬/온라인 공통 세션", 10.4, INK, True)
text(61, 518, "서버 권위형 대전 · MVP UI · Android Safe Area", 9.6, INK)

box(468, 195, 145, 338, PALE, 10)
draw_contain(GAMEPLAY, 474, 201, 133, 326, bg="#F5F7FA")
text(474, 548, "실제 온라인 대전 화면", 8.3, MUTED)

text(640, 211, "핵심 플레이", 10.0, MUTED, True)
bullet(640, 240, "로컬 2인", "한 기기에서 별도의 대기 없이 즉시 대전")
bullet(640, 298, "실시간 1:1", "빠른 매칭과 양쪽 경기 상태 동기화")
bullet(640, 356, "선택 후 확정", "미리보기 이후 확정해 모바일 오입력 감소")

box(637, 407, 161, 126, PALE_GREEN, 8)
text(653, 430, "구현 결과", 9.5, GREEN, True)
text(653, 455, "Google Play 출시", 13.1, INK, True)
text(653, 481, "로컬과 온라인에서", 9.5, INK)
text(653, 500, "동일한 규칙과 보드 경험 제공", 9.5, INK)
link(653, 523, "스토어에서 보기", "https://play.google.com/store/apps/details?id=com.Team5DD.DotsBoxes")

footer(2, [
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("플레이 영상", "https://www.youtube.com/watch?v=rTWcbsqDhEA"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
])
c.showPage()


# PAGE 03 - Game logic
box(0, 0, W, H, "#FFFFFF")
header("GAME PROJECT 01 · GAME LOGIC", 3)
text(44, 88, "규칙을 화면에서 분리해", 28.5, INK, True)
text(44, 121, "두 플레이 방식이 같은 판정을 공유", 28.5, INK, True)
text(46, 155, "DotsBoard · DotsRule · MoveResult · BoardTopology", 10.2, MUTED)
rule(44, 174, W - 44)

# Left explanation
text(44, 207, "한 번의 선 확정", 10.0, MUTED, True)
steps = [
    ("01", "입력 검증", "현재 턴·Edge 범위·기존 소유 상태 확인"),
    ("02", "인접 영역 판정", "선에 연결된 최대 두 개의 Box 검사"),
    ("03", "턴과 결과 갱신", "영역 획득 시 연속 턴, 아니면 상대 턴"),
]
for i, (num, title_value, body) in enumerate(steps):
    y = 222 + i * 74
    box(44, y, 446, 60, PALE_BLUE if i == 1 else PALE, 8, LINE)
    text(60, y + 24, num, 9.8, BLUE, True)
    text(98, y + 24, title_value, 11.7, INK, True)
    text(98, y + 45, body, 9.2, MUTED)

text(44, 466, "설계 결과", 10.0, MUTED, True)
bullet(44, 490, "규칙과 화면 분리", "로컬·온라인에서 같은 선·영역·턴 판정 사용")
bullet(44, 532, "ID 기반 보드 구조", "25 Dot · 40 Edge · 16 Box의 인접 관계 계산")

# Right chart
box(518, 195, 280, 342, "#FFFFFF", 10, LINE)
draw_contain(GAME_LOGIC, 526, 203, 264, 326, trim=True)

footer(3, [
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
])
c.showPage()


# PAGE 04 - Multiplayer
box(0, 0, W, H, "#FFFFFF")
header("GAME PROJECT 01 · MULTIPLAYER", 4)
text(44, 88, "네트워크 지연과 재전송에도", 28.5, INK, True)
text(44, 121, "한 번만 반영되는 경기 상태", 28.5, INK, True)
text(46, 155, "Server Authority · RequestId · Revision · Full Snapshot", 10.2, MUTED)
rule(44, 174, W - 44)

# Left chart
box(44, 195, 294, 342, "#FFFFFF", 10, LINE)
draw_contain(SERVER_FLOW, 52, 203, 278, 326, trim=True)

# Right explanation
text(366, 205, "서버 권위형 처리", 10.0, MUTED, True)
box(366, 219, 432, 64, PALE_BLUE, 8)
center_text(381, 244, 100, "클라이언트 요청", 9.3, BLUE, True)
text(491, 244, "→", 12.0, MUTED, True)
center_text(519, 244, 92, "서버 검증", 9.3, BLUE, True)
text(621, 244, "→", 12.0, MUTED, True)
center_text(649, 244, 132, "Snapshot 전송", 9.3, BLUE, True)
text(385, 269, "인증 · 매치 · 턴 · Revision · 게임 규칙을 서버에서 최종 판정", 9.2, INK)

cards = [
    (302, "RequestId", "동일 요청은 저장된 응답 재사용", "중복 실행 방지", BLUE, PALE),
    (376, "Revision", "오래된 상태의 요청은 거부", "처리 순서 검증", GREEN, PALE_GREEN),
    (450, "Snapshot", "보드·점수·턴·결과 전체 전달", "상태 불일치 복구", BLUE, PALE),
]
for y, title_value, body, foot, accent, fill in cards:
    box(366, y, 432, 61, fill, 8, LINE)
    box(366, y, 5, 61, accent, 3)
    text(385, y + 24, title_value, 11.4, INK, True)
    text(485, y + 24, body, 9.4, INK)
    text(385, y + 47, foot, 8.8, accent, True)

footer(4, [
    ("GitHub", "https://github.com/IIBluEll/Dots-Boxes"),
    ("기술 문서", "https://wiki.hmlee4135.cloud/books/e7b24/chapter/unity-dots-arena"),
])
c.showPage()
c.save()


# Structural validation
reader = PdfReader(str(PDF_PATH))
assert len(reader.pages) == 3
required = [
    ["Dots Arena", "Google Play 출시", "담당 범위"],
    ["규칙을 화면에서 분리해", "인접 영역 판정", "25 Dot"],
    ["네트워크 지연과 재전송에도", "RequestId", "Revision", "Snapshot"],
]
for page, values in zip(reader.pages, required):
    extracted = page.extract_text()
    for value in values:
        assert value in extracted, value

annotation_counts = [len(page.get("/Annots", [])) for page in reader.pages]
assert annotation_counts == [4, 2, 2], annotation_counts
print(PDF_PATH)
print("Validated: 3 pages, Korean text extraction, 8 clickable links.")
