"""Builds docs/report.html and docs/report.pdf (PDF printed with headless Edge).

Fill in STUDENT_ID (and GIT_URL once the repository is on GitHub), then run:
    python docs/build_diagrams.py
    python docs/build_report.py
"""
import html
import pathlib
import shutil
import subprocess

STUDENT_NAME = "Seilkhan Madiyar Kuanyshuly"
STUDENT_ID = "10624227"
GROUP = "ISU(US)-24-1-a"
COURSE_NAME = "Information and Communication Technologies"
TOPIC_NO = 19
TITLE = "Employee in a Banking System"
SUBMISSION_DATE = "December 2026"
TEACHER = "Celal Ceken"
GIT_URL = "https://github.com/madiyaka/bank-employee-system"

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

SOURCE_FILES = [
    "database/postgres-schema.sql",
    "database/mongo-init.js",
    "java-app/pom.xml",
    "java-app/src/main/resources/app.properties",
    "java-app/src/main/java/kz/nku/bank/model/Employee.java",
    "java-app/src/main/java/kz/nku/bank/repository/Repository.java",
    "java-app/src/main/java/kz/nku/bank/repository/IEmployeeRepository.java",
    "java-app/src/main/java/kz/nku/bank/repository/EmployeePostgresqlImplementation.java",
    "java-app/src/main/java/kz/nku/bank/repository/EmployeeMongodbImplementation.java",
    "java-app/src/main/java/kz/nku/bank/repository/EmployeeInMemoryImplementation.java",
    "java-app/src/main/java/kz/nku/bank/repository/RepositoryException.java",
    "java-app/src/main/java/kz/nku/bank/repository/StorageType.java",
    "java-app/src/main/java/kz/nku/bank/repository/RepositoryFactory.java",
    "java-app/src/main/java/kz/nku/bank/config/AppConfig.java",
    "java-app/src/main/java/kz/nku/bank/service/EmployeeService.java",
    "java-app/src/main/java/kz/nku/bank/EmployeeRepositoryMain.java",
    "java-app/src/test/java/kz/nku/bank/EmployeeServiceTest.java",
    "web-app/package.json",
    "web-app/src/server.js",
    "web-app/src/app.js",
    "web-app/src/db.js",
    "web-app/src/validation.js",
    "web-app/src/repository/employeeRepository.js",
    "web-app/src/routes/items.js",
    "web-app/scripts/init-db.js",
    "web-app/public/index.html",
    "web-app/public/style.css",
    "web-app/public/app.js",
    "web-app/tests/items.test.js",
    "web-app/rest.http",
]

ATTRIBUTES = [
    ("id", "id SERIAL PRIMARY KEY", "_id (Int64, from counters)", "Long", "Unique identifier"),
    ("firstName", "first_name VARCHAR(50)", "firstName", "String", "Required"),
    ("lastName", "last_name VARCHAR(50)", "lastName", "String", "Required"),
    ("email", "email VARCHAR(100) UNIQUE", "email (unique index)", "String", "Work e-mail, unique"),
    ("position", "position VARCHAR(50)", "position", "String", "Teller, Loan Officer, ..."),
    ("department", "department VARCHAR(50)", "department", "String", "Operations, Lending, Risk, ..."),
    ("branchCode", "branch_code VARCHAR(10)", "branchCode", "String", "Format AAA-00, e.g. PTR-01"),
    ("salary", "salary NUMERIC(12,2) CHECK (≥ 0)", "salary (Double)", "BigDecimal", "Monthly salary, KZT"),
    ("hireDate", "hire_date DATE", "hireDate (yyyy-MM-dd)", "LocalDate", "Not in the future"),
    ("active", "active BOOLEAN", "active (Boolean)", "boolean", "false = deactivated"),
]

ENDPOINTS = [
    ("GET", "/items", "—", "200", "List employees. Optional ?search=, ?department=, ?active=, ?sort=, ?order="),
    ("GET", "/items/:id", "—", "200 / 400 / 404", "One employee"),
    ("POST", "/items", "employee JSON", "201 / 400 / 409", "Create (hire). Returns the new row and a Location header"),
    ("PUT", "/items/:id", "all fields", "200 / 400 / 404 / 409", "Replace every field"),
    ("PATCH", "/items/:id", "some fields", "200 / 400 / 404 / 409", "Change only the fields sent, e.g. {\"active\": false}"),
    ("DELETE", "/items/:id", "—", "204 / 400 / 404", "Delete"),
    ("GET", "/items/stats", "—", "200", "Totals for the dashboard: employees, active, departments, payroll"),
    ("ANY", "/api/items…", "—", "same", "The same router is also mounted at /api/items, the URL style used in the course (module 6)"),
]

FUNCTIONAL = [
    ("FR-1", "Store bank employees with an id and nine attributes (name, e-mail, position, department, branch, salary, hire date, status)."),
    ("FR-2", "Create, read (all / by id / by department), update and delete employees from a Java application."),
    ("FR-3", "The Java application works with PostgreSQL and MongoDB; the database is chosen by configuration, not by changing the business logic."),
    ("FR-4", "Business operations: hire, raise salary by a percentage, transfer to another branch, deactivate, fire, monthly payroll of active staff."),
    ("FR-5", "A Node.js web service offers the REST endpoints GET/POST /items and GET/PUT/PATCH/DELETE /items/:id over PostgreSQL."),
    ("FR-6", "A web page lets the user list, search, filter, sort, add, edit, activate/deactivate and delete employees and shows results without reloading."),
]

NON_FUNCTIONAL = [
    ("Correctness", "Input is validated twice: in the service / API layer and by database constraints (UNIQUE, CHECK, $jsonSchema)."),
    ("Security", "All SQL uses parameters ($1, ?); sort columns come from a whitelist; HTML output is escaped; passwords live in .env / config.properties, not in Git."),
    ("Maintainability", "Layers: model → repository → service → UI. Database code is only in repository classes."),
    ("Extensibility", "A new storage needs one new class implementing IEmployeeRepository and one line in RepositoryFactory."),
    ("Usability", "One-page interface, inline form errors, confirmation before deletion, toast messages, works on narrow screens."),
    ("Testability", "Automated tests: 3 Java tests × 3 storages, 12 HTTP API tests."),
]

TEST_JAVA = [
    ("fullCrudCycle", "hire → getById → listByDepartment → raiseSalary 10 % → transfer → fire; count returns to the start value"),
    ("rulesAreCheckedBeforeSaving", "duplicate e-mail, wrong branch code, negative salary and an 80 % raise are rejected"),
    ("deactivatedEmployeeIsLeftOutOfPayroll", "payroll grows by the new salary, then drops back after deactivate()"),
]


def esc(text):
    return html.escape(str(text))


def table(head, rows, cls=""):
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def svg(name):
    text = (DOCS / name).read_text(encoding="utf-8")
    return text[text.index("<svg"):]


def code_appendix():
    parts = []
    for i, rel in enumerate(SOURCE_FILES, 1):
        src = (ROOT / rel).read_text(encoding="utf-8")
        parts.append(f'<h3 class="file">A.{i} &nbsp;{esc(rel)}</h3><pre><code>{esc(src)}</code></pre>')
    return "\n".join(parts)


def text_file(rel):
    return esc((ROOT / rel).read_text(encoding="utf-8").strip())


CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 18mm; }
body { font-family: 'Times New Roman', serif; font-size: 12.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 20pt; margin: 0 0 8pt; }
h2 { font-size: 15pt; margin: 18pt 0 8pt; border-bottom: 1.5px solid #0f5c4d; padding-bottom: 3pt; break-after: avoid; }
h3 { font-size: 13pt; margin: 12pt 0 6pt; break-after: avoid; }
p { margin: 0 0 7pt; text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 10.5pt; break-inside: auto; }
th, td { border: 1px solid #888; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #e3f1ed; }
tr { break-inside: avoid; }
code, pre { font-family: Consolas, 'Courier New', monospace; }
p code, li code, td code { font-size: 10.5pt; background: #f2f4f6; padding: 0 2pt; }
pre { font-size: 8.3pt; line-height: 1.3; background: #f7f8fa; border: 1px solid #d8dde3; padding: 6pt; white-space: pre-wrap; word-break: break-word; }
h3.file { font-size: 11pt; margin-top: 14pt; }
figure { margin: 8pt 0 14pt; text-align: center; break-inside: avoid; }
figure svg { width: 100%; height: auto; }
figure img { max-width: 100%; border: 1px solid #ccc; }
figcaption { font-size: 10.5pt; font-style: italic; margin-top: 4pt; }
.page-break { break-before: page; }
.cover { height: 255mm; display: flex; flex-direction: column; text-align: center; }
.cover .uni { font-size: 14pt; font-weight: bold; }
.cover .mid { margin-top: 55mm; }
.cover .title { font-size: 24pt; font-weight: bold; margin: 10pt 0; }
.cover .sub { font-size: 14pt; }
.cover .info { margin-top: auto; margin-left: auto; text-align: left; width: 105mm; font-size: 12.5pt; }
.cover .info td { border: none; padding: 2pt 4pt; font-size: 12.5pt; }
.cover .info td:first-child { white-space: nowrap; }
.cover .city { margin-top: 18mm; }
.toc li { margin: 2pt 0; }
.shots { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }
ul, ol { margin: 0 0 8pt; padding-left: 20pt; }
.small { font-size: 10.5pt; }
"""


def build():
    toc = ["Objective", "Requirement Analysis", "UML Class Diagram", "UML Deployment Diagram",
           "Design and Implementation Notes", "Testing and Results", "How to Run", "Conclusion",
           "Source Code (Appendix A)"]
    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{esc(TITLE)} — {esc(STUDENT_NAME)}</title>
<style>{CSS}</style></head><body>

<section class="cover">
  <div class="uni">NpLC «Manash Kozybayev North Kazakhstan University»</div>
  <div class="mid">
    <div class="sub">Creative exam project · Topic №{TOPIC_NO}</div>
    <div class="title">{esc(TITLE)}</div>
    <div class="sub">Java Repository Pattern with PostgreSQL and MongoDB,<br>
    Node.js REST web service and web CRUD interface</div>
    <p style="text-align:center;margin-top:14pt">Discipline: «{esc(COURSE_NAME)}»</p>
  </div>
  <table class="info">
    <tr><td>Student:</td><td><b>{esc(STUDENT_NAME)}</b></td></tr>
    <tr><td>Student ID:</td><td>{esc(STUDENT_ID)}</td></tr>
    <tr><td>Group:</td><td>{esc(GROUP)}</td></tr>
    <tr><td>Course:</td><td>{esc(COURSE_NAME)}</td></tr>
    <tr><td>Chairman:</td><td>{esc(TEACHER)}</td></tr>
    <tr><td>Submitted:</td><td>{esc(SUBMISSION_DATE)}</td></tr>
  </table>
  <div class="city">Petropavl, 2026</div>
</section>

<section class="page-break">
<h2>Contents</h2>
<ol class="toc">{''.join(f'<li>{esc(t)}</li>' for t in toc)}</ol>

<h2>1. Objective</h2>
<p>The project models one object of a banking information system: the <b>employee</b>. A bank keeps
a register of its staff — who works in which branch and department, in what position, for what salary,
and whether the person is still active. The register is used by HR, by branch managers and for payroll.</p>
<p>The goals of the work are:</p>
<ol>
  <li>Build a Java application that performs CRUD operations on employees using object-oriented design
  and the <b>Repository Pattern</b> with interfaces.</li>
  <li>Store the same entity in two real database systems, <b>PostgreSQL</b> (table) and <b>MongoDB</b>
  (collection), and switch between them without changing the business logic.</li>
  <li>Build a <b>Node.js</b> REST web service for the entity over PostgreSQL and a simple web interface in
  HTML, CSS and JavaScript that performs all CRUD operations and shows results dynamically.</li>
  <li>Document the design with UML class and deployment diagrams and test both applications.</li>
</ol>

<h2>2. Requirement Analysis</h2>
<h3>2.1 Actors and use cases</h3>
<p><b>HR officer / branch manager</b> — views the list of employees, searches and filters it, hires a new
employee, edits data, raises a salary, transfers an employee to another branch, deactivates or deletes a
record, and checks the monthly payroll. <b>Developer / administrator</b> — chooses the database
(PostgreSQL or MongoDB) in the configuration and runs the applications.</p>

<h3>2.2 Functional requirements</h3>
{table(["ID", "Requirement"], FUNCTIONAL)}

<h3>2.3 Non-functional requirements</h3>
{table(["Quality", "How it is met"], NON_FUNCTIONAL)}

<h3>2.4 Entity attributes</h3>
<p>Each record has an <code>id</code> and nine further attributes (the task asks for at least three).
The same structure is used in both databases; only the naming style differs (snake_case in SQL,
camelCase in MongoDB and JSON).</p>
{table(["Attribute", "PostgreSQL column", "MongoDB field", "Java type", "Rule"], ATTRIBUTES)}
</section>

<section class="page-break">
<h2>3. UML Class Diagram</h2>
<p>The diagram shows the Java application. <code>Repository&lt;T, ID&gt;</code> is a generic CRUD contract;
<code>IEmployeeRepository</code> extends it with employee-specific queries. Three classes implement the
interface. <code>EmployeeService</code> holds a reference of the interface type only, so it calls the same
methods whatever object is behind the reference — this is the polymorphism required by criterion 2.</p>
<figure>{svg("class-diagram.svg")}<figcaption>Figure 1. UML class diagram of the Java application</figcaption></figure>
</section>

<section class="page-break">
<h2>4. UML Deployment Diagram</h2>
<p>For the defense everything runs on one laptop: the browser, the Node.js process, the JVM and the
database servers. MongoDB may also be the course Atlas cluster; then the Java application connects over
TLS to the cloud instead of localhost, and only the connection string changes.</p>
<figure>{svg("deployment-diagram.svg")}<figcaption>Figure 2. UML deployment diagram</figcaption></figure>

<h2>5. Design and Implementation Notes</h2>
<h3>5.1 Layers of the Java application</h3>
<ul>
  <li><b>Model</b> — <code>Employee</code> is a plain Java object with private fields, getters/setters and a
  copy constructor. It contains no database code.</li>
  <li><b>Repository</b> — the interfaces <code>Repository&lt;T, ID&gt;</code> and <code>IEmployeeRepository</code>
  and their implementations. Driver exceptions (<code>SQLException</code>, <code>MongoException</code>) are
  wrapped into one unchecked <code>RepositoryException</code>, so upper layers do not depend on drivers.</li>
  <li><b>Service</b> — <code>EmployeeService</code> has the business rules: required fields, e-mail format and
  uniqueness, branch code format <code>AAA-00</code>, non-negative salary, no future hire date, raise limited
  to 0–50 %, payroll counts only active employees.</li>
  <li><b>Client</b> — <code>EmployeeRepositoryMain</code>: console menu (11 operations) and a scripted demo.</li>
</ul>

<h3>5.2 How switching works</h3>
<p><code>RepositoryFactory.create(StorageType, AppConfig)</code> is the only place where the concrete
classes are named. The type comes from <code>db.type</code> in <code>config.properties</code>, the
<code>DB_TYPE</code> environment variable, the first program argument, or menu item 11 at runtime:</p>
<pre><code>IEmployeeRepository repository = RepositoryFactory.create(type, config); // Postgres, Mongo or memory
EmployeeService service = new EmployeeService(repository);              // the same class every time
service.hire(employee);                                                 // polymorphic call</code></pre>
<p>Adding a fourth storage (for example MySQL) means writing one class that implements
<code>IEmployeeRepository</code> and adding one <code>case</code> to the factory; <code>EmployeeService</code>
and <code>EmployeeRepositoryMain</code> stay unchanged (open/closed principle).</p>

<h3>5.3 PostgreSQL implementation</h3>
<p><code>EmployeePostgresqlImplementation</code> uses JDBC with <code>PreparedStatement</code> for every query,
<code>INSERT … RETURNING id</code> to get the generated key, and maps rows with one <code>mapRow</code> method.
Money is <code>NUMERIC(12,2)</code> ↔ <code>BigDecimal</code>, so there are no rounding errors. The table has a
<code>UNIQUE</code> e-mail, a <code>CHECK (salary &gt;= 0)</code> and indexes on department and branch.</p>

<h3>5.4 MongoDB implementation</h3>
<p><code>EmployeeMongodbImplementation</code> stores one document per employee. To keep numeric ids like in
PostgreSQL, the next id comes from a <code>counters</code> document with an atomic
<code>findOneAndUpdate({{_id:"employees"}}, {{$inc:{{seq:1}}}})</code>. Department and e-mail searches use a
case-insensitive collation. The <code>mongo-init.js</code> script creates the collection with a
<code>$jsonSchema</code> validator, a unique index on e-mail and six sample documents.</p>

<h3>5.5 Node.js web service</h3>
<p>The service uses Express 5 and <code>pg</code>. The code is split the same way as in Java:
<code>routes/items.js</code> (HTTP), <code>validation.js</code> (rules), <code>repository/employeeRepository.js</code>
(the only file with SQL). The app object is created by <code>createApp(repository)</code>, which lets the
tests run the real app on an in-memory PostgreSQL (<code>pg-mem</code>) built from the same schema file.</p>
{table(["Method", "Endpoint", "Body", "Status codes", "Purpose"], ENDPOINTS, "small")}
<p>Errors always come back as JSON: 400 with a list of validation problems, 404 for a missing id,
409 for a duplicate e-mail (PostgreSQL error 23505), 500 only for unexpected failures. PATCH builds the
<code>SET</code> list from the fields that were actually sent; sorting uses a whitelist of columns so the
query text never contains user input.</p>

<h3>5.6 Web interface</h3>
<p>One page (<code>public/index.html</code>, <code>style.css</code>, <code>app.js</code>) with summary cards
(employees, active, departments, monthly payroll), search, department and status filters, sortable
columns, “find by id”, and a dialog form for create/edit. Clicking the status badge sends a PATCH; delete
asks for confirmation. All changes use <code>fetch</code> and redraw the table without reloading the page;
values are HTML-escaped before they are inserted.</p>
<div class="shots">
  <figure><img src="screenshots/ui-list.jpg"><figcaption>Figure 3. Employee list after POST (new row #7)</figcaption></figure>
  <figure><img src="screenshots/ui-edit.jpg"><figcaption>Figure 4. Edit form (GET /items/3, then PUT)</figcaption></figure>
  <figure><img src="screenshots/ui-validation.jpg"><figcaption>Figure 5. Validation message from the API (400)</figcaption></figure>
  <figure><img src="screenshots/ui-search.jpg"><figcaption>Figure 6. Search “teller”</figcaption></figure>
</div>
</section>

<section class="page-break">
<h2>6. Testing and Results</h2>
<h3>6.1 Java (JUnit 5)</h3>
<p><code>EmployeeServiceTest</code> is a parameterized test: each test method runs once for every
<code>StorageType</code>. The in-memory run always executes; PostgreSQL and MongoDB runs are switched on with
<code>TEST_DB=postgres,mongo</code>. Passing the same tests on all storages shows that the service does not
depend on the repository implementation.</p>
{table(["Test", "What it checks"], TEST_JAVA)}
<p>Result of <code>mvn test</code> with <code>TEST_DB=postgres,mongo</code> (local PostgreSQL 18 and
MongoDB Atlas): <b>Tests run: 9, Failures: 0, Errors: 0, Skipped: 0</b>. The same console demo
(<code>mvn compile exec:java -Dexec.args="&lt;db&gt; demo"</code>) gives identical results on both databases:</p>
<p><b>PostgreSQL:</b></p>
<pre><code>{text_file("docs/java-demo-postgres.txt")}</code></pre>
<p><b>MongoDB (Atlas):</b></p>
<pre><code>{text_file("docs/java-demo-mongo.txt")}</code></pre>
<p>The web service was also checked on the real PostgreSQL database with curl: GET 200, POST 201,
PATCH 200, PUT 200, duplicate e-mail 409, DELETE 204, then GET 404.</p>

<h3>6.2 Web service (node:test)</h3>
<p><code>npm test</code> starts the real Express app on a random port and calls it with <code>fetch</code>:</p>
<pre><code>{text_file("docs/web-test-output.txt")}</code></pre>

<h2>7. How to Run</h2>
<pre><code># 1. Databases
psql -U postgres -c "CREATE DATABASE bankdb;"
psql -U postgres -d bankdb -f database/postgres-schema.sql
mongosh "mongodb://localhost:27017" database/mongo-init.js

# 2. Java application
cd java-app
copy config.example.properties config.properties   (set pg.password, mongo.uri)
mvn compile exec:java -Dexec.args="postgres"        menu on PostgreSQL
mvn compile exec:java -Dexec.args="mongo"           menu on MongoDB
mvn compile exec:java -Dexec.args="mongo demo"      scripted CRUD demo

# 3. Web application
cd web-app
npm install
copy .env.example .env          (set PGPASSWORD)
npm run db:init                 creates bankdb + table + sample data
npm start                       http://localhost:3000</code></pre>

<h2>8. Conclusion</h2>
<p>The project delivers the three required parts for the “Employee in a Banking System” topic. The Java
application keeps all database code behind the <code>IEmployeeRepository</code> interface; PostgreSQL, MongoDB
and an in-memory store are interchangeable through one factory and a configuration value, while the
business rules in <code>EmployeeService</code> and the console client stay the same. Both databases hold the
same ten-field employee record, and each enforces it with its own tools: SQL constraints in PostgreSQL,
a JSON-Schema validator and a unique index in MongoDB.</p>
<p>The Node.js service exposes the five required REST endpoints plus PATCH and a statistics endpoint, and
the web page performs every CRUD operation without page reloads. Automated tests cover the full CRUD
cycle, validation and error codes.</p>
<p>The main lessons were: an interface plus a factory is enough to make storage replaceable; MongoDB
needs extra work (a counter collection) to imitate SQL auto-increment ids; and validating both in code
and in the database catches mistakes the other layer misses. Possible next steps are authentication
with roles (HR vs. read-only), a link to a Branch entity, and pagination for large registers.</p>

<h2>9. Source Code</h2>
<p>Git repository: <b>{esc(GIT_URL)}</b>. The full source code is also included below as Appendix A.</p>
</section>

<section class="page-break">
<h2>Appendix A. Source Code</h2>
{code_appendix()}
</section>
</body></html>"""
    out = DOCS / "report.html"
    out.write_text(doc, encoding="utf-8")
    print("report.html written")

    edge = shutil.which("msedge") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    pdf = DOCS / "report.pdf"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", out.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.copyfile(pdf, DOCS / "MadiyarSeilkhan-creative-exam-report.pdf")
    print("report.pdf + MadiyarSeilkhan-creative-exam-report.pdf written")


if __name__ == "__main__":
    build()
