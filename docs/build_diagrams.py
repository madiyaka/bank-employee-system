"""Draws the UML class diagram and the deployment diagram as SVG.

Run:  python docs/build_diagrams.py   -> docs/class-diagram.svg, docs/deployment-diagram.svg
"""
import html
import pathlib

DOCS = pathlib.Path(__file__).resolve().parent
FONT = "Consolas, 'Courier New', monospace"
LH = 17          # line height
PAD = 8

INK = "#16212e"
LINE = "#44515f"
HEAD = {"interface": "#e3f1ed", "class": "#eef2f7", "enum": "#fdf3e1", "main": "#f3eefb"}


def esc(t):
    return html.escape(t, quote=True)


class Box:
    def __init__(self, x, y, w, title, kind="class", stereo=None, fields=(), methods=()):
        self.x, self.y, self.w = x, y, w
        self.title, self.kind, self.stereo = title, kind, stereo
        self.fields, self.methods = list(fields), list(methods)
        head = (2 if stereo else 1) * LH + PAD
        self.head_h = head
        self.f_h = max(1, len(self.fields)) * LH + PAD if self.fields or kind != "interface" else 0
        self.m_h = len(self.methods) * LH + PAD if self.methods else 0
        self.h = self.head_h + self.f_h + self.m_h

    # anchor points
    def top(self, dx=0.5): return (self.x + self.w * dx, self.y)
    def bottom(self, dx=0.5): return (self.x + self.w * dx, self.y + self.h)
    def left(self, dy=0.5): return (self.x, self.y + self.h * dy)
    def right(self, dy=0.5): return (self.x + self.w, self.y + self.h * dy)

    def svg(self):
        x, y, w = self.x, self.y, self.w
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{self.h}" fill="#fff" stroke="{INK}" stroke-width="1.4"/>',
               f'<rect x="{x}" y="{y}" width="{w}" height="{self.head_h}" fill="{HEAD[self.kind]}" stroke="{INK}" stroke-width="1.4"/>']
        ty = y + PAD / 2 + LH - 4
        if self.stereo:
            out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="12" font-style="italic">{esc(self.stereo)}</text>')
            ty += LH
        style = ' font-style="italic"' if self.kind == "interface" else ""
        out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="14" font-weight="700"{style}>{esc(self.title)}</text>')
        cy = y + self.head_h
        if self.f_h:
            for i, f in enumerate(self.fields):
                out.append(f'<text x="{x + 8}" y="{cy + PAD / 2 + LH * (i + 1) - 4}" font-size="12.5">{esc(f)}</text>')
            cy += self.f_h
            out.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="{INK}" stroke-width="1.2"/>')
        for i, m in enumerate(self.methods):
            out.append(f'<text x="{x + 8}" y="{cy + PAD / 2 + LH * (i + 1) - 4}" font-size="12.5">{esc(m)}</text>')
        return "\n".join(out)


def path(points, kind, label=None, label_at=None):
    """kind: realize | extend | assoc | depend"""
    d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in points)
    dash = ' stroke-dasharray="7 5"' if kind in ("realize", "depend") else ""
    marker = {"realize": "tri", "extend": "tri", "assoc": "open", "depend": "open"}[kind]
    out = f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.4"{dash} marker-end="url(#{marker})"/>'
    if label:
        lx, ly = label_at
        out += (f'<text x="{lx}" y="{ly}" font-size="12" fill="{LINE}" text-anchor="middle" '
                f'paint-order="stroke" stroke="#fff" stroke-width="4">{esc(label)}</text>')
    return out


DEFS = f"""<defs>
  <marker id="tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="14" markerHeight="14" orient="auto">
    <path d="M1 1 L11 6 L1 11 Z" fill="#fff" stroke="{LINE}" stroke-width="1.2"/></marker>
  <marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto">
    <path d="M1 1 L11 6 L1 11" fill="none" stroke="{LINE}" stroke-width="1.4"/></marker>
</defs>"""


def class_diagram():
    repo = Box(440, 20, 330, "Repository<T, ID>", "interface", "«interface»", methods=[
        "+ save(entity: T): T",
        "+ findById(id: ID): Optional<T>",
        "+ findAll(): List<T>",
        "+ update(entity: T): boolean",
        "+ deleteById(id: ID): boolean",
        "+ count(): long"])
    erepo = Box(440, 240, 330, "IEmployeeRepository", "interface", "«interface»", methods=[
        "+ findByDepartment(d: String): List<Employee>",
        "+ findByEmail(e: String): Optional<Employee>",
        "+ storageName(): String",
        "+ close(): void"])
    emp = Box(850, 20, 320, "Employee", fields=[
        "- id: Long",
        "- firstName: String",
        "- lastName: String",
        "- email: String",
        "- position: String",
        "- department: String",
        "- branchCode: String",
        "- salary: BigDecimal",
        "- hireDate: LocalDate",
        "- active: boolean"], methods=[
        "+ getFullName(): String",
        "+ getters / setters, toString()"])
    service = Box(30, 20, 360, "EmployeeService", fields=[
        "- repository: IEmployeeRepository"], methods=[
        "+ EmployeeService(repo: IEmployeeRepository)",
        "+ hire(e: Employee): Employee",
        "+ listAll(): List<Employee>",
        "+ getById(id: long): Employee",
        "+ listByDepartment(d: String): List<Employee>",
        "+ updateEmployee(e: Employee): Employee",
        "+ raiseSalary(id: long, pct: double): Employee",
        "+ transfer(id: long, branch: String): Employee",
        "+ deactivate(id: long): Employee",
        "+ fire(id: long): void",
        "+ monthlyPayroll(): BigDecimal"])
    main = Box(30, 340, 360, "EmployeeRepositoryMain", "main", "«client / console UI»", fields=[
        "- config: AppConfig",
        "- repository: IEmployeeRepository",
        "- service: EmployeeService"], methods=[
        "+ main(args: String[]): void",
        "- connect(type: StorageType): void",
        "- menu(): void",
        "~ runDemo(s: EmployeeService): void"])
    y3 = 590
    pg = Box(30, y3, 360, "EmployeePostgresqlImplementation", fields=[
        "- connection: java.sql.Connection"], methods=[
        "+ EmployeePostgresqlImplementation(url, user, pwd)",
        "+ save / findById / findAll / update",
        "+ deleteById / count / findByDepartment",
        "- mapRow(rs: ResultSet): Employee"])
    mongo = Box(420, y3, 370, "EmployeeMongodbImplementation", fields=[
        "- client: MongoClient",
        "- employees: MongoCollection<Document>",
        "- counters: MongoCollection<Document>"], methods=[
        "+ EmployeeMongodbImplementation(uri, dbName)",
        "+ save / findById / findAll / update ...",
        "- nextId(): long   // $inc in counters",
        "- toDocument(e) / toEmployee(d)"])
    mem = Box(820, y3, 350, "EmployeeInMemoryImplementation", fields=[
        "- store: Map<Long, Employee>",
        "- sequence: AtomicLong"], methods=[
        "+ save / findById / findAll / update ...",
        "// tests and demo without a database"])
    y4 = 840
    factory = Box(300, y4, 480, "RepositoryFactory", methods=[
        "+ create(type: StorageType, cfg: AppConfig): IEmployeeRepository"])
    stype = Box(30, y4, 230, "StorageType", "enum", "«enumeration»", fields=[
        "POSTGRES", "MONGO", "MEMORY"], methods=["+ parse(v: String): StorageType"])
    cfg = Box(810, y4, 360, "AppConfig", fields=[
        "- props: Properties"], methods=[
        "+ load(): AppConfig",
        "+ get(key: String): String  // env wins"])

    boxes = [repo, erepo, emp, service, main, pg, mongo, mem, factory, stype, cfg]
    lines = [
        path([erepo.top(), repo.bottom()], "extend", "T = Employee, ID = Long", (685, 222)),
        path([pg.top(0.5), (210, 560), (520, 560), erepo.bottom(0.24)], "realize"),
        path([mongo.top(0.5), erepo.bottom(0.5)], "realize"),
        path([mem.top(0.5), (995, 560), (690, 560), erepo.bottom(0.76)], "realize"),
        path([service.right(0.62), (415, service.right(0.62)[1]), (415, erepo.left(0.35)[1]), erepo.left(0.35)],
             "assoc", "1", (428, erepo.left(0.35)[1] - 6)),
        path([erepo.right(0.3), (810, erepo.right(0.3)[1]), (810, emp.left(0.75)[1]), emp.left(0.75)],
             "depend", "«uses»", (810, 290)),
        path([main.top(0.5), service.bottom(0.5)], "assoc", "uses", (250, 330)),
        path([main.right(0.75), (405, main.right(0.75)[1]), (405, 820), (factory.x + 30, 820), (factory.x + 30, factory.y)],
             "depend", "«uses»", (405, 800)),
        path([factory.top(0.2), pg.bottom(0.75)], "depend"),
        path([factory.top(0.55), mongo.bottom(0.38)], "depend", "«create»", (558, 815)),
        path([factory.top(0.9), mem.bottom(0.3)], "depend"),
        path([factory.left(0.5), stype.right(0.5)], "depend"),
        path([factory.right(0.5), cfg.left(0.4)], "depend"),
    ]
    width, height = 1200, max(b.y + b.h for b in boxes) + 60
    note = (f'<text x="{width / 2}" y="{height - 20}" text-anchor="middle" font-size="13" fill="{LINE}">'
            'EmployeeService and EmployeeRepositoryMain depend only on the IEmployeeRepository interface; '
            'RepositoryFactory is the single place that creates a concrete repository.</text>')
    return wrap(width, height, "UML class diagram — Employee in a Banking System", boxes, lines, note)


def wrap(w, h, title, boxes, lines, extra=""):
    body = "\n".join(b.svg() for b in boxes)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     font-family="{FONT}" fill="{INK}">
<title>{esc(title)}</title>
{DEFS}
<rect width="100%" height="100%" fill="#fff"/>
{chr(10).join(lines)}
{body}
{extra}
</svg>"""


# ---------------------------------------------------------------- deployment

def node3d(x, y, w, h, title, stereo):
    d = 14
    return f"""
<path d="M{x} {y} l{d} {-d} h{w} v{h} l{-d} {d}" fill="#dfe6ee" stroke="{INK}" stroke-width="1.4"/>
<path d="M{x + w} {y} l{d} {-d}" stroke="{INK}" stroke-width="1.4"/>
<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f6f8fb" stroke="{INK}" stroke-width="1.4"/>
<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-size="12" font-style="italic">{esc(stereo)}</text>
<text x="{x + w / 2}" y="{y + 40}" text-anchor="middle" font-size="15" font-weight="700">{esc(title)}</text>"""


def artifact(x, y, w, title, lines_, stereo="«artifact»", fill="#fff"):
    h = 44 + LH * len(lines_)
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{INK}" stroke-width="1.2"/>',
           f'<path d="M{x + w - 22} {y + 6} h10 l6 6 v14 h-16 z M{x + w - 12} {y + 6} v6 h6" fill="#fff" stroke="{INK}" stroke-width="1"/>',
           f'<text x="{x + 10}" y="{y + 17}" font-size="11.5" font-style="italic">{esc(stereo)}</text>',
           f'<text x="{x + 10}" y="{y + 35}" font-size="13.5" font-weight="700">{esc(title)}</text>']
    for i, t in enumerate(lines_):
        out.append(f'<text x="{x + 10}" y="{y + 54 + LH * i}" font-size="12">{esc(t)}</text>')
    return "\n".join(out), h


def link(points, label, at, label2=None):
    d = "M " + " L ".join(f"{px} {py}" for px, py in points)
    out = f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.6"/>'
    out += (f'<text x="{at[0]}" y="{at[1]}" text-anchor="middle" font-size="12.5" fill="{INK}" '
            f'paint-order="stroke" stroke="#fff" stroke-width="5">{esc(label)}</text>')
    if label2:
        out += (f'<text x="{at[0]}" y="{at[1] + 16}" text-anchor="middle" font-size="11.5" fill="{LINE}" '
                f'paint-order="stroke" stroke="#fff" stroke-width="5">{esc(label2)}</text>')
    return out


def deployment_diagram():
    parts = []
    # Client
    parts.append(node3d(30, 60, 300, 230, "Client PC", "«device»"))
    a, _ = artifact(50, 120, 260, "Web browser", ["index.html, style.css, app.js", "fetch() → JSON"], "«execution environment»")
    parts.append(a)
    # Application server (student laptop)
    parts.append(node3d(400, 60, 420, 530, "Application server (laptop)", "«device» Windows 11"))
    a, _ = artifact(420, 120, 380, "Node.js 22 runtime", [
        "server.js → Express 5 app (port 3000)",
        "routes/items.js   REST /items",
        "repository/employeeRepository.js",
        "pg Pool (node-postgres)",
        "public/  static frontend files"], "«execution environment»")
    parts.append(a)
    a, _ = artifact(420, 340, 380, "JVM (Java 17+)", [
        "bank-employee-repository.jar",
        "EmployeeRepositoryMain → EmployeeService → IEmployeeRepository",
        "PostgreSQL JDBC driver 42.7",
        "MongoDB Java sync driver 5.6"], "«execution environment»")
    parts.append(a)
    # DB servers
    parts.append(node3d(970, 60, 290, 230, "PostgreSQL server", "«database server» 16/18"))
    a, _ = artifact(990, 120, 250, "bankdb", ["table: employees", "id SERIAL PK, 9 columns", "UNIQUE(email), CHECK(salary≥0)"], "«schema»")
    parts.append(a)
    parts.append(node3d(970, 360, 290, 230, "MongoDB server", "«database server» local / Atlas"))
    a, _ = artifact(990, 420, 250, "bankdb", ["collection: employees", "collection: counters", "$jsonSchema validator"], "«database»")
    parts.append(a)

    lines = [
        link([(330, 175), (400, 175)], "HTTP", (372, 166), ":3000"),
        link([(800, 160), (970, 160)], "TCP/IP (pg)", (900, 151), ":5432"),
        link([(800, 400), (900, 400), (900, 240), (970, 240)], "JDBC", (900, 320), ":5432"),
        link([(800, 430), (900, 430), (900, 470), (970, 470)], "MongoDB wire", (900, 491), ":27017 / TLS"),
    ]
    w, h = 1290, 650
    note = (f'<text x="{w / 2}" y="{h - 22}" text-anchor="middle" font-size="13" fill="{LINE}">'
            'The web service uses PostgreSQL only; the Java application can use PostgreSQL or MongoDB '
            '(chosen by db.type).</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     font-family="{FONT}" fill="{INK}">
<title>UML deployment diagram — Employee in a Banking System</title>
<rect width="100%" height="100%" fill="#fff"/>
{chr(10).join(parts)}
{chr(10).join(lines)}
{note}
</svg>"""


if __name__ == "__main__":
    (DOCS / "class-diagram.svg").write_text(class_diagram(), encoding="utf-8")
    (DOCS / "deployment-diagram.svg").write_text(deployment_diagram(), encoding="utf-8")
    print("class-diagram.svg, deployment-diagram.svg written")
