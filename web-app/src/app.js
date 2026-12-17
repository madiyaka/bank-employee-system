// Builds the Express application. The repository is passed in, so tests can
// use an in-memory PostgreSQL (pg-mem) and the server uses the real database.
const path = require('path');
const express = require('express');
const { itemsRouter } = require('./routes/items');

function createApp(repository) {
  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: '20kb' }));

  // Frontend (HTML/CSS/JS)
  app.use(express.static(path.join(__dirname, '..', 'public')));

  app.get('/health', (req, res) => res.json({ status: 'ok' }));
  app.use("/items", itemsRouter(repository));      // path required by the exam task
  app.use("/api/items", itemsRouter(repository));  // same API in the course style (/api/...)

  app.use((req, res) => res.status(404).json({ error: `No route ${req.method} ${req.path}` }));

  // Central error handler (Express 5 forwards rejected promises here)
  // eslint-disable-next-line no-unused-vars
  app.use((err, req, res, next) => {
    if (err.type === 'entity.parse.failed') {
      return res.status(400).json({ error: 'Body is not valid JSON' });
    }
    if (err.code === '23505') { // unique_violation
      return res.status(409).json({ error: 'An employee with this e-mail already exists' });
    }
    if (err.code === '23514' || err.code === '22P02') { // check_violation / invalid text
      return res.status(400).json({ error: 'Value rejected by the database', details: [err.message] });
    }
    console.error(err);
    return res.status(500).json({ error: 'Internal server error' });
  });

  return app;
}

module.exports = { createApp };
