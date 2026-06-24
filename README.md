# 🎓 AI-Driven Voice-Based Student Information System for Illiterate Parents

**SDG Goal 4 – Quality Education | Team 9**

A system that lets illiterate parents hear their child's
attendance, marks, homework and school notices — in their
own regional language — just by speaking into a phone.

---

## 📁 Folder Structure

```
ai-voice-parent-system/
│
├── app.py                        ← Run this to start the server
├── seed_db.py                    ← Run this to add sample data
├── requirements.txt
│
├── backend/
│   ├── config/settings.py        ← Database URL, API keys, languages
│   ├── models/__init__.py        ← All database tables (SQLAlchemy)
│   ├── routes/
│   │   ├── auth.py               ← Parent OTP login, Teacher login
│   │   ├── voice.py              ← 🎤 Core voice pipeline (STT→NLP→TTS)
│   │   ├── student.py            ← CRUD: attendance, marks, homework
│   │   └── parent.py             ← Parent profile management
│   └── utils/
│       ├── speech_utils.py       ← Speech recognition, intent NLP, TTS
│       └── auth_utils.py         ← OTP generation & verification
│
├── frontend/
│   ├── templates/
│   │   ├── index.html            ← Parent voice interface
│   │   └── dashboard.html        ← Teacher admin dashboard
│   └── static/
│       ├── css/style.css         ← All styles
│       └── js/
│           ├── app.js            ← Parent mic recording + API calls
│           └── dashboard.js      ← Teacher CRUD operations
│
└── database/
    └── seed_data.sql             ← Sample SQL (or use seed_db.py)
```

---

## ⚙️ Installation (Windows)

Open **Command Prompt** and run these one by one:

```cmd
pip install flask
pip install flask-sqlalchemy
pip install flask-cors
pip install SpeechRecognition
pip install gTTS
pip install googletrans==4.0.0rc1
pip install PyMySQL
pip install PyJWT
pip install werkzeug
```

For PyAudio (microphone support):
```cmd
pip install pipwin
pipwin install pyaudio
```

---

## ▶️ How to Run

### Step 1 — Go into the project folder
```cmd
cd ai-voice-parent-system
```

### Step 2 — Start the server
```cmd
python app.py
```

You will see:
```
* Running on http://0.0.0.0:5000
```

### Step 3 — Add sample data (first time only)
Open a **second** Command Prompt window:
```cmd
cd ai-voice-parent-system
python seed_db.py
```

### Step 4 — Open in browser
- **Parent Interface:** http://localhost:5000
- **Teacher Dashboard:** http://localhost:5000/dashboard

---

## 🔐 Login Credentials (after seeding)

| Role    | Login                                 | Credential    |
|---------|---------------------------------------|---------------|
| Teacher | Email: srivalli@school.com            | teacher123    |
| Parent  | Phone: 9876543210                     | OTP (shown in terminal) |

---

## 🌐 API Endpoints

| Method | URL                              | Description                  |
|--------|----------------------------------|------------------------------|
| POST   | /api/auth/parent/request-otp    | Send OTP to parent phone     |
| POST   | /api/auth/parent/verify-otp     | Verify OTP, get JWT token    |
| POST   | /api/auth/teacher/login         | Teacher email+password login |
| POST   | /api/voice/process              | 🎤 Main voice pipeline       |
| POST   | /api/voice/quick                | Quick button query (no audio)|
| POST   | /api/voice/tts                  | Text → speech audio          |
| GET    | /api/student/                   | List all students            |
| POST   | /api/student/                   | Add new student              |
| GET    | /api/student/<id>/attendance    | Get student attendance       |
| POST   | /api/student/<id>/attendance    | Mark attendance              |
| GET    | /api/student/<id>/marks         | Get student marks            |
| POST   | /api/student/<id>/marks         | Add marks                    |
| GET    | /api/student/<id>/homework      | Get homework                 |
| POST   | /api/student/<id>/homework      | Add homework                 |
| GET    | /api/student/announcements/<id> | Get school announcements     |
| POST   | /api/student/announcements      | Post new announcement        |

---

## 🗄️ Database Tables

| Table                  | Purpose                              |
|------------------------|--------------------------------------|
| schools                | School details                       |
| teachers               | Teacher accounts                     |
| parents                | Parent phone + language preference   |
| students               | Student info linked to parent        |
| attendance             | Daily attendance records             |
| marks                  | Subject-wise exam scores             |
| homework               | Pending homework assignments         |
| announcements          | School notices                       |
| voice_interaction_logs | All voice query history              |

---

## 🔄 Voice System Flow

```
Parent taps mic on phone
        ↓
Browser records audio (WebRTC)
        ↓
POST /api/voice/process (audio + parent_id + language)
        ↓
Google Speech API → text  (e.g. "నా బిడ్డ హాజరు చెప్పు")
        ↓
NLP Intent Classifier → "attendance"
        ↓
Fetch from database → {present: 22, total: 25}
        ↓
Build response → "Arjun attended 22 out of 25 days (88%)"
        ↓
gTTS → Telugu MP3 audio (Base64)
        ↓
Browser plays audio back to parent 🔊
```

---

## 🌍 Supported Languages

| Code | Language   |
|------|------------|
| te   | Telugu     |
| hi   | Hindi      |
| ta   | Tamil      |
| kn   | Kannada    |
| ml   | Malayalam  |
| en   | English    |

---

## 🛠️ Technologies Used

- **Backend:** Python, Flask, SQLAlchemy
- **Database:** SQLite (dev) / MySQL (production)
- **Speech Recognition:** Google Speech API (via SpeechRecognition library)
- **Text-to-Speech:** gTTS (Google Text-to-Speech)
- **Translation:** googletrans
- **NLP:** Rule-based intent classification + regex
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Audio:** Web MediaRecorder API (browser)
- **Auth:** JWT tokens + OTP via phone

---

## 👥 Team 9

| Name         | Roll No     |
|--------------|-------------|
| G. Vikas     | 25R25A6708  |
| D. Sujana    | 25R25A6705  |
| K. Dikshitha | 24R21A6736  |
| P. Poojith   | 24R21A6751  |

**Guide:** Ms. D. Srivalli (Asst. Professor, Department of Data Science)
