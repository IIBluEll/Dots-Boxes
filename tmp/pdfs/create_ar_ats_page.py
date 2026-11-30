from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps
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
PDF_PATH = OUT / "ar-ats-portfolio-page-08.pdf"

PHOTO = Path(r"C:\Users\hmlee\OneDrive\바탕 화면\포폴리소스\ARATS\현지공장_푸네_1.png")

pdfmetrics.registerFont(TTFont("KR", r"C:\Windows\Fonts\malgun.ttf"))
pdfmetrics.registerFont(TTFont("KR-Bold", r"C:\Windows\Fonts\malgunbd.ttf"))
pdfmetrics.registerFontFamily("KR", normal="KR", bold="KR-Bold")

W, H = landscape(A4)
INK = "#172638"
MUTED = "#687587"
BLUE = "#2464C6"
PALE_BLUE = "#EDF3FC"
PALE = "#F5F7FA"
LINE = "#DDE3EA"
GREEN = "#16836B"
PALE_GREEN = "#EAF7F3"

c = canvas.Canvas(str(PDF_PATH), pagesize=(W, H))
c.setTitle("이현민 포트폴리오 | 현대자동차 AR ATS")
c.setAuthor("이현민")
c.setSubject("HoloLens 2 기반 자동차 조립 교육 및 작업 안내 애플리케이션")


def ty(y):
    return H - y


def text(x, y, value, size=11, color=INK, bold=False):
    c.setFillColor(HexColor(color))
    c.setFont("KR-Bold" if bold else "KR", size)
    c.drawString(x, ty(y), value)


def box(x, y, w, h, fill, radius=0, stroke=None):
    c.setFillColor(HexColor(fill))
    if stroke:
        c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(0.7)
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


def cover_image(path, x, y, w, h):
    with Image.open(path) as source:
        source = source.convert("RGB")
        target_w = max(1, int(w * 3))
        target_h = max(1, int(h * 3))
        fitted = ImageOps.fit(
            source,
            (target_w, target_h),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.45),
        )
        buffer = BytesIO()
        fitted.save(buffer, format="JPEG", quality=93, optimize=True)
        buffer.seek(0)
        c.drawImage(ImageReader(buffer), x, H - y - h, width=w, height=h, mask="auto")


def link(x, y, label, url):
    text(x, y, label, 9.6, BLUE, True)
    width = pdfmetrics.stringWidth(label, "KR-Bold", 9.6)
    rule(x, y + 4, x + width, "#AEC5E8", 0.7)
    c.linkURL(url, (x, ty(y + 7), x + width, ty(y - 12)), relative=0, thickness=0)


def solution_card(y, number, title, lines, tag, accent=BLUE, fill=PALE):
    x, w, h = 392, 406, 92
    box(x, y, w, h, fill, 9, LINE)
    box(x, y, 5, h, accent, 3)
    text(x + 18, y + 25, number, 10.2, accent, True)
    text(x + 54, y + 25, title, 13.0, INK, True)
    text(x + 18, y + 52, lines[0], 9.7, INK)
    text(x + 18, y + 70, lines[1], 9.7, INK)
    tag_width = pdfmetrics.stringWidth(tag, "KR-Bold", 8.3) + 18
    box(x + w - tag_width - 14, y + 66, tag_width, 18, "#FFFFFF", 9, LINE)
    text(x + w - tag_width - 5, y + 79, tag, 8.3, accent, True)


# Page background and header
box(0, 0, W, H, "#FFFFFF")
box(44, 31, 23, 3, BLUE)
text(77, 36, "INDUSTRIAL MR PROJECT", 9.2, BLUE, True)
text(662, 36, "이현민  /  Unity · C#   08", 9.1, MUTED)

# Title block
text(44, 88, "현대자동차 AR ATS", 31.5, INK, True)
text(46, 121, "신입 작업자의 조립 교육과 작업 안내를 지원하는 HoloLens 2 MR 앱", 13.0, INK)
text(46, 153, "2024.07 - 2025.11", 10.0, MUTED)
text(177, 153, "회사 프로젝트", 10.0, MUTED)
text(268, 153, "Unity 2022.3 · C# · MRTK 2 · HoloLens 2", 10.0, MUTED)
rule(44, 174, W - 44)

# Left: field photo and ownership/result
box(44, 195, 324, 181, PALE, 10)
cover_image(PHOTO, 49, 200, 314, 171)
text(45, 395, "인도 푸네 현장에서 HoloLens 2 기반 MR 작업 가이드 검증", 9.3, INK, True)
text(45, 413, "보안 서약에 따라 일부 설비와 현장 정보는 마스킹했습니다.", 8.3, MUTED)

box(44, 431, 324, 62, PALE_BLUE, 8)
text(60, 452, "담당 범위", 9.4, BLUE, True)
text(60, 472, "앱 개발 · MVP/상태 전환 UI · CMS/FBX 런타임 로딩", 8.8, INK)
text(60, 487, "QR/World Locking · P6000/녹화 TCP · 의장/엔진 통합", 8.8, INK)

box(44, 501, 324, 45, PALE_GREEN, 8)
text(60, 519, "현장 결과", 9.3, GREEN, True)
text(120, 519, "첸나이·푸네·울산 프로젝트 수행", 8.8, INK, True)
text(60, 538, "푸네 양산 라인 기준 안정성 검증 · CMS 공정 데이터 운영", 8.6, INK)

# Right: three concise technical contributions
text(392, 204, "현장 공정과 공간 좌표를 운영 가능한 구조로", 10.0, MUTED, True)

solution_card(
    216,
    "01",
    "CMS 기반 콘텐츠 운영",
    [
        "공정·작업·미디어·모델 위치를 CMS 설정으로 런타임 반영하고,",
        "필요한 FBX 모델만 내려받아 현장의 콘텐츠 변경에 대응했습니다.",
    ],
    "Runtime FBX",
)

solution_card(
    320,
    "02",
    "QR + World Locking 위치 정합",
    [
        "QR 포즈와 저장 좌표의 오차를 비교해 필요한 경우에만 갱신하고,",
        "실제 설비 위 MR 모델의 좌표를 안정적으로 유지했습니다.",
    ],
    "Spatial Anchor",
    accent=GREEN,
    fill=PALE_GREEN,
)

solution_card(
    424,
    "03",
    "의장·엔진 단일 프로젝트 운영",
    [
        "공통 UI와 기능은 재사용하고 서로 다른 코어만 Define Symbol로 분리해,",
        "Editor Tool에서 빌드 모드와 Product Name을 함께 전환했습니다.",
    ],
    "Define Symbol",
)

# Footer links and page number
rule(44, 557, W - 44)
link(44, 581, "프로젝트 요약", "https://www.notion.so/3d73be4054dd80319be3c319bceb9c1c")
link(151, 581, "기술 문서", "https://wiki.hmlee4135.cloud/books/vrmedia/chapter/ar-ar-ats")
text(W - 139, 581, "PORTFOLIO  /  08", 8.5, MUTED)

c.showPage()
c.save()

# Structural validation
reader = PdfReader(str(PDF_PATH))
assert len(reader.pages) == 1
extracted = reader.pages[0].extract_text()
for required in [
    "현대자동차 AR ATS",
    "CMS 기반 콘텐츠 운영",
    "QR + World Locking 위치 정합",
    "의장·엔진 단일 프로젝트 운영",
    "푸네 양산 라인 기준 안정성 검증",
    "P6000/녹화 TCP",
]:
    assert required in extracted, required
assert len(reader.pages[0].get("/Annots", [])) == 2
print(PDF_PATH)
print("Validated: 1 page, Korean text extraction, 2 clickable links.")
