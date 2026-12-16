// npm run db:init
// Creates the database (if missing), the employees table and sample rows
// from ../database/postgres-schema.sql.
require('dotenv').config({ quiet: true });
const fs = require('fs');
const path = require('path');
const { Client } = require('pg');

const settings = {
  host: process.env.PGHOST || 'localhost',
  port: Number(process.env.PGPORT || 5432),
  user: process.env.PGUSER || 'postgres',
  password: process.env.PGPASSWORD || '',
};
const database = process.env.PGDATABASE || 'bankdb';

async function main() {
  const admin = new Client({ ...settings, database: 'postgres' });
  await admin.connect();
  const exists = await admin.query('SELECT 1 FROM pg_database WHERE datname = $1', [database]);
  if (exists.rowCount === 0) {
    await admin.query(`CREATE DATABASE "${database.replace(/"/g, '')}"`);
    console.log(`Database ${database} created`);
  }
  await admin.end();

  const sql = fs.readFileSync(path.join(__dirname, '..', '..', 'database', 'postgres-schema.sql'), 'utf8');
  const client = new Client({ ...settings, database });
  await client.connect();
  await client.query(sql);
  const { rows } = await client.query('SELECT COUNT(*) AS n FROM employees');
  console.log(`Table employees ready: ${rows[0].n} rows`);
  await client.end();
}

main().catch((err) => {
  console.error('db:init failed:', err.message);
  process.exit(1);
});
