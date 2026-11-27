# MargaFlow (మార్గఫ్లో) 🚆🎙️

**Voice-First Railway Journey Assistance Web Application**  
*Built for the Wispr Flow × Scaler India Runs on Voice Hackathon 2026*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-45%20Passed-success.svg)](https://pytest.org)
[![Zero API Keys](https://img.shields.io/badge/API%20Keys-Zero%20Required-brightgreen.svg)](#-zero-external-api-keys)

---

## 📌 Project Overview

**MargaFlow** (derived from the Sanskrit/Telugu word *Marga* meaning "path/way" + *Flow*) is an accessible, voice-first railway journey companion designed for everyday Indian Railways passengers.

It allows passengers to plan an end-to-end journey by speaking naturally in **Telugu (`te-IN`)** or **English (`en-IN`)**. MargaFlow converts conversational speech into a structured travel itinerary, intelligently asks for clarification when hospital branches or destinations are ambiguous, displays clearly labelled illustrative demo train options, and provides last-mile doorstep transit and pedestrian directions from the arrival station to the final destination.

---

## ✨ Key Features

1. **🎙️ Voice-First Interaction (Telugu & English)**:
   - Native Web Speech Recognition for Telugu (`te-IN`) and Indian English (`en-IN`).
   - Native Speech Synthesis (TTS) for spoken voice guidance in both languages.
   - Large, accessible microphone button with live visual pulse and audio state feedback.

2. **🧠 Rule-Based Journey Engine (Zero LLM / Zero External API Keys)**:
   - Fully deterministic extraction of origins and destinations in Telugu and English.
   - Multilingual station and city alias resolution (e.g. *Rajamahendravaram* ➔ *Rajahmundry*, *Vizag* ➔ *Visakhapatnam*).
   - Conversational state machine: `listen ➔ branch ➔ confirm ➔ train ➔ guide ➔ done`.
   - Universal navigation controls: **Confirm**, **Back**, **Retry**, **Restart**, and **Repeat**.

3. **🏥 Smart Ambiguity Disambiguation**:
   - Never guesses ambiguous landmarks or hospital branches.
   - Detects Apollo Hospital in Visakhapatnam and prompts the passenger to select their exact branch:
     - **Apollo Health City, Arilova**
     - **Apollo Hospitals, Ram Nagar**

4. **🚆 Illustrative Railway Journey Cards**:
   - Structured demo schedule data layer supporting fictional identifiers: `Demo Express A (DEMO-01)` and `Demo Express B (DEMO-02)`.
   - Simulated departure times, arrival times, and durations.
   - Visible, prominent bilingual demo data disclaimer banners on every card:
     `DEMO DATA — NOT LIVE RAILWAY INFORMATION` / `డెమో సమాచారం — లైవ్ రైల్వే సమాచారం కాదు`.

5. **🏁 Last-Mile Doorstep Guidance**:
   - Directions from **Visakhapatnam Railway Station (VSKP)** to the confirmed hospital branch.
   - Context-appropriate onward transport choices:
     - **Auto-rickshaw**: Follow official station exit signage to designated auto stand.
     - **Cab / Taxi**: Follow station signage to designated taxi pickup area.
     - **Walking**: Offered only where appropriate (Ram Nagar), with pedestrian guidance.
   - Numbered step-by-step directions based on official station signage and authorised railway staff.
   - **User-Initiated Google Maps Link**: Formatted directions URL that opens in a new tab **only** when explicitly clicked by the passenger. No automatic redirection or live GPS tracking.

6. **♿ Robust Accessibility & Fallbacks**:
   - Full keyboard typing fallback with submission controls.
   - Clickable option pills for one-tap selection during any step.
   - Graceful on-screen text display if client device lacks a Telugu TTS voice.

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Backend** | Python 3.11+ / 3.12 / 3.13, FastAPI, Uvicorn, Pydantic v2 |
| **Frontend** | Semantic HTML5, Modern CSS3 (CSS Custom Properties), Vanilla JavaScript (Zero bundlers / zero heavy JS frameworks) |
| **Voice APIs** | Native Browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`, `speechSynthesis`) |
| **Data Layer** | Local JSON datasets (`places.json`, `trains.json`, `prompts.json`) |
| **Testing** | `pytest`, `httpx` (FastAPI TestClient), `playwright` (Chromium E2E) |
| **Containerization** | Docker, Docker Compose |

---

## 🌐 Connectivity & Architecture Notes

- **Zero External API Keys**: MargaFlow does not require paid third-party cloud API keys, LLM tokens, or external payment gateways.
- **Local Application Backend**: The FastAPI backend, static frontend files, and rule-based journey engine run entirely on your local machine or container without external backend dependencies.
- **Speech Recognition Connectivity**: Native browser Speech Recognition (`webkitSpeechRecognition`) may require active internet connectivity depending on the browser engine (e.g. Google Chrome, Microsoft Edge), as standard browsers stream speech audio to vendor cloud speech recognizers. MargaFlow does not claim speech recognition functions offline.
- **Speech Synthesis (TTS) Device Availability**: Spoken voice output depends on the local client device/OS installed voices. If a Telugu TTS voice is unavailable, on-screen text announcements are displayed gracefully.
- **Typing & Tapping Fallbacks Always Available**: Full keyboard typing and clickable option pills remain available as a 100% reliable fallback whenever voice recognition is noisy or unavailable.

---

## 📂 Project Architecture

```text
Margaflow/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entrypoint & static mount
│   │   ├── api/
│   │   │   └── routes.py        # /health and POST /api/turn endpoints
│   │   ├── core/
│   │   │   └── config.py        # Centralized app configuration & environment bindings
│   │   ├── engine/
│   │   │   ├── conversation.py  # Conversational state machine & turn engine
│   │   │   └── extractor.py     # Rule-based multilingual entity extractor
│   │   └── models/
│   │       └── journey.py       # Pydantic request/response schemas
│   └── tests/
│       ├── test_health.py       # /health and static asset tests
│       ├── test_voice_assets.py # Voice UI element tests
│       ├── test_journey_engine.py # Milestone 3 turn extraction tests
│       ├── test_milestone4_trains.py # Milestone 4 demo train card tests
│       ├── test_milestone5_last_mile.py # Milestone 5 doorstep assistance tests
│       └── test_browser_e2e.py  # Live Chromium Playwright browser E2E tests
├── data/
│   ├── places.json              # Multilingual stations, hospital branches & directions
│   ├── trains.json              # Illustrative fictional demo railway schedules
│   └── prompts.json             # Bilingual localized conversation prompts
├── frontend/
│   ├── index.html               # Semantic accessible landing page & UI console
│   ├── css/
│   │   └── styles.css           # Custom styling with Indian Railways aesthetic
│   ├── js/
│   │   ├── app.js               # Client state, i18n, API integration & card renderers
│   │   └── voice.js             # Native Web Speech recognition & synthesis service
│   └── assets/
│       └── logo.svg             # MargaFlow custom vector logo
├── Dockerfile                   # Production-ready container image definition
├── docker-compose.yml           # Multi-platform container orchestration
├── .dockerignore                # Build context exclusion rules
├── .env.example                 # Optional environment configuration template
├── .gitignore                   # Version control exclusions
├── pytest.ini                   # Pytest testpath & pythonpath configuration
├── requirements.txt             # Python dependencies
├── run.py                       # Local development runner script
└── README.md                    # Documentation
```

---

## 🚀 How to Run Locally

### 1. Prerequisites
- **Python 3.10+** (Tested on Python 3.11, 3.12, and 3.13)
- Modern web browser (**Google Chrome**, **Microsoft Edge**, or **Brave** recommended for native Web Speech API support)

### 2. Clone the Repository
> [!NOTE]
> The URL below is a placeholder. Replace `your-username` with your actual GitHub username or organization once published.

```bash
git clone https://github.com/your-username/Margaflow.git
cd Margaflow
```

### 3. Create and Activate a Virtual Environment
**On Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

*(Optional for running browser E2E tests):*
```bash
playwright install chromium
```

### 5. Start the Application
Run using the convenience script:
```bash
python run.py
```

*Or run with Uvicorn directly:*
```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 6. Access the Application
- **Frontend Web App**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Backend Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Interactive Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🐳 How to Run with Docker

MargaFlow includes a hardened, multi-stage-ready `Dockerfile` and `docker-compose.yml` that runs under a non-root user (`appuser`) with an automatic Docker health check.

### 1. Run with Docker Compose (Recommended)
```bash
docker compose up --build
```
To run in detached background mode:
```bash
docker compose up -d --build
```
To stop the container:
```bash
docker compose down
```

### 2. Run with Docker CLI Directly
Build the Docker image:
```bash
docker build -t margaflow:latest .
```
Run the container:
```bash
docker run -d --name margaflow-app -p 8000:8000 margaflow:latest
```

### 3. Verify Container Health
```bash
docker ps
```
The status column will display `healthy` once the `GET /health` healthcheck passes.

Open your browser to [http://localhost:8000](http://localhost:8000).

---

## 🧪 Running Automated Tests

Run the full automated test suite (45 tests across all milestones and live Chromium Playwright E2E tests):

```bash
pytest -v
```

To run individual test suites:
```bash
# Health & Static Asset checks
pytest backend/tests/test_health.py -v

# Milestone 3 Journey Extraction & Conversation Engine
pytest backend/tests/test_journey_engine.py -v

# Milestone 4 Railway Journey Cards & Demo Data Layer
pytest backend/tests/test_milestone4_trains.py -v

# Milestone 5 Last-Mile Doorstep Guidance
pytest backend/tests/test_milestone5_last_mile.py -v

# Live Chromium Browser E2E Tests (Arilova & Ram Nagar)
pytest backend/tests/test_browser_e2e.py -v
```

---

## ⚠️ Demo Data & Limitations Disclaimer

1. **Simulated Railway Data**:
   - All train cards display simulated demo schedules (`Demo Express A - DEMO-01` and `Demo Express B - DEMO-02`).
   - Timings, train numbers, and durations carry visible `(Simulated)` markings.
   - The application **does not** invent live train availability, live PNR tracking, or real railway bookings.
2. **Directional Guidance Only**:
   - Last-mile transit suggestions (Auto, Cab, Walking) are travel guidance based on official station signage.
   - The application **does not** assign vehicles, book drivers, guarantee fares, or track live GPS locations.
3. **Target MVP Scope**:
   - Route: **Rajahmundry (`RJY`) ➔ Visakhapatnam (`VSKP`) ➔ Apollo Hospital branches**.
   - Other city combinations (e.g. Secunderabad to Vijayawada) politely inform the passenger that demo schedules in this MVP are restricted to the Rajahmundry ➔ Visakhapatnam corridor.
4. **No Medical Advice**:
   - MargaFlow assists with physical doorstep navigation to hospital branches. It does not provide medical triage or healthcare advice.

---

## 📜 Hackathon Compliance Checklist

- [x] **Zero External API Keys**: 100% operational with native Web Speech APIs and local JSON datasets.
- [x] **No Fake Live Data**: Illustrative demo schedules are explicitly and visibly labeled.
- [x] **Touch & Typing Fallbacks**: Full keyboard input and tap buttons available for all dialogue turns.
- [x] **Bilingual Support**: Fluent Telugu (`te-IN`) and English (`en-IN`) voice & text interactions.
- [x] **Modular & Maintainable**: Clean separation between FastAPI backend and vanilla frontend.
- [x] **Docker Ready**: Validated `Dockerfile` and `docker-compose.yml` with health check.
- [x] **Automated Testing**: 45 comprehensive test cases passing at 100%.

---

## 📄 License

Built for the **Wispr Flow × Scaler India Runs on Voice Hackathon 2026**. Open source under the MIT License.
