# ⚡ NOVA AI OS v3.5 — Next-Gen Voice Assistant Operating System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-v0.100-009688.svg)](https://fastapi.tiangolo.com/)
[![Neon PostgreSQL](https://img.shields.io/badge/Neon--DB-PostgreSQL-00e599.svg)](https://neon.tech/)
[![Vercel Deployment](https://img.shields.io/badge/Vercel-Serverless--Ready-000000.svg)](https://vercel.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **NOVA AI OS v3.5** is a futuristic, zero-latency voice-controlled Operating System built with FastAPI, Web Sockets, multi-agent orchestrators, automated OS process controls, and a high-contrast Cyberpunk Glassmorphism UI.

---

## 📸 Interface Preview

- **Page 1: Standalone Onboarding & Permissions Wizard** — Identity customization, custom wake word configuration, voice persona selection, and interactive Microphone & System Access permission toggles.
- **Page 2: Active Voice OS & Live Intelligence Dashboard** — Holographic Quantum Core Reactor visualizer, live CPU/RAM/Battery telemetry, universal app control, and real-time command feeds.

---

## 📐 System Architecture & Flowchart

```mermaid
sequenceDiagram
    autonumber
    actor User as 👤 User (Voice/Text)
    participant Browser as 🌐 Web UI (VAD & Speech API)
    participant WS as ⚡ WebSocket / REST API
    participant Router as 🧠 Command Router & Agent Orchestrator
    participant OS as 🖥️ Windows OS Daemon (psutil/PyAutoGUI)
    participant DB as 🐘 Neon PostgreSQL Database

    User->>Browser: Speaks "Hey Nova, open calculator" / "system status"
    Browser->>Browser: Web Audio VAD detects Wake Word ("Nova")
    Browser->>WS: Transmit Speech Query JSON via WebSocket
    WS->>Router: Route intent through Agent Orchestrator
    
    alt Application Launch / Close
        Router->>OS: Execute Taskkill / Start-Process / PowerShell
        OS-->>Router: Confirm App PID Launched / Closed
    else System Health Telemetry
        Router->>OS: Query psutil CPU %, RAM %, Battery
        OS-->>Router: Return Live Health Metrics
    else Web & Video Search
        Router->>Browser: Open Google / YouTube Query URL
    end

    Router->>DB: Log Session Transcript & Emotion Metrics
    Router-->>WS: Return Command Response Payload
    WS-->>Browser: Append Live Feed & Speak Response via Web Speech API
    Browser->>User: Audio Speech Feedback & Visual Reactor Glow
```

---

## 🔮 2-Page Stepper Wizard Flowchart

```mermaid
flowchart TD
    A[🚀 Page 1: Permissions Landing Page] --> B[Step 1: User Identity & Custom Wake Word]
    B --> C[Step 2: Voice Persona Selection: Jarvis / Cyberpunk / Friendly / Meditation]
    C --> D[Step 3: Permission Check: Grant Mic & System Access]
    D --> E[Step 4: Ready to Launch Summary]
    E -->|Click ACTIVATE ASSISTANT ⚡| F[⚡ Page 2: Active Voice Assistant OS]
    F --> G[Audio Engine Active: Web VAD + Quantum Reactor Visualizer]
    F --> H[System Automation: Open/Close Apps, Auto-Type, Telemetry, Web Search]
    F -->|Click EDIT SETUP| A
```

---

## 🔥 Key Features

- ⚡ **Universal Application Launching**: Open any Windows system or desktop application (*Notepad, Calculator, Chrome, Edge, VS Code, Word, Excel, Task Manager, Settings, Spotify, VLC, Discord, Steam*).
- 🛑 **Bulletproof Application Closing**: Multi-executable candidate matching combined with PowerShell `Stop-Process` wildcard fallback ensures applications close cleanly without hanging.
- ✍️ **Automated Text Typing (`type_text`)**: Speech-to-text automated typing into active windows (*"write Hello World in notepad"*).
- 📊 **Live System Telemetry**: Voice-queried CPU load %, RAM usage %, battery state, and memory capacity (*"system status"*, *"cpu usage"*, *"battery level"*).
- 🔍 **Universal Web & Video Search**: Automatic browser routing for Google and YouTube searches (*"search latest AI news"*, *"youtube quantum physics"*).
- 🔊 **OS Media & Volume Controls**: Voice-controlled hardware media keys (*"play music"*, *"pause"*, *"next track"*, *"volume up"*, *"volume down"*, *"mute"*).
- 🛡️ **Automated Port Guard (`main.py`)**: `free_port(8000)` automatically detects and clears occupied sockets before binding `0.0.0.0:8000`, completely eliminating `[Errno 10048]` socket errors.
- 🔇 **Single Speech Response (Zero Echo)**: Dedicated audio routing ensures only one voice engine speaks aloud, preventing audio feedback loops.
- 🐘 **Neon PostgreSQL Integration**: Remote persistent database logging for session histories and memory graph context RAG.

---

## 🛠️ Local Installation & Running Guide

### Prerequisites
- Python 3.10 or higher
- Windows 10/11 (for native system automation features)

### Step 1: Clone Repository
```powershell
git clone https://github.com/your-username/Nova-Voice-Assistant.git
cd Nova-Voice-Assistant
```

### Step 2: Create & Activate Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)
Create a `.env` file in the root directory:
```env
DATABASE_URL=postgresql://neondb_owner:npg_OmFy50Dsnkwr@ep-young-meadow-azv44a5t-pooler.c-3.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
PORT=8000
```

### Step 5: Start NOVA AI OS Server
```powershell
python run.py
```
Open **`http://localhost:8000`** in your browser and click **ACTIVATE ASSISTANT ⚡**!

---

## 🚀 Deploying to Vercel & GitHub

### GitHub Setup
```powershell
git init
git add .
git commit -m "Feat: NOVA AI OS v3.5 release with Vercel Serverless support"
git branch -M main
git remote add origin https://github.com/your-username/Nova-Voice-Assistant.git
git push -u origin main
```

### Vercel Deployment (1-Click)
This repository includes pre-configured `vercel.json` and `api/index.py` for serverless deployment on Vercel:

1. Install Vercel CLI or connect your GitHub repository to [Vercel Dashboard](https://vercel.com/).
2. Run deployment command:
   ```powershell
   vercel --prod
   ```
3. Add environment variable `DATABASE_URL` in Vercel Project Settings.

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for more information.

Developed with ❤️ by **Parth & NOVA DeepMind Agentic Team**.
