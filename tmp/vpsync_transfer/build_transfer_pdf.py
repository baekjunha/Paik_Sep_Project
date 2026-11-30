from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(r"C:\work\Paik_Sep_Project")
SOURCE = Path(r"C:\Users\PC\Desktop\VPSync_Transfer\세팅법.pdf")
TEMP = ROOT / "tmp" / "pdfs" / "transfer_revised"
OUTPUT = ROOT / "output" / "pdf" / "VPSync_새PC_세팅법.pdf"

FONT_REGULAR = r"C:\Windows\Fonts\malgun.ttf"
FONT_BOLD = r"C:\Windows\Fonts\malgunbd.ttf"

NAVY = HexColor("#15233A")
MUTED = HexColor("#627187")
LINE = HexColor("#CED8E5")
LIGHT_GRAY = HexColor("#F3F6FA")
GREEN = HexColor("#00A86B")
LIGHT_GREEN = HexColor("#EAF7F1")
BLUE = HexColor("#246BFD")
ORANGE = HexColor("#E67E22")
LIGHT_ORANGE = HexColor("#FFF3DE")
WHITE = HexColor("#FFFFFF")

PAGE_W, PAGE_H = A4
LEFT = 50
RIGHT = PAGE_W - 50


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Malgun", FONT_REGULAR))
    pdfmetrics.registerFont(TTFont("MalgunBold", FONT_BOLD))


def draw_header(c: canvas.Canvas, page_number: int) -> None:
    c.setFillColor(MUTED)
    c.setFont("Malgun", 7.5)
    c.drawString(LEFT, PAGE_H - 29, "VPSync 새 Windows PC 이전·복구 안내")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(LEFT, PAGE_H - 40, RIGHT, PAGE_H - 40)
    c.setFillColor(MUTED)
    c.setFont("Malgun", 7)
    c.drawRightString(RIGHT, 28, str(page_number))


def wrap_text(text: str, font_name: str, font_size: float, max_width: float) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        if not paragraph:
            lines.append("")
            continue
        current = ""
        for token in paragraph.split(" "):
            candidate = token if not current else f"{current} {token}"
            if pdfmetrics.stringWidth(candidate, font_name, font_size) <= max_width:
                current = candidate
                continue
            if current:
                lines.append(current)
            if pdfmetrics.stringWidth(token, font_name, font_size) <= max_width:
                current = token
                continue
            fragment = ""
            for char in token:
                candidate_fragment = fragment + char
                if pdfmetrics.stringWidth(candidate_fragment, font_name, font_size) <= max_width:
                    fragment = candidate_fragment
                else:
                    if fragment:
                        lines.append(fragment)
                    fragment = char
            current = fragment
        if current:
            lines.append(current)
    return lines


def draw_wrapped(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    max_width: float,
    font_name: str = "Malgun",
    font_size: float = 9,
    leading: float = 14,
    color=NAVY,
) -> float:
    c.setFillColor(color)
    c.setFont(font_name, font_size)
    for line in wrap_text(text, font_name, font_size, max_width):
        c.drawString(x, y, line)
        y -= leading
    return y


def draw_box(c: canvas.Canvas, x: float, y: float, width: float, height: float, fill, stroke) -> None:
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(0.8)
    c.roundRect(x, y, width, height, 4, fill=1, stroke=1)


def build_page_one(path: Path) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    draw_header(c, 1)

    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 24)
    c.drawCentredString(PAGE_W / 2, 670, "VPSync 새 Windows PC 세팅법")
    c.setFillColor(MUTED)
    c.setFont("Malgun", 11)
    c.drawCentredString(PAGE_W / 2, 640, "완성된 Unreal 프로젝트 ZIP + Review 서버 ZIP 기준")

    draw_box(c, LEFT, 540, RIGHT - LEFT, 58, LIGHT_GREEN, GREEN)
    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 8.5)
    c.drawString(65, 580, "완료 기준")
    draw_wrapped(
        c,
        "Shot 선택 → F6 캡처 → iPad 필기 SEND → SAVE → LOAD → 동일 Shot·Frame·필기·과거 PNG 복원 → LIVE 복귀를 끝까지 통과한다.",
        65,
        565,
        RIGHT - 80,
        font_size=8.5,
        leading=13,
    )

    rows = [
        ("전달 파일", "내용"),
        ("Paik_Sep_Project_2026-11-19.zip", "외부 Content·WebApp 백업·DB 백업·Review PNG를 포함한 Unreal 프로젝트"),
        ("VPSyncReviewServer_2026-11-19.zip", ".NET 8 Review API 전체 소스"),
        ("WebApp_복구.ps1", "10/6 public 미생성 문제를 포함한 WebApp 자동 복구"),
        ("SHA256SUMS.txt", "전달 중 파일 손상 확인용 해시"),
        ("세팅법.pdf", "이 문서"),
    ]
    table_x = LEFT
    table_top = 518
    col1 = 185
    col2 = RIGHT - LEFT - col1
    row_h = 22
    for index, (left_text, right_text) in enumerate(rows):
        y = table_top - row_h * (index + 1)
        if index == 0:
            c.setFillColor(NAVY)
            c.setStrokeColor(NAVY)
        else:
            c.setFillColor(WHITE if index % 2 else LIGHT_GRAY)
            c.setStrokeColor(LINE)
        c.rect(table_x, y, col1, row_h, fill=1, stroke=1)
        c.rect(table_x + col1, y, col2, row_h, fill=1, stroke=1)
        c.setFillColor(WHITE if index == 0 else NAVY)
        c.setFont("MalgunBold" if index == 0 else "Malgun", 7.2)
        c.drawString(table_x + 5, y + 7, left_text)
        c.drawString(table_x + col1 + 5, y + 7, right_text)

    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 17)
    c.drawString(57, 344, "권장 복원 순서")
    bullets = [
        "1. ZIP 해시·CRC 확인",
        "2. UE 5.7·Visual Studio·.NET 8·LocalDB 설치",
        "3. Unreal 프로젝트 빌드와 PIE 확인",
        "4. WebApp_복구.ps1로 강제 빌드·public 생성·ReviewPad 배치",
        "5. Review 서버 압축 해제와 DB·PNG 복원",
        "6. 포트 검사 후 SAVE/LOAD 전체 검증",
    ]
    y = 317
    c.setFont("Malgun", 8.5)
    for bullet in bullets:
        c.drawString(61, y, f"• {bullet}")
        y -= 17

    c.save()


def build_page_eight(path: Path) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    draw_header(c, 8)

    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 18)
    c.drawString(57, 760, "4. Remote Control WebApp 복원")
    draw_wrapped(
        c,
        "Unreal Editor와 기존 WebApp을 종료한 뒤 관리자 권한 PowerShell에서 실행한다. 새 PC에 Server/public이 없어도 복구 스크립트가 강제 빌드로 먼저 생성한다.",
        57,
        728,
        RIGHT - 57,
        font_size=8.5,
        leading=13,
    )

    c.setFillColor(BLUE)
    c.setFont("MalgunBold", 13)
    c.drawString(57, 680, "4-1. 자동 복구 실행")
    draw_box(c, 57, 610, RIGHT - 57, 56, LIGHT_GRAY, LINE)
    c.setFillColor(NAVY)
    c.setFont("Courier", 7.2)
    code_lines = [
        'Set-ExecutionPolicy -Scope Process Bypass',
        '& "D:\\VPSync_Transfer\\WebApp_복구.ps1" `',
        '  -ProjectPath "C:\\VPSync\\Paik_Sep_Project"',
    ]
    code_y = 646
    for line in code_lines:
        c.drawString(68, code_y, line)
        code_y -= 13

    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 10)
    c.drawString(57, 588, "스크립트 처리 순서")
    steps = [
        "기존 Server/public이 있으면 public_backup_날짜시간으로 보존",
        "프로젝트 bak/App.ts를 WebApp Server/src/App.ts에 배치",
        "Start.bat --build를 실행하여 build와 public을 강제 재생성",
        "App.js·index.html·version.json 생성 여부를 확인",
        "생성 완료 후 vpsync_review_pad.html을 새 public에 복사",
    ]
    y = 570
    c.setFont("Malgun", 8)
    for index, step in enumerate(steps, 1):
        c.drawString(64, y, f"{index}. {step}")
        y -= 15

    draw_box(c, 57, 445, RIGHT - 57, 48, LIGHT_ORANGE, ORANGE)
    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 8.5)
    c.drawString(69, 478, "주의")
    draw_wrapped(
        c,
        "Unreal Editor가 꺼진 상태의 ECONNREFUSED 127.0.0.1:30020은 빌드 실패가 아니다. Server/public과 필수 파일 생성 여부로 판정한다.",
        69,
        463,
        RIGHT - 82,
        font_size=7.7,
        leading=12,
    )

    c.setFillColor(BLUE)
    c.setFont("MalgunBold", 13)
    c.drawString(57, 420, "4-2. WebApp 검사")
    draw_box(c, 57, 312, RIGHT - 57, 92, LIGHT_GRAY, LINE)
    commands = [
        'Test-Path "$WebApp\\Server\\public\\index.html"',
        'Test-Path "$WebApp\\Server\\public\\version.json"',
        'Test-NetConnection 127.0.0.1 -Port 30000',
        'Test-NetConnection 127.0.0.1 -Port 30010',
        'Test-NetConnection 127.0.0.1 -Port 30020',
        '(Invoke-WebRequest "http://127.0.0.1:30000/vpsync_review_pad.html" -UseBasicParsing).StatusCode',
    ]
    c.setFillColor(NAVY)
    c.setFont("Courier", 6.5)
    command_y = 388
    for command in commands:
        c.drawString(68, command_y, command)
        command_y -= 13

    draw_box(c, 57, 232, RIGHT - 57, 58, LIGHT_GREEN, GREEN)
    c.setFillColor(NAVY)
    c.setFont("MalgunBold", 8.5)
    c.drawString(69, 272, "통과 판정")
    draw_wrapped(
        c,
        "필수 경로가 모두 True이고 ReviewPad StatusCode=200이다. 세 포트가 열리고 active-review 응답에 mode와 reviewId가 있으면 다음 단계로 이동한다.",
        69,
        255,
        RIGHT - 82,
        font_size=7.7,
        leading=12,
    )

    c.setFillColor(MUTED)
    c.setFont("Malgun", 7.3)
    c.drawString(57, 205, "빌드 로그: Paik_Sep_Project\\Saved\\VPSyncTransfer\\WebAppBuild_날짜시간.log")
    c.save()


def replace_pages() -> None:
    TEMP.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    page_one = TEMP / "page_01.pdf"
    page_eight = TEMP / "page_08.pdf"
    build_page_one(page_one)
    build_page_eight(page_eight)

    original = PdfReader(str(SOURCE))
    replacement_one = PdfReader(str(page_one)).pages[0]
    replacement_eight = PdfReader(str(page_eight)).pages[0]
    writer = PdfWriter()
    for index, page in enumerate(original.pages):
        if index == 0:
            writer.add_page(replacement_one)
        elif index == 7:
            writer.add_page(replacement_eight)
        else:
            writer.add_page(page)
    writer.add_metadata(original.metadata or {})
    with OUTPUT.open("wb") as stream:
        writer.write(stream)


if __name__ == "__main__":
    register_fonts()
    replace_pages()
    print(OUTPUT)
