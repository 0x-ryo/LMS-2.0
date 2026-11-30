# LMS 2.0: Interactive AI & Collaborative Learning Management System

> **A Next-Generation Learning Management System connecting Students, Faculty, Course Materials, and In-Context AI into a single unified canvas.**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://python.org)
[![TailwindCSS](https://img.shields.io/badge/UI-TailwindCSS-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Render Live](https://img.shields.io/badge/Render-Live%20Deployment-46E3B7?logo=render&logoColor=white)](https://lms-2-0-o5rq.onrender.com)

---

## 🌐 Live Cloud Deployment

* **Production URL (Render):** [https://lms-2-0-o5rq.onrender.com](https://lms-2-0-o5rq.onrender.com)
* **GitHub Repository:** [https://github.com/0x-ryo/LMS-2.0](https://github.com/0x-ryo/LMS-2.0)

---

## 📁 Academic Submission & Presentation Documents (`docs/`)

All official CSD233 Design Thinking CA2 deliverables are located in the [`docs/`](./docs) folder:

* **[LMS 2.0 Editable Presentation (PowerPoint)](./docs/LMS_2.0_Updated_Presentation.pptx)** — Widescreen 16:9 native editable deck.
* **[LMS 2.0 Presentation (Vector PDF)](./docs/LMS_2.0_Updated_Presentation.pdf)** — Crisp vector slide deck matching UI/UX design.
* **[Primary Research User Interview Transcripts (PDF)](./docs/CSD233_Primary_Research_Interview_Transcripts.pdf)** — 8 comprehensive user interviews (students, TAs, faculty) and synthesis matrix.
* **[Usability Testing & SUS Evaluation Report (PDF)](./docs/LMS2_Usability_Testing_and_SUS_Report.pdf)** — 10 standardized SUS questions, formulas, participant scoring sheets, and viva defense guide.
* **[Course Assessment Report (DOCX)](./docs/CA2_Design_Thinking_LMS2_Report.docx)** & **[(PDF)](./docs/CA2_Design_Thinking_LMS2_Report.pdf)** — Comprehensive project design thinking report.

---

## 🌟 Key Problems Solved & Core Features

### 1. In-Context Grounded AI Copilot (Zero Tab Switching)
- **Inline Assistant**: Highlight any sentence, diagram, or formula directly on a slide to open the AI context menu.
- **4 Action Modes**:
  - **Explain**: Detailed academic breakdown using syllabus terminology.
  - **Simplify (ELI5)**: Intuitive real-life analogies for complex abstractions.
  - **Real Example**: Practical code snippets and applied demonstrations.
  - **Practice Quiz**: Instant 60-second retention check.

### 2. Precise In-Slide Doubt Flagging & Teacher Confusion Heatmap
- **Pin Any Doubt**: Drop a flag marker directly onto ambiguous slide coordinates.
- **Threaded Resolution**: Asynchronous discussions anchored to exact slides.
- **One-Click Resolution**: Students mark doubts as *"I Understand Now!"* once clarified.
- **Pre-Class Confusion Heatmap**: Aggregated visibility for instructors before entering class.

### 3. Privacy-First Campus Collaboration
- **Zero Phone Number Leaks**: Interactions take place strictly via verified university handles.
- **Direct Mentoring**: Student-to-student and mentor-to-student threads with attached slide context.
- **Role Switcher**: Real-time perspective toggle between Student and Instructor views.

---

## 🚀 Local Quickstart Guide

### 1. Requirements & Setup
- Python 3.10+ (Tested on Python 3.12)
- Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```

### 2. Run the Application
```bash
python run.py
```
Open your browser at: `http://127.0.0.1:8080` (or `http://localhost:8080`).

---

## 🏗️ Repository Structure

```text
├── app/
│   ├── main.py              # FastAPI application & API endpoints
│   ├── database.py          # SQLite schema, initial seeding & migrations
│   ├── ai_service.py         # Grounded AI tutor engine & CSD233 knowledge base
│   ├── templates/           # Jinja2 HTML templates (index.html, login.html)
│   └── static/              # Frontend styles (Tailwind) & interactive UI scripts
├── docs/                    # Official presentation decks, reports & proof PDFs
├── Dockerfile               # Container build definition for cloud deployment
├── Procfile                 # Production process definition
├── render.yaml              # Infrastructure as code for Render cloud deployment
├── requirements.txt         # Production Python dependencies
├── run.py                   # Application entrypoint
└── README.md                # Project documentation & deployment overview
```
