// Input validation for employee data. Returns { value, errors }.
// partial = true for PATCH: only the fields that were sent are checked.

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const BRANCH = /^[A-Z]{3}-\d{2}$/;
const DATE = /^\d{4}-\d{2}-\d{2}$/;

const TEXT_FIELDS = {
  firstName: 50, lastName: 50, position: 50, department: 50,
};

function validateEmployee(body, { partial = false } = {}) {
  const errors = [];
  const value = {};

  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return { value, errors: ['Request body must be a JSON object'] };
  }

  const has = (f) => body[f] !== undefined && body[f] !== null && body[f] !== '';
  const need = (f) => {
    if (!partial && !has(f)) errors.push(`${f} is required`);
    return has(f);
  };

  for (const [field, max] of Object.entries(TEXT_FIELDS)) {
    if (need(field)) {
      const text = String(body[field]).trim();
      if (!text) errors.push(`${field} is required`);
      else if (text.length > max) errors.push(`${field} must be at most ${max} characters`);
      else value[field] = text;
    }
  }

  if (need('email')) {
    const email = String(body.email).trim().toLowerCase();
    if (!EMAIL.test(email) || email.length > 100) errors.push('email is not valid');
    else value.email = email;
  }

  if (need('branchCode')) {
    const code = String(body.branchCode).trim().toUpperCase();
    if (!BRANCH.test(code)) errors.push('branchCode must look like PTR-01');
    else value.branchCode = code;
  }

  if (need('salary')) {
    const salary = Number(body.salary);
    if (!Number.isFinite(salary) || salary < 0 || salary > 9_999_999_999) {
      errors.push('salary must be a number, 0 or more');
    } else {
      value.salary = Math.round(salary * 100) / 100;
    }
  }

  // hireDate is optional on create (database default = today)
  if (has('hireDate')) {
    const d = String(body.hireDate);
    const parsed = new Date(`${d}T00:00:00Z`);
    if (!DATE.test(d) || Number.isNaN(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== d) {
      errors.push('hireDate must be a real date YYYY-MM-DD');
    } else if (parsed > new Date()) {
      errors.push('hireDate cannot be in the future');
    } else {
      value.hireDate = d;
    }
  }

  if (body.active !== undefined) {
    if (typeof body.active !== 'boolean') errors.push('active must be true or false');
    else value.active = body.active;
  }

  if (partial && Object.keys(value).length === 0 && errors.length === 0) {
    errors.push('Send at least one field to change');
  }
  return { value, errors };
}

/** Parses :id; returns a positive integer or null. */
function parseId(raw) {
  return /^[1-9]\d{0,9}$/.test(raw) ? Number(raw) : null;
}

module.exports = { validateEmployee, parseId };
