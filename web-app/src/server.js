// Entry point: npm start
const { createPool } = require('./db');
const { EmployeeRepository } = require('./repository/employeeRepository');
const { createApp } = require('./app');

const PORT = Number(process.env.PORT || 3000);

async function main() {
  const pool = createPool();
  try {
    await pool.query('SELECT 1 FROM employees LIMIT 1');
  } catch (err) {
    console.error(`Cannot use the database: ${err.message}`);
    console.error('Check .env and run "npm run db:init" to create the table.');
    process.exit(1);
  }

  const app = createApp(new EmployeeRepository(pool));
  const server = app.listen(PORT, () => {
    console.log(`Bank employee service: http://localhost:${PORT}`);
  });

  const stop = () => server.close(() => pool.end().then(() => process.exit(0)));
  process.on('SIGINT', stop);
  process.on('SIGTERM', stop);
}

main();
