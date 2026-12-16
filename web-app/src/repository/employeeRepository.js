// Repository for the `employees` table: the only file that contains SQL.
// Routes call these methods and never build queries themselves.

const COLUMNS = `id, first_name, last_name, email, position, department,
                 branch_code, salary, hire_date, active`;

// Maps API (camelCase) field names to table columns.
const FIELD_TO_COLUMN = {
  firstName: 'first_name',
  lastName: 'last_name',
  email: 'email',
  position: 'position',
  department: 'department',
  branchCode: 'branch_code',
  salary: 'salary',
  hireDate: 'hire_date',
  active: 'active',
};

// Columns the list can be sorted by (whitelist: never put user text into ORDER BY).
const SORTABLE = {
  id: 'id', lastName: 'last_name', salary: 'salary', hireDate: 'hire_date', department: 'department',
};

function toDateString(value) {
  if (value instanceof Date) {
    const pad = (n) => String(n).padStart(2, '0');
    return `${value.getFullYear()}-${pad(value.getMonth() + 1)}-${pad(value.getDate())}`;
  }
  return value;
}

function toEmployee(row) {
  return {
    id: Number(row.id),
    firstName: row.first_name,
    lastName: row.last_name,
    email: row.email,
    position: row.position,
    department: row.department,
    branchCode: row.branch_code,
    salary: Number(row.salary),
    hireDate: toDateString(row.hire_date),
    active: row.active,
  };
}

class EmployeeRepository {
  /** @param {import('pg').Pool} pool */
  constructor(pool) {
    this.pool = pool;
  }

  /**
   * List with optional filters.
   * @param {{search?: string, department?: string, active?: boolean, sort?: string, order?: string}} f
   */
  async findAll(f = {}) {
    const where = [];
    const params = [];
    if (f.search) {
      params.push(`%${f.search.toLowerCase()}%`);
      where.push(`(LOWER(first_name) LIKE $${params.length} OR LOWER(last_name) LIKE $${params.length}
                   OR LOWER(email) LIKE $${params.length} OR LOWER(position) LIKE $${params.length})`);
    }
    if (f.department) {
      params.push(f.department.toLowerCase());
      where.push(`LOWER(department) = $${params.length}`);
    }
    if (typeof f.active === 'boolean') {
      params.push(f.active);
      where.push(`active = $${params.length}`);
    }
    const sortColumn = SORTABLE[f.sort] || 'id';
    const direction = f.order === 'desc' ? 'DESC' : 'ASC';
    const sql = `SELECT ${COLUMNS} FROM employees
                 ${where.length ? 'WHERE ' + where.join(' AND ') : ''}
                 ORDER BY ${sortColumn} ${direction}, id ASC`;
    const { rows } = await this.pool.query(sql, params);
    return rows.map(toEmployee);
  }

  async findById(id) {
    const { rows } = await this.pool.query(`SELECT ${COLUMNS} FROM employees WHERE id = $1`, [id]);
    return rows[0] ? toEmployee(rows[0]) : null;
  }

  async create(data) {
    const fields = Object.keys(FIELD_TO_COLUMN).filter((f) => data[f] !== undefined);
    const columns = fields.map((f) => FIELD_TO_COLUMN[f]);
    const placeholders = fields.map((_, i) => `$${i + 1}`);
    const { rows } = await this.pool.query(
      `INSERT INTO employees (${columns.join(', ')}) VALUES (${placeholders.join(', ')})
       RETURNING ${COLUMNS}`,
      fields.map((f) => data[f]),
    );
    return toEmployee(rows[0]);
  }

  /** Updates only the fields present in `data` (works for PUT and PATCH). */
  async update(id, data) {
    const fields = Object.keys(FIELD_TO_COLUMN).filter((f) => data[f] !== undefined);
    if (fields.length === 0) return this.findById(id);
    const sets = fields.map((f, i) => `${FIELD_TO_COLUMN[f]} = $${i + 1}`);
    const { rows } = await this.pool.query(
      `UPDATE employees SET ${sets.join(', ')} WHERE id = $${fields.length + 1} RETURNING ${COLUMNS}`,
      [...fields.map((f) => data[f]), id],
    );
    return rows[0] ? toEmployee(rows[0]) : null;
  }

  async delete(id) {
    const { rowCount } = await this.pool.query('DELETE FROM employees WHERE id = $1', [id]);
    return rowCount === 1;
  }

  /** Small summary for the dashboard cards. */
  async stats() {
    const { rows } = await this.pool.query(`
      SELECT COUNT(*) AS total,
             SUM(CASE WHEN active THEN 1 ELSE 0 END) AS active,
             COALESCE(SUM(CASE WHEN active THEN salary ELSE 0 END), 0) AS payroll,
             COUNT(DISTINCT department) AS departments
      FROM employees`);
    const r = rows[0];
    return {
      total: Number(r.total),
      active: Number(r.active),
      payroll: Number(r.payroll),
      departments: Number(r.departments),
    };
  }
}

module.exports = { EmployeeRepository, FIELD_TO_COLUMN };
