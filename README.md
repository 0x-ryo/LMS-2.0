# LMS 2.0: Interactive AI & Collaborative Learning Management System

> **A Next-Gen, Open-Source Learning Management System connecting Students, Faculty, Course Materials, and Embedded AI in a single unified canvas.**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://python.org)
[![TailwindCSS](https://img.shields.io/badge/UI-TailwindCSS-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![WebSockets](https://img.shields.io/badge/RealTime-WebSockets-25D366?logo=websocket&logoColor=white)](https://websockets.readthedocs.io)

---

## 🌟 Key Problems Solved & Features

### 1. Zero Tab Switching: In-Context AI Copilot
- **Inline Assistant**: Highlight any sentence, mathematical formula, or concept directly on a slide to open the AI quick-menu.
- **4 Action Modes**:
  - **Explain**: Detailed academic breakdown with mathematical foundations.
  - **Simplify (ELI5)**: Intuitive real-life analogies for complex abstractions.
  - **Real Example**: Working code snippets and numerical proofs.
  - **Practice Quiz**: Instant 60-second retention check.

### 2. Precise Coordinate-Based Pin Flagging & Confusion Heatmap
- **Pin Any Confusion**: Click directly on a slide or pause a video lecture to drop a pin marker with a question or difficulty note (`😕 Confused`, `💡 Needs Example`, `⚡ Fast Pace`, `❓ Question`).
- **Threaded Class Discussions**: Students and teachers discuss flagged topics directly on the slide where the confusion happened.
- **Teacher Confusion Analytics Heatmap**: Professors view aggregated charts showing exactly which slides or timestamps students struggle with before stepping into class.

### 3. Campus Social Layer: "Instagram for Education"
- **Zero Phone Numbers**: All students and instructors interact strictly via campus handles (e.g., `@alex_cs`, `@prof_alan`, `@priya_code`).
- **Direct Messaging (DMs)**: Private student-teacher chat with office-hour indicators and 1-click slide flag attachments.
- **Role Switcher**: 1-click toggle between Student and Teacher perspectives to test the entire lifecycle in real-time.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User["Student / Teacher (@handle)"] --> WebUI["Single Page Application (Tailwind + KaTeX)"]
    WebUI -->|REST & WebSockets| FastAPIServer["FastAPI Backend Server (Python 3.12)"]
    
    subgraph DataEngine["Persistence & AI Services"]
        FastAPIServer --> SQLite[("SQLite Database (Courses, Flags, DMs)")]
        FastAPIServer --> AICopilot["Contextual AI Engine (Free Gemini / Local Fallback)"]
    end

    WebUI --> SlideViewer["Coordinate Pin Flagging & In-Line Discussions"]
    WebUI --> Heatmap["Teacher Confusion Heatmap Dashboard"]
    WebUI --> DirectMsgs["Instagram-Style Academic DMs"]
```

---

## 🚀 Quickstart Guide (100% Free & Open-Source)

### 1. Requirements
- Python 3.10+ (Tested on Python 3.12)
- Dependencies installed:
  ```bash
  pip install -r requirements.txt
  ```

### 2. Run the Application
```bash
python run.py
```
Open your browser and navigate to:  
👉 **`http://127.0.0.1:8000`**

---

## 🧪 Testing the Prototype

1. **Test Slide Annotation & Pin Flagging**:
   - Click the **"Drop Pin to Flag"** button in the top bar.
   - Click on any concept in Slide 2 or 3 to drop a flag marker.
   - Watch the flag appear instantly in the right-side discussion panel!
2. **Test Inline AI Assistance**:
   - Highlight any text on the slide (e.g., *"Jacobian matrices"*, *"Vanishing & Exploding Gradients"*).
   - Click **Explain**, **ELI5**, **Example**, or **Quiz** in the floating pill.
3. **Test Direct Messaging ("Instagram for Students")**:
   - Click the Message icon in the top header or next to `@prof_alan` in the class directory.
   - Send a direct message—no phone numbers needed!
4. **Test Teacher Confusion Heatmap**:
   - Click the **"Confusion Heatmap"** button in the header to view which slides have the highest confusion count.
   - Switch your user role to **`👨‍🏫 @prof_alan`** using the top header pill to resolve flags or mark them as *"Addressed in Class"*.
