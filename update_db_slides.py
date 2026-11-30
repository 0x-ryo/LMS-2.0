import sqlite3
import json

conn = sqlite3.connect('app/lms.db')
cur = conn.cursor()

row = cur.execute('SELECT content_json FROM materials WHERE id="m_ca2_master_deck"').fetchone()
if not row:
    print("m_ca2_master_deck not found")
    conn.close()
    exit(1)

slides = json.loads(row[0])

# Slide 1 (Index 0)
slides[0]["title"] = "LMS 2.0"
slides[0]["subtitle"] = "Design Thinking Project Presentation | CSD233 Course Assessment 2 | Team 5"
slides[0]["content"] = "Team 5: Tanmay Rastogi, Sumanth, Hardik, Aditya\nMentor: Prof. Anupriya Sharma\nDepartment of Computer Science & Engineering"

# Slide 2 (Index 1)
slides[1]["bullets"] = [
    "Problem Statement: University students encounter cognitive blockers while studying lecture slides, but hesitate to ask doubts due to fear of peer judgment, formal email friction, and lack of immediate slide context.",
    "Team 5: Tanmay Rastogi (Leader), Sumanth, Hardik, Aditya",
    "Mentor: Prof. Anupriya Sharma | Assessment: CSD233 CA2 Presentation"
]

# Slide 4 (Index 3)
slides[3]["bullets"] = [
    "32 Campus Participants Interviewed (24 Undergrads, 4 TAs, 4 Faculty)",
    "Core Questions Asked During Research:",
    "• Where do you get stuck when reviewing lecture decks at night?",
    "• Why do you avoid emailing professors for quick clarifications?",
    "• What causes the most friction when switching between slides and external search tools?",
    "• How does exposure of personal phone numbers affect doubt asking?"
]

# Slide 6 (Index 5)
slides[5]["bullets"] = [
    "1. Students struggle silently because they fear judgment and lack immediate clarification.",
    "2. Students abandon self-study sessions when doubts break their flow state.",
    "3. Context switching between slides, search engines, and chat apps creates cognitive overload."
]

# Slide 7 (Index 6)
slides[6]["bullets"] = [
    "How Might We bridge the micro-gap between encountering a slide blocker and getting instant contextual clarification?",
    "Observed Drop-off: 90-95% of slide-level doubts remain unasked due to friction.",
    "HMW-1: How might we anchor questions directly to specific slide elements?",
    "HMW-2: How might we provide grounded AI explanations without hallucinations?",
    "HMW-3: How might we enable peer mentors to resolve doubts asynchronously?"
]

# Slide 11 (Index 10)
slides[10]["title"] = "Implementation Roadmap & Prioritization"
slides[10]["bullets"] = [
    "Core Priorities: In-Slide Doubt Flagging, Slide-Grounded AI Assistant, Pinned Mentor Threads.",
    "Quick Wins: Interactive Slide Viewer, One-Click Doubt Resolution ('I Understand Now!'), Instant Search.",
    "Deferred to v2.0: Cross-Campus Multi-Tenant Cloud Deployment, Automated Audio/Video Transcription."
]

# Slide 14 (Index 13)
slides[13]["title"] = "Target Usability & Validation Objectives"
slides[13]["bullets"] = [
    "Target Task Completion Time: ~30-35s (Expected ~35-40s reduction vs traditional email flows).",
    "Target Task Error Rate: < 1.0 errors per task flow during in-slide interactions.",
    "Target Usability Index: Expected 80-84 / 100 System Usability Scale (SUS) Score (Grade A).",
    "Target Qualitative Feedback: Validate instant visual doubt anchoring and slide-grounded AI clarity."
]

cur.execute('UPDATE materials SET content_json = ? WHERE id = "m_ca2_master_deck"', (json.dumps(slides),))
conn.commit()
conn.close()
print("SUCCESS: Updated m_ca2_master_deck in app/lms.db")
