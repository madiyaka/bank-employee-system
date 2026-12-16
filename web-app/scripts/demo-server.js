// npm run demo  -> same web service, but on an in-memory PostgreSQL copy.
// Handy for a quick look at the UI when PostgreSQL is not running.
const { createMemoryPool } = require('./memory-db');
const { EmployeeRepository } = require('../src/repository/employeeRepository');
const { createApp } = require('../src/app');

const PORT = Number(process.env.PORT || 3000);
createApp(new EmployeeRepository(createMemoryPool()))
  .listen(PORT, () => console.log(`Demo (in-memory DB): http://localhost:${PORT}`));
