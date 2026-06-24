/* =============================================
   dashboard.js  –  Teacher Dashboard
   ============================================= */

const API = '';
let token     = localStorage.getItem('teacher_token') || '';
let students  = [];
let schoolId  = 1;   // default; set after login

// ── Init ─────────────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
  if (!token) {
    showTeacherLogin();
    return;
  }
  initDashboard();
});

function showTeacherLogin() {
  document.querySelector('.sidebar').style.display = 'none';
  document.querySelector('.dash-main').innerHTML = `
    <div style="max-width:400px;margin:80px auto">
      <div style="background:#fff;border-radius:14px;padding:36px;box-shadow:0 4px 24px rgba(0,0,0,.1)">
        <h2 style="margin-bottom:20px">Teacher Login</h2>
        <input class="field" id="t-email" placeholder="Email" type="email"/>
        <input class="field" id="t-pass"  placeholder="Password" type="password"/>
        <button class="btn-primary" style="width:100%" onclick="teacherLogin()">Login</button>
        <div id="t-msg" style="margin-top:12px;color:#ef4444;font-size:.9rem"></div>
      </div>
    </div>`;
}

async function teacherLogin() {
  const email = document.getElementById('t-email').value;
  const pass  = document.getElementById('t-pass').value;

  try {
    const res  = await fetch(`${API}/api/auth/teacher/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password: pass }),
    });
    const data = await res.json();

    if (res.ok) {
      token = data.token;
      localStorage.setItem('teacher_token', token);
      location.reload();
    } else {
      document.getElementById('t-msg').textContent = data.error || 'Login failed';
    }
  } catch (e) {
    document.getElementById('t-msg').textContent = 'Server error';
  }
}

function teacherLogout() {
  localStorage.removeItem('teacher_token');
  token = '';
  location.reload();
}

// ── Dashboard Init ───────────────────────────
async function initDashboard() {
  setupTabs();
  await loadStudents();
  await loadOverview();
  populateStudentDropdowns();
}

function setupTabs() {
  document.querySelectorAll('.s-link').forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      const tab = link.dataset.tab;
      document.querySelectorAll('.s-link').forEach(l => l.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(t => t.classList.add('hidden'));
      link.classList.add('active');
      document.getElementById(`tab-${tab}`).classList.remove('hidden');

      if (tab === 'attendance') loadAttendanceForm();
      if (tab === 'marks')      loadMarksTable();
      if (tab === 'homework')   loadHomeworkTable();
      if (tab === 'announcements') loadAnnouncements();
    });
  });
}

// ── Students ─────────────────────────────────
async function loadStudents() {
  try {
    const res = await fetch(`${API}/api/student/`, {
      headers: { 'Authorization': `Bearer ${token}` },
    });
    students = await res.json();
    renderStudentsTable();
    document.getElementById('stat-students').textContent = students.length;
  } catch (e) {
    students = [];
  }
}

function renderStudentsTable() {
  const tbody = document.getElementById('students-tbody');
  if (!students.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#94a3b8">No students yet</td></tr>';
    return;
  }
  tbody.innerHTML = students.map(s => `
    <tr>
      <td>${s.student_id}</td>
      <td><strong>${s.name}</strong></td>
      <td>${s.class_name || '—'}</td>
      <td>${s.section   || '—'}</td>
      <td>${s.roll_number || '—'}</td>
      <td>
        <button class="badge badge-blue" onclick="viewStudent(${s.id})">View</button>
      </td>
    </tr>`).join('');
}

async function addStudent() {
  const body = {
    student_id:  document.getElementById('s-id').value,
    name:        document.getElementById('s-name').value,
    class_name:  document.getElementById('s-class').value,
    section:     document.getElementById('s-section').value,
    roll_number: document.getElementById('s-roll').value,
    school_id:   schoolId,
  };

  // Register parent phone and link
  const phone = document.getElementById('s-phone').value;
  if (phone) {
    try {
      const pRes = await fetch(`${API}/api/parent/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone, name: 'Parent of ' + body.name }),
      });
      const pData = await pRes.json();
      if (pData.parent) body.parent_id = pData.parent.id;
    } catch (e) {}
  }

  try {
    const res = await fetch(`${API}/api/student/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(body),
    });
    if (res.ok) {
      closeModal('add-student-modal');
      await loadStudents();
      populateStudentDropdowns();
    }
  } catch (e) { alert('Error adding student'); }
}

function populateStudentDropdowns() {
  ['m-student', 'hw-student'].forEach(id => {
    const sel = document.getElementById(id);
    if (!sel) return;
    sel.innerHTML = '<option value="">Select Student</option>' +
      students.map(s => `<option value="${s.id}">${s.name} (${s.class_name || '?'})</option>`).join('');
  });
}

// ── Overview ─────────────────────────────────
async function loadOverview() {
  // Attendance average
  let totalPct = 0, count = 0;
  for (const s of students.slice(0, 10)) {
    try {
      const r = await fetch(`${API}/api/student/${s.id}/attendance`,
        { headers: { 'Authorization': `Bearer ${token}` } });
      const d = await r.json();
      totalPct += d.percentage || 0;
      count++;
    } catch (e) {}
  }
  document.getElementById('stat-attendance').textContent =
    count ? Math.round(totalPct / count) + '%' : '—%';

  // Recent voice logs (placeholder)
  const tbody = document.getElementById('recent-tbody');
  tbody.innerHTML = `
    <tr>
      <td style="color:#94a3b8" colspan="5">
        Voice interaction logs will appear here after parents use the system.
      </td>
    </tr>`;
  document.getElementById('stat-queries').textContent = '0';
}

// ── Attendance ───────────────────────────────
function loadAttendanceForm() {
  const date = document.getElementById('att-date').value || new Date().toISOString().slice(0,10);
  document.getElementById('att-date').value = date;

  const area = document.getElementById('attendance-form-area');
  if (!students.length) {
    area.innerHTML = '<p style="color:#94a3b8;padding:20px">No students found.</p>';
    return;
  }
  area.innerHTML = `
    <div style="background:#fff;border-radius:14px;padding:24px;box-shadow:0 4px 24px rgba(0,0,0,.08)">
      ${students.map(s => `
        <div class="att-row">
          <span>${s.name} <small style="color:#94a3b8">(${s.roll_number || s.student_id})</small></span>
          <label><input type="radio" name="att_${s.id}" value="present" checked/> ✅ Present</label>
          <label><input type="radio" name="att_${s.id}" value="absent"/>  ❌ Absent</label>
          <label><input type="radio" name="att_${s.id}" value="late"/>    ⏰ Late</label>
        </div>`).join('')}
    </div>`;
}

async function submitAttendance() {
  const date = document.getElementById('att-date').value;
  if (!date) { alert('Select a date'); return; }

  const promises = students.map(s => {
    const radio  = document.querySelector(`input[name="att_${s.id}"]:checked`);
    const status = radio ? radio.value : 'present';
    return fetch(`${API}/api/student/${s.id}/attendance`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify({ date, status }),
    });
  });

  await Promise.all(promises);
  alert('✅ Attendance saved for ' + date);
}

// ── Marks ────────────────────────────────────
async function loadMarksTable() {
  const tbody = document.getElementById('marks-tbody');
  tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#94a3b8">Loading…</td></tr>';

  const rows = [];
  for (const s of students.slice(0, 20)) {
    try {
      const r = await fetch(`${API}/api/student/${s.id}/marks`,
        { headers: { 'Authorization': `Bearer ${token}` } });
      const marks = await r.json();
      marks.forEach(m => rows.push({ ...m, studentName: s.name }));
    } catch (e) {}
  }

  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#94a3b8">No marks entered yet</td></tr>';
    return;
  }
  tbody.innerHTML = rows.map(m => `
    <tr>
      <td>${m.studentName}</td>
      <td>${m.subject}</td>
      <td><span class="badge badge-blue">${m.exam_type}</span></td>
      <td><strong>${m.marks}</strong></td>
      <td>${m.max_marks}</td>
      <td>${m.exam_date || '—'}</td>
    </tr>`).join('');
}

async function addMarks() {
  const body = {
    subject:   document.getElementById('m-subject').value,
    exam_type: document.getElementById('m-type').value,
    marks:     parseFloat(document.getElementById('m-marks').value),
    max_marks: parseFloat(document.getElementById('m-max').value),
    exam_date: document.getElementById('m-date').value,
  };
  const sid = document.getElementById('m-student').value;
  if (!sid || !body.subject || isNaN(body.marks)) {
    alert('Fill all required fields'); return;
  }

  await fetch(`${API}/api/student/${sid}/marks`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  closeModal('add-marks-modal');
  loadMarksTable();
}

// ── Homework ──────────────────────────────────
async function loadHomeworkTable() {
  const tbody = document.getElementById('hw-tbody');
  tbody.innerHTML = '';
  let hwCount = 0;

  for (const s of students.slice(0, 20)) {
    try {
      const r = await fetch(`${API}/api/student/${s.id}/homework`,
        { headers: { 'Authorization': `Bearer ${token}` } });
      const hws = await r.json();
      hwCount += hws.length;
      hws.forEach(h => {
        tbody.innerHTML += `
          <tr>
            <td>${s.name}</td>
            <td>${h.subject}</td>
            <td>${h.description || '—'}</td>
            <td>${h.due_date || '—'}</td>
            <td><span class="badge ${h.is_submitted ? 'badge-green' : 'badge-orange'}">
              ${h.is_submitted ? 'Submitted' : 'Pending'}
            </span></td>
          </tr>`;
      });
    } catch (e) {}
  }

  document.getElementById('stat-hw').textContent = hwCount;
  if (!tbody.innerHTML) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#94a3b8">No homework found</td></tr>';
  }
}

async function addHomework() {
  const body = {
    subject:     document.getElementById('hw-subject').value,
    description: document.getElementById('hw-desc').value,
    due_date:    document.getElementById('hw-due').value,
  };
  const sid = document.getElementById('hw-student').value;
  if (!sid || !body.subject) { alert('Fill all fields'); return; }

  await fetch(`${API}/api/student/${sid}/homework`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  closeModal('add-hw-modal');
  loadHomeworkTable();
}

// ── Announcements ─────────────────────────────
async function loadAnnouncements() {
  const container = document.getElementById('ann-list');
  try {
    const res  = await fetch(`${API}/api/student/announcements/${schoolId}`,
      { headers: { 'Authorization': `Bearer ${token}` } });
    const anns = await res.json();

    if (!anns.length) {
      container.innerHTML = '<p style="color:#94a3b8">No announcements yet.</p>';
      return;
    }
    container.innerHTML = anns.map(a => `
      <div class="ann-card">
        <h4>${a.title}</h4>
        <p>${a.message}</p>
        <small>${new Date(a.created_at).toLocaleString()}</small>
      </div>`).join('');
  } catch (e) {
    container.innerHTML = '<p style="color:#ef4444">Error loading announcements</p>';
  }
}

async function addAnnouncement() {
  const body = {
    school_id: schoolId,
    title:     document.getElementById('ann-title').value,
    message:   document.getElementById('ann-msg').value,
  };
  if (!body.title || !body.message) { alert('Fill all fields'); return; }

  await fetch(`${API}/api/student/announcements`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  closeModal('add-ann-modal');
  loadAnnouncements();
}

// ── Modal Helpers ─────────────────────────────
function openModal(id) {
  document.getElementById(id).classList.remove('hidden');
}
function closeModal(id) {
  document.getElementById(id).classList.add('hidden');
}

// Close modal on overlay click
document.querySelectorAll('.modal-overlay').forEach(overlay => {
  overlay.addEventListener('click', e => {
    if (e.target === overlay) overlay.classList.add('hidden');
  });
});

function viewStudent(sid) {
  alert('Student detail view – connect to a detail page or modal for full profile.');
}
