// Frontend for /items (bank employees): list, search, create, edit, delete.
const API = '/items';
const $ = (id) => document.getElementById(id);

const state = { sort: 'id', order: 'asc', editingId: null };
const money = new Intl.NumberFormat('ru-RU', { minimumFractionDigits: 0, maximumFractionDigits: 2 });

// ---------------------------------------------------------------- API helper
async function api(method, url, body) {
  const res = await fetch(url, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data.error || `HTTP ${res.status}`);
    err.details = data.details || [];
    err.status = res.status;
    throw err;
  }
  return data;
}

// ---------------------------------------------------------------- rendering
function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
}

function rowHtml(e) {
  return `<tr data-id="${e.id}">
    <td>${e.id}</td>
    <td>${escapeHtml(e.firstName)} ${escapeHtml(e.lastName)}<span class="sub">${escapeHtml(e.email)}</span></td>
    <td>${escapeHtml(e.position)}</td>
    <td>${escapeHtml(e.department)}</td>
    <td>${escapeHtml(e.branchCode)}</td>
    <td class="num">${money.format(e.salary)}</td>
    <td>${e.hireDate}</td>
    <td><button class="badge ${e.active ? 'on' : 'off'}" data-act="toggle"
         title="Click to ${e.active ? 'deactivate' : 'activate'} (PATCH)">${e.active ? 'Active' : 'Inactive'}</button></td>
    <td><div class="actions">
      <button class="btn small" data-act="edit">Edit</button>
      <button class="btn small danger" data-act="delete">Delete</button>
    </div></td>
  </tr>`;
}

async function loadEmployees(flashId) {
  const params = new URLSearchParams({ sort: state.sort, order: state.order });
  if ($('search').value.trim()) params.set('search', $('search').value.trim());
  if ($('department').value) params.set('department', $('department').value);
  if ($('active').value) params.set('active', $('active').value);

  try {
    const list = await api('GET', `${API}?${params}`);
    $('rows').innerHTML = list.map(rowHtml).join('');
    $('empty').hidden = list.length > 0;
    if (flashId) document.querySelector(`tr[data-id="${flashId}"]`)?.classList.add('flash');
  } catch (err) {
    toast(err.message, true);
  }
  loadStats();
}

async function loadStats() {
  try {
    const s = await api('GET', `${API}/stats`);
    $('statTotal').textContent = s.total;
    $('statActive').textContent = s.active;
    $('statDepts').textContent = s.departments;
    $('statPayroll').textContent = `${money.format(s.payroll)} ₸`;
  } catch { /* cards just stay empty */ }
}

async function loadDepartments() {
  const all = await api('GET', API).catch(() => []);
  const current = $('department').value;
  const names = [...new Set(all.map((e) => e.department))].sort();
  $('department').innerHTML = '<option value="">All departments</option>'
    + names.map((d) => `<option ${d === current ? 'selected' : ''}>${escapeHtml(d)}</option>`).join('');
}

function markSortedHeader() {
  document.querySelectorAll('th[data-sort]').forEach((th) => {
    th.classList.toggle('sorted', th.dataset.sort === state.sort);
    th.classList.toggle('desc', th.dataset.sort === state.sort && state.order === 'desc');
  });
}

let toastTimer;
function toast(message, isError = false) {
  const t = $('toast');
  t.textContent = message;
  t.className = `show${isError ? ' error' : ''}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.className = ''; }, 2800);
}

// ---------------------------------------------------------------- form
function openForm(employee) {
  const form = $('form');
  form.reset();
  $('formErrors').hidden = true;
  state.editingId = employee ? employee.id : null;
  $('formTitle').textContent = employee ? `Edit employee #${employee.id}` : 'Hire employee';
  if (employee) {
    for (const [key, value] of Object.entries(employee)) {
      const input = form.elements[key];
      if (!input) continue;
      if (input.type === 'checkbox') input.checked = value;
      else input.value = value;
    }
  } else {
    form.elements.hireDate.value = new Date().toISOString().slice(0, 10);
  }
  $('dialog').showModal();
  form.elements.firstName.focus();
}

function readForm() {
  const f = $('form').elements;
  const data = {
    firstName: f.firstName.value,
    lastName: f.lastName.value,
    email: f.email.value,
    position: f.position.value,
    department: f.department.value,
    branchCode: f.branchCode.value.toUpperCase(),
    salary: f.salary.value === '' ? undefined : Number(f.salary.value),
    active: f.active.checked,
  };
  if (f.hireDate.value) data.hireDate = f.hireDate.value;
  return data;
}

function showErrors(messages) {
  $('formErrors').innerHTML = messages.map((m) => `<li>${escapeHtml(m)}</li>`).join('');
  $('formErrors').hidden = false;
}

$('form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const data = readForm();
  try {
    const saved = state.editingId
      ? await api('PUT', `${API}/${state.editingId}`, data)
      : await api('POST', API, data);
    $('dialog').close();
    toast(state.editingId ? `Employee #${saved.id} updated` : `Employee #${saved.id} hired`);
    await loadDepartments();
    loadEmployees(saved.id);
  } catch (err) {
    showErrors(err.details.length ? err.details : [err.message]);
  }
});

$('cancelBtn').addEventListener('click', () => $('dialog').close());
$('addBtn').addEventListener('click', () => openForm(null));

// ---------------------------------------------------------------- table actions
$('rows').addEventListener('click', async (ev) => {
  const button = ev.target.closest('button[data-act]');
  if (!button) return;
  const id = Number(button.closest('tr').dataset.id);
  try {
    if (button.dataset.act === 'edit') {
      openForm(await api('GET', `${API}/${id}`));
    } else if (button.dataset.act === 'toggle') {
      const active = button.classList.contains('off');
      await api('PATCH', `${API}/${id}`, { active });
      toast(`Employee #${id} ${active ? 'activated' : 'deactivated'}`);
      loadEmployees(id);
    } else if (button.dataset.act === 'delete') {
      const name = button.closest('tr').children[1].firstChild.textContent.trim();
      if (!confirm(`Delete employee #${id} (${name})? This cannot be undone.`)) return;
      await api('DELETE', `${API}/${id}`);
      toast(`Employee #${id} deleted`);
      await loadDepartments();
      loadEmployees();
    }
  } catch (err) {
    toast(err.message, true);
    if (err.status === 404) loadEmployees();
  }
});

$('findForm').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const id = $('findId').value;
  if (!id) return;
  try {
    openForm(await api('GET', `${API}/${id}`));
  } catch (err) {
    toast(err.message, true);
  }
});

document.querySelectorAll('th[data-sort]').forEach((th) => th.addEventListener('click', () => {
  if (state.sort === th.dataset.sort) state.order = state.order === 'asc' ? 'desc' : 'asc';
  else { state.sort = th.dataset.sort; state.order = 'asc'; }
  markSortedHeader();
  loadEmployees();
}));

let searchTimer;
$('search').addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadEmployees(), 250);
});
$('department').addEventListener('change', () => loadEmployees());
$('active').addEventListener('change', () => loadEmployees());

markSortedHeader();
loadDepartments();
loadEmployees();
