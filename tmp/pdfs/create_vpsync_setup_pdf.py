from __future__ import annotations

import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    LongTable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


OUTPUT = r"C:\work\Paik_Sep_Project\output\pdf\VPSync_새PC_세팅법.pdf"

NAVY = colors.HexColor("#17243A")
BLUE = colors.HexColor("#2563EB")
PALE_BLUE = colors.HexColor("#EAF2FF")
GREEN = colors.HexColor("#159A62")
PALE_GREEN = colors.HexColor("#E9F8F0")
AMBER = colors.HexColor("#D97706")
PALE_AMBER = colors.HexColor("#FFF4D8")
RED = colors.HexColor("#C2413B")
PALE_RED = colors.HexColor("#FDECEC")
SLATE = colors.HexColor("#526176")
LIGHT = colors.HexColor("#F5F7FB")
GRID = colors.HexColor("#CFD7E4")


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Malgun", r"C:\Windows\Fonts\malgun.ttf"))
    pdfmetrics.registerFont(TTFont("MalgunBold", r"C:\Windows\Fonts\malgunbd.ttf"))
    pdfmetrics.registerFont(TTFont("Consolas", r"C:\Windows\Fonts\consola.ttf"))


register_fonts()

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="KTitle", fontName="MalgunBold", fontSize=26, leading=34,
    textColor=NAVY, alignment=TA_CENTER, spaceAfter=10,
))
styles.add(ParagraphStyle(
    name="KSubtitle", fontName="Malgun", fontSize=12, leading=19,
    textColor=SLATE, alignment=TA_CENTER, spaceAfter=18,
))
styles.add(ParagraphStyle(
    name="KH1", fontName="MalgunBold", fontSize=18, leading=25,
    textColor=NAVY, spaceBefore=2, spaceAfter=10,
))
styles.add(ParagraphStyle(
    name="KH2", fontName="MalgunBold", fontSize=13, leading=19,
    textColor=BLUE, spaceBefore=8, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="KBody", fontName="Malgun", fontSize=9.3, leading=15,
    textColor=NAVY, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="KSmall", fontName="Malgun", fontSize=8, leading=12,
    textColor=SLATE, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="KBullet", fontName="Malgun", fontSize=9.2, leading=14.5,
    textColor=NAVY, leftIndent=13, firstLineIndent=-8, bulletIndent=3,
    spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="KCallout", fontName="Malgun", fontSize=9.3, leading=15,
    textColor=NAVY, leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="KCode", fontName="Consolas", fontSize=7.4, leading=10.4,
    textColor=colors.HexColor("#162033"), leftIndent=6, rightIndent=6,
    borderPadding=6, backColor=colors.HexColor("#EEF2F7"),
    borderColor=GRID, borderWidth=0.5, borderRadius=3,
    spaceBefore=4, spaceAfter=8,
))


def P(text: str, style: str = "KBody") -> Paragraph:
    return Paragraph(text, styles[style])


def bullet(text: str) -> Paragraph:
    return Paragraph("• " + text, styles["KBullet"])


def code(text: str) -> Preformatted:
    return Preformatted(text.strip("\n"), styles["KCode"])


def callout(title: str, body: str, bg=PALE_BLUE, stroke=BLUE) -> Table:
    content = Paragraph(
        f'<font name="MalgunBold">{escape(title)}</font><br/>{body}',
        styles["KCallout"],
    )
    table = Table([[content]], colWidths=[174 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.9, stroke),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("ROUNDEDCORNERS", [5]),
    ]))
    return table


def data_table(rows, widths, header=True, font_size=8.2) -> LongTable:
    cooked = []
    for r_idx, row in enumerate(rows):
        style = "KSmall"
        cooked.append([
            Paragraph(
                f'<font name="MalgunBold">{escape(str(cell))}</font>' if header and r_idx == 0 else escape(str(cell)),
                ParagraphStyle(
                    f"cell_{r_idx}_{c_idx}", parent=styles[style],
                    fontName="MalgunBold" if header and r_idx == 0 else "Malgun",
                    fontSize=font_size, leading=font_size * 1.45,
                    textColor=colors.white if header and r_idx == 0 else NAVY,
                ),
            )
            for c_idx, cell in enumerate(row)
        ])
    table = LongTable(cooked, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    for i in range(1 if header else 0, len(rows)):
        commands.append(("BACKGROUND", (0, i), (-1, i), colors.white if i % 2 else LIGHT))
    table.setStyle(TableStyle(commands))
    return table


def page_header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor("#D7DEE9"))
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.setFont("Malgun", 7.5)
    canvas.setFillColor(SLATE)
    canvas.drawString(18 * mm, h - 10.5 * mm, "VPSync 새 Windows PC 이전·복구 안내")
    canvas.drawRightString(w - 18 * mm, 10 * mm, f"{doc.page}")
    canvas.restoreState()


def build_story():
    story = []
    story += [Spacer(1, 26 * mm), P("VPSync 새 Windows PC 세팅법", "KTitle")]
    story += [P("완성된 Unreal 프로젝트 ZIP + Review 서버 ZIP 기준", "KSubtitle")]
    story += [Spacer(1, 5 * mm)]
    story += [callout(
        "완료 기준",
        "Shot 선택 → F6 캡처 → iPad 필기 SEND → SAVE → LOAD → 동일 Shot·Frame·필기·과거 PNG 복원 → LIVE 복귀를 끝까지 통과한다.",
        PALE_GREEN, GREEN,
    )]
    story += [Spacer(1, 8 * mm)]
    story += [data_table([
        ["전달 파일", "내용"],
        ["Paik_Sep_Project_2026-11-19.zip", "외부 Content·WebApp 백업·DB 백업·Review PNG를 포함한 Unreal 프로젝트"],
        ["VPSyncReviewServer_2026-11-19.zip", ".NET 8 Review API 전체 소스"],
        ["SHA256SUMS.txt", "전달 중 파일 손상 확인용 해시"],
        ["세팅법.pdf", "이 문서"],
    ], [65 * mm, 109 * mm])]
    story += [Spacer(1, 8 * mm), P("권장 복원 순서", "KH1")]
    for t in [
        "1. ZIP 해시·CRC 확인",
        "2. UE 5.7·Visual Studio·.NET 8·LocalDB 설치",
        "3. Unreal 프로젝트 빌드와 PIE 확인",
        "4. Remote Control WebApp 3개 파일 배치",
        "5. Review 서버 압축 해제와 DB·PNG 복원",
        "6. 포트 검사 후 SAVE/LOAD 전체 검증",
    ]:
        story.append(bullet(t))
    story.append(PageBreak())

    story += [P("1. ZIP 무결성 확인과 압축 해제", "KH1")]
    story += [P("Windows 탐색기보다 7-Zip을 권장한다. 긴 경로와 큰 ZIP에서 오류를 더 명확하게 확인할 수 있다.")]
    story += [P("1-1. SHA-256 비교", "KH2")]
    story += [code(r'''
Get-FileHash "D:\VPSync_Transfer\Paik_Sep_Project_2026-11-19.zip" -Algorithm SHA256
Get-FileHash "D:\VPSync_Transfer\VPSyncReviewServer_2026-11-19.zip" -Algorithm SHA256
''')]
    story += [P("결과를 같은 폴더의 SHA256SUMS.txt와 비교한다. 한 글자라도 다르면 ZIP을 다시 전달한다.")]
    story += [P("1-2. ZIP 내부 검사", "KH2")]
    story += [code(r'''
& "C:\Program Files\7-Zip\7z.exe" t `
  "D:\VPSync_Transfer\Paik_Sep_Project_2026-11-19.zip"

& "C:\Program Files\7-Zip\7z.exe" t `
  "D:\VPSync_Transfer\VPSyncReviewServer_2026-11-19.zip"
''')]
    story += [callout("통과 판정", "두 검사 모두 마지막에 <b>Everything is Ok</b>가 표시되고 SHA-256이 일치한다.", PALE_GREEN, GREEN)]
    story += [P("1-3. 짧은 경로에 압축 해제", "KH2")]
    story += [code(r'''
C:\VPSync\Paik_Sep_Project
C:\VPSync\VPSyncReviewServer
''')]
    story += [P("ZIP 속성에 '차단 해제'가 보이면 체크한 뒤 압축을 푼다. 불완전하게 풀린 폴더에서 프로젝트를 열지 않는다.")]
    story += [P("필수 파일 확인", "KH2")]
    story += [code(r'''
$Project = "C:\VPSync\Paik_Sep_Project"
Test-Path "$Project\Paik_Sep_Project.uproject"
Test-Path "$Project\Content\Junha_Made"
Test-Path "$Project\Content\Characters"
Test-Path "$Project\Source"
Test-Path "$Project\Plugins"
Test-Path "$Project\bak\Database\VPSyncReviewDb_2026-11-19.bak"
''')]
    story += [callout("통과 판정", "모든 Test-Path 결과가 True다.", PALE_GREEN, GREEN)]
    story.append(PageBreak())

    story += [P("2. 설치 환경", "KH1")]
    story += [data_table([
        ["구성", "필수 내용"],
        ["Unreal Engine", "Epic Games Launcher, UE 5.7"],
        ["Visual Studio 2022", "C++ 게임 개발, 데스크톱 C++, Windows SDK, Unreal 도구"],
        ["압축 도구", "7-Zip"],
        ["Review 서버", ".NET 8 SDK x64 - Runtime만 설치하면 안 됨"],
        ["DB", "SQL Server Express LocalDB + SQL Server Management Studio 22"],
        ["GPU", "DX12·SM6 지원 GPU와 최신 드라이버"],
    ], [52 * mm, 122 * mm])]
    story += [Spacer(1, 5 * mm), callout(
        "버전 주의",
        ".NET 8은 2026-11-10에 지원이 종료됐지만 현재 VPSyncReviewServer가 net8.0을 대상으로 하므로 동일 실행을 위해 최신 8.0 SDK가 필요하다. 이전 작업이 끝난 뒤 별도 일정으로 지원 중인 .NET 버전 업그레이드를 검토한다.",
        PALE_AMBER, AMBER,
    )]
    story += [Spacer(1, 5 * mm), P("Microsoft 공식 설치 주소", "KH2")]
    story += [code(r'''
.NET 8 SDK
https://dotnet.microsoft.com/download/dotnet/8.0

SQL Server Express / LocalDB
https://learn.microsoft.com/sql/database-engine/configure-windows/sql-server-express-localdb

SQL Server Management Studio 22
https://learn.microsoft.com/ssms/install/install
''')]
    story += [callout("주의", "ZIP 방식이면 새 PC에 Git과 Git LFS는 필수가 아니다. 프로젝트를 이후에도 Git으로 관리할 때만 설치한다.", PALE_BLUE, BLUE)]
    story.append(PageBreak())

    story += [P("2-1. .NET 8 SDK 설치", "KH1")]
    story += [P("Review 서버를 빌드하고 실행하려면 Runtime이 아니라 <b>SDK</b>를 설치해야 한다. 일반적인 Intel·AMD Windows PC는 Windows x64 Installer를 선택한다.")]
    for t in [
        "Microsoft .NET 8 다운로드 페이지를 연다.",
        "Build apps - SDK 영역에서 최신 8.0 SDK의 Windows x64 Installer를 다운로드한다.",
        "현재 공식 최종 패치 기준은 SDK 8.0.428이며, 이후 같은 8.0 계열 패치가 보이면 더 최신 패치를 선택한다.",
        "다운로드한 실행 파일을 관리자 권한으로 실행하고 기본 옵션으로 설치한다.",
        "설치가 끝나면 열려 있던 PowerShell과 Visual Studio를 모두 닫고 새 PowerShell을 연다.",
    ]:
        story.append(bullet(t))
    story += [P("설치 확인", "KH2")]
    story += [code(r'''
dotnet --list-sdks
dotnet --info
Get-Command dotnet
''')]
    story += [P("정상 예시:", "KBody")]
    story += [code(r'''
8.0.428 [C:\Program Files\dotnet\sdk]
''')]
    story += [callout(
        "통과 판정",
        "dotnet --list-sdks에 8.0.x가 표시되고 설치 경로가 C:\\Program Files\\dotnet\\sdk다. 8.0 Runtime만 보이고 SDK 목록이 비어 있으면 SDK 설치 파일을 다시 실행한다.",
        PALE_GREEN, GREEN,
    )]
    story += [P("자주 막히는 경우", "KH2")]
    story += [data_table([
        ["증상", "해결"],
        ["dotnet 명령을 찾을 수 없음", "새 PowerShell을 열고 재확인. 계속 실패하면 재부팅 후 PATH의 C:\\Program Files\\dotnet 확인"],
        ["SDK가 없고 Runtime만 표시", ".NET Runtime이 아니라 .NET 8 SDK x64 Installer 설치"],
        ["8.0과 다른 SDK가 함께 있음", "정상. 여러 SDK는 나란히 설치 가능하며 프로젝트가 net8.0 SDK를 선택"],
        ["dotnet restore 실패", "인터넷·프록시·NuGet 접근 확인 후 서버 폴더에서 다시 실행"],
    ], [58 * mm, 116 * mm], font_size=7.8)]
    story.append(PageBreak())

    story += [P("2-2. SQL Server Express LocalDB 설치", "KH1")]
    story += [P("LocalDB는 SQL Server Express의 개발자용 경량 기능이다. 현재 Microsoft 문서 기준 SQL Server 2025 Express에는 LocalDB가 포함되며, 2022 이하에서는 Express Advanced 또는 독립 SqlLocalDB.msi를 사용할 수 있다.")]
    story += [P("방법 A - Visual Studio Installer 사용", "KH2")]
    for t in [
        "Visual Studio Installer를 실행하고 Visual Studio 2022의 수정을 누른다.",
        "워크로드의 데이터 저장 및 처리 또는 개별 구성 요소에서 SQL Server Express LocalDB를 선택한다.",
        "수정을 눌러 설치하고 완료 후 새 PowerShell을 연다.",
    ]:
        story.append(bullet(t))
    story += [P("방법 B - SQL Server Express 설치 미디어 사용", "KH2")]
    for t in [
        "Microsoft SQL Server Express 공식 다운로드 페이지에서 설치 미디어를 받는다.",
        "설치 마법사의 Feature Selection 또는 Shared Features 화면에서 LocalDB를 선택한다.",
        "독립 설치 파일을 사용하는 경우 설치 미디어의 SqlLocalDB.msi를 실행한다.",
    ]:
        story.append(bullet(t))
    story += [P("LocalDB 설치·인스턴스 확인", "KH2")]
    story += [code(r'''
sqllocaldb info
sqllocaldb info MSSQLLocalDB

# MSSQLLocalDB가 없을 때만 실행
sqllocaldb create MSSQLLocalDB
sqllocaldb start MSSQLLocalDB
sqllocaldb info MSSQLLocalDB
''')]
    story += [callout(
        "통과 판정",
        "sqllocaldb info 목록에 MSSQLLocalDB가 보인다. 상세 정보에서 State가 Running 또는 연결 시 자동 시작 가능한 Stopped 상태면 된다.",
        PALE_GREEN, GREEN,
    )]
    story += [P("2-3. SQL Server Management Studio 22 설치", "KH1")]
    for t in [
        "Microsoft 공식 SSMS 설치 페이지에서 SSMS 22 installer를 다운로드한다.",
        "vs_SSMS.exe를 관리자 권한으로 실행한다.",
        "Visual Studio Installer 화면에서 Install을 선택한다. 별도 MSI가 아니라 이 설치 관리자를 사용한다.",
        "설치 후 시작 메뉴에서 SQL Server Management Studio 22를 실행한다.",
        "Server name에 (localdb)\\MSSQLLocalDB, Authentication에 Windows Authentication을 입력해 연결한다.",
    ]:
        story.append(bullet(t))
    story += [callout(
        "통과 판정",
        "SSMS의 Object Explorer에서 (localdb)\\MSSQLLocalDB가 열리고 Databases 노드가 표시된다.",
        PALE_GREEN, GREEN,
    )]
    story.append(PageBreak())

    story += [P("2-4. 설치 여부 최종 확인", "KH1")]
    story += [P("관리자 PowerShell이 아니어도 아래 읽기 검사는 실행할 수 있다.")]
    story += [code(r'''
dotnet --list-sdks
dotnet --info

sqllocaldb info
sqllocaldb info MSSQLLocalDB

Test-Path "C:\Program Files\dotnet\dotnet.exe"
Test-Path "C:\Program Files\Epic Games\UE_5.7"
Test-Path "C:\Program Files\7-Zip\7z.exe"

Get-Command dotnet
Get-Command sqllocaldb
Get-Command sqlcmd -ErrorAction SilentlyContinue
''')]
    story += [data_table([
        ["검사", "정상 기대값"],
        ["dotnet --list-sdks", "8.0.x SDK 한 줄 이상"],
        ["sqllocaldb info", "MSSQLLocalDB 표시"],
        ["sqllocaldb info MSSQLLocalDB", "Owner·Version·State 정보 표시"],
        ["SSMS 연결", "(localdb)\\MSSQLLocalDB의 Databases 노드 표시"],
        ["Get-Command sqlcmd", "선택 사항. 없으면 DB 확인은 SSMS New Query 사용"],
    ], [60 * mm, 114 * mm], font_size=8.0)]
    story += [Spacer(1, 5 * mm), P("Review 서버 사전 빌드 검사", "KH2")]
    story += [code(r'''
cd "C:\VPSync\VPSyncReviewServer\VPSyncReviewServer"
dotnet restore
dotnet build
''')]
    story += [callout(
        "설치 단계 최종 통과",
        "dotnet build가 오류 0개로 끝나고 SSMS가 MSSQLLocalDB에 연결된다. 이 상태에서 DB 백업 복원 단계로 이동한다.",
        PALE_GREEN, GREEN,
    )]
    story.append(PageBreak())

    story += [P("3. Unreal 프로젝트 빌드", "KH1")]
    for t in [
        "Paik_Sep_Project.uproject가 UE 5.7에 연결됐는지 확인한다.",
        "우클릭 → Generate Visual Studio project files를 실행한다.",
        "Paik_Sep_Project.sln을 열고 Development Editor / Win64, Paik_Sep_ProjectEditor를 빌드한다.",
        "빌드 성공 후 LV_SC01을 열고 PIE를 실행한다.",
        "Shot 버튼, PLAY, PAUSE, PlayBar, RESET을 먼저 시험한다.",
    ]:
        story.append(bullet(t))
    story += [callout("통과 판정", "Visual Studio 오류 0개, LV_SC01 정상 로드, PIE에서 Shot 재생 기능 정상.", PALE_GREEN, GREEN)]
    story.append(PageBreak())

    story += [P("4. Remote Control WebApp 복원", "KH1")]
    story += [P("Unreal과 WebApp을 종료하고 관리자 권한 PowerShell에서 실행한다.")]
    story += [code(r'''
$Project = "C:\VPSync\Paik_Sep_Project"
$WebApp = "C:\Program Files\Epic Games\UE_5.7\Engine\Plugins\VirtualProduction\RemoteControlWebInterface\WebApp"

Copy-Item "$Project\bak\App.ts" `
  "$WebApp\Server\src\App.ts" -Force
Copy-Item "$Project\bak\App.js" `
  "$WebApp\Server\build\Server\src\App.js" -Force
Copy-Item "$Project\bak\vpsync_review_pad.html" `
  "$WebApp\Server\public\vpsync_review_pad.html" -Force
''')]
    story += [callout("주의", "Epic Launcher의 Verify 또는 UE 업데이트는 수정 WebApp을 원본으로 되돌릴 수 있다. 프로젝트 ZIP의 bak 파일을 유지한다.", PALE_AMBER, AMBER)]
    story += [P("WebApp 검사", "KH2")]
    story += [code(r'''
Test-NetConnection 127.0.0.1 -Port 30000
Test-NetConnection 127.0.0.1 -Port 30010
Test-NetConnection 127.0.0.1 -Port 30020

(Invoke-WebRequest `
  "http://127.0.0.1:30000/vpsync_review_pad.html" `
  -UseBasicParsing).StatusCode

Invoke-RestMethod "http://127.0.0.1:30000/vpsync/active-review"
''')]
    story += [callout("통과 판정", "세 포트의 TcpTestSucceeded=True, ReviewPad StatusCode=200, active-review 응답에 mode와 reviewId가 존재.", PALE_GREEN, GREEN)]
    story.append(PageBreak())

    story += [P("5. Review 서버·DB·PNG 복원", "KH1")]
    story += [P("5-1. 서버 경로와 설정", "KH2")]
    story += [P("VPSyncReviewServer ZIP을 C:\\VPSync\\VPSyncReviewServer에 푼다. appsettings.Development.json에서 아래 경로를 새 PC에 맞춘다.")]
    story += [data_table([
        ["설정", "기준값"],
        ["ReviewImagesDirectory", r"C:\VPSyncData\ReviewImages"],
        ["CaptureSourcePath", r"UE_5.7\...\WebApp\Server\public\ScreenShot00002.png"],
    ], [58 * mm, 116 * mm])]
    story += [P("5-2. DB 복원", "KH2")]
    story += [P("SSMS에서 (localdb)\\MSSQLLocalDB에 연결하고 Restore Database → Device로 아래 파일을 선택한다.")]
    story += [code(r'''
C:\VPSync\Paik_Sep_Project\bak\Database\VPSyncReviewDb_2026-11-19.bak
''')]
    story += [P("Files 화면에서 MDF/LDF 경로를 새 PC의 쓰기 가능한 위치로 변경한다. 기존 DB가 있으면 먼저 백업한다.")]
    story += [callout("Migration 기준", "기존 Review ID 1~11을 복원할 때 Add-Migration·Update-Database는 실행하지 않는다. 새 빈 DB를 만들 때만 기존 Migration으로 Update-Database를 실행한다.", PALE_BLUE, BLUE)]
    story += [P("5-3. Review PNG 복원", "KH2")]
    story += [code(r'''
New-Item -ItemType Directory -Force `
  -Path "C:\VPSyncData\ReviewImages"

Copy-Item `
  "C:\VPSync\Paik_Sep_Project\bak\ReviewImages\review_*.png" `
  "C:\VPSyncData\ReviewImages\" -Force
''')]
    story += [P("5-4. 서버 실행", "KH2")]
    story += [code(r'''
cd "C:\VPSync\VPSyncReviewServer\VPSyncReviewServer"
dotnet restore
dotnet build
dotnet run --launch-profile http
''')]
    story += [callout("통과 판정", "빌드 오류 0개, http://localhost:5000/api/reviews가 Review 11건을 반환.", PALE_GREEN, GREEN)]
    story.append(PageBreak())

    story += [P("6. 실행 순서와 포트", "KH1")]
    story += [data_table([
        ["순서", "실행·확인"],
        ["1", "VPSyncReviewServer 실행"],
        ["2", "UE 5.7에서 LV_SC01 열기"],
        ["3", "Remote Control Web Interface 시작"],
        ["4", "PIE 실행"],
        ["5", "PC: http://127.0.0.1:30000/vpsync_review_pad.html"],
        ["6", "iPad: http://PC-LAN-IP:30000/vpsync_review_pad.html"],
    ], [18 * mm, 156 * mm])]
    story += [Spacer(1, 6 * mm), data_table([
        ["포트", "역할", "검증"],
        ["30000", "Web Interface·ReviewPad", "iPad 사용 시 사설 네트워크 인바운드 허용"],
        ["30010", "Unreal RC HTTP", "로컬 연결"],
        ["30020", "RC WebSocket", "로컬 연결"],
        ["5000", "Review API", "외부 공개 불필요"],
    ], [25 * mm, 55 * mm, 94 * mm])]
    story += [Spacer(1, 6 * mm), code(r'''
Test-NetConnection 127.0.0.1 -Port 30000
Test-NetConnection 127.0.0.1 -Port 30010
Test-NetConnection 127.0.0.1 -Port 30020
Test-NetConnection 127.0.0.1 -Port 5000
''')]
    story += [P("DB 확인", "KH2")]
    story += [code(r'''
sqlcmd -S "(localdb)\MSSQLLocalDB" -E -C `
  -d VPSyncReviewDb `
  -Q "SELECT COUNT(*) AS ReviewCount, MAX(Id) AS MaxReviewId FROM dbo.Reviews;"
''')]
    story += [callout("정상 백업 기준", "ReviewCount=11, MaxReviewId=11. sqlcmd 인증서 오류가 나면 -C를 포함한다.", PALE_GREEN, GREEN)]
    story.append(PageBreak())

    story += [P("7. SAVE·LOAD 최종 검증", "KH1")]
    story += [P("SAVE", "KH2")]
    for t in [
        "Shot 선택 후 Pause",
        "F6 캡처 후 ScreenShot00002.png 갱신 확인",
        "iPad에서 필기하고 SEND → PC 필기 표시 확인",
        "SAVE → API Review 개수 1 증가",
        "C:\\VPSyncData\\ReviewImages\\review_새ID.png 생성 확인",
    ]:
        story.append(bullet(t))
    story += [P("LOAD", "KH2")]
    for t in [
        "Review ID로 LOAD",
        "동일 Shot·상대 Frame으로 Unreal 이동",
        "DrawingData와 ARCHIVE PNG 복원",
        "PC·iPad가 같은 ARCHIVE 화면 표시",
        "LIVE 복귀 후 두 화면이 다시 실시간 화면 표시",
    ]:
        story.append(bullet(t))
    story += [Spacer(1, 5 * mm), callout("완료 판정", "Shot·Frame·필기·PNG가 함께 복원되고 PC·iPad ARCHIVE/LIVE가 동기화된다.", PALE_GREEN, GREEN)]
    story += [P("막히면 확인", "KH1")]
    story += [data_table([
        ["증상", "확인"],
        ["Map의 메시·재질 누락", "ZIP 내부 Content/Characters·SoulCity 등 외부 Asset 포함 여부"],
        ["ReviewPad 404", "vpsync_review_pad.html이 WebApp/Server/public에 있는지"],
        ["웹은 열리나 Unreal 무반응", "30010·30020, 수정 App.js, PIE, RC Preset"],
        ["SAVE 실패", "5000, CaptureSourcePath, ScreenShot00002.png, 이미지 폴더 권한"],
        ["LOAD 이미지 없음", "DB ScreenshotFileName과 실제 review_ID.png 일치"],
        ["과거 Review 없음", "빈 DB가 아닌 .bak 복원 여부"],
        ["iPad 접속 불가", "같은 Wi-Fi, LAN IP, Private 네트워크, 방화벽 30000"],
        ["RC 값이 다음 Frame에 원복", "Sequencer Track Mute/Unmute 제어권"],
    ], [55 * mm, 119 * mm], font_size=7.8)]
    story += [Spacer(1, 5 * mm), callout("중단 기준", "같은 오류를 세 번 반복하면 더 덮어쓰지 않는다. 오류 화면, 실행 명령, 포트 결과, 서버 콘솔 마지막 20줄, Unreal Output Log를 보관한다.", PALE_RED, RED)]
    return story


def main():
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=16 * mm,
        title="VPSync 새 Windows PC 세팅법",
        author="VPSync Project",
        subject="Unreal 프로젝트 ZIP 및 Review 서버 복원 안내",
    )
    doc.build(build_story(), onFirstPage=page_header_footer, onLaterPages=page_header_footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()
