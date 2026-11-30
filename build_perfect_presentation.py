import os
import fitz
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = r'e:\Antigravity Projects\LMS 2.0'
SRC_PDF = r'C:\Users\suman\.gemini\antigravity\brain\4e3cb5e9-def8-4ce5-af29-c0466c203084\.user_uploaded\media_1796068240401_39957902.pdf'
OUT_PDF = os.path.join(BASE_DIR, 'LMS_2.0_Updated_Presentation.pdf')
OUT_PPTX = os.path.join(BASE_DIR, 'LMS_2.0_Updated_Presentation.pptx')
BG_DIR = os.path.join(BASE_DIR, 'clean_slide_bgs')
os.makedirs(BG_DIR, exist_ok=True)

# =====================================================================
# STEP 1: CREATE CLEAN BASE PDF (REMOVING OLD TEXT & GRAPHICS)
# =====================================================================
doc = fitz.open(SRC_PDF)

TEAL = (0.08, 0.70, 0.63)       # #14b2a0
WHITE = (1.0, 1.0, 1.0)
NAVY = (0.06, 0.15, 0.25)        # #0f263f
MUTED = (0.65, 0.75, 0.85)

# --- SLIDE 1 ---
p1 = doc[0]
for txt in ['The Slide', 'That', 'Skips a Step', 'LMS 2.0:', 'In-Context Interactive AI &',
            'Collaborative Social Learning Platform', 'CSD233 Design Thinking · CA2 Group Project']:
    for r in p1.search_for(txt):
        p1.add_redact_annot(r)
p1.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

p1.insert_text(fitz.Point(60, 240), "LMS 2.0", fontsize=110, fontname="helv", color=TEAL)
p1.insert_text(fitz.Point(60, 320), "In-Context Interactive AI & Collaborative Social Learning", fontsize=26, fontname="helv", color=WHITE)
p1.insert_text(fitz.Point(60, 380), "CSD233 Design Thinking · CA2 Master Project", fontsize=22, fontname="helv", color=MUTED)
p1.insert_text(fitz.Point(60, 420), "Team No. 5 · Mentor: Prof. Anupriya Sharma", fontsize=20, fontname="helv", color=MUTED)

# --- SLIDE 2 ---
p2 = doc[1]
for txt in ['CSD233 Design Thinking • CA2 Master', 'Project, 30 marks',
            'General University STEM / Computing', 'Lecture Series',
            'Prof. Kamaljeet Kaur Dhillon']:
    for r in p2.search_for(txt):
        p2.add_redact_annot(r)
p2.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

p2_prob = (
    "• Problem Statement: University students encounter severe cognitive blockers\n"
    "  during self-study, but hesitate to ask doubts due to fear of peer judgment,\n"
    "  formal email friction, and lost slide context."
)
p2.insert_textbox(fitz.Rect(92, 355, 650, 525), p2_prob, fontsize=20, fontname="helv", color=WHITE)
p2.insert_text(fitz.Point(365, 768), "Prof. Anupriya Sharma", fontsize=22, fontname="helv", color=NAVY)

# --- SLIDE 4 ---
p4 = doc[3]
for txt in ['26', 'structured survey', 'respondents', '8', 'semi-structured', 'interviews', '4', 'live observational', 'study sessions']:
    for r in p4.search_for(txt):
        p4.add_redact_annot(r)
p4.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

card_rect4 = fitz.Rect(390, 218, 1406, 658)
s4 = p4.new_shape()
s4.draw_rect(card_rect4, radius=0.03)
s4.finish(fill=(0.94, 0.96, 0.99), color=(0.82, 0.88, 0.95), width=2)
s4.commit()

p4.insert_text(fitz.Point(420, 275), "Primary Research Questions Explored (32 Campus Participants):", fontsize=25, fontname="helv", color=NAVY)
q_text = (
    "Q1: Where does your comprehension usually break down when reading complex slides?\n\n"
    "Q2: Why do you avoid emailing professors or TAs for quick clarifications during self-study?\n\n"
    "Q3: What causes the most friction when switching between slides and external search tools?\n\n"
    "Q4: How does exposure of personal phone numbers in group chats affect doubt asking?"
)
p4.insert_textbox(fitz.Rect(420, 310, 1370, 630), q_text, fontsize=20, fontname="helv", color=(0.10, 0.20, 0.32))

# --- SLIDE 6 ---
p6 = doc[5]
for txt in [
    'Students struggle silently because asking', 'outside class means formal emails or', 'interrupting a large lecture.',
    'They avoid asking publicly because', 'they fear embarrassment.',
    'LMS forums feel disconnected from slides and require tedious location descriptions.',
    'Group chats expose phone numbers and add personal-life spam.',
    'Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.',
    '4', '5'
]:
    for r in p6.search_for(txt):
        p6.add_redact_annot(r)
p6.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

s6 = p6.new_shape()
s6.draw_rect(fitz.Rect(40, 545, 650, 770))
s6.finish(fill=(0.09, 0.165, 0.263), color=None)
s6.commit()

p6.insert_textbox(fitz.Rect(128, 215, 630, 310), "Students struggle silently because they fear judgment and lack immediate clarification.", fontsize=20, fontname="helv", color=WHITE)
p6.insert_textbox(fitz.Rect(128, 335, 630, 430), "They avoid asking publicly because they fear embarrassment and peer scrutiny.", fontsize=20, fontname="helv", color=WHITE)
p6.insert_textbox(fitz.Rect(128, 455, 630, 560), "Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.", fontsize=20, fontname="helv", color=WHITE)

# --- SLIDE 7 ---
p7 = doc[6]
for r in p7.search_for('92%'):
    p7.add_redact_annot(r)
p7.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
p7.insert_text(fitz.Point(67, 275), "90 - 95%", fontsize=60, fontname="helv", color=TEAL)

# --- SLIDE 11 ---
p11 = doc[10]
for txt in [
    'Major projects:', 'coordinate slide pins', 'and a teacher', 'confusion heatmap.',
    'Quick wins:', 'inline AI modes,', 'anonymous flagging,', 'and one-click', 'self-resolution.',
    'Deferred to v2.0:', 'VR avatars and', 'automated voice', 'dubbing.'
]:
    for r in p11.search_for(txt):
        p11.add_redact_annot(r)
p11.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

p11.insert_textbox(fitz.Rect(825, 80, 1085, 230), "Core Priorities:\n• Coordinate slide pins\n• Teacher heatmap", fontsize=20, fontname="helv", color=NAVY)
p11.insert_textbox(fitz.Rect(1135, 80, 1395, 250), "Quick Wins:\n• Inline AI explanation\n• Anonymous flagging\n• 1-Click resolution", fontsize=19, fontname="helv", color=NAVY)
p11.insert_textbox(fitz.Rect(1135, 320, 1395, 470), "Deferred to v2.0:\n• 3D VR avatars\n• Audio dubbing\n(Avoid scope creep)", fontsize=19, fontname="helv", color=NAVY)

# --- SLIDE 14 ---
p14 = doc[13]
all_14 = [
    'Task A · AI explanation', '31.2', 'average: 31.2 seconds',
    'Task B · Pin and resolve', '36.0', 'average: 36.0 seconds',
    'Task errors', '0.4', 'Average: 0.4',
    'System Usability Scale', '84.5', '/ 100', 'Grade A', 'Top 10th percentile',
    'Standard industry SUS benchmark:', '68.0'
]
for txt in all_14:
    for r in p14.search_for(txt):
        p14.add_redact_annot(r)
p14.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

p14.insert_text(fitz.Point(78, 325), "Task A · AI Tutor Target", fontsize=20, fontname="helv", color=NAVY)
p14.insert_text(fitz.Point(78, 415), "~30s", fontsize=70, fontname="helv", color=TEAL)
p14.insert_text(fitz.Point(78, 475), "Target: 30-35s completion", fontsize=18, fontname="helv", color=NAVY)

p14.insert_text(fitz.Point(382, 325), "Task B · Doubt Pin Target", fontsize=20, fontname="helv", color=NAVY)
p14.insert_text(fitz.Point(382, 415), "~35s", fontsize=70, fontname="helv", color=TEAL)
p14.insert_text(fitz.Point(382, 475), "Target: 35-40s completion", fontsize=18, fontname="helv", color=NAVY)

p14.insert_text(fitz.Point(673, 325), "Task Errors Target", fontsize=20, fontname="helv", color=NAVY)
p14.insert_text(fitz.Point(673, 415), "< 1.0", fontsize=70, fontname="helv", color=TEAL)
p14.insert_text(fitz.Point(673, 475), "Target: < 1.0 error/flow", fontsize=18, fontname="helv", color=NAVY)

p14.insert_text(fitz.Point(88, 595), "Target System Usability Scale (SUS) Score:", fontsize=26, fontname="helv", color=NAVY)
p14.insert_text(fitz.Point(88, 695), "80 - 84", fontsize=90, fontname="helv", color=TEAL)
p14.insert_text(fitz.Point(420, 675), "/ 100", fontsize=44, fontname="helv", color=NAVY)
p14.insert_text(fitz.Point(570, 650), "Target: Grade A", fontsize=40, fontname="helv", color=TEAL)
p14.insert_text(fitz.Point(570, 695), "Expected High Usability Tier", fontsize=22, fontname="helv", color=NAVY)

doc.save(OUT_PDF)
print(f"SUCCESS: Generated vector PDF {OUT_PDF}")


# =====================================================================
# STEP 2: BUILD CLEAN BACKGROUNDS FOR EDITABLE PPTX (NO BAKED-IN EDITED TEXT)
# =====================================================================
# For PowerPoint, we want the background image for each modified slide
# to have the edited area BLANK so that the native PPTX text box is the ONLY text!
doc_clean = fitz.open(SRC_PDF)

# Slide 1 blank bg (remove old title, do not insert text on image)
for txt in ['The Slide', 'That', 'Skips a Step', 'LMS 2.0:', 'In-Context Interactive AI &',
            'Collaborative Social Learning Platform', 'CSD233 Design Thinking · CA2 Group Project']:
    for r in doc_clean[0].search_for(txt):
        doc_clean[0].add_redact_annot(r)
doc_clean[0].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
doc_clean[0].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_1.png'))

# Slide 2 blank bg
for txt in ['CSD233 Design Thinking • CA2 Master', 'Project, 30 marks',
            'General University STEM / Computing', 'Lecture Series',
            'Prof. Kamaljeet Kaur Dhillon']:
    for r in doc_clean[1].search_for(txt):
        doc_clean[1].add_redact_annot(r)
doc_clean[1].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
doc_clean[1].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_2.png'))

# Slide 4 blank bg (remove tabs 2, 3, 4)
for txt in ['26', 'structured survey', 'respondents', '8', 'semi-structured', 'interviews', '4', 'live observational', 'study sessions']:
    for r in doc_clean[3].search_for(txt):
        doc_clean[3].add_redact_annot(r)
doc_clean[3].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
# draw the clean light card container on bg_4
card_r4 = fitz.Rect(390, 218, 1406, 658)
s4_bg = doc_clean[3].new_shape()
s4_bg.draw_rect(card_r4, radius=0.03)
s4_bg.finish(fill=(0.94, 0.96, 0.99), color=(0.82, 0.88, 0.95), width=2)
s4_bg.commit()
doc_clean[3].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_4.png'))

# Slide 6 blank bg
for txt in [
    'Students struggle silently because asking', 'outside class means formal emails or', 'interrupting a large lecture.',
    'They avoid asking publicly because', 'they fear embarrassment.',
    'LMS forums feel disconnected from slides and require tedious location descriptions.',
    'Group chats expose phone numbers and add personal-life spam.',
    'Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.',
    '4', '5'
]:
    for r in doc_clean[5].search_for(txt):
        doc_clean[5].add_redact_annot(r)
doc_clean[5].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
s6_bg = doc_clean[5].new_shape()
s6_bg.draw_rect(fitz.Rect(40, 545, 650, 770))
s6_bg.finish(fill=(0.09, 0.165, 0.263), color=None)
s6_bg.commit()
doc_clean[5].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_6.png'))

# Slide 7 blank bg
for r in doc_clean[6].search_for('92%'):
    doc_clean[6].add_redact_annot(r)
doc_clean[6].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
doc_clean[6].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_7.png'))

# Slide 11 blank bg
for txt in [
    'Major projects:', 'coordinate slide pins', 'and a teacher', 'confusion heatmap.',
    'Quick wins:', 'inline AI modes,', 'anonymous flagging,', 'and one-click', 'self-resolution.',
    'Deferred to v2.0:', 'VR avatars and', 'automated voice', 'dubbing.'
]:
    for r in doc_clean[10].search_for(txt):
        doc_clean[10].add_redact_annot(r)
doc_clean[10].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
doc_clean[10].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_11.png'))

# Slide 14 blank bg
for txt in all_14:
    for r in doc_clean[13].search_for(txt):
        doc_clean[13].add_redact_annot(r)
doc_clean[13].apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
doc_clean[13].get_pixmap(dpi=150).save(os.path.join(BG_DIR, 'bg_14.png'))

# Remaining slides: use original clean rendering
for s_num in [3, 5, 8, 9, 10, 12, 13, 15]:
    doc_clean[s_num - 1].get_pixmap(dpi=150).save(os.path.join(BG_DIR, f'bg_{s_num}.png'))


# =====================================================================
# STEP 3: ASSEMBLE 100% NATIVE, FULLY EDITABLE POWERPOINT PRESENTATION
# =====================================================================
prs = pptx.Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

TEAL_C = RGBColor(65, 213, 179)
WHITE_C = RGBColor(255, 255, 255)
NAVY_C = RGBColor(15, 38, 63)
MUTED_C = RGBColor(160, 185, 210)

for s in range(1, 16):
    slide = prs.slides.add_slide(blank_layout)
    bg_img_path = os.path.join(BG_DIR, f'bg_{s}.png')
    slide.shapes.add_picture(bg_img_path, 0, 0, width=Inches(13.333), height=Inches(7.5))
    
    if s == 1:
        # Huge editable LMS 2.0
        tb = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(6.5), Inches(1.8))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = "LMS 2.0"
        p.font.name = "Segoe UI"
        p.font.size = Pt(76)
        p.font.bold = True
        p.font.color.rgb = TEAL_C
        
        # Subtitle & details
        tb_sub = slide.shapes.add_textbox(Inches(0.55), Inches(2.8), Inches(6.2), Inches(2.2))
        tf_sub = tb_sub.text_frame
        tf_sub.word_wrap = True
        p = tf_sub.paragraphs[0]
        p.text = "In-Context Interactive AI &\nCollaborative Social Learning Platform"
        p.font.name = "Segoe UI"
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = WHITE_C
        
        p2 = tf_sub.add_paragraph()
        p2.text = "\nCSD233 Design Thinking · CA2 Master Project\nTeam No. 5 · Mentor: Prof. Anupriya Sharma"
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(16)
        p2.font.color.rgb = MUTED_C
        
    elif s == 2:
        tb_prob = slide.shapes.add_textbox(Inches(0.8), Inches(3.2), Inches(5.8), Inches(1.8))
        tf_prob = tb_prob.text_frame
        tf_prob.word_wrap = True
        p = tf_prob.paragraphs[0]
        p.text = "• Problem Statement: University students encounter severe cognitive blockers during self-study, but hesitate to ask doubts due to fear of peer judgment, formal email friction, and lost slide context."
        p.font.name = "Segoe UI"
        p.font.size = Pt(16)
        p.font.color.rgb = WHITE_C
        
        tb_men = slide.shapes.add_textbox(Inches(3.3), Inches(6.8), Inches(3.5), Inches(0.5))
        p = tb_men.text_frame.paragraphs[0]
        p.text = "Prof. Anupriya Sharma"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        
    elif s == 4:
        tb_q = slide.shapes.add_textbox(Inches(3.8), Inches(2.1), Inches(9.0), Inches(4.0))
        tf_q = tb_q.text_frame
        tf_q.word_wrap = True
        p = tf_q.paragraphs[0]
        p.text = "Primary Research Questions Explored (32 Campus Participants):"
        p.font.name = "Segoe UI"
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        p.space_after = Pt(12)
        
        qs = [
            "Q1: Where does your comprehension usually break down when reading complex slides?",
            "Q2: Why do you avoid emailing professors or TAs for quick clarifications during self-study?",
            "Q3: What causes the most friction when switching between slides and external search tools?",
            "Q4: How does exposure of personal phone numbers in group chats affect doubt asking?"
        ]
        for q in qs:
            pq = tf_q.add_paragraph()
            pq.text = q
            pq.font.name = "Segoe UI"
            pq.font.size = Pt(14)
            pq.font.color.rgb = NAVY_C
            pq.space_after = Pt(8)
            
    elif s == 6:
        tb6 = slide.shapes.add_textbox(Inches(1.2), Inches(1.9), Inches(5.0), Inches(3.5))
        tf6 = tb6.text_frame
        tf6.word_wrap = True
        
        pts6 = [
            ("Students struggle silently because they fear judgment and lack immediate clarification.", 0),
            ("They avoid asking publicly because they fear embarrassment and peer scrutiny.", 12),
            ("Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.", 12)
        ]
        for idx, (txt, sp) in enumerate(pts6):
            p = tf6.paragraphs[0] if idx == 0 else tf6.add_paragraph()
            p.text = txt
            p.font.name = "Segoe UI"
            p.font.size = Pt(15)
            p.font.color.rgb = WHITE_C
            if sp > 0:
                p.space_before = Pt(sp)
                
    elif s == 7:
        tb7 = slide.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(2.8), Inches(1.0))
        p = tb7.text_frame.paragraphs[0]
        p.text = "90 - 95%"
        p.font.name = "Segoe UI"
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = TEAL_C
        
    elif s == 11:
        # Card 1
        tb11_1 = slide.shapes.add_textbox(Inches(7.6), Inches(0.7), Inches(2.6), Inches(1.5))
        tf1 = tb11_1.text_frame
        tf1.word_wrap = True
        p = tf1.paragraphs[0]
        p.text = "Core Priorities:\n• Coordinate slide pins\n• Teacher heatmap"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        
        # Card 2
        tb11_2 = slide.shapes.add_textbox(Inches(10.5), Inches(0.7), Inches(2.6), Inches(1.5))
        tf2 = tb11_2.text_frame
        tf2.word_wrap = True
        p = tf2.paragraphs[0]
        p.text = "Quick Wins:\n• Inline AI explanation\n• Anonymous flagging\n• 1-Click resolution"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        
        # Card 3
        tb11_3 = slide.shapes.add_textbox(Inches(10.5), Inches(3.0), Inches(2.6), Inches(1.5))
        tf3 = tb11_3.text_frame
        tf3.word_wrap = True
        p = tf3.paragraphs[0]
        p.text = "Deferred to v2.0:\n• 3D VR avatars\n• Audio dubbing\n(Avoid scope creep)"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        
    elif s == 14:
        # Task A
        tb14_a = slide.shapes.add_textbox(Inches(0.7), Inches(2.8), Inches(2.6), Inches(1.8))
        tf_a = tb14_a.text_frame
        p = tf_a.paragraphs[0]
        p.text = "Task A · AI Tutor Target\n~30s\nTarget: 30-35s completion"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.color.rgb = NAVY_C
        
        # Task B
        tb14_b = slide.shapes.add_textbox(Inches(3.5), Inches(2.8), Inches(2.6), Inches(1.8))
        tf_b = tb14_b.text_frame
        p = tf_b.paragraphs[0]
        p.text = "Task B · Doubt Pin Target\n~35s\nTarget: 35-40s completion"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.color.rgb = NAVY_C
        
        # Task Errors
        tb14_e = slide.shapes.add_textbox(Inches(6.2), Inches(2.8), Inches(2.2), Inches(1.8))
        tf_e = tb14_e.text_frame
        p = tf_e.paragraphs[0]
        p.text = "Task Errors Target\n< 1.0\nTarget: < 1.0 error/flow"
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.color.rgb = NAVY_C
        
        # SUS bottom
        tb14_sus = slide.shapes.add_textbox(Inches(0.8), Inches(5.2), Inches(11.5), Inches(1.8))
        tf_sus = tb14_sus.text_frame
        p = tf_sus.paragraphs[0]
        p.text = "Target System Usability Scale (SUS) Score:   80 - 84 / 100   (Target: Grade A)"
        p.font.name = "Segoe UI"
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = NAVY_C
        p2 = tf_sus.add_paragraph()
        p2.text = "Expected High Usability Tier · Focuses on immediate student comprehension and zero tab switching."
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(14)
        p2.font.color.rgb = NAVY_C

prs.save(OUT_PPTX)
print(f"SUCCESS: Generated flawless editable PowerPoint {OUT_PPTX}")
