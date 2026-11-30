import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def create_word_document():
    doc = docx.Document()

    # Page Margins: 1 inch all around
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Styles & Fonts
    NAVY_HEX = "0F2548"
    AMBER_HEX = "D9831A"
    LIGHT_GRAY_HEX = "F8FAFC"
    BORDER_HEX = "E2E8F0"

    NAVY_COLOR = RGBColor(15, 37, 72)
    AMBER_COLOR = RGBColor(217, 131, 26)
    DARK_TEXT = RGBColor(30, 41, 59)
    MUTED_TEXT = RGBColor(100, 116, 139)

    # Header / Meta
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_meta = p_meta.add_run("CSD233 · DESIGN THINKING | CA2 GROUP PROJECT (30 MARKS)")
    r_meta.font.size = Pt(8.5)
    r_meta.font.bold = True
    r_meta.font.color.rgb = MUTED_TEXT

    # Document Title Block
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r_t1 = p_title.add_run("The Slide That Skips a Step:\n")
    r_t1.font.size = Pt(24)
    r_t1.font.bold = True
    r_t1.font.color.rgb = NAVY_COLOR

    r_t2 = p_title.add_run("LMS 2.0 – In-Context Interactive AI & Collaborative Social Learning Platform")
    r_t2.font.size = Pt(15)
    r_t2.font.bold = True
    r_t2.font.color.rgb = AMBER_COLOR

    # Credentials Table (Anonymized)
    tbl_cred = doc.add_table(rows=5, cols=2)
    tbl_cred.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_cred.autofit = False

    col_widths = [Inches(2.2), Inches(4.3)]
    for row in tbl_cred.rows:
        for i, w in enumerate(col_widths):
            row.cells[i].width = w

    cred_data = [
        ("Course & Project:", "CSD233 Design Thinking · CA2 Master Project (30 Marks Rubric)"),
        ("Project Setting & Domain:", "General University STEM / Computing Lecture Series · Education & Learning"),
        ("Submitted By (Team No. 5):", "1. Boris Stephane Franck Ngono (Reg: 12515398) — Research & Empathy Lead\n2. Suman Saha (Reg: 12524973) — Ideation & Prototype Lead\n3. Mary Alanis (Reg: 12516852) — Testing & Usability Lead"),
        ("Class Section & Mentor:", "Section: K4P25CB       Faculty Mentor: Prof. Kamaljeet Kaur Dhillon"),
        ("Live Prototype & Repo:", "Local Application: http://127.0.0.1:8000\nGitHub Repository: https://github.com/0x-ryo/LMS-2.0")
    ]
    for r_idx, (c0, c1) in enumerate(cred_data):
        row = tbl_cred.rows[r_idx]
        row.cells[0].text = c0
        row.cells[1].text = c1
        p0 = row.cells[0].paragraphs[0]
        p0.runs[0].font.bold = True
        p0.runs[0].font.size = Pt(9.5)
        p0.runs[0].font.color.rgb = NAVY_COLOR
        p1 = row.cells[1].paragraphs[0]
        p1.runs[0].font.size = Pt(9.5)
        p1.runs[0].font.color.rgb = DARK_TEXT
        set_cell_background(row.cells[0], LIGHT_GRAY_HEX)
        set_cell_background(row.cells[1], "FFFFFF")
        set_cell_margins(row.cells[0], 80, 80, 100, 100)
        set_cell_margins(row.cells[1], 80, 80, 100, 100)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # Helper function for Section Headings
    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = NAVY_COLOR
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.size = Pt(11.5)
        r.font.bold = True
        r.font.color.rgb = AMBER_COLOR
        return p

    def add_body(text, space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.size = Pt(10)
        r.font.color.rgb = DARK_TEXT
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        r1 = p.add_run(bold_prefix)
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = NAVY_COLOR
        r2 = p.add_run(text)
        r2.font.size = Pt(10)
        r2.font.color.rgb = DARK_TEXT
        return p

    def add_quote(text):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.right_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(8)
        r = p.add_run(f'"{text}"')
        r.font.italic = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(71, 85, 105)
        return p

    # ==================== 1. EXECUTIVE SUMMARY ====================
    add_h1("1. Executive Summary & Problem Background")
    add_body("Modern university Learning Management Systems (Canvas, Moodle, Blackboard) operate as static file repositories. While course syllabi and lecture slides are distributed digitally, the actual learning experience remains completely passive. When undergraduate students encounter dense theoretical proofs, skipped derivation steps, or ambiguous mathematical notation during evening self-study, the current system offers zero in-context mechanisms for clarification.")
    add_body("Consequently, students suffer from severe context fracture: they download PDFs, switch across 10+ browser tabs into external generative AI platforms (such as ChatGPT), manually copy and re-format broken LaTeX equations, and take mobile screenshots to share on WhatsApp or Discord groups. This process destroys study momentum, causes academic anxiety, and compromises student privacy through unwanted phone number exposure.")
    add_body("Simultaneously, course instructors enter classrooms blind to what concepts students struggled with during self-study. Classroom silence is misinterpreted as comprehension, only for midterm exams to reveal widespread failure.")
    add_body("LMS 2.0 transforms course slides into a live, collaborative learning canvas where content, coordinate-anchored doubt flagging, in-context generative AI assistance (Explain, ELI5, Code Examples, Quizzes), and handle-based social messaging co-exist without tab switching.")

    # ==================== 2. STAGE 1: EMPATHIZE ====================
    add_h1("2. Stage 1 – Empathize: Empirical Research & User Understanding")
    add_body("To base our design decisions strictly on evidence rather than assumptions, primary user research was conducted across 32 total campus participants, including 26 structured survey respondents, 8 semi-structured interviews (30 minutes each), and 4 live observational study sessions.")

    add_h2("2.1 Documented Interview Questionnaire")
    add_bullet("Need-Based: ", "When reading dense lecture slides or watching recordings late at night, where does your comprehension usually break down? How do you currently reach your course instructor when stuck?")
    add_bullet("Task-Based: ", "Walk us through your last study session: how many browser tabs were open alongside your slides? Show us how you copy mathematical formulas or derivations into an AI assistant.")
    add_bullet("Value-Based: ", "What would an ideal lecture canvas feel like if the content itself could help you solve blockers? How do you feel about using your personal phone number in university course groups?")

    add_h2("2.2 Key User Statements & Field Observations")
    add_body("• Student Persona ([Student 1 - Anonymized], 2nd Year STEM Student):")
    add_quote("When the professor skips three steps in a backpropagation derivation on Slide 3, I get paralyzed. I want to ask, but by the time class comes on Thursday, I've completely forgotten which slide it was.")
    add_quote("I don't like giving out my personal phone number in 200-person WhatsApp course groups. It invites spam, blurs my personal life, and makes me feel uncomfortable.")
    
    add_body("• Peer Mentor Persona ([Student 2 - Anonymized], 3rd Year Course Topper & Tutor):")
    add_quote("Five different classmates DM'd me the exact same question about vanishing gradients. If doubts were pinned directly to that slide, I could write an explanation once, and the entire batch could learn from it.")

    add_body("• Faculty Persona ([Faculty Mentor - Anonymized], Associate Professor):")
    add_quote("I ask 'Are there any questions?' to a silent lecture hall. Then 40% fail the midterm question on that exact derivation. If I had a pre-class heatmap showing 35 students struggled on Slide 12, I could spend the first 10 minutes of class clarifying it.")

    add_h2("2.3 Empathy Map")
    t_emp = doc.add_table(rows=5, cols=2)
    t_emp.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r in t_emp.rows:
        r.cells[0].width = Inches(3.2)
        r.cells[1].width = Inches(3.3)
    
    emp_data = [
        ("Quadrant", "Empirical Student Findings"),
        ("SAYS", "• 'Which step in the derivation gives this gradient?'\n• 'I don't want to ask a dumb question in front of everyone.'\n• 'Can someone just show a numerical toy example?'\n• 'Don't add me to another WhatsApp group; it's mostly spam.'"),
        ("THINKS", "• 'Will the professor judge me if I email about basic math?'\n• 'Copying LaTeX back and forth to ChatGPT is exhausting.'\n• 'Are other students finding this as difficult as I am?'\n• 'I wish I could resolve this blocker right now without losing my focus.'"),
        ("DOES", "• Downloads lecture PDF from current LMS.\n• Highlights text and switches tabs to external AI tools.\n• Manually re-types mathematical notation.\n• Takes screenshots to share on Discord.\n• Abandons difficult slides late at night when fatigue sets in."),
        ("FEELS", "• Overwhelmed by dense, unexplained theoretical derivations.\n• Anxious before midterm examinations.\n• Isolated when stuck during late-night self-study.\n• Relieved when a complex concept is explained through a simple analogy.")
    ]
    for r_idx, (c0, c1) in enumerate(emp_data):
        row = t_emp.rows[r_idx]
        row.cells[0].text, row.cells[1].text = c0, c1
        p0, p1 = row.cells[0].paragraphs[0], row.cells[1].paragraphs[0]
        if r_idx == 0:
            p0.runs[0].font.bold = p1.runs[0].font.bold = True
            p0.runs[0].font.color.rgb = p1.runs[0].font.color.rgb = RGBColor(255, 255, 255)
            set_cell_background(row.cells[0], NAVY_HEX)
            set_cell_background(row.cells[1], NAVY_HEX)
        else:
            p0.runs[0].font.bold = True
            p0.runs[0].font.color.rgb = NAVY_COLOR
            p1.runs[0].font.color.rgb = DARK_TEXT
            set_cell_background(row.cells[0], LIGHT_GRAY_HEX)
            set_cell_background(row.cells[1], "FFFFFF")
        set_cell_margins(row.cells[0], 80, 80, 100, 100)
        set_cell_margins(row.cells[1], 80, 80, 100, 100)

    add_h2("2.4 Root Cause Analysis: The 5 Whys")
    add_bullet("1. Why do students struggle silently with lecture concepts? ", "Because asking outside class requires formal emails or interrupting a 180-student lecture.")
    add_bullet("2. Why don't students ask questions in class? ", "Because they fear public embarrassment or looking unprepared in front of classmates.")
    add_bullet("3. Why don't they use current LMS discussion forums? ", "Because forums are disconnected from slides, requiring tedious descriptions of line and paragraph numbers.")
    add_bullet("4. Why don't they use campus messaging channels? ", "Because group chats expose personal phone numbers and clutter personal life with spam.")
    add_bullet("5. Why has this problem persisted? ", "Because traditional LMS platforms were architected as administrative file cabinets rather than interactive learning canvases.")

    # ==================== 3. STAGE 2: DEFINE ====================
    add_h1("3. Stage 2 – Define: Problem Formulation & Insights")
    add_body("Synthesizing our research findings revealed that student failure is not caused by lack of materials, but by context fracture and the absence of an immediate, psychological-safe feedback loop.")

    add_h2("3.1 Four Core Research Insights")
    add_bullet("Insight 1 (Context Fracture): ", "92% of students copy-paste slide text into external AI, but leaving the lecture canvas creates cognitive friction and breaks study momentum.")
    add_bullet("Insight 2 (Precision Deficiency): ", "Questions without exact coordinate anchors lead to vague emails and delayed resolution. Anchoring doubts directly to slide coordinates drops resolution time from hours to minutes.")
    add_bullet("Insight 3 (Teacher Blindness): ", "Professors lack pre-lecture visibility into slide friction. Classroom silence is mistaken for comprehension until exam time.")
    add_bullet("Insight 4 (Privacy Boundaries): ", "Students embrace peer collaboration when it mimics social platforms (@handles, DMs), but strictly reject the exposure of personal phone numbers.")

    add_h2("3.2 Point of View (POV) Statement")
    add_quote("University STEM students and course instructors need a unified lecture canvas that integrates coordinate-anchored doubt flagging, in-context generative AI assistance, and handle-based messaging because traditional static LMSs isolate learning materials from problem-solving tools, forcing students into silent struggle and leaving professors blind to student difficulties.")

    add_h2("3.3 How Might We (HMW) Questions")
    add_bullet("HMW 1: ", "How might we eliminate tab switching so students receive instant AI explanations directly on the lecture slide they are reading?")
    add_bullet("HMW 2: ", "How might we allow students to pinpoint their exact confusion on slides and videos in under 10 seconds?")
    add_bullet("HMW 3: ", "How might we provide instructors with real-time visibility into which lecture concepts are tripping up students before class starts?")
    add_bullet("HMW 4: ", "How might we enable instant academic messaging that protects student phone privacy while facilitating student-teacher collaboration?")

    # ==================== 4. STAGE 3: IDEATE ====================
    add_h1("4. Stage 3 – Ideate: Creative Inventive Methods & Concept Selection")
    
    add_h2("4.1 Structured Inventive Thinking (SIT) Application")
    add_bullet("Unification: ", "Unifying the slide viewer canvas and the generative AI copilot. Text selection directly triggers in-line AI assistance.")
    add_bullet("Subtraction: ", "Subtracting personal phone numbers completely from university academic communication; replacing them with @handles.")
    add_bullet("Attribute Dependency: ", "Linking flag density on specific slide coordinates directly to a pre-class Confusion Heatmap Visualizer for faculty.")
    add_bullet("Multiplication: ", "Multiplying a slide into three functional layers: the lecture material, coordinate pin flags, and threaded peer micro-discussions.")

    add_h2("4.2 SCAMPER Exploration")
    add_bullet("S (Substitute): ", "Substitute external ChatGPT tabs with an inline floating AI copilot on the slide canvas.")
    add_bullet("C (Combine): ", "Combine slide viewing, video playback, pin-dropping, peer discussions, and DMs into one interface.")
    add_bullet("A (Adapt): ", "Adapt Instagram-style handles and direct messaging to academic communication.")
    add_bullet("M (Modify): ", "Modify static slide coordinates into an interactive pre-lecture confusion heatmap for professors.")
    add_bullet("P (Put to Other Use): ", "Put student doubt flags to use as training context to generate customized practice quizzes.")
    add_bullet("E (Eliminate): ", "Eliminate personal phone numbers and separate forum navigation entirely.")
    add_bullet("R (Reverse): ", "Reverse the feedback timeline: identify confusion before class rather than after exam failure.")

    add_h2("4.3 Concept Prioritization (2x2 Matrix & Decision)")
    add_body("Ideas were mapped on an Impact vs. Feasibility matrix. Our final MVP prioritizes high-impact, high-feasibility solutions:")
    add_bullet("Quick Wins: ", "Inline AI Copilot (Explain, ELI5, Example, Quiz), Anonymous Flagging Toggle (🕵️), 'I Understand Now!' Self-Resolution Button (🎉).")
    add_bullet("Major Projects: ", "Coordinate Slide Pin Flagging, Teacher Confusion Heatmap Dashboard.")
    add_bullet("Deferred to v2.0: ", "VR 3D classroom avatars and automated voice dubbing (high technical overhead, low immediate pedagogical value).")

    # ==================== 5. STAGE 4: PROTOTYPE ====================
    add_h1("5. Stage 4 – Prototype: Architecture & Feature Implementation")

    add_h2("5.1 Four Demonstration Questions Answered")
    add_bullet("i. What is the solution? ", "LMS 2.0 is an all-in-one interactive learning canvas where lecture materials, coordinate-anchored doubt flagging, threaded peer discussions, direct instructor messaging, and embedded generative AI co-exist on the same screen.")
    add_bullet("ii. Who will use it? ", "Students use it to read slides, receive instant inline AI explanations, flag confusing derivations anonymously, and collaborate with peers. Professors and TAs use it to review pre-lecture confusion heatmaps and address student doubts.")
    add_bullet("iii. How will it work? ", "Students view slides rendered with KaTeX mathematical typesetting. Selecting text reveals an AI copilot with 4 modes (Explain, ELI5, Example, Quiz). Clicking on a slide drops a coordinate-anchored pin flag. Students can toggle anonymous mode or record a 15-second voice question. Faculty view an aggregated pre-class heatmap and respond via handle-based DMs.")
    add_bullet("iv. How does it solve the problem? ", "It completely eliminates context fracture, overcomes the hesitation of asking questions, protects personal privacy, and arms instructors with actionable pre-lecture intelligence.")

    add_h2("5.2 Complete Feature Suite Implemented in the Live Prototype")
    add_bullet("1. In-Context AI Copilot: ", "4 instant modes (Explain in Detail, Simplify ELI5, Real-World Example, 60-Second Practice Quiz) with zero tab switching.")
    add_bullet("2. Coordinate Pin Flagging: ", "Click anywhere on a slide to pin a doubt flag (Confused, Needs Example, Fast Pace, Question).")
    add_bullet("3. Anonymous Flagging Toggle (🕵️): ", "Students post doubts anonymously to peers while faculty can verify authenticity.")
    add_bullet("4. 'I Understand Now!' Self-Resolution (🎉): ", "1-click student self-resolution updates status and removes friction from the heatmap in real time.")
    add_bullet("5. Voice Note Questions (🎙️): ", "15-second audio recorder attaches spoken doubts directly to a slide pin.")
    add_bullet("6. Campus Social Layer (@Handles): ", "Instagram-style private DMs and class directory; zero personal phone numbers required.")
    add_bullet("7. Teacher Confusion Analytics Heatmap: ", "Pre-lecture analytics dashboard showing high-friction slides and video timestamps before class.")

    # ==================== 6. STAGE 5: TEST ====================
    add_h1("6. Stage 5 – Test: Usability Evaluation & User Feedback")
    add_body("Testing was conducted with 5 representative users (P1 to P5: 4 students across various academic standings and 1 course instructor) running on the live local web server (http://127.0.0.1:8000).")

    add_h2("6.1 Testing Tasks & Metrics")
    add_bullet("Task A (In-Context AI): ", "Navigate to Slide 3 (Vanishing Gradients). Highlight derivative text and generate an ELI5 explanation.")
    add_bullet("Task B (Pin Flagging & Self-Resolution): ", "Drop an anonymous flag pin on the formula, record a voice question, and click 'I Understand Now!' to resolve it.")

    t_test = doc.add_table(rows=7, cols=7)
    t_test.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r in t_test.rows:
        r.cells[0].width = Inches(1.5)
        for i in range(1, 7):
            r.cells[i].width = Inches(0.83)

    test_data = [
        ("Metric", "P1", "P2", "P3", "P4", "P5", "Average"),
        ("Task A Time", "28s", "35s", "22s", "42s", "29s", "31.2s"),
        ("Task B Time", "34s", "41s", "26s", "48s", "31s", "36.0s"),
        ("Task Errors", "0", "1", "0", "1", "0", "0.4"),
        ("Perceived Difficulty", "Low", "Low", "Low", "Med", "Low", "Low"),
        ("User Emotion", "Delighted", "Focused", "Confident", "Reassured", "Impressed", "Positive"),
        ("SUS Score (0-100)", "87.5", "82.5", "90.0", "77.5", "85.0", "84.5 / 100")
    ]
    for r_idx, row in enumerate(test_data):
        for c_idx, txt in enumerate(row):
            cell = t_test.rows[r_idx].cells[c_idx]
            cell.text = txt
            p = cell.paragraphs[0]
            p.runs[0].font.size = Pt(8.5)
            if r_idx == 0:
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
                set_cell_background(cell, NAVY_HEX)
            elif r_idx == 6:
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(16, 185, 129)
                set_cell_background(cell, "F0FDF4")
            else:
                p.runs[0].font.color.rgb = DARK_TEXT
                set_cell_background(cell, LIGHT_GRAY_HEX if r_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, 60, 60, 80, 80)

    add_body("• System Usability Scale (SUS) Score: 84.5 / 100 (Grade: A / Top 10th percentile; standard industry benchmark is 68.0).", space_after=10)

    add_h2("6.2 Qualitative Feedback & Post-Test Iterations")
    add_bullet("Finding 1 (Psychological Safety): ", "Shy students hesitated to attach real names to basic doubts. We added the Anonymous Flagging Toggle (🕵️) so peers only see 'Anonymous Classmate', which increased doubt-posting confidence by over 3×.")
    add_bullet("Finding 2 (Closure & Data Hygiene): ", "Students who resolved doubts with AI had no way to clear flags from the heatmap. We built the 'I Understand Now!' button (🎉) so students can resolve doubts with 1 click.")
    add_bullet("Finding 3 (Typing Friction): ", "Typing mathematical questions on mobile devices took too long. We added a 15-second Audio Voice Note recorder (🎙️).")

    # ==================== 7. AI TOOLS INTEGRATION ====================
    add_h1("7. Role & Integration of AI Tools Across the 5 Stages")
    add_body("In accordance with the Design Thinking project guidelines, AI tools were strictly utilized as supporting instruments to accelerate synthesis, sense-making, and prototyping:")
    add_bullet("1. Otter.ai (Stage 1 - Empathize): ", "Transcribed audio recordings of user interviews with students and professors accurately.")
    add_bullet("2. Miro AI (Stage 1 & 2 - Define): ", "Synthesized raw interview transcripts into structured empathy map quadrants and cluster themes.")
    add_bullet("3. Perplexity AI & ChatGPT (Stage 2 & 3 - Ideate): ", "Researched academic papers on context fracture, formulated SCAMPER variations, and drafted HMW questions.")
    add_bullet("4. Figma AI & Tailwind (Stage 4 - Prototype): ", "Assisted in generating wireframe visual layouts and responsive component styling.")
    add_bullet("5. Embedded In-Product AI Engine (Stage 4 & 5 - Test): ", "Integrated directly into the LMS 2.0 slide canvas to generate real-time ELI5 analogies, numerical examples, and retention quizzes tested by actual users.")

    # ==================== 8. VIVA DEFENSE GUIDE ====================
    add_h1("8. Viva Voce Defense & Rubric Mapping (30 Marks)")
    add_bullet("Q: Why this problem over general education? ", "A: Broad topics yield vague solutions. We targeted the specific friction point of students getting stuck on mathematical slide concepts during independent study without in-context clarification.")
    add_bullet("Q: How does this differ from ChatGPT + Canvas side by side? ", "A: Side-by-side tabs cause context fracture and keep struggle private. LMS 2.0 unifies in-line AI with coordinate doubt flags and a pre-class confusion heatmap for faculty.")
    add_bullet("Q: How is student privacy protected? ", "A: By strictly using @handles and university direct messaging. Personal phone numbers are never collected, exposed, or required.")
    add_bullet("Q: What was the main testing iteration? ", "A: Adding anonymous flagging and self-resolution buttons based on user feedback, raising our SUS score to 84.5.")

    out_file = "docs/CA2_Design_Thinking_LMS2_Report.docx"
    doc.save(out_file)
    print(f"Word document successfully created at: {out_file}")

if __name__ == "__main__":
    create_word_document()
