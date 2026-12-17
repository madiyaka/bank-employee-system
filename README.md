# Employee in a Banking System

ICT creative exam project, topic №19 — **Seilkhan Madiyar Kuanyshuly**, group ISU(US)-24-1-a,
Manash Kozybayev North Kazakhstan University.

| Part | Technology | Folder |
|---|---|---|
| Java application (Repository Pattern, switch PostgreSQL ⇄ MongoDB) | Java 17+, JDBC, MongoDB Java driver, Maven | [`java-app/`](java-app) |
| REST web service + web CRUD interface | Node.js, Express 5, PostgreSQL (`pg`), HTML/CSS/JS | [`web-app/`](web-app) |
| Database scripts | PostgreSQL table, MongoDB collection with JSON-Schema validator | [`database/`](database) |
| Report, UML diagrams, presentation, speech | | [`docs/`](docs) |

## Entity: `Employee`

| Field | PostgreSQL column | MongoDB field | Type |
|---|---|---|---|
| id | `id SERIAL PK` | `_id` (number, from `counters`) | long |
| first name / last name | `first_name`, `last_name` | `firstName`, `lastName` | text |
| e-mail (unique) | `email` | `email` | text |
| position | `position` | `position` | text |
| department | `department` | `department` | text |
| branch code (e.g. `PTR-01`) | `branch_code` | `branchCode` | text |
| salary, KZT | `salary NUMERIC(12,2)` | `salary` | decimal |
| hire date | `hire_date DATE` | `hireDate` (yyyy-MM-dd) | date |
| active | `active BOOLEAN` | `active` | boolean |

## 1. Databases

```powershell
# PostgreSQL (or simply: cd web-app; npm run db:init)
psql -U postgres -c "CREATE DATABASE bankdb;"
psql -U postgres -d bankdb -f database/postgres-schema.sql

# MongoDB (local server or Atlas)
mongosh "mongodb://localhost:27017" database/mongo-init.js
```

## 2. Java application

```powershell
cd java-app
copy config.example.properties config.properties   # set pg.password and mongo.uri
mvn compile exec:java                                # menu, storage from db.type
mvn compile exec:java "-Dexec.args=mongo"            # menu on MongoDB
mvn compile exec:java "-Dexec.args=postgres demo"    # scripted CRUD demo
mvn test                                             # unit tests (in-memory)
$env:TEST_DB="postgres,mongo"; mvn test              # same tests on both real databases
```

Switching the database changes **only** `db.type` (or the first argument). `EmployeeService` and
`EmployeeRepositoryMain` work with the `IEmployeeRepository` interface and never mention a concrete database class;
menu item 11 switches storage while the program is running.

## 3. Web application

```powershell
cd web-app
npm install
copy .env.example .env      # set PGPASSWORD
npm run db:init             # creates bankdb, the table and 6 sample employees
npm start                   # http://localhost:3000
npm test                    # 12 API tests (in-memory PostgreSQL, no setup needed)
npm run demo                # UI on an in-memory database, if PostgreSQL is not running
```

| Method | Endpoint | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/items?search=&department=&active=&sort=&order=` | – | 200 | – |
| GET | `/items/:id` | – | 200 | 400, 404 |
| POST | `/items` | all fields (hireDate, active optional) | 201 + Location | 400, 409 |
| PUT | `/items/:id` | all fields | 200 | 400, 404, 409 |
| PATCH | `/items/:id` | any fields | 200 | 400, 404, 409 |
| DELETE | `/items/:id` | – | 204 | 400, 404 |
| GET | `/items/stats` | – | 200 | – |
