// API tests: node --test tests/
// Runs the real Express app against an in-memory PostgreSQL built from the same schema.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createMemoryPool } = require('../scripts/memory-db');
const { EmployeeRepository } = require('../src/repository/employeeRepository');
const { createApp } = require('../src/app');

let server;
let base;

before(async () => {
  const app = createApp(new EmployeeRepository(createMemoryPool()));
  await new Promise((resolve) => { server = app.listen(0, resolve); });
  base = `http://localhost:${server.address().port}`;
});
after(() => server.close());

async function call(method, path, body) {
  const res = await fetch(base + path, {
    method,
    headers: body !== undefined ? { 'Content-Type': 'application/json' } : {},
    body: body !== undefined ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
  });
  const text = await res.text();
  return { status: res.status, body: text ? JSON.parse(text) : null, headers: res.headers };
}

const newEmployee = {
  firstName: 'Madiyar', lastName: 'Seilkhan', email: 'm.seilkhan@nkbank.kz',
  position: 'Teller', department: 'Operations', branchCode: 'ptr-01',
  salary: 350000, hireDate: '2025-09-01',
};

test('GET /items returns the seeded employees ordered by id', async () => {
  const r = await call('GET', '/items');
  assert.equal(r.status, 200);
  assert.equal(r.body.length, 6);
  assert.deepEqual(r.body.map((e) => e.id), [1, 2, 3, 4, 5, 6]);
  assert.equal(r.body[0].firstName, 'Aidos');
  assert.equal(typeof r.body[0].salary, 'number');
  assert.equal(r.body[0].hireDate, '2019-03-11');
});

test('GET /items supports search, department, status and sort', async () => {
  assert.equal((await call('GET', '/items?search=teller')).body.length, 1);
  assert.equal((await call('GET', '/items?department=risk')).body[0].lastName, 'Omarova');
  assert.equal((await call('GET', '/items?active=false')).body.length, 1);
  const bySalary = (await call('GET', '/items?sort=salary&order=desc')).body;
  assert.equal(bySalary[0].salary, 950000);
  // unknown sort column is ignored, not injected into SQL
  assert.equal((await call('GET', '/items?sort=salary;DROP TABLE employees')).status, 200);
});

test('GET /items/:id returns one employee, 404 and 400 otherwise', async () => {
  const ok = await call('GET', '/items/3');
  assert.equal(ok.status, 200);
  assert.equal(ok.body.position, 'Loan Officer');
  assert.equal((await call('GET', '/items/999')).status, 404);
  assert.equal((await call('GET', '/items/abc')).status, 400);
});

test('POST /items creates an employee (201) and normalises input', async () => {
  const r = await call('POST', '/items', newEmployee);
  assert.equal(r.status, 201);
  assert.equal(r.body.id, 7);
  assert.equal(r.body.branchCode, 'PTR-01');
  assert.equal(r.body.active, true);
  assert.equal(r.headers.get('location'), '/items/7');
  assert.equal((await call('GET', '/items/7')).body.email, 'm.seilkhan@nkbank.kz');
});

test('POST /items rejects invalid data with 400 and a list of problems', async () => {
  const r = await call('POST', '/items', { firstName: 'X', email: 'not-an-email', salary: -5, branchCode: 'Petropavl' });
  assert.equal(r.status, 400);
  assert.ok(r.body.details.includes('lastName is required'));
  assert.ok(r.body.details.includes('email is not valid'));
  assert.ok(r.body.details.includes('salary must be a number, 0 or more'));
  assert.ok(r.body.details.includes('branchCode must look like PTR-01'));

  const future = await call('POST', '/items', { ...newEmployee, email: 'f@nkbank.kz', hireDate: '2099-01-01' });
  assert.equal(future.status, 400);
  assert.equal((await call('POST', '/items', '{broken json')).status, 400);
});

test('POST /items with a duplicate e-mail returns 409', async () => {
  const r = await call('POST', '/items', newEmployee);
  assert.equal(r.status, 409);
});

test('PUT /items/:id replaces all fields', async () => {
  const r = await call('PUT', '/items/7', {
    ...newEmployee, position: 'Loan Officer', department: 'Lending', salary: 420000, active: true,
  });
  assert.equal(r.status, 200);
  assert.equal(r.body.position, 'Loan Officer');
  assert.equal(r.body.salary, 420000);
  assert.equal((await call('PUT', '/items/7', { firstName: 'Only' })).status, 400);
  assert.equal((await call('PUT', '/items/999', newEmployee)).status, 404);
});

test('PATCH /items/:id changes only the sent fields', async () => {
  const r = await call('PATCH', '/items/7', { active: false, branchCode: 'ast-01' });
  assert.equal(r.status, 200);
  assert.equal(r.body.active, false);
  assert.equal(r.body.branchCode, 'AST-01');
  assert.equal(r.body.position, 'Loan Officer');
  assert.equal((await call('PATCH', '/items/7', {})).status, 400);
  assert.equal((await call('PATCH', '/items/999', { active: true })).status, 404);
});

test('GET /items/stats summarises active staff and payroll', async () => {
  const r = await call('GET', '/items/stats');
  assert.equal(r.status, 200);
  assert.equal(r.body.total, 7);
  assert.equal(r.body.active, 5);
  assert.equal(r.body.payroll, 950000 + 320000 + 540000 + 680000 + 720000);
});

test('DELETE /items/:id removes the employee (204), then 404', async () => {
  assert.equal((await call('DELETE', '/items/7')).status, 204);
  assert.equal((await call('GET', '/items/7')).status, 404);
  assert.equal((await call('DELETE', '/items/7')).status, 404);
});

test('the same API is available at /api/items (course style)', async () => {
  const r = await call('GET', '/api/items/1');
  assert.equal(r.status, 200);
  assert.equal(r.body.firstName, 'Aidos');
});

test('unknown routes return JSON 404 and the UI is served', async () => {
  assert.equal((await call('GET', '/nope')).status, 404);
  const page = await fetch(`${base}/`);
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Bank Employees/);
});
