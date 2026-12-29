# **CogniSync – GenAI-Powered Music Therapy Platform**

### *Empowering neurorehabilitation through AI-personalized rhythmic therapy & real-time adaptive entrainment.*

---

## **🌟 Overview**

**CogniSync** is a clinical-grade neurorehabilitation system that combines **AI**, **real-time rhythmic entrainment**, and **interactive therapy** to support patients with **Parkinson’s disease**, **stroke recovery**, and other motor impairments.
The platform leverages auditory–motor coupling, where patients synchronize movements with dynamically personalized beats to rebuild motor pathways.

---

## **✨ Key Features**

### 🔹 *AI-Personalized Rhythmic Therapy*

Custom tempo & rhythm based on patient motor abilities.

### 🔹 *Real-time Adaptation*

Dynamic BPM adjustment based on tapping/gait accuracy.

### 🔹 *Complete Clinical Workflow*

**Assessment → Prescription → Therapy → Monitoring**

### 🔹 *Deep Progress Tracking*

Charts, analytics, and session trends for clinicians.

### 🔹 *Multi-Modal Therapy*

* Gait training
* Tapping & fine motor coordination
* Speech rhythm training

---

## **🧠 Technology Stack**

### **Backend**

* Flask (Python)
* SQLAlchemy ORM
* SQLite (dev) / PostgreSQL (prod)
* Werkzeug password hashing
* Flask secure server-side sessions

### **Frontend**

* Jinja2 + Bootstrap (Dark UI)
* Tone.js for audio & beat synthesis
* Chart.js for analytics dashboards
* Feather Icons

---

## **⚙️ Getting Started**

### **Prerequisites**

Ensure you have:

* Python **3.8+**
* pip
* Browser with Web Audio API support

---

## **📥 Installation**

### **1. Clone the Repository**

```bash
git clone https://github.com/umangjzx/Cognisync-Neurorehabilitation.git
cd Cognisync-Neurorehabilitation
```

### **2. Install Dependencies**

```bash
pip install -r requirements.txt
```

### **3. Configure Environment (Optional)**

```bash
export DATABASE_URL="postgresql://user:password@localhost/cognisync"
export SECRET_KEY="your-secret-key"
```

### **4. Initialize the Database**

```bash
python main.py
```

### **5. Run the Application**

```bash
flask run
```

### Access at:

👉 [http://localhost:5000](http://localhost:5000)

---

## **🧑‍⚕️ Usage**

### **For Clinicians**

1. Register/login
2. Create patient profiles
3. Enter assessments (gait, tapping, speech)
4. Prescribe therapy parameters
5. Track patient progress
6. Adjust therapy as needed

### **For Patients**

1. Log in
2. Complete assessments
3. Start rhythmic therapy sessions
4. Follow audio/visual cues
5. Track personal improvement

---

## **🔬 Clinical Workflow**

### **1. Assessment**

Captures baseline:

* Steps per minute
* Tapping consistency
* Speech rhythm accuracy

### **2. Prescription**

Clinician defines:

* Target BPM
* Rhythm pattern
* Session frequency & duration

### **3. Therapy**

Real-time interactive:

* Adaptive tempo control
* Visual metronome
* Accuracy feedback

### **4. Monitoring**

* Trend charts
* Session history
* Progress KPIs

---

## **🏗 Architecture**

### **System Diagram**

```mermaid
flowchart LR
    Browser["Browser<br/>Jinja2 templates + Tone.js + Chart.js"]
    subgraph flask["Flask app"]
        Routes["routes.py<br/>pages and JSON API"]
        Security["security.py<br/>CSRF, login throttle, headers"]
        Coach["coach.py<br/>AdaptiveBpmController<br/>InsightsAgent"]
        Beat["beat_generator.py<br/>BeatGenerator"]
        Models["models.py<br/>SQLAlchemy models"]
        Predict["ml/predict.py<br/>progress prediction"]
        LLMClient["llm.py<br/>chat client"]
    end
    DB[("DATABASE_URL<br/>default SQLite neurobeat.db")]
    Pkl[("ml/model.pkl")]
    LLM["Optional LLM provider<br/>ollama, groq, gemini, openrouter"]

    Browser -->|"HTTP"| Security
    Security --> Routes
    Routes --> Models
    Models --> DB
    Routes -->|"session start"| Beat
    Routes -->|"session update"| Coach
    Routes -->|"/api/predict_progress"| Predict
    Predict -->|"reads baseline_assessments"| DB
    Predict --> Pkl
    Routes -->|"/api/patient/id/insights"| Coach
    Coach --> LLMClient
    LLMClient -.->|"only if LLM_PROVIDER is set"| LLM
```

```mermaid
erDiagram
    User ||--o| PatientProfile : "user_id"
    User ||--o| ClinicianProfile : "user_id"
    User ||--o{ PatientProfile : "assigned_clinician_id"
    PatientProfile ||--o{ TherapySession : "patient_id"
    PatientProfile ||--o{ BaselineAssessment : "patient_id"
    TherapySession ||--o{ SessionMetrics : "session_id"
```

* **Pages and API**: `routes.py` (login, dashboards, `/session/*`, `/baseline/assessment`, `/api/*`)
* **Security middleware**: `security.py` (wired in `app.py` through `init_security`)
* **Adaptive tempo and insights**: `coach.py`, with the optional model client in `llm.py`
* **Beat generation**: `beat_generator.py` (server side), `static/js/audio.js` (browser audio)
* **Data models**: `models.py`; **progress prediction**: `ml/` (`predict.py`, `train.py`, `model.pkl`)

### **Data Models**

* **Users** (Clinician/Patient)
* **Patient Profiles**
* **Assessments**
* **Therapy Sessions**

### **Audio System**

* Tone.js beat generator
* Dynamic BPM adjustments
* Mode-based rhythmic therapy

---

## **🛠 Configuration**

### **Database (env-based)**

```python
# SQLite (Default)
DATABASE_URL = "sqlite:///neurobeat.db"  # app.py default (stored under Flask's instance/ folder)

# PostgreSQL (Production)
DATABASE_URL="postgresql://user:password@host/dbname"
```

> **Note:** `ml/predict.py` (and `ml/train.py`) open `instance/neurobeat.db` directly via `sqlite3` and ignore `DATABASE_URL`. If you point the web app at PostgreSQL, the ML progress prediction/training still reads the local SQLite file.

### Environment Variables

* `DATABASE_URL`
* `SECRET_KEY`
* `FLASK_ENV`

---

## **🤝 Contributing**

1. Fork the repository
2. Create a branch
3. Commit changes
4. Push & open a Pull Request

---

## **🔐 Security**

* Password hashing (Werkzeug)
* Server-side sessions
* Input validation
* Sanitized DB interaction

---

## **📜 License**

This project is licensed under the **MIT License**.

---

## **📧 Support**

* Email: [support@cognisync.com](mailto:support@cognisync.com)
* Issues: GitHub Issues Tab

---

## **🚀 Roadmap**

* [ ] Mobile App (Flutter/React Native)
* [ ] Wearable device integration
* [ ] AI-driven autoprediction
* [ ] Telehealth video sessions
* [ ] Multi-language support

---

## **🙌 Acknowledgments**

* Neurology research community
* Stroke rehabilitation practitioners
* Open-source contributors

---

## Adaptive coach, insights and security (upgrade)

- **Adaptive tempo** (`coach.AdaptiveBpmController`): smooths recent sync-accuracy readings, slows down on sustained low accuracy, speeds up only while below the session target, and never leaves 40-120 BPM.
- **Clinician insights** (`GET /api/patient/<id>/insights`, assigned clinician only): rule-based observations, flags (declining accuracy, low adherence, inactivity) and suggestions. Optionally narrated by an LLM tool-calling agent; the rules always produce the flags, so the LLM cannot invent or hide one. Only a de-identified numbers-only snapshot is ever sent to a model. Decision support for clinician review, not a diagnosis.
- **Free / local LLM** (optional, see `.env.example`): `LLM_PROVIDER` = `ollama` (local, data never leaves your machine), `groq`, `gemini` or `openrouter`. Unset = rule-based summary.
- **Security hardening**: CSRF protection on all state-changing requests (forms and `fetch`), login throttling (5 failures / 15 min), session rotation on login, secure cookie flags, security headers, `no-store` on health-data API responses, and no hardcoded session secret (random key + warning if `SECRET_KEY` is unset).

Run the tests: `pip install -r requirements.txt -r requirements-dev.txt && python -m pytest`
