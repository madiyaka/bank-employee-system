// REST endpoints required by the assignment:
//   GET    /items          list (filters: ?search= &department= &active= &sort= &order=)
//   GET    /items/:id      one employee
//   POST   /items          create
//   PUT    /items/:id      replace all fields
//   PATCH  /items/:id      change some fields
//   DELETE /items/:id      delete
// "items" here are employees of the bank.
const express = require('express');
const { validateEmployee, parseId } = require('../validation');

function itemsRouter(repository) {
  const router = express.Router();

  // Resolve :id once for every route that has it
  router.param('id', (req, res, next, raw) => {
    const id = parseId(raw);
    if (id === null) return res.status(400).json({ error: 'id must be a positive integer' });
    req.employeeId = id;
    return next();
  });

  router.get('/', async (req, res) => {
    const { search, department, active, sort, order } = req.query;
    const filters = { search, department, sort, order };
    if (active === 'true') filters.active = true;
    if (active === 'false') filters.active = false;
    res.json(await repository.findAll(filters));
  });

  router.get('/stats', async (req, res) => {
    res.json(await repository.stats());
  });

  router.get('/:id', async (req, res) => {
    const employee = await repository.findById(req.employeeId);
    if (!employee) return res.status(404).json({ error: `Employee ${req.employeeId} not found` });
    return res.json(employee);
  });

  router.post('/', async (req, res) => {
    const { value, errors } = validateEmployee(req.body);
    if (errors.length) return res.status(400).json({ error: 'Validation failed', details: errors });
    const created = await repository.create(value);
    return res.status(201).location(`/items/${created.id}`).json(created);
  });

  const update = (partial) => async (req, res) => {
    const { value, errors } = validateEmployee(req.body, { partial });
    if (errors.length) return res.status(400).json({ error: 'Validation failed', details: errors });
    if (!partial && value.active === undefined) value.active = true;
    const updated = await repository.update(req.employeeId, value);
    if (!updated) return res.status(404).json({ error: `Employee ${req.employeeId} not found` });
    return res.json(updated);
  };
  router.put('/:id', update(false));
  router.patch('/:id', update(true));

  router.delete('/:id', async (req, res) => {
    const deleted = await repository.delete(req.employeeId);
    if (!deleted) return res.status(404).json({ error: `Employee ${req.employeeId} not found` });
    return res.status(204).end();
  });

  return router;
}

module.exports = { itemsRouter };
