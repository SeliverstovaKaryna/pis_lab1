from html import escape


UI_ROUTES = {
    "",
    "/",
    "/auth/register",
    "/auth/login",
    "/exercises",
    "/activity-entries",
    "/activity-summary",
}


def wants_html(environ):
    accept = environ.get("HTTP_ACCEPT", "")
    return "text/html" in accept or "application/xhtml+xml" in accept


def is_ui_route(route):
    return route in UI_ROUTES


def ui_page(route, today):
    initial_view = {
        "/auth/register": "auth",
        "/auth/login": "auth",
        "/exercises": "exercises",
        "/activity-entries": "entries",
        "/activity-summary": "summary",
    }.get(route, "entries")

    html = HTML_TEMPLATE.format(
        initial_view=escape(initial_view),
        today=escape(today.isoformat()),
    )
    return 200, html, [("Content-Type", "text/html; charset=utf-8")]


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sports Activity Control</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f5f7fb;
      --panel: #ffffff;
      --text: #172033;
      --muted: #667085;
      --line: #d9e0ea;
      --primary: #146c63;
      --primary-dark: #0e514b;
      --danger: #b42318;
      --accent: #245bdb;
      --soft: #eef6f4;
      --shadow: 0 18px 50px rgba(23, 32, 51, 0.10);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, Arial, sans-serif;
      letter-spacing: 0;
    }}
    header {{
      background: #10233f;
      color: #fff;
      padding: 22px 32px;
    }}
    .topbar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 24px;
      max-width: 1180px;
      margin: 0 auto;
    }}
    h1 {{
      margin: 0;
      font-size: 24px;
      font-weight: 750;
    }}
    main {{
      max-width: 1180px;
      margin: 24px auto;
      padding: 0 24px 40px;
    }}
    .layout {{
      display: grid;
      grid-template-columns: 320px 1fr;
      gap: 20px;
      align-items: start;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }}
    .panel-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 18px 20px;
      border-bottom: 1px solid var(--line);
    }}
    h2 {{
      margin: 0;
      font-size: 18px;
      font-weight: 750;
    }}
    .panel-body {{ padding: 20px; }}
    .stack {{ display: grid; gap: 14px; }}
    .tabs {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
      margin-bottom: 16px;
    }}
    .nav {{
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    button, input, select, textarea {{
      font: inherit;
      letter-spacing: 0;
    }}
    button {{
      min-height: 38px;
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 8px 13px;
      cursor: pointer;
      font-weight: 700;
      background: var(--primary);
      color: #fff;
    }}
    button:hover {{ background: var(--primary-dark); }}
    button.secondary {{
      background: #fff;
      color: var(--text);
      border-color: var(--line);
    }}
    button.secondary:hover {{ background: #f7f9fc; }}
    button.danger {{
      background: #fff;
      color: var(--danger);
      border-color: #f0b8b3;
    }}
    button.danger:hover {{ background: #fff4f2; }}
    button.active {{
      background: var(--soft);
      color: var(--primary-dark);
      border-color: #9bd3ca;
    }}
    label {{
      display: grid;
      gap: 6px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }}
    input, select, textarea {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px 11px;
      background: #fff;
      color: var(--text);
    }}
    textarea {{
      min-height: 78px;
      resize: vertical;
    }}
    .row {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }}
    .status {{
      min-height: 20px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 650;
    }}
    .status.error {{ color: var(--danger); }}
    .status.ok {{ color: var(--primary-dark); }}
    .toolbar {{
      display: flex;
      gap: 10px;
      align-items: end;
      flex-wrap: wrap;
    }}
    .toolbar label {{ min-width: 160px; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      min-width: 680px;
    }}
    th, td {{
      text-align: left;
      padding: 12px 10px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0;
    }}
    .empty {{
      padding: 26px;
      text-align: center;
      color: var(--muted);
      border: 1px dashed var(--line);
      border-radius: 8px;
      background: #fbfcfe;
    }}
    .metric-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }}
    .metric {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      background: #fbfcfe;
    }}
    .metric strong {{
      display: block;
      font-size: 24px;
      color: var(--accent);
      margin-top: 4px;
    }}
    .hidden {{ display: none !important; }}
    .pill {{
      display: inline-flex;
      align-items: center;
      min-height: 28px;
      padding: 4px 9px;
      border-radius: 999px;
      background: var(--soft);
      color: var(--primary-dark);
      font-weight: 750;
      font-size: 12px;
    }}
    @media (max-width: 900px) {{
      .layout {{ grid-template-columns: 1fr; }}
      .topbar {{ align-items: flex-start; flex-direction: column; }}
      main {{ padding: 0 14px 28px; }}
      header {{ padding: 20px 18px; }}
      .metric-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body data-initial-view="{initial_view}" data-today="{today}">
  <header>
    <div class="topbar">
      <h1>Sports Activity Control</h1>
      <div class="nav">
        <button class="secondary" data-view-button="entries">Entries</button>
        <button class="secondary" data-view-button="exercises">Exercises</button>
        <button class="secondary" data-view-button="summary">Summary</button>
      </div>
    </div>
  </header>
  <main>
    <div class="layout">
      <section class="panel">
        <div class="panel-header">
          <h2>Account</h2>
          <span class="pill" id="sessionState">Signed out</span>
        </div>
        <div class="panel-body">
          <div class="tabs">
            <button class="active" id="showLogin" type="button">Login</button>
            <button class="secondary" id="showRegister" type="button">Register</button>
          </div>
          <form id="loginForm" class="stack">
            <label>Login
              <input name="login" autocomplete="username" required>
            </label>
            <label>Password
              <input name="password" type="password" autocomplete="current-password" required>
            </label>
            <button type="submit">Login</button>
          </form>
          <form id="registerForm" class="stack hidden">
            <label>Login
              <input name="login" autocomplete="username" required>
            </label>
            <label>Password
              <input name="password" type="password" autocomplete="new-password" required>
            </label>
            <button type="submit">Create account</button>
          </form>
          <div class="status" id="authStatus"></div>
          <button class="secondary hidden" id="clearSession" type="button">Clear local session</button>
        </div>
      </section>

      <section class="stack">
        <section class="panel" id="entriesView">
          <div class="panel-header">
            <h2>Activity Entries</h2>
            <button class="secondary" id="refreshEntries" type="button">Refresh</button>
          </div>
          <div class="panel-body stack">
            <form id="entryForm" class="stack">
              <div class="row">
                <label>Exercise
                  <select name="exercise_id" required></select>
                </label>
                <label>Duration minutes
                  <input name="duration_minutes" type="number" min="1" max="1440" required>
                </label>
              </div>
              <label>Performed date
                <input name="performed_date" type="date" required>
              </label>
              <label>Notes
                <textarea name="notes" maxlength="1000"></textarea>
              </label>
              <div class="toolbar">
                <button type="submit" id="saveEntry">Add entry</button>
                <button class="secondary hidden" type="button" id="cancelEdit">Cancel edit</button>
              </div>
            </form>
            <div class="toolbar">
              <label>Date from
                <input id="filterFrom" type="date">
              </label>
              <label>Date to
                <input id="filterTo" type="date">
              </label>
              <label>Exercise name
                <input id="filterExercise" placeholder="run">
              </label>
              <button class="secondary" id="applyFilters" type="button">Apply</button>
            </div>
            <div class="status" id="entryStatus"></div>
            <div id="entriesEmpty" class="empty hidden">No activity entries.</div>
            <div class="table-wrap">
              <table id="entriesTable">
                <thead>
                  <tr>
                    <th>Exercise</th>
                    <th>Minutes</th>
                    <th>Calories</th>
                    <th>Date</th>
                    <th>Notes</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </section>

        <section class="panel hidden" id="exercisesView">
          <div class="panel-header">
            <h2>Exercise Catalog</h2>
            <button class="secondary" id="refreshExercises" type="button">Refresh</button>
          </div>
          <div class="panel-body">
            <div class="status" id="exerciseStatus"></div>
            <div class="table-wrap">
              <table id="exercisesTable">
                <thead>
                  <tr><th>ID</th><th>Name</th><th>Calories</th></tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </section>

        <section class="panel hidden" id="summaryView">
          <div class="panel-header">
            <h2>Activity Summary</h2>
            <button class="secondary" id="refreshSummary" type="button">Refresh</button>
          </div>
          <div class="panel-body stack">
            <div class="toolbar">
              <label>Period
                <select id="summaryPeriod">
                  <option value="day">Day</option>
                  <option value="week">Week</option>
                  <option value="month">Month</option>
                  <option value="year">Year</option>
                </select>
              </label>
              <label>Date
                <input id="summaryDate" type="date">
              </label>
              <label>Exercise name
                <input id="summaryExercise" placeholder="run">
              </label>
            </div>
            <div class="metric-grid">
              <div class="metric">Total minutes<strong id="summaryTotal">0</strong></div>
              <div class="metric">Calories burned<strong id="summaryCalories">0</strong></div>
              <div class="metric">Date from<strong id="summaryFrom">-</strong></div>
              <div class="metric">Date to<strong id="summaryTo">-</strong></div>
            </div>
            <div class="status" id="summaryStatus"></div>
            <div id="summaryEmpty" class="empty hidden">No summary items.</div>
            <div class="table-wrap">
              <table id="summaryTable">
                <thead>
                  <tr><th>Exercise</th><th>Total minutes</th><th>Calories</th></tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </section>
      </section>
    </div>
  </main>
  <script>
    const apiBase = '/api/v1';
    const state = {{
      token: localStorage.getItem('sportsActivityToken') || '',
      user: JSON.parse(localStorage.getItem('sportsActivityUser') || 'null'),
      exercises: [],
      entries: [],
      editingId: null
    }};

    const el = (id) => document.getElementById(id);
    const today = document.body.dataset.today;

    el('summaryDate').value = today;
    document.querySelector('[name="performed_date"]').value = today;

    function authHeaders() {{
      return state.token ? {{ Authorization: `Bearer ${{state.token}}` }} : {{}};
    }}

    async function api(path, options = {{}}) {{
      const headers = {{
        Accept: 'application/json',
        ...(options.body ? {{ 'Content-Type': 'application/json' }} : {{}}),
        ...authHeaders(),
        ...(options.headers || {{}})
      }};
      const response = await fetch(apiBase + path, {{ ...options, headers }});
      const text = await response.text();
      const body = text ? JSON.parse(text) : null;
      if (!response.ok) {{
        const message = body?.error?.message || `Request failed with ${{response.status}}`;
        const error = new Error(message);
        error.body = body;
        throw error;
      }}
      return body;
    }}

    function setStatus(id, message, type = '') {{
      const target = el(id);
      target.textContent = message;
      target.className = `status ${{type}}`;
    }}

    function setView(view) {{
      for (const name of ['entries', 'exercises', 'summary']) {{
        el(`${{name}}View`).classList.toggle('hidden', name !== view);
        document.querySelector(`[data-view-button="${{name}}"]`).classList.toggle('active', name === view);
      }}
      if (view === 'exercises') loadExercises();
      if (view === 'entries') loadEntries();
      if (view === 'summary') loadSummary();
    }}

    function updateSession() {{
      const signedIn = Boolean(state.token);
      el('sessionState').textContent = signedIn ? state.user?.login || 'Signed in' : 'Signed out';
      el('clearSession').classList.toggle('hidden', !signedIn);
    }}

    function requireSession(statusId) {{
      if (state.token) return true;
      setStatus(statusId, 'Login or create an account first.', 'error');
      return false;
    }}

    async function loadExercises() {{
      if (!requireSession('exerciseStatus')) return;
      try {{
        state.exercises = await api('/exercises');
        fillExerciseSelect();
        renderExercises();
        setStatus('exerciseStatus', `${{state.exercises.length}} exercises loaded.`, 'ok');
      }} catch (error) {{
        setStatus('exerciseStatus', error.message, 'error');
      }}
    }}

    function fillExerciseSelect() {{
      const select = document.querySelector('[name="exercise_id"]');
      select.innerHTML = state.exercises
        .map((exercise) => `<option value="${{exercise.id}}">${{exercise.name}} · ${{exercise.calories_per_minute}} kcal/min</option>`)
        .join('');
    }}

    function renderExercises() {{
      const rows = state.exercises
        .map((exercise) => `<tr><td>${{exercise.id}}</td><td>${{exercise.name}}</td><td>${{exercise.calories_per_minute}} kcal/min</td></tr>`)
        .join('');
      document.querySelector('#exercisesTable tbody').innerHTML = rows;
    }}

    function entryQuery() {{
      const params = new URLSearchParams();
      if (el('filterFrom').value) params.set('date_from', el('filterFrom').value);
      if (el('filterTo').value) params.set('date_to', el('filterTo').value);
      if (el('filterExercise').value) params.set('exercise_name', el('filterExercise').value);
      const query = params.toString();
      return query ? `?${{query}}` : '';
    }}

    async function loadEntries() {{
      if (!requireSession('entryStatus')) return;
      try {{
        if (!state.exercises.length) {{
          state.exercises = await api('/exercises');
          fillExerciseSelect();
        }}
        state.entries = await api('/activity-entries' + entryQuery());
        renderEntries();
        setStatus('entryStatus', `${{state.entries.length}} entries loaded.`, 'ok');
      }} catch (error) {{
        setStatus('entryStatus', error.message, 'error');
      }}
    }}

    function renderEntries() {{
      el('entriesEmpty').classList.toggle('hidden', state.entries.length > 0);
      const rows = state.entries.map((entry) => `
        <tr>
          <td>${{entry.exercise.name}}</td>
          <td>${{entry.duration_minutes}}</td>
          <td>${{entry.calories_burned}}</td>
          <td>${{entry.performed_date}}</td>
          <td>${{entry.notes || ''}}</td>
          <td>
            <button class="secondary" data-edit="${{entry.id}}" type="button">Edit</button>
            <button class="danger" data-delete="${{entry.id}}" type="button">Delete</button>
          </td>
        </tr>
      `).join('');
      document.querySelector('#entriesTable tbody').innerHTML = rows;
    }}

    async function loadSummary() {{
      if (!requireSession('summaryStatus')) return;
      const params = new URLSearchParams();
      params.set('period', el('summaryPeriod').value);
      params.set('date', el('summaryDate').value || today);
      if (el('summaryExercise').value) params.set('exercise_name', el('summaryExercise').value);
      try {{
        const summary = await api('/activity-summary?' + params.toString());
        el('summaryTotal').textContent = summary.total_minutes;
        el('summaryCalories').textContent = summary.total_calories;
        el('summaryFrom').textContent = summary.date_from;
        el('summaryTo').textContent = summary.date_to;
        el('summaryEmpty').classList.toggle('hidden', summary.items.length > 0);
        document.querySelector('#summaryTable tbody').innerHTML = summary.items
          .map((item) => `<tr><td>${{item.exercise.name}}</td><td>${{item.total_minutes}}</td><td>${{item.total_calories}}</td></tr>`)
          .join('');
        setStatus('summaryStatus', `${{summary.items.length}} summary items loaded.`, 'ok');
      }} catch (error) {{
        setStatus('summaryStatus', error.message, 'error');
      }}
    }}

    async function submitAuth(path, form, statusText) {{
      const data = Object.fromEntries(new FormData(form).entries());
      try {{
        if (path === '/auth/register') {{
          await api(path, {{ method: 'POST', body: JSON.stringify(data) }});
        }}
        const login = await api('/auth/login', {{ method: 'POST', body: JSON.stringify(data) }});
        state.token = login.access_token;
        localStorage.setItem('sportsActivityToken', state.token);
        state.user = {{ login: data.login }};
        localStorage.setItem('sportsActivityUser', JSON.stringify(state.user));
        updateSession();
        setStatus('authStatus', statusText, 'ok');
        await loadEntries();
      }} catch (error) {{
        setStatus('authStatus', error.message, 'error');
      }}
    }}

    function entryPayload() {{
      const form = el('entryForm');
      const data = Object.fromEntries(new FormData(form).entries());
      return {{
        exercise_id: data.exercise_id,
        duration_minutes: Number(data.duration_minutes),
        performed_date: data.performed_date,
        notes: data.notes
      }};
    }}

    el('loginForm').addEventListener('submit', (event) => {{
      event.preventDefault();
      submitAuth('/auth/login', event.currentTarget, 'Logged in.');
    }});

    el('registerForm').addEventListener('submit', (event) => {{
      event.preventDefault();
      submitAuth('/auth/register', event.currentTarget, 'Account created.');
    }});

    el('entryForm').addEventListener('submit', async (event) => {{
      event.preventDefault();
      if (!requireSession('entryStatus')) return;
      try {{
        const payload = entryPayload();
        const path = state.editingId ? `/activity-entries/${{state.editingId}}` : '/activity-entries';
        const method = state.editingId ? 'PUT' : 'POST';
        await api(path, {{ method, body: JSON.stringify(payload) }});
        event.currentTarget.reset();
        document.querySelector('[name="performed_date"]').value = today;
        state.editingId = null;
        el('saveEntry').textContent = 'Add entry';
        el('cancelEdit').classList.add('hidden');
        await loadEntries();
      }} catch (error) {{
        setStatus('entryStatus', error.message, 'error');
      }}
    }});

    document.querySelector('#entriesTable tbody').addEventListener('click', async (event) => {{
      const editId = event.target.dataset.edit;
      const deleteId = event.target.dataset.delete;
      if (editId) {{
        const entry = state.entries.find((item) => item.id === editId);
        document.querySelector('[name="exercise_id"]').value = entry.exercise.id;
        document.querySelector('[name="duration_minutes"]').value = entry.duration_minutes;
        document.querySelector('[name="performed_date"]').value = entry.performed_date;
        document.querySelector('[name="notes"]').value = entry.notes || '';
        state.editingId = entry.id;
        el('saveEntry').textContent = 'Save changes';
        el('cancelEdit').classList.remove('hidden');
      }}
      if (deleteId) {{
        try {{
          await api(`/activity-entries/${{deleteId}}`, {{ method: 'DELETE' }});
          await loadEntries();
        }} catch (error) {{
          setStatus('entryStatus', error.message, 'error');
        }}
      }}
    }});

    el('cancelEdit').addEventListener('click', () => {{
      el('entryForm').reset();
      document.querySelector('[name="performed_date"]').value = today;
      state.editingId = null;
      el('saveEntry').textContent = 'Add entry';
      el('cancelEdit').classList.add('hidden');
    }});

    el('clearSession').addEventListener('click', () => {{
      state.token = '';
      state.user = null;
      localStorage.removeItem('sportsActivityToken');
      localStorage.removeItem('sportsActivityUser');
      updateSession();
      setStatus('authStatus', 'Local session cleared.', 'ok');
    }});

    el('showLogin').addEventListener('click', () => {{
      el('loginForm').classList.remove('hidden');
      el('registerForm').classList.add('hidden');
      el('showLogin').className = 'active';
      el('showRegister').className = 'secondary';
    }});

    el('showRegister').addEventListener('click', () => {{
      el('registerForm').classList.remove('hidden');
      el('loginForm').classList.add('hidden');
      el('showRegister').className = 'active';
      el('showLogin').className = 'secondary';
    }});

    document.querySelectorAll('[data-view-button]').forEach((button) => {{
      button.addEventListener('click', () => setView(button.dataset.viewButton));
    }});
    el('refreshEntries').addEventListener('click', loadEntries);
    el('refreshExercises').addEventListener('click', loadExercises);
    el('refreshSummary').addEventListener('click', loadSummary);
    el('applyFilters').addEventListener('click', loadEntries);
    el('summaryPeriod').addEventListener('change', loadSummary);
    el('summaryDate').addEventListener('change', loadSummary);
    el('summaryExercise').addEventListener('input', () => clearTimeout(window.summaryTimer));
    el('summaryExercise').addEventListener('input', () => window.summaryTimer = setTimeout(loadSummary, 300));

    updateSession();
    setView(document.body.dataset.initialView);
  </script>
</body>
</html>
"""
