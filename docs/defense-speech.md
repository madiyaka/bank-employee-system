# Defense speech (≈ 5 minutes) — Seilkhan Madiyar, topic №19

About 600 words; at a calm pace that is 4½–5 minutes. Slide numbers are in brackets.

---

**[1] Title**
Good afternoon. My name is Madiyar Seilkhan, group ISU(US)-24-1-a. My topic is number nineteen,
"Employee in a Banking System".

**[2] Task**
The task had three parts. First, a Java application that does CRUD on one entity with the
Repository Pattern and can switch between PostgreSQL and MongoDB without changing the business logic.
Second, the two databases themselves. Third, a Node.js web service with a web page for the same entity.
Everything runs locally on this laptop, and I will show it live at the end.

**[3] Entity**
My entity is a bank employee. Besides the id it has nine fields: first and last name, e-mail,
position, department, branch code, salary, hire date and an active flag. Each field has a rule —
for example the e-mail must be unique, the branch code looks like PTR-01, the salary cannot be negative
and the hire date cannot be in the future. Inactive employees stay in the database but are not counted
in the payroll.

**[4] Class diagram**
This is the core of the Java part. At the top is a generic interface `Repository<T, ID>` with save,
findById, findAll, update, deleteById and count. `IEmployeeRepository` extends it with two employee
queries — by department and by e-mail. Below are three implementations: PostgreSQL, MongoDB and an
in-memory one. `EmployeeService` on the left holds only a reference of the interface type. It has the
business operations: hire, raise salary, transfer to another branch, deactivate, fire and payroll.

**[5] Switching**
Here is how the switch works. `RepositoryFactory` is the only class that creates a concrete repository.
The service receives an `IEmployeeRepository` and calls its methods — that is polymorphism: the same call
`service.hire()` goes to PostgreSQL or to MongoDB depending on the object behind the interface.
The choice is one setting, `db.type`, or a program argument, and menu item eleven switches it while the
program is running. The in-memory implementation proves the design: the same JUnit tests run on all three.

**[6] Databases**
In PostgreSQL the employee is a table with a serial id, a unique e-mail and a check on salary.
I use prepared statements everywhere, so there is no SQL injection. In MongoDB it is a collection with
a JSON-Schema validator and a unique index. MongoDB has no auto-increment, so I keep a counters document
and get the next id with an atomic increment — that way ids look the same in both databases.

**[7] Deployment**
On the deployment diagram you see the browser, the Node.js runtime and the JVM on the laptop, and the two
database servers. The web service talks only to PostgreSQL, as the task allows one database for it.

**[8] REST API**
The web service is Express with the `pg` driver. It has the required endpoints: GET all, GET by id,
POST, PUT, PATCH and DELETE on `/items`. It returns proper status codes: 201 when created, 400 with a list
of validation errors, 404 when the id does not exist, and 409 for a duplicate e-mail.

**[9] Web interface**
The page shows summary cards — number of employees, active staff, departments and the monthly payroll.
You can search, filter, sort, add and edit through a form, change status with one click, which sends
a PATCH, and delete with confirmation. Everything updates without reloading the page.

**[10] Testing**
For Java, three JUnit tests run for each storage type: the full CRUD cycle, the business rules and the
payroll. For the web service, twelve API tests start the real server and call every endpoint. All pass.

**[11] Conclusion**
To sum up: an interface plus a factory made the database replaceable without touching business logic;
the same employee record lives in PostgreSQL and MongoDB; and the web service and page cover all CRUD
operations. Now I will show the demo. Thank you.

---

## Live demo checklist (2–3 minutes, after the speech)

Prepare before the defense: PostgreSQL service running, MongoDB running (or Atlas URI in
`java-app/config.properties`), `npm run db:init` and `mongosh … database/mongo-init.js` done once.

1. **Web app** — `cd web-app; npm start`, open http://localhost:3000
   - Hire employee → fill the form → Save (POST, new row is highlighted)
   - Type a wrong branch code `Petropavl` → show the red validation message (400)
   - Edit a row → change salary → Save (PUT)
   - Click the "Active" badge → becomes "Inactive", payroll card drops (PATCH)
   - Delete the new row → confirm (DELETE)
2. **Java on PostgreSQL** — `cd java-app; mvn -q compile exec:java "-Dexec.args=postgres"`
   - 1 (list) → 4 (hire) → 6 (raise 10 %) → 10 (payroll)
3. **Same program, switch to MongoDB** — menu **11** → `mongo` → 1 (list) → 4 (hire) → 9 (delete)
   - Say: "I did not restart or change any code — only the repository object changed."
4. Optional: `mvn test` with `$env:TEST_DB="postgres,mongo"` — 9 tests, 0 skipped.

## Likely questions

- **What is the Repository Pattern?** A layer that hides how data is stored behind an interface with
  collection-like methods; the rest of the program works with objects, not SQL or BSON.
- **Where is polymorphism?** `EmployeeService.repository` has the interface type; at runtime it is a
  `EmployeePostgresqlImplementation` or `EmployeeMongodbImplementation`, and the overridden methods are called.
- **Why a factory?** So exactly one place knows the concrete classes (open/closed principle).
- **Why BigDecimal for salary?** `double` cannot store money exactly; NUMERIC ↔ BigDecimal keeps cents.
- **PUT vs PATCH?** PUT sends the whole object (all fields required); PATCH sends only changed fields.
- **How do you prevent SQL injection?** Parameters (`?` in JDBC, `$1` in pg) and a whitelist for ORDER BY.
