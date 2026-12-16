// PostgreSQL connection pool. Settings come from .env (see .env.example).
require('dotenv').config({ quiet: true });
const { Pool, types } = require('pg');

// Return DATE columns as 'YYYY-MM-DD' text instead of a JS Date,
// so the hire date never shifts because of the server time zone.
types.setTypeParser(1082, (value) => value);

function createPool() {
  return new Pool({
    host: process.env.PGHOST || 'localhost',
    port: Number(process.env.PGPORT || 5432),
    database: process.env.PGDATABASE || 'bankdb',
    user: process.env.PGUSER || 'postgres',
    password: process.env.PGPASSWORD || '',
    max: 10,
  });
}

module.exports = { createPool };
