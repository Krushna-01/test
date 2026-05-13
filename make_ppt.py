"""Generate EmpFlow System Overview PowerPoint presentation."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── Brand colours ──────────────────────────────────────────────────────────────
ORANGE      = RGBColor(0xF9, 0x73, 0x16)   # #F97316
DARK        = RGBColor(0x1E, 0x29, 0x3B)   # #1E293B
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG    = RGBColor(0xFF, 0xF7, 0xED)   # #FFF7ED
GRAY        = RGBColor(0x6B, 0x72, 0x80)   # #6B7280
LIGHT_GRAY  = RGBColor(0xF3, 0xF4, 0xF6)   # #F3F4F6
GREEN       = RGBColor(0x16, 0xA3, 0x4A)
BLUE        = RGBColor(0x25, 0x63, 0xEB)
RED         = RGBColor(0xDC, 0x26, 0x26)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

blank = prs.slide_layouts[6]   # completely blank


# ── Helpers ────────────────────────────────────────────────────────────────────

def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=None):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.line.fill.background()
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w or 1)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, x, y, w, h,
             size=14, bold=False, color=DARK, align=PP_ALIGN.LEFT,
             italic=False, wrap=True):
    txb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txb


def add_label_box(slide, text, x, y, w, h,
                  bg=ORANGE, fg=WHITE, size=11, bold=True, radius=False):
    box = add_rect(slide, x, y, w, h, fill=bg)
    tf  = box.text_frame
    tf.word_wrap = True
    p   = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.color.rgb = fg
    # Vertical centre
    from pptx.enum.text import MSO_ANCHOR
    tf.auto_size = None
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return box


def add_arrow(slide, x1, y1, x2, y2, color=ORANGE, width=2):
    """Add a simple horizontal or vertical connector arrow."""
    from pptx.util import Inches
    from pptx.oxml.ns import qn
    from lxml import etree
    import math

    # Use a line connector
    cx = slide.shapes.add_connector(1,
        Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cx.line.color.rgb = color
    cx.line.width = Pt(width)
    return cx


def slide_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def section_header(slide, text, sub=""):
    slide_bg(slide, DARK)
    add_rect(slide, 0, 0, 13.33, 7.5, fill=DARK)
    # Orange accent bar
    add_rect(slide, 0, 3.2, 0.12, 1.1, fill=ORANGE)
    add_text(slide, text, 0.35, 3.0, 12, 0.9,
             size=40, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if sub:
        add_text(slide, sub, 0.35, 3.95, 10, 0.5,
                 size=18, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, DARK)

# Left orange panel
add_rect(s, 0, 0, 5.2, 7.5, fill=ORANGE)

# Big E logo
add_text(s, "E", 1.5, 1.2, 2, 2, size=120, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Title
add_text(s, "EmpFlow", 5.6, 1.5, 7.3, 1.2,
         size=54, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(s, "Employee Monitoring & Productivity System", 5.6, 2.75, 7.3, 0.7,
         size=20, color=RGBColor(0xFD, 0xBA, 0x74), align=PP_ALIGN.LEFT)

# Divider
add_rect(s, 5.6, 3.55, 6.5, 0.04, fill=ORANGE)

# Bullets
bullets = [
    "Desktop Agent  (Windows EXE — always running)",
    "Automatic file & application tracking",
    "Client / Project hierarchy file organisation",
    "Web dashboard with Excel / CSV export",
]
for i, b in enumerate(bullets):
    add_text(s, f"  ›  {b}", 5.6, 3.75 + i * 0.55, 7.1, 0.5,
             size=14, color=RGBColor(0xE2, 0xE8, 0xF0), align=PP_ALIGN.LEFT)

add_text(s, "EmpFlow — Krushna  |  2026", 5.6, 6.9, 7.3, 0.4,
         size=11, color=GRAY, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — Agenda
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  What We'll Cover", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)
add_rect(s, 0, 0.9, 0.08, 6.6, fill=ORANGE)

topics = [
    ("01", "System Architecture",      "How all parts connect together"),
    ("02", "Desktop Agent (EXE)",       "Auto-start, login, system tray"),
    ("03", "App & Window Tracking",     "What the employee is doing — captured silently"),
    ("04", "File Open Detection",       "PDF / Word / Excel / PPT — instant popup"),
    ("05", "Hierarchy File Saving",     "Client Group → Client → Sub-Client → Project folders"),
    ("06", "Employee Management",       "Add, edit, bulk import — synced everywhere"),
    ("07", "Org Chart",                 "Live hierarchy tree from the employees table"),
    ("08", "Web Application",           "React dashboard — Activity Monitor & more"),
    ("09", "Data & Reports",            "Download Excel / CSV reports"),
    ("10", "Setup & Build",             "How to install, build EXE, run everything"),
]

for i, (num, title, sub) in enumerate(topics):
    row = i % 4
    col = i // 4
    x = 0.3 + col * 6.6
    y = 1.1 + row * 1.5

    add_rect(s, x, y, 6.2, 1.3, fill=LIGHT_GRAY, line=RGBColor(0xE5,0xE7,0xEB), line_w=0.5)
    add_label_box(s, num, x, y, 0.55, 1.3, bg=ORANGE, size=16, bold=True)
    add_text(s, title, x + 0.65, y + 0.1, 5.4, 0.5, size=14, bold=True, color=DARK)
    add_text(s, sub,   x + 0.65, y + 0.62, 5.4, 0.55, size=11, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — System Architecture
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  System Architecture", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

# Three columns
cols = [
    ("EMPLOYEE PC", ORANGE, [
        "EmpFlowAgent.exe",
        "Runs at Windows startup",
        "System tray icon",
        "Tracks active windows",
        "Detects file opens",
        "Shows hierarchy popup",
    ]),
    ("BACKEND SERVER", BLUE, [
        "FastAPI + Python",
        "REST API (port 8000)",
        "JWT Authentication",
        "Activity endpoints",
        "File log endpoints",
        "Download reports",
    ]),
    ("DATABASE", GREEN, [
        "PostgreSQL",
        "users / employees",
        "app_activity table",
        "file_activity table",
        "client hierarchy",
        "projects / tasks",
    ]),
]

for i, (title, color, items) in enumerate(cols):
    x = 0.4 + i * 4.3
    add_rect(s, x, 1.05, 3.9, 0.55, fill=color)
    add_text(s, title, x, 1.05, 3.9, 0.55,
             size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_rect(s, x, 1.6, 3.9, 5.3, fill=LIGHT_GRAY, line=color, line_w=1.5)
    for j, item in enumerate(items):
        add_text(s, f"• {item}", x + 0.15, 1.7 + j * 0.78, 3.6, 0.7,
                 size=12, color=DARK)

# Arrows between columns
add_text(s, "HTTP / REST", 4.4, 3.6, 1.3, 0.4, size=10, color=GRAY, align=PP_ALIGN.CENTER)
add_text(s, "→", 4.5, 3.3, 0.8, 0.5, size=28, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
add_text(s, "SQL", 8.7, 3.6, 1.3, 0.4, size=10, color=GRAY, align=PP_ALIGN.CENTER)
add_text(s, "→", 8.75, 3.3, 0.8, 0.5, size=28, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)

# Also web app
add_rect(s, 4.7, 6.15, 3.9, 0.55, fill=DARK)
add_text(s, "WEB BROWSER  (Manager / Admin)", 4.7, 6.15, 3.9, 0.55,
         size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, "↕  HTTP", 5.9, 5.65, 1.5, 0.45, size=10, color=GRAY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — Desktop Agent Overview
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  Desktop Agent (EmpFlowAgent.exe)", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)

steps = [
    ("1", "Windows Startup",
     "Agent is registered in Windows Registry\n(HKCU\\...\\Run) on first login.\nRuns automatically every time PC starts."),
    ("2", "System Tray Icon",
     "Silent background process.\nOrange 'E' icon in system tray.\nNo window — no disruption to work."),
    ("3", "Click to Login",
     "Right-click tray → 'Login…'\nor single/double click the icon.\nEnter username & password\n(same as web app)."),
    ("4", "Tracking Starts",
     "After login, three background\nthreads start silently:\n• Window tracker\n• File watcher\n• Batch sender"),
]

for i, (num, title, body) in enumerate(steps):
    x = 0.3 + (i % 2) * 6.5
    y = 1.1 + (i // 2) * 3.0

    add_rect(s, x, y, 6.2, 2.7, fill=LIGHT_GRAY)
    add_rect(s, x, y, 6.2, 0.6, fill=DARK)
    add_label_box(s, num, x, y, 0.6, 0.6, bg=ORANGE, size=18, bold=True)
    add_text(s, title, x + 0.7, y + 0.08, 5.3, 0.5,
             size=15, bold=True, color=WHITE)
    add_text(s, body,  x + 0.2, y + 0.75, 5.8, 1.85,
             size=12, color=DARK)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — Login Flow
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  Login Flow — Desktop Agent", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)

flow = [
    (ORANGE,  "EXE Starts",            "Auto on Windows\nstartup"),
    (BLUE,    "Load saved session?",    "Reads %APPDATA%\\\nEmpFlow\\session.json"),
    (GREEN,   "YES → Start Tracking",  "Token still valid\nTracking begins"),
    (ORANGE,  "NO → Show Login",       "Username + password\ndialog appears"),
    (DARK,    "POST /api/auth/login",  "Backend verifies\nusers table"),
    (GREEN,   "Tracking Starts",       "Save token, register\nautostart, begin"),
]

for i, (color, title, sub) in enumerate(flow):
    x = 0.4 + i * 2.1
    add_rect(s, x, 1.2, 1.8, 0.65, fill=color)
    add_text(s, title, x, 1.2, 1.8, 0.65,
             size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, sub, x, 2.0, 1.8, 0.9,
             size=9, color=GRAY, align=PP_ALIGN.CENTER)
    if i < len(flow) - 1:
        add_text(s, "→", x + 1.82, 1.27, 0.3, 0.5,
                 size=20, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)

add_rect(s, 0.3, 3.1, 12.7, 0.04, fill=RGBColor(0xE5,0xE7,0xEB))

# What's in the JWT
add_text(s, "What the backend returns on successful login:", 0.4, 3.25, 12, 0.4,
         size=13, bold=True, color=DARK)

jwt_items = [
    ("access_token", "JWT token — sent with every API request as Bearer token"),
    ("employee_id",  "String code e.g. 'EMP001' — from users table"),
    ("employee_db_id", "Integer employees.id — used as FK in activity tables"),
    ("user_role",    "admin / manager / employee"),
    ("user_name",    "Display name shown in tray tooltip"),
]
for i, (field, desc) in enumerate(jwt_items):
    x = 0.4 + (i % 2) * 6.3
    y = 3.75 + (i // 2) * 0.7
    add_rect(s, x, y, 6.0, 0.55, fill=LIGHT_GRAY, line=RGBColor(0xE5,0xE7,0xEB), line_w=0.5)
    add_label_box(s, field, x, y, 1.9, 0.55, bg=DARK, size=9, bold=True)
    add_text(s, desc, x + 2.0, y + 0.07, 3.9, 0.45, size=10, color=DARK)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — App & Window Tracking
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  App & Window Tracking", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

# Left: how it works
add_text(s, "How It Works", 0.4, 1.05, 6, 0.45, size=16, bold=True, color=DARK)
how_items = [
    ("Every 1 second",    "win32gui.GetForegroundWindow() polls the active window"),
    ("App name",          "psutil.Process(pid).name()  →  e.g. 'EXCEL.EXE'"),
    ("Window title",      "win32gui.GetWindowText(hwnd)  →  e.g. 'Budget 2026.xlsx'"),
    ("Session tracking",  "When active window changes, previous session is finalised"),
    ("Min 2 seconds",     "Sub-2s flickers are ignored (alt-tab, notifications)"),
    ("Every 60 seconds",  "Batch POST to  /api/activity/app-log  with all sessions"),
]
for i, (label, desc) in enumerate(how_items):
    y = 1.55 + i * 0.75
    add_rect(s, 0.4, y, 1.7, 0.55, fill=DARK)
    add_text(s, label, 0.4, y, 1.7, 0.55, size=9, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, desc, 2.2, y + 0.05, 4.2, 0.5, size=10, color=DARK)

# Right: categories table
add_text(s, "App Categories Tracked", 7.0, 1.05, 5.9, 0.45, size=16, bold=True, color=DARK)
cat_headers = ["Category", "Examples", "Productive"]
cat_rows = [
    ("office",        "Word, Excel, PowerPoint, PDF",  "Yes", GREEN),
    ("browser",       "Chrome, Edge, Firefox",          "Yes", GREEN),
    ("ide",           "VS Code, PyCharm, Visual Studio","Yes", GREEN),
    ("communication", "Teams, Slack, Zoom, Outlook",   "Yes", GREEN),
    ("media",         "VLC, Spotify, Windows Media",   "No",  RED),
    ("other",         "Everything else",                "Yes", ORANGE),
]
for j, h in enumerate(cat_headers):
    add_rect(s, 7.0 + j * 2.1, 1.55, 2.0, 0.45, fill=DARK)
    add_text(s, h, 7.0 + j * 2.1, 1.55, 2.0, 0.45,
             size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
for i, (cat, ex, prod, pcolor) in enumerate(cat_rows):
    y = 2.05 + i * 0.67
    bg = LIGHT_GRAY if i % 2 == 0 else WHITE
    add_rect(s, 7.0, y, 2.0, 0.6, fill=bg)
    add_label_box(s, cat, 7.0, y, 2.0, 0.6, bg=bg, fg=DARK, size=10, bold=False)
    add_text(s, ex,   9.1, y + 0.1, 3.5, 0.45, size=9, color=DARK)
    add_label_box(s, prod, 12.65, y, 0.6, 0.6,
                  bg=pcolor, fg=WHITE, size=9, bold=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — File Open Detection
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  File Open Detection — Instant Popup", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)

# Flow diagram
steps2 = [
    ("Double-click\nBudget.xlsx",    BLUE),
    ("Windows launches\nEXCEL.EXE\n\"C:\\...\\Budget.xlsx\"", DARK),
    ("Agent detects\nnew excel.exe\nprocess in 0.5s", ORANGE),
    ("Reads filepath\nfrom cmdline\nargv[1]", ORANGE),
    ("Waits for\nExcel window\nto appear", GRAY),
    ("Popup shown\non top of Excel", GREEN),
]
for i, (label, color) in enumerate(steps2):
    x = 0.3 + i * 2.15
    add_rect(s, x, 1.1, 1.85, 1.1, fill=color)
    add_text(s, label, x, 1.1, 1.85, 1.1, size=10, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    if i < len(steps2) - 1:
        add_text(s, "→", x + 1.88, 1.38, 0.3, 0.5,
                 size=22, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)

# Popup mockup
add_rect(s, 0.4, 2.55, 5.5, 4.7, fill=WHITE, line=RGBColor(0xD1,0xD5,0xDB), line_w=1.5)
add_rect(s, 0.4, 2.55, 5.5, 0.5, fill=DARK)
add_text(s, "  EmpFlow — File Detected", 0.4, 2.55, 5.5, 0.5,
         size=12, bold=True, color=WHITE)
add_rect(s, 0.4, 3.05, 5.5, 0.55, fill=LIGHT_GRAY)
add_text(s, "  Budget 2026.xlsx", 0.4, 3.05, 5.5, 0.55, size=11, color=DARK)

popup_fields = ["Client Group", "Client", "Sub-Client", "Project"]
for i, field in enumerate(popup_fields):
    y = 3.75 + i * 0.65
    add_text(s, field, 0.6, y, 1.5, 0.35, size=10, bold=True, color=DARK)
    add_rect(s, 2.1, y, 3.6, 0.38, fill=WHITE, line=RGBColor(0xD1,0xD5,0xDB), line_w=1)
    add_text(s, "  — Select —  ▼", 2.1, y, 3.6, 0.38, size=10, color=GRAY)

add_rect(s, 0.6, 6.43, 2.1, 0.45, fill=LIGHT_GRAY)
add_text(s, "Skip", 0.6, 6.43, 2.1, 0.45, size=11, color=DARK, align=PP_ALIGN.CENTER)
add_rect(s, 3.2, 6.43, 2.5, 0.45, fill=ORANGE)
add_text(s, "Save & Log", 3.2, 6.43, 2.5, 0.45,
         size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Right: what happens
add_text(s, "What happens after Save & Log:", 6.3, 2.55, 6.7, 0.45,
         size=14, bold=True, color=DARK)
right_items = [
    (ORANGE, "File Copied",
     "shutil.copy2() saves a copy to:\nEmpFlowFiles / GroupName / Client /\nSubClient / ProjectName / filename"),
    (BLUE,   "POST /api/files/log",
     "Sends to backend:\nemployee_id, filename, filepath,\nclient_group_id, client_id,\nsub_client_id, project_id, opened_at"),
    (GREEN,  "On Close",
     "PATCH /api/files/log/{id}/close\nSends: closed_at, duration_seconds,\nsaved_path"),
]
for i, (color, title, body) in enumerate(right_items):
    y = 3.15 + i * 1.45
    add_rect(s, 6.3, y, 6.7, 1.35, fill=LIGHT_GRAY)
    add_rect(s, 6.3, y, 0.12, 1.35, fill=color)
    add_text(s, title, 6.55, y + 0.05, 6.3, 0.38, size=12, bold=True, color=color)
    add_text(s, body,  6.55, y + 0.45, 6.3, 0.85, size=10, color=DARK)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — Hierarchy Folder Structure
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  Hierarchy File Organisation", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

# Folder tree on left
add_text(s, "Folder Structure on Employee PC", 0.4, 1.05, 6, 0.4, size=14, bold=True, color=DARK)

tree = [
    (0, "📁 EmpFlowFiles\\",       ORANGE, True),
    (1, "📁 Infosys (Client Group)", DARK,  True),
    (2, "📁 Infosys Ltd (Client)",   DARK,  True),
    (3, "📁 HR Portal (Sub-Client)", DARK,  True),
    (4, "📁 Payroll System (Project)",DARK, True),
    (5, "📄 Budget 2026.xlsx",        BLUE, False),
    (5, "📄 Report_Draft.docx",       BLUE, False),
    (4, "📁 Attendance Module",       DARK, True),
    (5, "📄 Schema.pdf",              BLUE, False),
    (3, "📁 Leave Module",            DARK, True),
    (4, "📁 v2.0 Project",            DARK, True),
    (5, "📄 Presentation.pptx",       BLUE, False),
]
for i, (indent, label, color, is_folder) in enumerate(tree):
    x = 0.4 + indent * 0.35
    y = 1.55 + i * 0.43
    add_text(s, label, x, y, 6.0 - indent * 0.35, 0.4,
             size=11, color=color, bold=is_folder)

# Selection popup flow on right
add_text(s, "How the hierarchy is selected:", 7.2, 1.05, 5.8, 0.4, size=14, bold=True, color=DARK)

hier_steps = [
    (ORANGE, "Client Group", "GET /api/client-hierarchy/dropdowns\nReturns all client groups"),
    (BLUE,   "Client",       "GET ...?client_group_id=N\nFiltered clients"),
    (GREEN,  "Sub-Client",   "GET ...?client_id=M\nFiltered sub-clients"),
    (DARK,   "Project",      "GET /api/projects/?sub_client_id=X\nProjects under sub-client"),
]
for i, (color, title, desc) in enumerate(hier_steps):
    y = 1.6 + i * 1.3
    add_rect(s, 7.2, y, 5.8, 1.15, fill=LIGHT_GRAY)
    add_label_box(s, str(i+1), 7.2, y, 0.45, 1.15, bg=color, size=14)
    add_text(s, title, 7.75, y + 0.08, 5.1, 0.4, size=13, bold=True, color=color)
    add_text(s, desc,  7.75, y + 0.52, 5.1, 0.6, size=10, color=DARK)
    if i < 3:
        add_text(s, "↓", 9.85, y + 1.18, 0.5, 0.3, size=14, bold=True,
                 color=ORANGE, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — Employee Management
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  Employee Management", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

# Left column — Employees page features
add_text(s, "Employees Page", 0.4, 1.05, 6.0, 0.42, size=15, bold=True, color=DARK)
emp_features = [
    (ORANGE, "View All Employees",
     "Table with Employee ID, Name, Designation,\nRole, Status. Search & filter in real time."),
    (BLUE,   "Add Employee",
     "6-step wizard: Personal → Job Details →\nSalary & Bank → Address → Access → Documents"),
    (GREEN,  "Edit Employee",
     "Click pencil icon → same 6-step form pre-filled\nwith existing data. Password optional on edit."),
    (DARK,   "Import Org Chart",
     "One-click bulk import of entire firm hierarchy.\nInserted / Skipped / Failed summary shown."),
]
for i, (color, title, body) in enumerate(emp_features):
    y = 1.55 + i * 1.38
    add_rect(s, 0.4, y, 6.0, 1.28, fill=LIGHT_GRAY)
    add_rect(s, 0.4, y, 0.1, 1.28, fill=color)
    add_text(s, title, 0.6, y + 0.06, 5.7, 0.38, size=12, bold=True, color=color)
    add_text(s, body,  0.6, y + 0.5,  5.7, 0.72, size=10, color=DARK)

# Right column — Add/Edit form steps
add_text(s, "Multi-Step Employee Form", 7.0, 1.05, 5.9, 0.42, size=15, bold=True, color=DARK)
form_steps = [
    (ORANGE, "1", "Personal",      "Name, Email, Phone,\nDate of Birth, Gender"),
    (BLUE,   "2", "Job Details",   "Dept, Designation, Joining Date,\nEmployment Type, Reporting Manager"),
    (GREEN,  "3", "Salary & Bank", "Pay Type, Base Salary,\nBank Account, PAN, PF/UAN"),
    (DARK,   "4", "Address",       "Residential address,\nEmergency contact details"),
    (ORANGE, "5", "System Access", "System Role (admin/manager/employee),\nUsername, Password"),
    (BLUE,   "6", "Documents",     "Upload Aadhaar, PAN, degree,\noffice letter attachments"),
]
for i, (color, num, step, desc) in enumerate(form_steps):
    x = 7.0 + (i % 2) * 3.05
    y = 1.55 + (i // 2) * 1.85
    add_rect(s, x, y, 2.85, 1.65, fill=LIGHT_GRAY)
    add_rect(s, x, y, 2.85, 0.45, fill=color)
    add_label_box(s, num, x, y, 0.42, 0.45, bg=DARK, size=13)
    add_text(s, step, x + 0.5, y + 0.05, 2.25, 0.38, size=11, bold=True, color=WHITE)
    add_text(s, desc, x + 0.1, y + 0.55, 2.65, 1.0, size=9, color=DARK)

# Bottom note
add_rect(s, 0.4, 7.0, 12.5, 0.38, fill=RGBColor(0xEF, 0xF6, 0xFF),
         line=BLUE, line_w=0.5)
add_text(s, "  Cache sync: both Employees page and Org Chart use queryKey=['employees'] — any change updates both instantly.",
         0.4, 7.03, 12.5, 0.33, size=9, color=BLUE)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — Org Chart
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  Organisation Chart", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

# Left: features list
add_text(s, "Features", 0.4, 1.05, 5.8, 0.42, size=15, bold=True, color=DARK)
org_features = [
    (BLUE,   "Table View",
     "Lists all active employees.\nShows: EmpID, Name, Designation, Reports-To,\nRole badge, Contact. Searchable."),
    (GREEN,  "Tree View",
     "Full org hierarchy rendered as a\nnested tree. Expand / collapse each node.\nColour-coded by depth and designation."),
    (ORANGE, "Live Data",
     "Both views read from GET /employees/\nand GET /employees/org-tree.\nSame data as the Employees page."),
    (DARK,   "Edit from Chart",
     "Pencil icon → navigates to\n/employees/add?emp=EMP001\n(pre-filled multi-step edit form)."),
]
for i, (color, title, body) in enumerate(org_features):
    y = 1.55 + i * 1.38
    add_rect(s, 0.4, y, 5.8, 1.28, fill=LIGHT_GRAY)
    add_rect(s, 0.4, y, 0.1, 1.28, fill=color)
    add_text(s, title, 0.6, y + 0.06, 5.5, 0.38, size=12, bold=True, color=color)
    add_text(s, body,  0.6, y + 0.5,  5.5, 0.72, size=10, color=DARK)

# Right: tree mockup of the firm hierarchy
add_text(s, "Live Tree — Firm Hierarchy (example)", 6.6, 1.05, 6.4, 0.42, size=15, bold=True, color=DARK)

# Draw mini org tree
def mini_card(slide, x, y, name, desig, depth=0):
    colors = [BLUE, RGBColor(0x63,0x66,0xF1), RGBColor(0xA5,0xB4,0xFC)]
    bg = colors[min(depth, 2)]
    add_rect(slide, x, y, 1.8, 0.7, fill=LIGHT_GRAY, line=bg, line_w=1.2)
    add_text(slide, name,  x + 0.1, y + 0.04, 1.6, 0.3, size=8, bold=True, color=DARK)
    add_text(slide, desig, x + 0.1, y + 0.36, 1.6, 0.28, size=7, color=GRAY)

# Level 0 — Managing Partner
mini_card(s, 9.4, 1.55, "Dhaval Vussonji", "Managing Partner", 0)
add_text(s, "│", 10.31, 2.25, 0.3, 0.3, size=12, color=GRAY, align=PP_ALIGN.CENTER)

# Level 1 — partners
level1 = [
    (6.7,  "Sonam Mhatre",   "Partner - Litigation"),
    (8.7,  "Prachi Dave",    "Managing Partner"),
    (10.7, "Manisha P.",     "Partner"),
    (12.7, "Bharati N",      "Associate Partner"),
]
add_text(s, "├────────────────────────────────┤",
         6.7, 2.55, 6.6, 0.25, size=8, color=GRAY, align=PP_ALIGN.CENTER)
for (lx, lname, ldesig) in level1:
    mini_card(s, lx - 0.9, 2.8, lname, ldesig, 1)
    add_text(s, "│", lx - 0.0, 3.5, 0.3, 0.25, size=10, color=GRAY, align=PP_ALIGN.CENTER)

# Level 2 — associates under Sonam Mhatre
level2 = [
    (6.15, "Sakshi Mehta",    "Sr. Associate"),
    (8.05, "Krushna Udheshi", "Associate"),
    (9.95, "Krishna Kankar",  "Intern"),
]
add_text(s, "├──────────┤", 6.15, 3.75, 3.8, 0.22, size=8, color=GRAY, align=PP_ALIGN.CENTER)
for (lx, lname, ldesig) in level2:
    mini_card(s, lx - 0.45, 3.95, lname, ldesig, 2)

# Legend
add_rect(s, 6.6, 5.55, 6.4, 1.62, fill=LIGHT_GRAY, line=RGBColor(0xE5,0xE7,0xEB), line_w=0.5)
add_text(s, "Badge colour legend", 6.7, 5.6, 6.2, 0.38, size=11, bold=True, color=DARK)
legend = [
    (DARK,    "Managing Partner / Director"),
    (GREEN,   "Partner / Associate Partner"),
    (RGBColor(0x63,0x86,0xE8), "Sr. Associate / Solicitor"),
    (RGBColor(0x81,0x8C,0xF8), "Associate"),
    (RGBColor(0xD1,0xD5,0xDB), "Intern / Trainee / Clerk"),
    (ORANGE,  "Support Staff / Office"),
]
for i, (lc, ldesc) in enumerate(legend):
    lx = 6.7 + (i % 2) * 3.1
    ly = 6.05 + (i // 2) * 0.32
    add_rect(s, lx, ly + 0.02, 0.28, 0.22, fill=lc)
    add_text(s, ldesc, lx + 0.35, ly, 2.65, 0.28, size=9, color=DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — Web Application Dashboard (React)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  Web Application — Activity Monitor", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)

# Mock browser chrome
add_rect(s, 0.4, 1.0, 12.5, 0.45, fill=RGBColor(0xF3,0xF4,0xF6),
         line=RGBColor(0xD1,0xD5,0xDB), line_w=0.5)
add_rect(s, 0.45, 1.05, 0.3, 0.35, fill=RGBColor(0xD1,0xD5,0xDB))
add_rect(s, 0.8,  1.05, 0.3, 0.35, fill=RGBColor(0xD1,0xD5,0xDB))
add_rect(s, 1.2,  1.08, 6.0, 0.28, fill=WHITE, line=RGBColor(0xD1,0xD5,0xDB), line_w=0.5)
add_text(s, "  http://localhost:8000/activity-monitor", 1.2, 1.08, 6.0, 0.28,
         size=9, color=GRAY)

# Sidebar mock
add_rect(s, 0.4, 1.45, 1.6, 5.8, fill=DARK)
sidebar_items = ["Dashboard", "Analytics", "Activity\nMonitor", "Employees",
                 "Attendance", "Projects", "Tasks", "Salary"]
for i, item in enumerate(sidebar_items):
    bg = ORANGE if item.startswith("Activity") else DARK
    add_rect(s, 0.4, 1.45 + i * 0.72, 1.6, 0.68, fill=bg)
    add_text(s, item, 0.45, 1.5 + i * 0.72, 1.5, 0.6,
             size=8, color=WHITE, align=PP_ALIGN.CENTER)

# Main content
add_rect(s, 2.1, 1.45, 10.7, 0.55, fill=LIGHT_GRAY)
add_text(s, "  Activity Monitor  —  Desktop app usage, file tracking and productivity per employee",
         2.1, 1.45, 10.7, 0.55, size=11, bold=True, color=DARK)

# Filter bar
add_rect(s, 2.1, 2.05, 10.7, 0.55, fill=WHITE, line=RGBColor(0xE5,0xE7,0xEB), line_w=0.5)
add_text(s, "  Employee: [All ▼]    From: [2026-04-01]    To: [2026-04-16]"
         "    [Load Report]    [⬇ Excel]    [⬇ CSV]",
         2.1, 2.1, 10.7, 0.45, size=9, color=DARK)

# Metric cards
metrics = [("Total Tracked", "08:32:14", DARK),
           ("Productive Time", "06:45:00", GREEN),
           ("Applications Used", "12", BLUE),
           ("Files Tracked", "7", ORANGE)]
for i, (label, val, color) in enumerate(metrics):
    x = 2.1 + i * 2.65
    add_rect(s, x, 2.7, 2.5, 0.9, fill=LIGHT_GRAY, line=RGBColor(0xE5,0xE7,0xEB), line_w=0.5)
    add_rect(s, x, 2.7, 2.5, 0.12, fill=color)
    add_text(s, label, x + 0.1, 2.85, 2.3, 0.3, size=9, color=GRAY)
    add_text(s, val,   x + 0.1, 3.15, 2.3, 0.4, size=16, bold=True, color=DARK)

# App table
add_rect(s, 2.1, 3.7, 5.5, 0.4, fill=DARK)
for j, h in enumerate(["Application", "Duration", "Sessions", "Productive"]):
    add_text(s, h, 2.15 + j * 1.35, 3.73, 1.3, 0.35,
             size=9, bold=True, color=WHITE)

app_rows = [
    ("Microsoft Excel", "02:15:00", "8",  "Yes", GREEN),
    ("Google Chrome",   "01:48:30", "12", "Yes", GREEN),
    ("Microsoft Word",  "01:20:00", "5",  "Yes", GREEN),
    ("Zoom",            "00:55:00", "3",  "Yes", GREEN),
    ("Spotify",         "00:28:00", "1",  "No",  RED),
    ("VS Code",         "01:45:44", "6",  "Yes", GREEN),
]
for i, (app, dur, sess, prod, pcolor) in enumerate(app_rows):
    y = 4.15 + i * 0.42
    bg = LIGHT_GRAY if i % 2 == 0 else WHITE
    add_rect(s, 2.1, y, 5.5, 0.4, fill=bg)
    add_text(s, app,  2.15, y + 0.05, 1.3, 0.33, size=8, color=DARK, bold=True)
    add_text(s, dur,  3.5,  y + 0.05, 1.3, 0.33, size=8, color=DARK)
    add_text(s, sess, 4.85, y + 0.05, 1.3, 0.33, size=8, color=DARK, align=PP_ALIGN.CENTER)
    add_label_box(s, prod, 6.15, y + 0.04, 0.8, 0.33,
                  bg=pcolor, fg=WHITE, size=7, bold=True)

# File activity table
add_rect(s, 7.7, 3.7, 5.1, 0.4, fill=DARK)
add_text(s, "File Activity Log", 7.7, 3.73, 5.1, 0.35, size=10, bold=True, color=WHITE)
file_rows = [
    ("Budget 2026.xlsx",    "xlsx", "Infosys", "Payroll System",  "02m 30s"),
    ("Report_Draft.docx",   "docx", "TCS",     "HR Portal",       "15m 00s"),
    ("Schema.pdf",          "pdf",  "Wipro",   "Attendance Mod",  "08m 45s"),
    ("Presentation.pptx",   "pptx", "Infosys", "Leave Module",    "01m 20s"),
    ("Data_Analysis.xlsx",  "xlsx", "HCL",     "Analytics v2",    "22m 10s"),
]
for i, (fname, ext, grp, proj, dur) in enumerate(file_rows):
    y = 4.15 + i * 0.6
    bg = LIGHT_GRAY if i % 2 == 0 else WHITE
    add_rect(s, 7.7, y, 5.1, 0.55, fill=bg)
    add_label_box(s, ext, 7.73, y + 0.08, 0.55, 0.38, bg=BLUE, size=8, bold=True)
    add_text(s, fname, 8.35, y + 0.08, 2.0, 0.38, size=8, color=DARK, bold=True)
    add_text(s, f"{grp} › {proj}", 8.35, y + 0.38, 2.3, 0.2, size=7, color=GRAY)
    add_text(s, dur,   11.6, y + 0.1, 1.1, 0.35, size=8, color=DARK, align=PP_ALIGN.RIGHT)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — Database Tables
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  Database — Tables & Data Flow", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

tables = [
    ("users", DARK, [
        "id  (PK)",
        "employee_id  (→ employees.employee_id)",
        "username / email",
        "hashed_password",
        "role  (admin|manager|employee)",
        "is_active",
    ]),
    ("employees", BLUE, [
        "id  (PK integer)",
        "employee_id  (string code)",
        "first_name / last_name",
        "department_id",
        "designation / job_title",
        "joining_date / salary",
    ]),
    ("app_activity", ORANGE, [
        "id  (PK)",
        "employee_id  (FK → employees.id)",
        "app_name  / window_title",
        "start_time / end_time",
        "duration_seconds",
        "is_productive / category",
    ]),
    ("file_activity", GREEN, [
        "id  (PK)",
        "employee_id  (FK → employees.id)",
        "filename / original_path / file_ext",
        "client_group_id / client_id",
        "sub_client_id / project_id",
        "opened_at / closed_at / duration_seconds / saved_path",
    ]),
]

for i, (tname, color, fields) in enumerate(tables):
    x = 0.3 + (i % 2) * 6.55
    y = 1.05 + (i // 2) * 3.1
    add_rect(s, x, y, 6.2, 0.52, fill=color)
    add_text(s, f"  {tname}", x, y, 6.2, 0.52,
             size=14, bold=True, color=WHITE)
    add_rect(s, x, y + 0.52, 6.2, len(fields) * 0.42, fill=LIGHT_GRAY,
             line=color, line_w=1)
    for j, field in enumerate(fields):
        fy = y + 0.57 + j * 0.42
        if j % 2 == 0:
            add_rect(s, x, fy - 0.02, 6.2, 0.42, fill=WHITE)
        add_text(s, f"  {field}", x, fy, 6.2, 0.4, size=10, color=DARK)

# Arrow in centre showing relationship
add_text(s, "↓ same\nemployee_id", 6.35, 3.2, 0.7, 0.7,
         size=9, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — Download Reports
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  Download Reports — Excel & CSV", 0, 0.1, 13, 0.7,
         size=24, bold=True, color=WHITE)

# Left: how to download
add_text(s, "From the web app  /activity-monitor:", 0.4, 1.05, 6.5, 0.4,
         size=14, bold=True, color=DARK)

dl_items = [
    ("Select Employee",   "Choose from dropdown\n(All Employees or specific person)"),
    ("Set Date Range",    "Pick 'From' and 'To' dates\n(defaults to current month)"),
    ("Click Load Report", "Fetches live data from\nGET /api/activity/report"),
    ("Click Download",    "Excel → .xlsx (2 sheets)\nCSV  → single .csv file"),
]
for i, (title, body) in enumerate(dl_items):
    x = 0.4 + (i % 2) * 3.3
    y = 1.55 + (i // 2) * 1.8
    add_rect(s, x, y, 3.0, 1.6, fill=LIGHT_GRAY)
    add_label_box(s, str(i+1), x, y, 0.45, 0.45, bg=ORANGE, size=13)
    add_text(s, title, x + 0.55, y + 0.05, 2.35, 0.4, size=12, bold=True, color=DARK)
    add_text(s, body,  x + 0.1,  y + 0.55, 2.8, 0.95, size=10, color=DARK)

# Right: Excel file structure
add_text(s, "Excel File Contents (.xlsx):", 7.1, 1.05, 5.9, 0.4, size=14, bold=True, color=DARK)

# Sheet 1
add_rect(s, 7.1, 1.55, 5.9, 0.42, fill=GREEN)
add_text(s, "  Sheet 1 — App Activity", 7.1, 1.55, 5.9, 0.42,
         size=12, bold=True, color=WHITE)
sheet1_cols = ["Employee", "Application", "Category", "Total Time", "Sessions"]
for j, c in enumerate(sheet1_cols):
    add_rect(s, 7.1 + j * 1.18, 1.97, 1.15, 0.35, fill=DARK)
    add_text(s, c, 7.1 + j * 1.18, 1.97, 1.15, 0.35,
             size=8, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
sheet1_data = [
    ("Krushna", "MS Excel",    "office",  "02:15:00", "8"),
    ("Krushna", "Chrome",      "browser", "01:48:30", "12"),
    ("John",    "MS Word",     "office",  "01:20:00", "5"),
]
for i, row in enumerate(sheet1_data):
    y = 2.35 + i * 0.38
    bg = LIGHT_GRAY if i % 2 == 0 else WHITE
    for j, cell in enumerate(row):
        add_rect(s, 7.1 + j * 1.18, y, 1.15, 0.35, fill=bg)
        add_text(s, cell, 7.1 + j * 1.18 + 0.05, y + 0.05, 1.1, 0.28,
                 size=8, color=DARK)

# Sheet 2
add_rect(s, 7.1, 3.6, 5.9, 0.42, fill=BLUE)
add_text(s, "  Sheet 2 — File Activity", 7.1, 3.6, 5.9, 0.42,
         size=12, bold=True, color=WHITE)
sheet2_cols = ["Employee", "File", "Client Grp", "Project", "Duration"]
for j, c in enumerate(sheet2_cols):
    add_rect(s, 7.1 + j * 1.18, 4.02, 1.15, 0.35, fill=DARK)
    add_text(s, c, 7.1 + j * 1.18, 4.02, 1.15, 0.35,
             size=8, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
sheet2_data = [
    ("Krushna", "Budget.xlsx",  "Infosys",  "Payroll",   "02:30"),
    ("Krushna", "Schema.pdf",   "Wipro",    "Attendance","08:45"),
    ("John",    "Report.docx",  "TCS",      "HR Portal", "15:00"),
]
for i, row in enumerate(sheet2_data):
    y = 4.4 + i * 0.38
    bg = LIGHT_GRAY if i % 2 == 0 else WHITE
    for j, cell in enumerate(row):
        add_rect(s, 7.1 + j * 1.18, y, 1.15, 0.35, fill=bg)
        add_text(s, cell, 7.1 + j * 1.18 + 0.05, y + 0.05, 1.1, 0.28,
                 size=8, color=DARK)

# Endpoint
add_rect(s, 7.1, 5.6, 5.9, 0.45, fill=ORANGE)
add_text(s, "  GET /api/activity/download?format=excel&employee_id=5&date_from=2026-04-01",
         7.1, 5.62, 5.9, 0.42, size=8, bold=True, color=WHITE)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — Setup & Build Guide
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=ORANGE)
add_text(s, "  Setup & Build Guide", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

setup_steps = [
    (DARK,   "1. Install backend dependencies",
     "cd empflow\\backend\n.\\venv\\Scripts\\Activate.ps1\npip install -r requirements.txt"),
    (BLUE,   "2. Start backend server",
     "uvicorn app.main:app --reload --port 8000\nOr use:  .\\start.ps1  from project root"),
    (GREEN,  "3. Build the Desktop Agent EXE",
     "cd empflow\\desktop_agent\npython -m PyInstaller --clean empflow_agent.spec\nOutput:  dist\\EmpFlowAgent.exe"),
    (ORANGE, "4. Run everything together",
     "cd C:\\one\\pro_v1\\empflow\n.\\start.ps1\n→ Opens backend + desktop agent together"),
    (DARK,   "5. Employee Login",
     "Click tray icon → Login…\nSame credentials as web app (users table)\nAuto-starts with Windows after first login"),
    (BLUE,   "6. View reports (web)",
     "http://localhost:8000/activity-monitor\nFilter by employee and date\nDownload Excel or CSV"),
]

for i, (color, title, code) in enumerate(setup_steps):
    x = 0.3 + (i % 3) * 4.35
    y = 1.1 + (i // 3) * 2.9
    add_rect(s, x, y, 4.1, 2.7, fill=LIGHT_GRAY)
    add_rect(s, x, y, 4.1, 0.48, fill=color)
    add_text(s, title, x + 0.08, y + 0.05, 4.0, 0.4,
             size=12, bold=True, color=WHITE)
    add_rect(s, x + 0.1, y + 0.58, 3.9, 1.95, fill=DARK)
    add_text(s, code, x + 0.2, y + 0.65, 3.7, 1.85,
             size=9, color=RGBColor(0x86, 0xEF, 0xAC))


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — Tech Stack
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, WHITE)
add_rect(s, 0, 0, 13.33, 0.9, fill=DARK)
add_text(s, "  Tech Stack", 0, 0.1, 13, 0.7, size=24, bold=True, color=WHITE)

stacks = [
    ("Backend", ORANGE, [
        ("FastAPI",          "Python web framework"),
        ("PostgreSQL",       "Database"),
        ("SQLAlchemy",       "ORM + raw SQL"),
        ("python-jose",      "JWT authentication"),
        ("passlib / bcrypt", "Password hashing"),
        ("openpyxl",         "Excel export"),
        ("Alembic",          "DB migrations"),
        ("Uvicorn",          "ASGI server"),
    ]),
    ("Frontend (React)", BLUE, [
        ("React 18 + Vite",  "SPA — fast HMR dev build"),
        ("TanStack Query",   "Server-state, caching, invalidation"),
        ("React Router v6",  "Client-side navigation"),
        ("Tailwind CSS",     "Utility-first styling"),
        ("react-hook-form",  "Multi-step employee form"),
        ("Zod",              "Schema validation"),
        ("Recharts",         "Bar / line charts"),
        ("Lucide React",     "Icon library"),
    ]),
    ("Desktop Agent", GREEN, [
        ("PyQt5",            "GUI framework (tray, dialogs)"),
        ("pywin32",          "win32gui, win32process"),
        ("psutil",           "Process & system info"),
        ("requests",         "HTTP calls to backend"),
        ("winreg",           "Windows registry autostart"),
        ("PyInstaller",      "Build single .exe"),
        ("shutil",           "File copy to hierarchy"),
        ("threading",        "Background workers"),
    ]),
]

for i, (name, color, items) in enumerate(stacks):
    x = 0.3 + i * 4.35
    add_rect(s, x, 1.05, 4.1, 0.52, fill=color)
    add_text(s, name, x, 1.05, 4.1, 0.52,
             size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    for j, (lib, desc) in enumerate(items):
        y = 1.65 + j * 0.67
        bg = LIGHT_GRAY if j % 2 == 0 else WHITE
        add_rect(s, x, y, 4.1, 0.62, fill=bg)
        add_rect(s, x, y, 1.4, 0.62, fill=bg)
        add_text(s, lib,  x + 0.1, y + 0.1, 1.3, 0.45, size=11, bold=True, color=color)
        add_text(s, desc, x + 1.5, y + 0.1, 2.5, 0.45, size=10, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 14 — Summary
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
slide_bg(s, DARK)
add_rect(s, 0, 0, 13.33, 7.5, fill=DARK)

# Orange left strip
add_rect(s, 0, 0, 0.2, 7.5, fill=ORANGE)

add_text(s, "EmpFlow", 0.5, 0.8, 12, 1.1,
         size=52, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, "Complete Employee Monitoring & Productivity System",
         0.5, 1.95, 12, 0.6,
         size=19, color=RGBColor(0xFD, 0xBA, 0x74), align=PP_ALIGN.CENTER)

add_rect(s, 2.5, 2.7, 8.3, 0.05, fill=ORANGE)

summary_pts = [
    ("Desktop EXE",       "Runs silently at Windows startup — system tray always"),
    ("Instant Detection", "File open detected in 0.5s via process cmdline args"),
    ("Hierarchy Popup",   "Employee selects Client Group → Client → Sub-Client → Project"),
    ("Auto File Save",    "Copy saved to organised OneDrive folder structure"),
    ("Employee Mgmt",     "Add / Edit / Bulk-import with 6-step form — full CRUD"),
    ("Org Chart",         "Live tree from employees table — table + tree views"),
    ("React Dashboard",   "TanStack Query — all pages sync on every change"),
    ("Export",            "Download full reports as Excel (.xlsx) or CSV"),
]

for i, (title, desc) in enumerate(summary_pts):
    x = 0.5 + (i % 2) * 6.2
    y = 2.9 + (i // 2) * 1.08
    add_rect(s, x, y, 5.8, 0.95, fill=RGBColor(0x1E, 0x40, 0x6E))
    add_rect(s, x, y, 0.08, 0.95, fill=ORANGE)
    add_text(s, title, x + 0.18, y + 0.05, 2.0, 0.4, size=11, bold=True, color=ORANGE)
    add_text(s, desc,  x + 0.18, y + 0.48, 5.5, 0.42, size=10, color=RGBColor(0xE2,0xE8,0xF0))

add_text(s, "Built with  FastAPI  ·  PostgreSQL  ·  PyQt5  ·  pywin32  ·  PyInstaller",
         0.5, 7.05, 12.3, 0.35,
         size=10, color=GRAY, align=PP_ALIGN.CENTER)


# ── Save ───────────────────────────────────────────────────────────────────────
output = r"C:\one\pro_v1\empflow\EmpFlow_System_Overview.pptx"
prs.save(output)
print(f"Saved: {output}")
print(f"Slides: {len(prs.slides)}")
