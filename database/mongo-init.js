// =====================================================================
//  Employee in a Banking System — MongoDB collection setup
//  Author : Seilkhan Madiyar Kuanyshuly, ISU(US)-24-2-a
//  Usage  : mongosh "mongodb://localhost:27017" database/mongo-init.js
//           (or paste into mongosh connected to your Atlas cluster)
// =====================================================================

const dbName = "bankdb";
const bank = db.getSiblingDB(dbName);

bank.employees.drop();
bank.counters.drop();

// Collection with a JSON-Schema validator: every document must have
// a numeric _id and the same attributes as the PostgreSQL table.
bank.createCollection("employees", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "firstName", "lastName", "email", "position",
                 "department", "branchCode", "salary", "hireDate", "active"],
      properties: {
        _id:        { bsonType: ["int", "long"], description: "numeric employee id" },
        firstName:  { bsonType: "string" },
        lastName:   { bsonType: "string" },
        email:      { bsonType: "string", pattern: "^.+@.+\\..+$" },
        position:   { bsonType: "string" },
        department: { bsonType: "string" },
        branchCode: { bsonType: "string" },
        salary:     { bsonType: ["double", "int", "long", "decimal"], minimum: 0 },
        hireDate:   { bsonType: "string", description: "ISO date yyyy-MM-dd" },
        active:     { bsonType: "bool" }
      }
    }
  }
});

bank.employees.createIndex({ email: 1 }, { unique: true });
bank.employees.createIndex({ department: 1 });

const seed = [
  ["Aidos",   "Nurlanov",  "a.nurlanov@nkbank.kz",  "Branch Manager",   "Management",       "PTR-01", 950000, "2019-03-11", true],
  ["Aruzhan", "Sadykova",  "a.sadykova@nkbank.kz",  "Teller",           "Operations",       "PTR-01", 320000, "2022-07-01", true],
  ["Timur",   "Bekov",     "t.bekov@nkbank.kz",     "Loan Officer",     "Lending",          "PTR-02", 540000, "2021-01-18", true],
  ["Dana",    "Omarova",   "d.omarova@nkbank.kz",   "Risk Analyst",     "Risk",             "AST-01", 680000, "2020-09-14", true],
  ["Ilya",    "Petrov",    "i.petrov@nkbank.kz",    "IT Specialist",    "IT",               "AST-01", 720000, "2023-02-06", true],
  ["Saule",   "Akhmetova", "s.akhmetova@nkbank.kz", "Customer Advisor", "Customer Service", "PTR-02", 380000, "2018-05-21", false]
];

bank.employees.insertMany(seed.map((e, i) => ({
  _id: NumberLong(String(i + 1)),
  firstName: e[0], lastName: e[1], email: e[2], position: e[3],
  department: e[4], branchCode: e[5], salary: Double(e[6]), hireDate: e[7], active: e[8]
})));

// Sequence document used by the Java app to generate the next id
bank.counters.insertOne({ _id: "employees", seq: NumberLong(String(seed.length)) });

print("bankdb.employees ready: " + bank.employees.countDocuments() + " documents");
