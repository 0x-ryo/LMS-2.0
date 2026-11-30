import os
import fitz

BASE_DIR = r'e:\Antigravity Projects\LMS 2.0'
SRC_PDF = r'C:\Users\suman\.gemini\antigravity\brain\4e3cb5e9-def8-4ce5-af29-c0466c203084\.user_uploaded\media_1796068240401_39957902.pdf'
OUT_PDF = os.path.join(BASE_DIR, 'LMS_2.0_Updated_Presentation.pdf')

doc = fitz.open(SRC_PDF)

# Color constants
TEAL = (0.21, 0.82, 0.75)       # #36d0c0 / #14b2a0
WHITE = (1.0, 1.0, 1.0)
NAVY_TEXT = (0.07, 0.18, 0.30)  # #112a42
MUTED_BLUE = (0.60, 0.75, 0.85)

# =====================================================================
# SLIDE 1: Remove "The Slide That Skips a Step", make "LMS 2.0" bigger
# =====================================================================
page1 = doc[0]

# Search and redact old title & subtitle
for text in ['The Slide', 'That', 'Skips a Step', 'LMS 2.0:']:
    for r in page1.search_for(text):
        page1.add_redact_annot(r)

# Redact subtitle text block
sub_rects = page1.search_for('In-Context Interactive AI &')
for r in sub_rects:
    page1.add_redact_annot(r)
sub_rects2 = page1.search_for('Collaborative Social Learning Platform')
for r in sub_rects2:
    page1.add_redact_annot(r)
proj_rects = page1.search_for('CSD233 Design Thinking · CA2 Group Project')
for r in proj_rects:
    page1.add_redact_annot(r)

page1.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Insert new bold LMS 2.0 and subtitle
page1.insert_text(
    fitz.Point(60, 240),
    "LMS 2.0",
    fontsize=110,
    fontname="helv",
    color=TEAL
)

page1.insert_text(
    fitz.Point(60, 320),
    "In-Context Interactive AI & Collaborative Social Learning",
    fontsize=26,
    fontname="helv",
    color=WHITE
)

page1.insert_text(
    fitz.Point(60, 390),
    "CSD233 Design Thinking · CA2 Master Project",
    fontsize=22,
    fontname="helv",
    color=MUTED_BLUE
)

page1.insert_text(
    fitz.Point(60, 430),
    "Team No. 5 · Mentor: Prof. Anupriya Sharma",
    fontsize=20,
    fontname="helv",
    color=MUTED_BLUE
)

# =====================================================================
# SLIDE 2: Replace 1st two points with concise Problem Statement
# =====================================================================
page2 = doc[1]

# Redact the first 2 points
p1_rects = page2.search_for('CSD233 Design Thinking • CA2 Master')
for r in p1_rects:
    page2.add_redact_annot(r)
for r in page2.search_for('Project, 30 marks'):
    page2.add_redact_annot(r)
for r in page2.search_for('General University STEM / Computing'):
    page2.add_redact_annot(r)
for r in page2.search_for('Lecture Series'):
    page2.add_redact_annot(r)

# Update mentor line if needed
for r in page2.search_for('Prof. Kamaljeet Kaur Dhillon'):
    page2.add_redact_annot(r)

page2.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Insert Problem Statement & Objective
prob_text = (
    "• Problem Statement: University students encounter severe cognitive blockers\n"
    "  during self-study, but hesitate to ask doubts due to fear of peer judgment,\n"
    "  formal email friction, and lack of immediate slide context.\n\n"
    "• Project Objective: Anchor questions directly onto lecture slides with instant\n"
    "  contextual AI tutoring and asynchronous peer mentor resolution."
)
page2.insert_textbox(
    fitz.Rect(92, 355, 650, 530),
    prob_text,
    fontsize=20,
    fontname="helv",
    color=WHITE
)

page2.insert_text(
    fitz.Point(365, 768),
    "Prof. Anupriya Sharma",
    fontsize=22,
    fontname="helv",
    color=NAVY_TEXT
)

# =====================================================================
# SLIDE 4: Keep 32 campus participants, replace 3 tabs with core questions
# =====================================================================
page4 = doc[3]

# Redact tabs 2, 3, 4 text
for txt in ['26', 'structured survey', 'respondents', '8', 'semi-structured', 'interviews', '4', 'live observational', 'study sessions']:
    for r in page4.search_for(txt):
        page4.add_redact_annot(r)

# Redact images of tabs 2, 3, 4 by applying a clean rounded container over them
page4.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Draw a clean rounded card replacing cards 2, 3, 4
card_rect = fitz.Rect(390, 218, 1406, 658)
shape4 = page4.new_shape()
shape4.draw_rect(card_rect, radius=0.03)
shape4.finish(fill=(0.94, 0.96, 0.99), color=(0.82, 0.88, 0.95), width=2)
shape4.commit()

# Insert questions inside the card
q_title = "Core Primary Research Questions Explored (32 Participants):"
shape4_t = page4.new_shape()
page4.insert_text(fitz.Point(420, 275), q_title, fontsize=26, fontname="helv", color=NAVY_TEXT)

questions_text = (
    "Q1: Where does your comprehension usually break down when reading complex slides?\n\n"
    "Q2: Why do you avoid emailing professors or TAs for quick clarifications during self-study?\n\n"
    "Q3: What causes the most friction when switching between slides and external search tools?\n\n"
    "Q4: How does exposure of personal phone numbers in group chats affect doubt asking?"
)
page4.insert_textbox(
    fitz.Rect(420, 310, 1370, 630),
    questions_text,
    fontsize=21,
    fontname="helv",
    color=(0.12, 0.22, 0.35)
)

# =====================================================================
# SLIDE 6: Update Point 1, remove Points 3 & 4, keep clean 1, 2, 3
# =====================================================================
page6 = doc[5]

# Redact all 5 text items and numbers 3, 4, 5
for txt in [
    'Students struggle silently because asking',
    'outside class means formal emails or',
    'interrupting a large lecture.',
    'They avoid asking publicly because',
    'they fear embarrassment.',
    'LMS forums feel disconnected from slides and require tedious location descriptions.',
    'Group chats expose phone numbers and add personal-life spam.',
    'Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.',
    '3', '4', '5'
]:
    for r in page6.search_for(txt):
        page6.add_redact_annot(r)

page6.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Cover badges 4 & 5 cleanly with background color (0.09, 0.165, 0.263)
shape6 = page6.new_shape()
shape6.draw_rect(fitz.Rect(40, 550, 115, 750))
shape6.finish(fill=(0.09, 0.165, 0.263), color=None)
shape6.commit()

# Point 1 (badge 1 is already at y~222)
page6.insert_textbox(
    fitz.Rect(128, 205, 640, 315),
    "Students struggle silently because they fear judgment and lack immediate in-context clarification.",
    fontsize=24,
    fontname="helv",
    color=WHITE
)

# Point 2 (badge 2 is already at y~338)
page6.insert_textbox(
    fitz.Rect(128, 335, 640, 430),
    "They avoid asking publicly because they fear embarrassment and appearing behind peers.",
    fontsize=24,
    fontname="helv",
    color=WHITE
)

# Point 3 (reuse badge 3 at y~454)
page6.insert_text(fitz.Point(68, 485), "3", fontsize=38, fontname="helv", color=NAVY_TEXT)
page6.insert_textbox(
    fitz.Rect(128, 450, 640, 550),
    "Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.",
    fontsize=24,
    fontname="helv",
    color=WHITE
)

# =====================================================================
# SLIDE 7: Change 92% to 90–95%
# =====================================================================
page7 = doc[6]
for r in page7.search_for('92%'):
    page7.add_redact_annot(r)

page7.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
page7.insert_text(fitz.Point(67, 275), "90–95%", fontsize=76, fontname="helv", color=TEAL)

# =====================================================================
# SLIDE 11: Simplify Prioritization into easy, plain text
# =====================================================================
page11 = doc[10]

for txt in [
    'Major projects:', 'coordinate slide pins', 'and a teacher', 'confusion heatmap.',
    'Quick wins:', 'inline AI modes,', 'anonymous flagging,', 'and one-click', 'self-resolution.',
    'Deferred to v2.0:', 'VR avatars and', 'automated voice', 'dubbing.'
]:
    for r in page11.search_for(txt):
        page11.add_redact_annot(r)

page11.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Insert plain easy text inside the cards
page11.insert_textbox(
    fitz.Rect(825, 80, 1085, 230),
    "Core Priorities:\n• Coordinate slide doubt pins\n• Pre-class confusion heatmap",
    fontsize=22,
    fontname="helv",
    color=NAVY_TEXT
)

page11.insert_textbox(
    fitz.Rect(1135, 80, 1395, 260),
    "Quick Wins:\n• Inline AI explanation modes\n• Anonymous doubt flagging\n• 1-Click resolution ('I Understand!')",
    fontsize=20,
    fontname="helv",
    color=NAVY_TEXT
)

page11.insert_textbox(
    fitz.Rect(1135, 320, 1395, 470),
    "Deferred to v2.0:\n• 3D VR avatars & audio dubbing\n(Omitted to keep scope focused)",
    fontsize=20,
    fontname="helv",
    color=NAVY_TEXT
)

# =====================================================================
# SLIDE 14: Future Tense Objectives, Remove SUS Benchmark Box
# =====================================================================
page14 = doc[13]

for txt in [
    'Task A · AI explanation', '31.2', 'average: 31.2 seconds',
    'Task B · Pin and resolve', '36.0', 'average: 36.0 seconds',
    '0.4', 'Average: 0.4',
    '84.5', 'Grade A', 'Top 10th percentile',
    'Standard industry SUS benchmark:', '68.0'
]:
    for r in page14.search_for(txt):
        page14.add_redact_annot(r)

page14.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

# Cover the benchmark area on the right side of the bottom card cleanly
shape14 = page14.new_shape()
shape14.draw_rect(fitz.Rect(930, 580, 1390, 740))
# Fill with card background color #eef5fc = (0.933, 0.961, 0.988)
shape14.finish(fill=(0.933, 0.961, 0.988), color=None)
shape14.commit()

# Task A
page14.insert_text(fitz.Point(78, 325), "Task A · AI Tutor", fontsize=22, fontname="helv", color=NAVY_TEXT)
page14.insert_text(fitz.Point(78, 415), "~30s", fontsize=80, fontname="helv", color=TEAL)
page14.insert_text(fitz.Point(78, 475), "Target: ~30-35 seconds", fontsize=20, fontname="helv", color=NAVY_TEXT)

# Task B
page14.insert_text(fitz.Point(382, 325), "Task B · Pin & Resolve", fontsize=22, fontname="helv", color=NAVY_TEXT)
page14.insert_text(fitz.Point(382, 415), "~35s", fontsize=80, fontname="helv", color=TEAL)
page14.insert_text(fitz.Point(382, 475), "Target: ~35-40 seconds", fontsize=20, fontname="helv", color=NAVY_TEXT)

# Task Errors
page14.insert_text(fitz.Point(673, 415), "<1.0", fontsize=80, fontname="helv", color=TEAL)
page14.insert_text(fitz.Point(673, 475), "Target: < 1.0 errors/flow", fontsize=20, fontname="helv", color=NAVY_TEXT)

# Bottom SUS Card (Future Tense Objectives)
page14.insert_text(fitz.Point(88, 590), "Target System Usability Scale (SUS) Score:", fontsize=28, fontname="helv", color=NAVY_TEXT)
page14.insert_text(fitz.Point(88, 690), "80–84", fontsize=105, fontname="helv", color=TEAL)
page14.insert_text(fitz.Point(400, 665), "/ 100", fontsize=52, fontname="helv", color=NAVY_TEXT)
page14.insert_text(fitz.Point(560, 645), "Target: Grade A", fontsize=48, fontname="helv", color=TEAL)
page14.insert_text(fitz.Point(560, 700), "Expected High Acceptability Tier", fontsize=26, fontname="helv", color=NAVY_TEXT)

doc.save(OUT_PDF)
print(f"SUCCESS: Generated pure vector {OUT_PDF}")
