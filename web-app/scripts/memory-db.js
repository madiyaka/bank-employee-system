// In-memory PostgreSQL (pg-mem) loaded with ../database/postgres-schema.sql.
// Used by the automated tests and by "npm run demo" (no real database needed).
const fs = require('fs');
const path = require('path');
const { newDb, DataType } = require('pg-mem');

function createMemoryPool() {
  const db = newDb();
  // NOW()/CURRENT_DATE need a fixed implementation in pg-mem
  db.public.registerFunction({
    name: 'current_date', returns: DataType.date, implementation: () => new Date(), impure: true,
  });
  const sql = fs.readFileSync(path.join(__dirname, '..', '..', 'database', 'postgres-schema.sql'), 'utf8');
  db.public.none(sql);
  const { Pool } = db.adapters.createPg();
  return new Pool();
}

module.exports = { createMemoryPool };
