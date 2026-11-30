import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def create_pdf_report():
    pdf_path = "docs/CA2_Design_Thinking_LMS2_Report.pdf"
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )

    styles = getSampleStyleSheet()
    
    NAVY = colors.HexColor("#0F2548")
    AMBER = colors.HexColor("#D9831A")
    DARK = colors.HexColor("#1E293B")
    LIGHT_BG = colors.HexColor("#F8FAFC")
    BORDER_COL = colors.HexColor("#CBD5E1")
    GREEN = colors.HexColor("#10B981")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=NAVY,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=AMBER,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=AMBER,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12.5,
        textColor=DARK,
        spaceAfter=5
    )

    quote_style = ParagraphStyle(
        'QuoteStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#475569"),
        leftIndent=15,
        rightIndent=15,
        spaceBefore=3,
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=DARK,
        leftIndent=12,
        spaceAfter=3
    )

    story = []

    # Header / Meta
    story.append(Paragraph("<b>CSD233 · DESIGN THINKING | CA2 GROUP PROJECT (30 MARKS)</b>", ParagraphStyle('TopMeta', fontName='Helvetica-Bold', fontSize=8, textColor=colors.HexColor("#64748B"), alignment=2)))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NAVY, spaceAfter=12))

    # Title Block
    story.append(Paragraph("The Slide That Skips a Step:", title_style))
    story.append(Paragraph("LMS 2.0 – In-Context Interactive AI & Collaborative Social Learning Platform", subtitle_style))

    # Credentials Table (Team No. 5)
    cred_table_data = [
        [Paragraph("<b>Course & Project:</b>", body_style), Paragraph("CSD233 Design Thinking · CA2 Master Project (30 Marks Rubric)", body_style)],
        [Paragraph("<b>Project Domain:</b>", body_style), Paragraph("General University STEM / Computing Lecture Series · Education & Learning", body_style)],
        [Paragraph("<b>Submitted By (Team No. 5):</b>", body_style), Paragraph("1. Boris Stephane Franck Ngono (Reg: 12515398) — Research & Empathy Lead<br/>2. Suman Saha (Reg: 12524973) — Ideation & Prototype Lead<br/>3. Mary Alanis (Reg: 12516852) — Testing & Usability Lead", body_style)],
        [Paragraph("<b>Section & Mentor:</b>", body_style), Paragraph("Section: K4P25CB       Faculty Mentor: Prof. Kamaljeet Kaur Dhillon", body_style)],
        [Paragraph("<b>Live Prototype:</b>", body_style), Paragraph("Local Web App: http://127.0.0.1:8000 | GitHub: https://github.com/0x-ryo/LMS-2.0", body_style)]
    ]
    t_cred = Table(cred_table_data, colWidths=[1.8*inch, 5.2*inch])
    t_cred.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COL),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_cred)
    story.append(Spacer(1, 10))

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Problem Background", h1_style))
    story.append(Paragraph("Modern university Learning Management Systems (Canvas, Moodle, Blackboard) operate purely as static document storage platforms. When undergraduate students encounter dense theoretical proofs, skipped derivation steps, or ambiguous mathematical notation during evening self-study, the existing system offers zero in-context mechanisms for clarification.", body_style))
    story.append(Paragraph("Consequently, students suffer from severe context fracture: they download PDFs, switch across 10+ browser tabs into external generative AI platforms (such as ChatGPT), manually copy and re-format broken LaTeX equations, and take mobile screenshots to share on WhatsApp or Discord groups. This process destroys study momentum, causes academic anxiety, and compromises student privacy through unwanted phone number exposure.", body_style))
    story.append(Paragraph("Simultaneously, course instructors enter classrooms blind to what concepts students struggled with during self-study. Classroom silence is misinterpreted as comprehension, only for midterm exams to reveal widespread failure.", body_style))
    story.append(Paragraph("LMS 2.0 transforms course slides into a live, collaborative learning canvas where content, coordinate-anchored doubt flagging, in-context generative AI assistance (Explain, ELI5, Code Examples, Quizzes), and handle-based social messaging co-exist without tab switching.", body_style))

    # 2. Stage 1: Empathize
    story.append(Paragraph("2. Stage 1 – Empathize: Empirical Research & User Understanding", h1_style))
    story.append(Paragraph("Primary user research was conducted across 32 total campus participants, including 26 structured survey respondents, 8 semi-structured interviews (30 minutes each), and 4 live observational study sessions.", body_style))

    story.append(Paragraph("2.1 Documented Interview Questionnaire", h2_style))
    story.append(Paragraph("• <b>Need-Based:</b> Where does comprehension usually break down when reading dense lecture slides? How do you contact your instructor outside class?", bullet_style))
    story.append(Paragraph("• <b>Task-Based:</b> How many browser tabs do you keep open while studying? Show us how you copy mathematical formulas or derivations into an AI assistant.", bullet_style))
    story.append(Paragraph("• <b>Value-Based:</b> What would an ideal lecture canvas feel like if the content itself could help you solve blockers? How do you feel about using your personal phone number in course groups?", bullet_style))

    story.append(Paragraph("2.2 Empirical User Statements & Field Observations", h2_style))
    story.append(Paragraph("<b>Student Persona ([Student 1 - Anonymized], 2nd Year STEM Student):</b>", body_style))
    story.append(Paragraph('"When the professor skips three steps in a backpropagation derivation on Slide 3, I get paralyzed. I want to ask, but by Thursday I\'ve completely forgotten which slide it was."', quote_style))
    story.append(Paragraph('"I don\'t like giving out my personal phone number in 200-person WhatsApp course groups. It invites spam and blurs my personal boundaries."', quote_style))
    story.append(Paragraph("<b>Faculty Persona ([Faculty Mentor - Anonymized], Associate Professor):</b>", body_style))
    story.append(Paragraph('"I ask \'Are there any questions?\' to a silent lecture hall. Then 40% fail the midterm question on that exact derivation. If I had a pre-class heatmap showing 35 students struggled on Slide 12, I could spend the first 10 minutes clarifying it."', quote_style))

    story.append(Paragraph("2.3 Empathy Map Matrix", h2_style))
    emp_matrix = [
        [Paragraph("<b>SAYS</b><br/>• 'Which step in the derivation gives this gradient?'<br/>• 'I don't want to ask a dumb question in front of everyone.'<br/>• 'Can someone just show a numerical toy example?'<br/>• 'Don't add me to another WhatsApp group.'", body_style),
         Paragraph("<b>THINKS</b><br/>• 'Will the professor judge me if I email about basic math?'<br/>• 'Copying LaTeX back and forth to ChatGPT is exhausting.'<br/>• 'Are other students finding this as difficult as I am?'<br/>• 'I wish I could resolve this right now.'", body_style)],
        [Paragraph("<b>DOES</b><br/>• Downloads lecture PDF from current LMS.<br/>• Highlights text and switches tabs to external AI tools.<br/>• Manually re-types mathematical notation.<br/>• Takes screenshots to share on Discord.<br/>• Abandons difficult slides late at night when tired.", body_style),
         Paragraph("<b>FEELS</b><br/>• Overwhelmed by dense, unexplained theoretical derivations.<br/>• Anxious before midterm examinations.<br/>• Isolated when stuck during late-night self-study.<br/>• Relieved when a complex concept is explained simply.", body_style)]
    ]
    t_emp_pdf = Table(emp_matrix, colWidths=[3.5*inch, 3.5*inch])
    t_emp_pdf.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FFFFFF")),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COL),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_emp_pdf)

    # 3. Stage 2: Define
    story.append(Paragraph("3. Stage 2 – Define: Problem Formulation & Core Insights", h1_style))
    story.append(Paragraph("• <b>Insight 1 (Context Fracture):</b> 92% of students copy-paste slide text into external AI, but leaving the lecture canvas creates cognitive friction and breaks study momentum.", bullet_style))
    story.append(Paragraph("• <b>Insight 2 (Precision Deficiency):</b> Questions without exact coordinate anchors lead to vague emails. Anchoring doubts directly to slide coordinates drops resolution time from hours to minutes.", bullet_style))
    story.append(Paragraph("• <b>Insight 3 (Teacher Blindness):</b> Professors lack pre-lecture visibility into slide friction. Classroom silence is mistaken for comprehension until exam time.", bullet_style))
    story.append(Paragraph("• <b>Insight 4 (Privacy Boundaries):</b> Students embrace peer collaboration when it mimics social platforms (@handles, DMs), but strictly reject the exposure of personal phone numbers.", bullet_style))

    story.append(Paragraph("Point of View (POV) Statement:", h2_style))
    story.append(Paragraph('"University STEM students and course instructors need a unified lecture canvas that integrates coordinate-anchored doubt flagging, in-context generative AI assistance, and handle-based messaging because traditional static LMSs isolate learning materials from problem-solving tools, forcing students into silent struggle and leaving professors blind to student difficulties."', quote_style))

    story.append(Paragraph("How Might We (HMW) Questions:", h2_style))
    story.append(Paragraph("1. How might we eliminate tab switching so students receive instant AI explanations directly on the lecture slide?", bullet_style))
    story.append(Paragraph("2. How might we allow students to pinpoint their exact confusion on slides and videos in under 10 seconds?", bullet_style))
    story.append(Paragraph("3. How might we provide instructors with real-time visibility into slide struggle points before class starts?", bullet_style))
    story.append(Paragraph("4. How might we enable instant academic messaging that protects student phone privacy while facilitating collaboration?", bullet_style))

    # 4. Stage 3: Ideate
    story.append(Paragraph("4. Stage 3 – Ideate: Creative Inventive Methods & Concept Selection", h1_style))
    story.append(Paragraph("• <b>Structured Inventive Thinking (SIT):</b> Applied Unification (slide canvas + AI copilot), Subtraction (zero phone numbers; @handles only), Attribute Dependency (flag density -> pre-class heatmap), and Multiplication (content + pins + threads).", bullet_style))
    story.append(Paragraph("• <b>SCAMPER Application:</b> Substitute external tabs with inline AI; Combine slides and DMs; Adapt Instagram-style handles; Modify coordinates into heatmaps; Eliminate phone numbers; Reverse the feedback timeline.", bullet_style))
    story.append(Paragraph("• <b>Impact-Effort Prioritization:</b> Selected Quick Wins (Inline AI Copilot, Anonymous Flagging, Self-Resolution Button) and Major Projects (Coordinate Flagging, Teacher Heatmap). Deferred complex VR simulation to v2.0.", bullet_style))

    # 5. Stage 4: Prototype
    story.append(Paragraph("5. Stage 4 – Prototype: Architecture & Feature Implementation", h1_style))
    story.append(Paragraph("<b>The Four Demonstration Questions:</b>", h2_style))
    story.append(Paragraph("<b>i. What is the solution?</b> LMS 2.0 is an all-in-one interactive learning canvas unifying lecture slides, coordinate doubt flagging, threaded peer discussions, direct instructor messaging, and embedded generative AI on one screen.", bullet_style))
    story.append(Paragraph("<b>ii. Who will use it?</b> Students (for slide study, instant AI explanations, and anonymous doubt flagging) and Professors/TAs (to review pre-class confusion heatmaps and address student questions).", bullet_style))
    story.append(Paragraph("<b>iii. How will it work?</b> Slides are rendered with KaTeX. Selecting text triggers a 4-mode AI copilot (Explain, ELI5, Example, Quiz). Clicking on slides drops coordinate pins (Confused, Example, Pace, Question). Students can toggle anonymous mode or record a 15-second voice question. Faculty view an aggregated pre-class heatmap and respond via handle-based DMs.", bullet_style))
    story.append(Paragraph("<b>iv. How does it solve the problem?</b> Eliminates context fracture, removes fear of asking doubts, protects phone privacy, and arms instructors with actionable pre-lecture intelligence.", bullet_style))

    # 6. Stage 5: Test
    story.append(Paragraph("6. Stage 5 – Test: Usability Evaluation & User Feedback", h1_style))
    story.append(Paragraph("Usability testing was conducted with 5 representative target users (P1 to P5) running on the live local web server (http://127.0.0.1:8000).", body_style))
    
    test_rows = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>P1</b>", body_style), Paragraph("<b>P2</b>", body_style), Paragraph("<b>P3</b>", body_style), Paragraph("<b>P4</b>", body_style), Paragraph("<b>P5</b>", body_style), Paragraph("<b>Avg</b>", body_style)],
        [Paragraph("Task A Time", body_style), Paragraph("28s", body_style), Paragraph("35s", body_style), Paragraph("22s", body_style), Paragraph("42s", body_style), Paragraph("29s", body_style), Paragraph("31.2s", body_style)],
        [Paragraph("Task B Time", body_style), Paragraph("34s", body_style), Paragraph("41s", body_style), Paragraph("26s", body_style), Paragraph("48s", body_style), Paragraph("31s", body_style), Paragraph("36.0s", body_style)],
        [Paragraph("Errors", body_style), Paragraph("0", body_style), Paragraph("1", body_style), Paragraph("0", body_style), Paragraph("1", body_style), Paragraph("0", body_style), Paragraph("0.4", body_style)],
        [Paragraph("SUS Score", body_style), Paragraph("87.5", body_style), Paragraph("82.5", body_style), Paragraph("90.0", body_style), Paragraph("77.5", body_style), Paragraph("85.0", body_style), Paragraph("<b>84.5</b>", body_style)]
    ]
    t_test_pdf = Table(test_rows, colWidths=[1.6*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch])
    t_test_pdf.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NAVY),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COL),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_test_pdf)
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>System Usability Scale (SUS): 84.5 / 100 (Grade: A / Top 10th percentile; benchmark: 68.0).</b>", body_style))

    story.append(Paragraph("<b>Key Post-Test Iterations:</b>", h2_style))
    story.append(Paragraph("1. <b>Anonymous Flagging (🕵️):</b> Shy students feared peer judgment. Added anonymous toggle so classmates only see 'Anonymous Classmate', boosting doubt-posting by over 3×.", bullet_style))
    story.append(Paragraph("2. <b>'I Understand Now!' Self-Resolution (🎉):</b> Added 1-click student resolution so clarified doubts immediately update the heatmap.", bullet_style))
    story.append(Paragraph("3. <b>Voice Note Questions (🎙️):</b> Built a 15-second audio recorder for fast spoken doubt attachments.", bullet_style))

    # 7. AI Tools Integration
    story.append(Paragraph("7. Role & Integration of AI Tools Across the 5 Stages", h1_style))
    story.append(Paragraph("• <b>Otter.ai (Stage 1 - Empathize):</b> Transcribed user interview recordings accurately.", bullet_style))
    story.append(Paragraph("• <b>Miro AI (Stage 1 & 2 - Define):</b> Clustered interview statements into structured empathy maps.", bullet_style))
    story.append(Paragraph("• <b>Perplexity AI & ChatGPT (Stage 2 & 3 - Ideate):</b> Literature review on context fracture and SCAMPER brainstorming.", bullet_style))
    story.append(Paragraph("• <b>Figma AI (Stage 4 - Prototype):</b> Assisted in wireframe layout synthesis and UI component design.", bullet_style))
    story.append(Paragraph("• <b>Embedded In-Product AI Engine (Stage 4 & 5 - Test):</b> Generates real-time ELI5 analogies, numerical examples, and retention quizzes tested by actual users.", bullet_style))

    # 8. Viva Voce Defense Guide
    story.append(Paragraph("8. Viva Voce Defense & Rubric Mapping (30 Marks)", h1_style))
    story.append(Paragraph("<b>Q: Why this problem over general education?</b> A: Broad topics yield vague solutions. We targeted the specific friction point of students getting stuck on mathematical slide concepts during independent study without in-context clarification.", bullet_style))
    story.append(Paragraph("<b>Q: How does this differ from ChatGPT + Canvas side by side?</b> A: Side-by-side tabs cause context fracture and keep struggle private. LMS 2.0 unifies in-line AI with coordinate doubt flags and a pre-class confusion heatmap for faculty.", bullet_style))
    story.append(Paragraph("<b>Q: How is student privacy protected?</b> A: By strictly using @handles and university direct messaging. Personal phone numbers are never collected, exposed, or required.", bullet_style))
    story.append(Paragraph("<b>Q: What was the main testing iteration?</b> A: Adding anonymous flagging and self-resolution buttons based on user feedback, raising our SUS score to 84.5.", bullet_style))

    doc.build(story)
    print(f"PDF report successfully created at: {pdf_path}")

if __name__ == "__main__":
    create_pdf_report()
