"""Builds docs/presentation.html and docs/presentation.pdf (16:9 slides, printed with headless Edge).

Run: python docs/build_slides.py
Open presentation.html in a browser and press F11 for full screen; arrows / PageDown switch slides.
"""
import pathlib
import shutil
import subprocess

DOCS = pathlib.Path(__file__).resolve().parent


def svg(name):
    t = (DOCS / name).read_text(encoding="utf-8")
    return t[t.index("<svg"):]


SLIDES = [
    # 1
    """<section class="title">
  <p class="kicker">ICT creative exam · Topic №19</p>
  <h1>Employee in a<br>Banking System</h1>
  <p class="lead">Java Repository Pattern on PostgreSQL &amp; MongoDB<br>Node.js REST service with a web CRUD interface</p>
  <p class="who"><b>Seilkhan Madiyar Kuanyshuly</b><br>ISU(US)-24-2-a · NKU named after M. Kozybayev · Petropavl 2026</p>
</section>""",
    # 2
    """<section>
  <h2>Task and what I built</h2>
  <div class="cols3">
    <div class="card"><span class="num">1</span><h3>Java application</h3><p>CRUD on employees through the Repository Pattern. PostgreSQL ⇄ MongoDB switch without touching business logic.</p></div>
    <div class="card"><span class="num">2</span><h3>Two databases</h3><p>PostgreSQL table <code>employees</code> and MongoDB collection <code>employees</code>, same 10 fields.</p></div>
    <div class="card"><span class="num">3</span><h3>Web application</h3><p>Node.js + Express REST API <code>/items</code> over PostgreSQL, one-page HTML/CSS/JS interface.</p></div>
  </div>
  <p class="note">Everything runs locally on this laptop · tests: 9 JUnit runs + 11 API tests</p>
</section>""",
    # 3
    """<section>
  <h2>The entity: Employee</h2>
  <table class="attrs">
    <tr><th>Field</th><th>Type</th><th>Rule</th></tr>
    <tr><td>id</td><td>Long</td><td>SERIAL in PostgreSQL, counter in MongoDB</td></tr>
    <tr><td>firstName, lastName</td><td>String</td><td>required</td></tr>
    <tr><td>email</td><td>String</td><td>valid format, unique</td></tr>
    <tr><td>position, department</td><td>String</td><td>Teller, Loan Officer… / Lending, Risk…</td></tr>
    <tr><td>branchCode</td><td>String</td><td>format <code>PTR-01</code></td></tr>
    <tr><td>salary</td><td>BigDecimal</td><td>≥ 0, NUMERIC(12,2)</td></tr>
    <tr><td>hireDate</td><td>LocalDate</td><td>not in the future</td></tr>
    <tr><td>active</td><td>boolean</td><td>inactive staff are left out of payroll</td></tr>
  </table>
</section>""",
    # 4
    f"""<section>
  <h2>Repository Pattern — class diagram</h2>
  <div class="diagram">{svg("class-diagram.svg")}</div>
</section>""",
    # 5
    """<section>
  <h2>Switching the database = one setting</h2>
  <div class="cols2">
<pre><code><span class="c">// Main.java — the client never names a database class</span>
EmployeeRepository repository =
    RepositoryFactory.create(type, config);
EmployeeService service =
    new EmployeeService(repository);

service.hire(employee);      <span class="c">// polymorphic call</span>
service.raiseSalary(id, 10);
service.fire(id);</code></pre>
    <ul class="points">
      <li><code>db.type=postgres</code> or <code>mongo</code> in config, or a program argument</li>
      <li>menu item 11 switches storage while running</li>
      <li><code>RepositoryFactory</code> is the only place with <code>new PostgresEmployeeRepository</code> / <code>new MongoEmployeeRepository</code></li>
      <li>a 3rd implementation (in-memory) proves it: the same tests pass on all of them</li>
    </ul>
  </div>
</section>""",
    # 6
    """<section>
  <h2>Two databases, one record</h2>
  <div class="cols2">
    <div><h3>PostgreSQL · table</h3>
<pre><code>CREATE TABLE employees (
  id          SERIAL PRIMARY KEY,
  first_name  VARCHAR(50) NOT NULL,
  ...
  email       VARCHAR(100) NOT NULL UNIQUE,
  salary      NUMERIC(12,2) CHECK (salary &gt;= 0),
  hire_date   DATE NOT NULL,
  active      BOOLEAN NOT NULL DEFAULT TRUE);</code></pre>
      <p>JDBC <code>PreparedStatement</code>, <code>INSERT … RETURNING id</code></p></div>
    <div><h3>MongoDB · collection</h3>
<pre><code>{ _id: 7, firstName: "Madiyar",
  lastName: "Seilkhan",
  email: "m.seilkhan@nkbank.kz",
  position: "Teller", branchCode: "PTR-01",
  salary: 350000.0, hireDate: "2026-12-16",
  active: true }</code></pre>
      <p><code>$jsonSchema</code> validator, unique index, ids from <code>counters</code> with atomic <code>$inc</code></p></div>
  </div>
</section>""",
    # 7
    f"""<section>
  <h2>Deployment</h2>
  <div class="diagram">{svg("deployment-diagram.svg")}</div>
</section>""",
    # 8
    """<section>
  <h2>Web service — REST API</h2>
  <table class="api">
    <tr><th>Method</th><th>Endpoint</th><th>Result</th></tr>
    <tr><td class="m get">GET</td><td>/items?search=&amp;department=&amp;active=&amp;sort=</td><td>200 list</td></tr>
    <tr><td class="m get">GET</td><td>/items/:id</td><td>200 · 404 · 400</td></tr>
    <tr><td class="m post">POST</td><td>/items</td><td>201 + Location · 400 · 409 duplicate e-mail</td></tr>
    <tr><td class="m put">PUT</td><td>/items/:id</td><td>200 · 400 · 404</td></tr>
    <tr><td class="m put">PATCH</td><td>/items/:id</td><td>200 — only sent fields change</td></tr>
    <tr><td class="m del">DELETE</td><td>/items/:id</td><td>204 · 404</td></tr>
  </table>
  <p class="note">Express 5 + pg · routes → validation → repository (only file with SQL) · parameterised queries, sort whitelist</p>
</section>""",
    # 9
    """<section>
  <h2>Web interface</h2>
  <div class="shots">
    <img src="screenshots/ui-list.jpg" alt="Employee list">
    <img src="screenshots/ui-edit.jpg" alt="Edit form">
  </div>
  <p class="note">Search · filters · sortable columns · status badge = PATCH · confirm before delete · no page reloads</p>
</section>""",
    # 10
    """<section>
  <h2>Testing</h2>
  <div class="cols2">
    <div class="card"><h3>Java · JUnit 5</h3>
      <p>Each test runs for every <code>StorageType</code>: full CRUD cycle, business rules, payroll.</p>
      <p class="big">3 tests × 3 storages</p></div>
    <div class="card"><h3>Node.js · node:test</h3>
      <p>Real Express app on an in-memory PostgreSQL built from the same schema file.</p>
      <p class="big">11 / 11 passed</p></div>
  </div>
</section>""",
    # 11
    """<section class="title end">
  <h2>Conclusion</h2>
  <ul class="points big-list">
    <li>Interface + factory → the storage is replaceable, business logic untouched</li>
    <li>Same Employee record in PostgreSQL and MongoDB, validated in code and in the database</li>
    <li>REST service with all CRUD endpoints and a working web interface</li>
  </ul>
  <p class="lead">Now — live demo. Thank you!</p>
</section>""",
]

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; background: #1b2530; }
body { font-family: 'Segoe UI', system-ui, sans-serif; color: #16212e; }
section { width: 1280px; height: 720px; padding: 56px 72px; background: #fff; position: relative;
  overflow: hidden; break-after: page; margin: 0 auto 24px; display: flex; flex-direction: column; }
section::after { content: counter(slide); counter-increment: slide; position: absolute; right: 32px; bottom: 22px; color: #8a96a3; font-size: 16px; }
body { counter-reset: slide; }
section::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 12px; background: #0f5c4d; }
h1 { font-size: 72px; line-height: 1.05; margin: 0 0 24px; }
h2 { font-size: 40px; margin: 0 0 28px; }
h3 { font-size: 24px; margin: 0 0 10px; color: #0f5c4d; }
p { font-size: 22px; line-height: 1.45; margin: 0 0 12px; }
code { font-family: Consolas, monospace; background: #eef3f1; padding: 0 5px; border-radius: 4px; font-size: .9em; }
pre { margin: 0; background: #16212e; color: #e8eef4; padding: 20px 22px; border-radius: 10px; font-size: 17px; line-height: 1.5; }
pre code { background: none; padding: 0; color: inherit; font-size: inherit; }
pre .c { color: #8fd3bd; }
.title { justify-content: center; background: linear-gradient(135deg, #ffffff 55%, #e3f1ed); }
.kicker { color: #0f5c4d; font-weight: 600; letter-spacing: .5px; text-transform: uppercase; font-size: 20px; }
.lead { font-size: 28px; color: #3c4a58; }
.who { margin-top: 40px; font-size: 22px; color: #3c4a58; }
.cols3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
.cols2 { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; align-items: start; }
.card { border: 1px solid #dfe4ea; border-radius: 14px; padding: 26px; background: #fafcfb; }
.card p { font-size: 20px; }
.num { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: #0f5c4d; color: #fff; font-weight: 700; font-size: 20px; margin-bottom: 12px; }
.note { margin-top: auto; color: #5d6b7a; font-size: 19px; }
table { border-collapse: collapse; width: 100%; font-size: 21px; }
th, td { text-align: left; padding: 9px 14px; border-bottom: 1px solid #dfe4ea; }
th { color: #5d6b7a; font-size: 16px; text-transform: uppercase; letter-spacing: .5px; }
.api td:nth-child(2) { font-family: Consolas, monospace; }
.m { font-weight: 700; font-family: Consolas, monospace; width: 110px; }
.get { color: #1a6fb5; } .post { color: #0f7a4d; } .put { color: #a86400; } .del { color: #b3261e; }
.diagram { flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }
.diagram svg { max-width: 100%; max-height: 560px; width: auto; height: 100%; }
.points { margin: 0; padding-left: 26px; }
.points li { font-size: 21px; line-height: 1.45; margin-bottom: 12px; }
.big-list li { font-size: 26px; }
.big { font-size: 34px; font-weight: 700; color: #0f5c4d; margin-top: 18px; }
.shots { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.shots img { width: 100%; border: 1px solid #dfe4ea; border-radius: 10px; box-shadow: 0 6px 20px rgba(0,0,0,.08); }
.end { justify-content: center; }
@media screen { body { padding: 24px 0; } }
@media print { body { background: #fff; } section { margin: 0; } }
"""

NAV = """<script>
// keyboard navigation in the browser: arrows / PageUp / PageDown / Space
const s = [...document.querySelectorAll('section')]; let i = 0;
const go = (n) => { i = Math.max(0, Math.min(s.length - 1, n)); s[i].scrollIntoView({behavior: 'smooth', block: 'center'}); };
addEventListener('keydown', (e) => {
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); go(i + 1); }
  if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) { e.preventDefault(); go(i - 1); }
});
</script>"""


def build():
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Employee in a Banking System — Seilkhan Madiyar</title><style>{CSS}</style></head>
<body>{''.join(SLIDES)}{NAV}</body></html>"""
    out = DOCS / "presentation.html"
    out.write_text(page, encoding="utf-8")
    edge = shutil.which("msedge") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={DOCS / 'presentation.pdf'}", out.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("presentation.html and presentation.pdf written")


if __name__ == "__main__":
    build()
