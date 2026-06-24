/* =============================================
   app.js  –  Parent Voice Interface
   ============================================= */

const API = '';   // same origin; change to 'http://localhost:5000' if needed

// ── State ────────────────────────────────────
let state = {
  parentId:   null,
  token:      null,
  language:   'te',
  phone:      null,
  mediaRec:   null,
  recording:  false,
  audioChunks: [],
};

// ── Language Selection ───────────────────────
document.querySelectorAll('.lang-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.language = btn.dataset.lang;
  });
});

// ── OTP Login ────────────────────────────────
async function requestOTP() {
  const phone = document.getElementById('phone-input').value.trim();
  if (!/^\d{10}$/.test(phone)) {
    showMsg('Enter a valid 10-digit phone number', 'error');
    return;
  }
  state.phone = phone;

  try {
    const res = await fetch(`${API}/api/auth/parent/request-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone, language: state.language }),
    });
    const data = await res.json();

    if (res.ok) {
      document.getElementById('phone-step').classList.add('hidden');
      document.getElementById('otp-step').classList.remove('hidden');
      showMsg(`OTP sent to ${phone}. (Dev OTP: ${data.dev_otp || '------'})`, 'success');
    } else {
      showMsg(data.error || 'Failed to send OTP', 'error');
    }
  } catch (err) {
    showMsg('Server error. Make sure Flask is running.', 'error');
  }
}

async function verifyOTP() {
  const otp = document.getElementById('otp-input').value.trim();
  if (!/^\d{6}$/.test(otp)) {
    showMsg('Enter the 6-digit OTP', 'error');
    return;
  }

  try {
    const res = await fetch(`${API}/api/auth/parent/verify-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone: state.phone, otp }),
    });
    const data = await res.json();

    if (res.ok) {
      state.token    = data.token;
      state.parentId = data.parent.id;
      loadVoiceInterface(data.parent);
    } else {
      showMsg(data.error || 'Invalid OTP', 'error');
    }
  } catch (err) {
    showMsg('Server error', 'error');
  }
}

function goBack() {
  document.getElementById('otp-step').classList.add('hidden');
  document.getElementById('phone-step').classList.remove('hidden');
  document.getElementById('login-msg').classList.add('hidden');
}

function showMsg(text, type) {
  const el = document.getElementById('login-msg');
  el.textContent = text;
  el.className = `msg-box ${type}`;
  el.classList.remove('hidden');
}

// ── Load Voice Interface ─────────────────────
async function loadVoiceInterface(parent) {
  document.getElementById('login-section').classList.add('hidden');
  document.getElementById('voice-section').classList.remove('hidden');

  // Fetch student linked to parent
  try {
    const res = await fetch(`${API}/api/parent/${parent.id}/students`, {
      headers: { 'Authorization': `Bearer ${state.token}` },
    });
    const students = await res.json();
    if (students.length > 0) {
      const s = students[0];
      document.getElementById('student-name').textContent  = s.name;
      document.getElementById('student-class').textContent = `Class ${s.class_name || '—'} | Section ${s.section || '—'}`;
    }
  } catch (e) {
    document.getElementById('student-name').textContent = parent.name + "'s Child";
  }

  speakWelcome();
}

function logout() {
  state = { parentId: null, token: null, language: 'te', phone: null,
            mediaRec: null, recording: false, audioChunks: [] };
  document.getElementById('voice-section').classList.add('hidden');
  document.getElementById('login-section').classList.remove('hidden');
  document.getElementById('phone-input').value = '';
  document.getElementById('otp-input').value   = '';
  document.getElementById('phone-step').classList.remove('hidden');
  document.getElementById('otp-step').classList.add('hidden');
}

// ── Welcome Message ──────────────────────────
function speakWelcome() {
  const msgs = {
    te: 'నమస్కారం! మీ పిల్లల సమాచారం కోసం మైక్ నొక్కండి.',
    hi: 'नमस्ते! अपने बच्चे की जानकारी के लिए माइक दबाएं।',
    ta: 'வணக்கம்! உங்கள் குழந்தையின் தகவலுக்கு மைக்கை அழுத்தவும்.',
    kn: 'ನಮಸ್ಕಾರ! ನಿಮ್ಮ ಮಗುವಿನ ಮಾಹಿತಿಗಾಗಿ ಮೈಕ್ ಒತ್ತಿರಿ.',
    en: 'Welcome! Press the mic to ask about your child.',
  };
  const msg = msgs[state.language] || msgs.en;
  playTTS(msg);
}

// ── Microphone Recording ─────────────────────
async function toggleRecording() {
  if (state.recording) {
    stopRecording();
  } else {
    await startRecording();
  }
}

async function startRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    state.audioChunks = [];
    state.mediaRec = new MediaRecorder(stream, { mimeType: 'audio/webm' });

    state.mediaRec.ondataavailable = e => {
      if (e.data.size > 0) state.audioChunks.push(e.data);
    };

    state.mediaRec.onstop = async () => {
      const blob = new Blob(state.audioChunks, { type: 'audio/webm' });
      await sendAudioToServer(blob);
      stream.getTracks().forEach(t => t.stop());
    };

    state.mediaRec.start();
    state.recording = true;
    setMicActive(true);

  } catch (err) {
    alert('Microphone access denied. Please allow microphone access.');
  }
}

function stopRecording() {
  if (state.mediaRec && state.recording) {
    state.mediaRec.stop();
    state.recording = false;
    setMicActive(false);
  }
}

function setMicActive(active) {
  const btn  = document.getElementById('mic-btn');
  const ring = document.getElementById('pulse-ring');
  const lbl  = document.getElementById('mic-label');

  if (active) {
    btn.classList.add('active');
    ring.classList.remove('hidden');
    lbl.textContent = 'Listening… Tap to Stop';
  } else {
    btn.classList.remove('active');
    ring.classList.add('hidden');
    lbl.textContent = 'Processing…';
    setTimeout(() => { lbl.textContent = 'Tap to Speak'; }, 3000);
  }
}

// ── Send Audio to Flask API ──────────────────
async function sendAudioToServer(blob) {
  setTranscript('🎤 Processing your voice…', '');

  const formData = new FormData();
  formData.append('audio_file', blob, 'recording.webm');
  formData.append('parent_id', state.parentId);
  formData.append('language',  state.language);

  try {
    const res  = await fetch(`${API}/api/voice/process`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${state.token}` },
      body: formData,
    });
    const data = await res.json();

    setTranscript(
      `🗣️ You said: "${data.transcribed_text || '...'}"`,
      data.response_text || 'Sorry, could not process.'
    );

    if (data.audio_base64) {
      playAudioBase64(data.audio_base64);
    }

  } catch (err) {
    setTranscript('', '❌ Server error. Is Flask running?');
  }
}

// ── Quick Action Buttons ─────────────────────
async function quickAsk(intent) {
  const queries = {
    attendance:   { te: 'హాజరు చెప్పు', hi: 'उपस्थिति बताओ',   en: 'Tell attendance' },
    marks:        { te: 'మార్కులు చెప్పు', hi: 'मार्क्स बताओ',   en: 'Tell marks'      },
    homework:     { te: 'హోంవర్క్ చెప్పు', hi: 'होमवर्क बताओ',  en: 'Tell homework'   },
    announcement: { te: 'నోటీస్ చెప్పు',   hi: 'सूचना बताओ',    en: 'Tell notices'    },
  };

  const queryText = (queries[intent] || {})[state.language] || queries[intent]['en'];
  setTranscript(`🗣️ You asked: "${queryText}"`, '⏳ Fetching…');

  // Build synthetic request as text (no audio)
  try {
    const res = await fetch(`${API}/api/voice/quick`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${state.token}`,
      },
      body: JSON.stringify({
        parent_id: state.parentId,
        intent,
        language: state.language,
        query_text: queryText,
      }),
    });
    const data = await res.json();

    setTranscript(`🗣️ "${queryText}"`, data.response_text || '—');

    if (data.audio_base64) playAudioBase64(data.audio_base64);

  } catch (err) {
    setTranscript(`🗣️ "${queryText}"`, '❌ Server error. Is Flask running?');
  }
}

// ── UI Helpers ───────────────────────────────
function setTranscript(you, bot) {
  document.getElementById('you-said').textContent   = you;
  document.getElementById('bot-response').textContent = bot;
}

function playAudioBase64(b64) {
  const audio = new Audio(`data:audio/mp3;base64,${b64}`);
  audio.play().catch(() => {});
}

// ── Text to Speech Helper ─────────────────────
async function playTTS(text) {
  try {
    const res = await fetch(`${API}/api/voice/tts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language: state.language }),
    });
    const data = await res.json();
    if (data.audio_base64) playAudioBase64(data.audio_base64);
  } catch (e) {
    console.error("TTS failed", e);
  }
} // <--- Make sure this brace closes playTTS

// ── Teacher Login Logic ───────────────────────
async function handleTeacherLogin() {
  const email = document.getElementById('teacher-email').value.trim();
  const password = document.getElementById('teacher-password').value.trim();
  const msgEl = document.getElementById('teacher-msg');

  if (!email || !password) {
    showTeacherMsg('Please enter email and password', 'error');
    return;
  }

  try {
    const res = await fetch(`${API}/api/auth/teacher/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    const data = await res.json();

    if (res.ok) {
      localStorage.setItem('teacher_token', data.token);
      localStorage.setItem('teacher_info', JSON.stringify(data.teacher));
      
      showTeacherMsg('Login Successful! Redirecting...', 'success');
      
      // Matches your dashboard route
      setTimeout(() => { window.location.href = '/teacher_dashboard.html'; }, 1000);
    } else {
      showTeacherMsg(data.error || "Invalid Credentials", 'error');
    }
  } catch (err) {
    showTeacherMsg('Server error. Is Flask running?', 'error');
  }
}

function showTeacherMsg(text, type) {
  const el = document.getElementById('teacher-msg');
  if (el) {
    el.textContent = text;
    el.className = `msg-box ${type}`;
    el.classList.remove('hidden');
  } else {
    alert(text); // Fallback if the element isn't on the current page
  }
}

// Check if teacher is logged in
function checkTeacherAuth() {
    const token = localStorage.getItem('teacher_token');
    if (!token) {
        window.location.href = 'teacher_login.html'; // Kick out if no token
        return;
    }
    const info = JSON.parse(localStorage.getItem('teacher_info'));
    document.getElementById('teacher-name-display').textContent = `Welcome, ${info.name}`;
    loadStudents();
}

// Fetch students from Python backend
async function loadStudents() {
    const token = localStorage.getItem('teacher_token');
    try {
        const res = await fetch('/api/auth/teacher/students', { // Update this URL to match your route
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const students = await res.json();
        
        const tbody = document.getElementById('student-list-body');
        tbody.innerHTML = ''; 
        
        students.forEach(s => {
            tbody.innerHTML += `
                <tr>
                    <td>${s.roll_no}</td>
                    <td>${s.name}</td>
                    <td>${s.attendance_percentage}%</td>
                    <td>
                        <button class="btn-sm" onclick='openModal(${JSON.stringify(s)})'>Manage</button>
                    </td>
                </tr>
            `;
        });
        document.getElementById('student-count').textContent = students.length;
    } catch (err) {
        console.error("Error loading students", err);
    }
}

function logoutTeacher() {
    localStorage.clear();
    window.location.href = 'teacher_login.html';
}