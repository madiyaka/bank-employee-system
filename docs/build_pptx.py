"""Builds docs/presentation.pptx (16:9, editable text, tables and images).

Run: pip install python-pptx ; python docs/build_pptx.py
"""
import pathlib

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

DOCS = pathlib.Path(__file__).resolve().parent

INK = RGBColor(0x16, 0x21, 0x2E)
MUTED = RGBColor(0x5D, 0x6B, 0x7A)
BRAND = RGBColor(0x0F, 0x5C, 0x4D)
SOFT = RGBColor(0xE3, 0xF1, 0xED)
LINE = RGBColor(0xDF, 0xE4, 0xEA)
CARD = RGBColor(0xFA, 0xFC, 0xFB)
CODE_BG = RGBColor(0x16, 0x21, 0x2E)
CODE_FG = RGBColor(0xE8, 0xEE, 0xF4)
COMMENT = RGBColor(0x8F, 0xD3, 0xBD)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Segoe UI"
MONO = "Consolas"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height
LEFT = Inches(0.75)
CONTENT_W = W - Inches(1.5)


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, size=20, color=INK, bold=False, font=FONT, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.15):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        parts = para if isinstance(para, list) else [(para, {})]
        for t, o in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = o.get("color", color)
    return tb


def base(slide_no, title=None):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, Inches(0.14), H, BRAND)
    if title:
        text(s, LEFT, Inches(0.5), CONTENT_W, Inches(0.9), title, size=34, bold=True)
    text(s, W - Inches(1.2), H - Inches(0.55), Inches(0.8), Inches(0.35), str(slide_no),
         size=12, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def bullets(slide, x, y, w, h, items, size=20):
    paras = [[("•  ", {"color": BRAND, "bold": True}), *([(i, {})] if isinstance(i, str) else i)] for i in items]
    tb = text(slide, x, y, w, h, paras, size=size, spacing=1.2)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(10)
    return tb


def code_block(slide, x, y, w, h, lines, size=14):
    box = rect(slide, x, y, w, h, CODE_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box.adjustments[0] = 0.04
    paras = []
    for ln in lines:
        if "//" in ln:
            code, cmt = ln.split("//", 1)
            paras.append([(code, {"font": MONO, "color": CODE_FG}), ("//" + cmt, {"font": MONO, "color": COMMENT})])
        else:
            paras.append([(ln if ln else " ", {"font": MONO, "color": CODE_FG})])
    text(slide, x + Inches(0.25), y + Inches(0.2), w - Inches(0.5), h - Inches(0.4), paras, size=size, spacing=1.1)


def table(slide, x, y, w, rows, col_w, size=16, header_size=12, row_h=0.46, mono_cols=(), colors=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), x, y, w, Inches(row_h * len(rows)))
    tbl = shape.table
    tbl.first_row = True
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = SOFT if r == 0 else (WHITE if r % 2 else CARD)
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.text = val
            run = tf.paragraphs[0].runs[0]
            run.font.name = MONO if (c in mono_cols and r > 0) else FONT
            run.font.size = Pt(header_size if r == 0 else size)
            run.font.bold = r == 0 or (colors is not None and c == 0)
            run.font.color.rgb = MUTED if r == 0 else (colors[r - 1] if colors and c == 0 else INK)
    return tbl


def picture_fit(slide, path, x, y, max_w, max_h, border=False):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w, h = int(iw * scale), int(ih * scale)
    px = x + (max_w - w) // 2
    pic = slide.shapes.add_picture(str(path), px, y, w, h)
    if border:
        pic.line.color.rgb = LINE
        pic.line.width = Pt(1)
    return pic


def card(slide, x, y, w, h, num, title, body, big=None):
    c = rect(slide, x, y, w, h, CARD, LINE, MSO_SHAPE.ROUNDED_RECTANGLE)
    c.adjustments[0] = 0.06
    ty = y + Inches(0.3)
    if num:
        circle = rect(slide, x + Inches(0.3), ty, Inches(0.5), Inches(0.5), BRAND, shape=MSO_SHAPE.OVAL)
        circle.text_frame.text = str(num)
        r = circle.text_frame.paragraphs[0].runs[0]
        r.font.size, r.font.bold, r.font.color.rgb, r.font.name = Pt(18), True, WHITE, FONT
        circle.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        ty += Inches(0.7)
    text(slide, x + Inches(0.3), ty, w - Inches(0.6), Inches(0.5), title, size=22, bold=True, color=BRAND)
    text(slide, x + Inches(0.3), ty + Inches(0.55), w - Inches(0.6), h - Inches(1.6), body, size=17, spacing=1.25)
    if big:
        text(slide, x + Inches(0.3), y + h - Inches(0.95), w - Inches(0.6), Inches(0.6), big, size=30, bold=True, color=BRAND)


def note(slide, t):
    text(slide, LEFT, H - Inches(1.0), CONTENT_W - Inches(0.6), Inches(0.5), t, size=16, color=MUTED)


# ---------------------------------------------------------------- slides
def s1():
    s = base(1)
    bg = rect(s, Inches(0.14), 0, W, H, WHITE)
    rect(s, Inches(8.6), 0, W - Inches(8.6), H, SOFT)
    rect(s, 0, 0, Inches(0.14), H, BRAND)
    text(s, Inches(0.9), Inches(1.5), Inches(7.5), Inches(0.5), "ICT CREATIVE EXAM · TOPIC №19",
         size=18, bold=True, color=BRAND)
    text(s, Inches(0.9), Inches(2.05), Inches(7.8), Inches(2.0), ["Employee in a", "Banking System"],
         size=56, bold=True, spacing=0.95)
    text(s, Inches(0.9), Inches(4.0), Inches(7.6), Inches(1.0),
         ["Java Repository Pattern on PostgreSQL & MongoDB", "Node.js REST service with a web CRUD interface"],
         size=22, color=RGBColor(0x3C, 0x4A, 0x58))
    text(s, Inches(0.9), Inches(5.5), Inches(7.6), Inches(1.0),
         [[("Seilkhan Madiyar Kuanyshuly", {"bold": True})],
          "ISU(US)-24-1-a · M. Kozybayev NKU · Petropavl 2026"], size=18, color=RGBColor(0x3C, 0x4A, 0x58))
    picture_fit(s, DOCS / "screenshots" / "ui-list.jpg", Inches(9.0), Inches(2.0), Inches(3.9), Inches(3.5), border=True)


def s2():
    s = base(2, "Task and what I built")
    cw, gap, y, h = Inches(3.75), Inches(0.33), Inches(1.7), Inches(3.9)
    items = [
        ("Java application", "CRUD on employees through the Repository Pattern. PostgreSQL ⇄ MongoDB switch without touching business logic."),
        ("Two databases", "PostgreSQL table employees and MongoDB collection employees with the same 10 fields."),
        ("Web application", "Node.js + Express REST API /items over PostgreSQL and a one-page HTML/CSS/JS interface."),
    ]
    for i, (t, b) in enumerate(items):
        card(s, LEFT + i * (cw + gap), y, cw, h, i + 1, t, b)
    note(s, "Everything runs locally on this laptop · tested on local PostgreSQL and MongoDB Atlas")


def s3():
    s = base(3, "The entity: Employee")
    rows = [["FIELD", "TYPE", "RULE"],
            ["id", "Long", "SERIAL in PostgreSQL, counter in MongoDB"],
            ["firstName, lastName", "String", "required"],
            ["email", "String", "valid format, unique"],
            ["position, department", "String", "Teller, Loan Officer… / Lending, Risk…"],
            ["branchCode", "String", "format PTR-01"],
            ["salary", "BigDecimal", "≥ 0, NUMERIC(12,2)"],
            ["hireDate", "LocalDate", "not in the future"],
            ["active", "boolean", "inactive staff are left out of payroll"]]
    table(s, LEFT, Inches(1.6), CONTENT_W, rows, [3.6, 2.2, 6.03], size=18, row_h=0.52, mono_cols=(0,))


def s4():
    s = base(4, "Repository Pattern — class diagram")
    picture_fit(s, DOCS / "class-diagram.png", LEFT, Inches(1.35), CONTENT_W, Inches(5.75))


def s5():
    s = base(5, "Switching the database = one setting")
    code_block(s, LEFT, Inches(1.65), Inches(6.2), Inches(3.9), [
        "// EmployeeRepositoryMain.java — no DB class",
        "IEmployeeRepository repository =",
        "    RepositoryFactory.create(type, config);",
        "EmployeeService service =",
        "    new EmployeeService(repository);",
        "",
        "service.hire(employee);   // polymorphic call",
        "service.raiseSalary(id, 10);",
        "service.fire(id);"], size=16)
    bullets(s, Inches(7.3), Inches(1.65), Inches(5.3), Inches(4.5), [
        "db.type=postgres or mongo in config, or a program argument",
        "menu item 11 switches storage while the program runs",
        "RepositoryFactory is the only place that creates a concrete repository",
        "a 3rd implementation (in-memory) proves it: the same tests pass on all of them",
    ], size=19)


def s6():
    s = base(6, "Two databases, one record")
    colw = Inches(5.75)
    text(s, LEFT, Inches(1.5), colw, Inches(0.5), "PostgreSQL · table", size=22, bold=True, color=BRAND)
    code_block(s, LEFT, Inches(2.1), colw, Inches(3.3), [
        "CREATE TABLE employees (",
        "  id         SERIAL PRIMARY KEY,",
        "  first_name VARCHAR(50) NOT NULL,",
        "  ...",
        "  email      VARCHAR(100) UNIQUE,",
        "  salary     NUMERIC(12,2)",
        "             CHECK (salary >= 0),",
        "  hire_date  DATE NOT NULL,",
        "  active     BOOLEAN DEFAULT TRUE);"], size=14)
    text(s, LEFT, Inches(5.6), colw, Inches(0.8), "JDBC PreparedStatement · INSERT … RETURNING id", size=17)
    x2 = LEFT + colw + Inches(0.33)
    text(s, x2, Inches(1.5), colw, Inches(0.5), "MongoDB · collection", size=22, bold=True, color=BRAND)
    code_block(s, x2, Inches(2.1), colw, Inches(3.3), [
        "{ _id: 7,",
        "  firstName: \"Madiyar\",",
        "  lastName: \"Seilkhan\",",
        "  email: \"m.seilkhan@nkbank.kz\",",
        "  position: \"Teller\",",
        "  branchCode: \"PTR-01\",",
        "  salary: 350000.0,",
        "  hireDate: \"2026-12-16\",",
        "  active: true }"], size=14)
    text(s, x2, Inches(5.6), colw, Inches(0.8),
         "$jsonSchema validator · unique index · ids from counters with atomic $inc", size=17)


def s7():
    s = base(7, "Deployment")
    picture_fit(s, DOCS / "deployment-diagram.png", LEFT, Inches(1.5), CONTENT_W, Inches(5.4))


def s8():
    s = base(8, "Web service — REST API")
    rows = [["METHOD", "ENDPOINT", "RESULT"],
            ["GET", "/items?search=&department=&sort=", "200 list"],
            ["GET", "/items/:id", "200 · 404 · 400"],
            ["POST", "/items", "201 + Location · 400 · 409 duplicate e-mail"],
            ["PUT", "/items/:id", "200 · 400 · 404"],
            ["PATCH", "/items/:id", "200 — only sent fields change"],
            ["DELETE", "/items/:id", "204 · 404"]]
    colors = [RGBColor(0x1A, 0x6F, 0xB5)] * 2 + [RGBColor(0x0F, 0x7A, 0x4D)] + [RGBColor(0xA8, 0x64, 0x00)] * 2 + [RGBColor(0xB3, 0x26, 0x1E)]
    table(s, LEFT, Inches(1.6), CONTENT_W, rows, [1.5, 4.8, 5.53], size=18, row_h=0.55, mono_cols=(0, 1), colors=colors)
    note(s, "Express 5 + pg · routes → validation → repository (only file with SQL) · parameterised queries")


def s9():
    s = base(9, "Web interface")
    half = (CONTENT_W - Inches(0.4)) // 2
    picture_fit(s, DOCS / "screenshots" / "ui-list.jpg", LEFT, Inches(1.5), half, Inches(4.5), border=True)
    picture_fit(s, DOCS / "screenshots" / "ui-edit.jpg", LEFT + half + Inches(0.4), Inches(1.5), half, Inches(4.5), border=True)
    note(s, "Search · filters · sortable columns · status badge = PATCH · confirm before delete · no page reloads")


def s10():
    s = base(10, "Testing")
    cw = (CONTENT_W - Inches(0.4)) // 2
    card(s, LEFT, Inches(1.7), cw, Inches(4.2), None, "Java · JUnit 5",
         "Each test runs for every storage: full CRUD cycle, business rules, payroll. "
         "Run on in-memory, local PostgreSQL and MongoDB Atlas.", big="9 / 9 passed, 0 skipped")
    card(s, LEFT + cw + Inches(0.4), Inches(1.7), cw, Inches(4.2), None, "Node.js · node:test",
         "Real Express app on an in-memory PostgreSQL built from the same schema; "
         "checked again on real PostgreSQL with curl.", big="12 / 12 passed")


def s11():
    s = base(11)
    rect(s, Inches(0.14), 0, W, H, SOFT)
    rect(s, 0, 0, Inches(0.14), H, BRAND)
    text(s, Inches(0.9), Inches(1.4), CONTENT_W, Inches(0.9), "Conclusion", size=40, bold=True)
    bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(2.8), [
        "Interface + factory → the storage is replaceable, business logic untouched",
        "Same Employee record in PostgreSQL and MongoDB, validated in code and in the database",
        "REST service with all CRUD endpoints and a working web interface",
    ], size=24)
    text(s, Inches(0.9), Inches(5.4), Inches(11), Inches(0.8), "Now — live demo. Thank you!",
         size=30, bold=True, color=BRAND)
    text(s, W - Inches(1.2), H - Inches(0.55), Inches(0.8), Inches(0.35), "11", size=12, color=MUTED, align=PP_ALIGN.RIGHT)


for build in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11):
    build()

out = DOCS / "presentation.pptx"
prs.save(out)
print(f"{out.name} written ({len(prs.slides)} slides)")
