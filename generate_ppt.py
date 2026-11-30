import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_custom_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # ==================== BRAND COLOR PALETTE (ORIGINAL ED-TECH AESTHETIC) ====================
    BG_DARK = RGBColor(15, 23, 42)          # #0f172a (Deep Midnight Slate)
    INDIGO_PRIMARY = RGBColor(79, 70, 229)  # #4f46e5 (Electric Indigo)
    INDIGO_DARK = RGBColor(30, 27, 75)      # #1e1b4b (Deep Indigo)
    VIOLET_ACCENT = RGBColor(139, 92, 246)  # #8b5cf6 (Vibrant Violet / AI Purple)
    CYAN_ACCENT = RGBColor(14, 165, 233)    # #0ea5e9 (Sky / Clarity Blue)
    EMERALD_ACCENT = RGBColor(16, 185, 129) # #10b981 (Success / Resolution Green)
    ROSE_ACCENT = RGBColor(244, 63, 94)     # #f43f5e (Friction / Problem Coral)
    AMBER_ACCENT = RGBColor(245, 158, 11)   # #f59e0b (Insight Amber)
    
    PAGE_BG = RGBColor(248, 250, 252)       # #f8fafc (Crisp Canvas)
    CARD_WHITE = RGBColor(255, 255, 255)
    CARD_LIGHT = RGBColor(241, 245, 249)    # #f1f5f9
    BORDER_LIGHT = RGBColor(226, 232, 240)  # #e2e8f0
    
    TEXT_MAIN = RGBColor(15, 23, 42)        # Deep Charcoal
    TEXT_MUTED = RGBColor(100, 116, 139)    # Slate Gray

    def apply_slide_background(slide, color):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, stage_tag, title_text, category="CSD233 · CA2 GROUP PROJECT"):
        add_page_header(slide, stage_tag, title_text, category)

    def add_page_header(slide, stage_tag, title_text, category="CSD233 · CA2 GROUP PROJECT"):
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.04))
        line.fill.solid()
        line.fill.fore_color.rgb = INDIGO_PRIMARY
        line.line.fill.background()

        tag_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.55), Inches(len(stage_tag)*0.13 + 0.55), Inches(0.32))
        tag_box.fill.solid()
        tag_box.fill.fore_color.rgb = INDIGO_DARK
        tag_box.line.color.rgb = INDIGO_PRIMARY
        tag_box.line.width = Pt(1)
        ttf = tag_box.text_frame
        ttf.word_wrap = False
        ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
        tp = ttf.paragraphs[0]
        tp.text = stage_tag.upper()
        tp.font.size = Pt(9.5)
        tp.font.bold = True
        tp.font.color.rgb = VIOLET_ACCENT
        tp.alignment = PP_ALIGN.CENTER

        tb = slide.shapes.add_textbox(Inches(0.8 + len(stage_tag)*0.13 + 0.7), Inches(0.50), Inches(8.5), Inches(0.45))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEXT_MAIN

        tb_r = slide.shapes.add_textbox(Inches(9.2), Inches(0.52), Inches(3.3), Inches(0.4))
        rtf = tb_r.text_frame
        rtf.margin_left = rtf.margin_top = rtf.margin_right = rtf.margin_bottom = 0
        rp = rtf.paragraphs[0]
        rp.text = category
        rp.font.size = Pt(9)
        rp.font.bold = True
        rp.font.color.rgb = TEXT_MUTED
        rp.alignment = PP_ALIGN.RIGHT

        fb = slide.shapes.add_textbox(Inches(0.8), Inches(7.12), Inches(11.733), Inches(0.3))
        ftf = fb.text_frame
        ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
        fp = ftf.paragraphs[0]
        fp.text = "LMS 2.0: The Slide That Skips a Step · Team 5 (Sec: K4P25CB)                                           Design Thinking CA2"
        fp.font.size = Pt(8.5)
        fp.font.color.rgb = TEXT_MUTED

    # ==================== SLIDE 1: HERO TITLE SLIDE ====================
    s1 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s1, BG_DARK)

    glow = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.5), Inches(-1.0), Inches(5.0), Inches(5.0))
    glow.fill.solid()
    glow.fill.fore_color.rgb = INDIGO_DARK
    glow.line.fill.background()

    t_box = s1.shapes.add_textbox(Inches(1.0), Inches(0.75), Inches(7.4), Inches(6.0))
    tf1 = t_box.text_frame
    tf1.word_wrap = True

    p_badge = tf1.paragraphs[0]
    p_badge.text = "CSD233 · DESIGN THINKING | CA2 MASTER PROJECT"
    p_badge.font.size = Pt(11)
    p_badge.font.bold = True
    p_badge.font.color.rgb = VIOLET_ACCENT
    p_badge.space_after = Pt(16)

    p_title = tf1.add_paragraph()
    p_title.text = "LMS 2.0"
    p_title.font.size = Pt(48)
    p_title.font.bold = True
    p_title.font.color.rgb = CARD_WHITE
    p_title.space_after = Pt(2)

    p_sub1 = tf1.add_paragraph()
    p_sub1.text = "The Slide That Skips a Step"
    p_sub1.font.size = Pt(24)
    p_sub1.font.bold = True
    p_sub1.font.color.rgb = CYAN_ACCENT
    p_sub1.space_after = Pt(16)

    p_sub2 = tf1.add_paragraph()
    p_sub2.text = (
        "A Design-Thinking Case Report on In-Context Lecture Comprehension, "
        "Embedded Generative AI, and Privacy-Safe Campus Collaboration"
    )
    p_sub2.font.size = Pt(12)
    p_sub2.font.color.rgb = RGBColor(203, 213, 225)
    p_sub2.space_after = Pt(24)

    p_meta = tf1.add_paragraph()
    p_meta.text = (
        "Project Track: Education & Learning / Digital Campus Services\n"
        "Setting: University Computing & STEM Lecture Courses\n"
        "Faculty Mentor: Prof. Kamaljeet Kaur Dhillon  |  Section: K4P25CB"
    )
    p_meta.font.size = Pt(10.5)
    p_meta.font.color.rgb = RGBColor(148, 163, 184)

    rc = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.7), Inches(1.1), Inches(3.7), Inches(5.3))
    rc.fill.solid()
    rc.fill.fore_color.rgb = RGBColor(23, 37, 84)
    rc.line.color.rgb = INDIGO_PRIMARY
    rc.line.width = Pt(1.5)
    rtf = rc.text_frame
    rtf.word_wrap = True

    rp1 = rtf.paragraphs[0]
    rp1.text = "TEAM NO. 5"
    rp1.font.size = Pt(14)
    rp1.font.bold = True
    rp1.font.color.rgb = VIOLET_ACCENT
    rp1.alignment = PP_ALIGN.CENTER
    rp1.space_after = Pt(14)

    members = [
        ("Boris Stephane Franck Ngono", "12515398", "Research & Empathy Lead"),
        ("Suman Saha", "12524973", "Ideation & Prototype Lead"),
        ("Mary Alanis", "12516852", "Testing & Usability Lead")
    ]
    for name, reg, role in members:
        p_name = rtf.add_paragraph()
        p_name.text = name
        p_name.font.size = Pt(12)
        p_name.font.bold = True
        p_name.font.color.rgb = CARD_WHITE
        p_info = rtf.add_paragraph()
        p_info.text = f"Reg: {reg} · {role}"
        p_info.font.size = Pt(9.5)
        p_info.font.color.rgb = RGBColor(148, 163, 184)
        p_info.space_after = Pt(12)

    p_tool = rtf.add_paragraph()
    p_tool.text = "AI Tools: Otter.ai · Miro AI · ChatGPT · Figma AI"
    p_tool.font.size = Pt(9)
    p_tool.font.bold = True
    p_tool.font.color.rgb = CYAN_ACCENT
    p_tool.alignment = PP_ALIGN.CENTER

    # ==================== SLIDE 2: ROADMAP & SKELETON ====================
    s2 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s2, PAGE_BG)
    add_header(s2, "EXECUTIVE SUMMARY", "Project Roadmap & Report Architecture")

    c_info = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.1), Inches(3.7), Inches(5.7))
    c_info.fill.solid()
    c_info.fill.fore_color.rgb = CARD_WHITE
    c_info.line.color.rgb = BORDER_LIGHT
    c_tf = c_info.text_frame
    c_tf.word_wrap = True

    cp1 = c_tf.paragraphs[0]
    cp1.text = "How to Read This Study"
    cp1.font.size = Pt(15)
    cp1.font.bold = True
    cp1.font.color.rgb = INDIGO_DARK
    cp1.space_after = Pt(10)

    cp2 = c_tf.add_paragraph()
    cp2.text = (
        "This project strictly operationalizes the 5 stages of Design Thinking "
        "to solve the 'context fracture' that occurs when university students get stuck on lecture slides.\n\n"
        "Rather than treating an LMS as a passive file vault, we explore how in-context AI, "
        "coordinate doubt pins, and privacy-first DMs create an interactive classroom loop."
    )
    cp2.font.size = Pt(10.5)
    cp2.font.color.rgb = TEXT_MAIN
    cp2.space_after = Pt(16)

    cp3 = c_tf.add_paragraph()
    cp3.text = "Core Assessment Metrics:\n■ Evidence from 32 campus users\n■ Primary interview transcripts\n■ Working code prototype\n■ Usability testing (SUS: 84.5)"
    cp3.font.size = Pt(10.5)
    cp3.font.bold = True
    cp3.font.color.rgb = INDIGO_PRIMARY

    t_shape = s2.shapes.add_table(13, 2, Inches(4.8), Inches(1.1), Inches(7.7), Inches(5.7))
    tbl = t_shape.table
    tbl.columns[0].width = Inches(2.7)
    tbl.columns[1].width = Inches(5.0)

    sections = [
        ("Design Stage / Section", "Guiding User Research Question"),
        ("1. Problem Statement", "Whose problem is this, what breaks, and why does it matter?"),
        ("2. Research Plan", "What are the research goals, objectives, and testable hypotheses?"),
        ("3. Primary Research", "Who did we reach, sample size, and interview methodologies?"),
        ("4. Questionnaire & Findings", "What exact barriers do students and professors experience?"),
        ("5. Competitive Analysis", "Where do Canvas, ChatGPT, and WhatsApp fail the learning loop?"),
        ("6. Personas & Empathy Map", "Who are we designing for? (Student & Faculty archetypes)"),
        ("7. Ideation: HMW & SCAMPER", "Which creative techniques produced the shortlist of solutions?"),
        ("8. Prioritising: Impact-Effort", "Which features form our core MVP and what was deferred?"),
        ("9. Storyboard & Journey Map", "How does the study experience transform before vs. after LMS 2.0?"),
        ("10. IA & User Flow", "How is the platform structured and navigated in ≤ 7 steps?"),
        ("11. Wireframes & Prototype", "What does the live working interface look like?"),
        ("12. Testing, Audit & Learnings", "How did users score the system (SUS) and what did we pivot?")
    ]
    for r_idx, (c0, c1) in enumerate(sections):
        cell0, cell1 = tbl.cell(r_idx, 0), tbl.cell(r_idx, 1)
        cell0.text, cell1.text = c0, c1
        for cell in (cell0, cell1):
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    # ==================== SLIDE 3: PROBLEM STATEMENT ====================
    s3 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s3, PAGE_BG)
    add_header(s3, "PROBLEM DEFINITION", "The Core Dilemma: The Static LMS & Context Fracture")

    p_card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.1), Inches(6.8), Inches(5.7))
    p_card.fill.solid()
    p_card.fill.fore_color.rgb = CARD_WHITE
    p_card.line.color.rgb = BORDER_LIGHT
    ptf = p_card.text_frame
    ptf.word_wrap = True

    h_prob = ptf.paragraphs[0]
    h_prob.text = "The Problem Context"
    h_prob.font.size = Pt(15)
    h_prob.font.bold = True
    h_prob.font.color.rgb = INDIGO_DARK
    h_prob.space_after = Pt(8)

    p_desc = ptf.add_paragraph()
    p_desc.text = (
        "Modern university LMSs (Canvas, Moodle) act as static document vaults. "
        "When students encounter complex derivations, formulas, or dense code during evening study, "
        "they have to leave the LMS, copy equations into ChatGPT, fix broken LaTeX, and screenshot slides to WhatsApp. "
        "Questions are forgotten, phone numbers get compromised, and professors walk into lecture halls blind to student difficulties."
    )
    p_desc.font.size = Pt(10.5)
    p_desc.font.color.rgb = TEXT_MAIN
    p_desc.space_after = Pt(14)

    h_pov = ptf.add_paragraph()
    h_pov.text = "Point of View (POV)"
    h_pov.font.size = Pt(13)
    h_pov.font.bold = True
    h_pov.font.color.rgb = VIOLET_ACCENT
    h_pov.space_after = Pt(4)

    p_pov = ptf.add_paragraph()
    p_pov.text = (
        "A second-year STEM student needs an in-context way to clarify confusing lecture concepts "
        "without switching tabs or exposing personal phone numbers, because context fracture and unanswered doubts "
        "lead to silent struggle, lost study momentum, and exam failure."
    )
    p_pov.font.size = Pt(10)
    p_pov.font.color.rgb = TEXT_MAIN
    p_pov.space_after = Pt(14)

    h_goal = ptf.add_paragraph()
    h_goal.text = "Design Goal"
    h_goal.font.size = Pt(13)
    h_goal.font.bold = True
    h_goal.font.color.rgb = EMERALD_ACCENT
    h_goal.space_after = Pt(4)

    p_goal = ptf.add_paragraph()
    p_goal.text = (
        "Build a single interactive canvas connecting coordinate-anchored doubt flags, "
        "an inline AI copilot (Explain, ELI5, Example, Quiz), and direct handle-based student-teacher messaging."
    )
    p_goal.font.size = Pt(10)
    p_goal.font.color.rgb = TEXT_MAIN

    # Right 4 Stat Cards
    metrics = [
        ("87%", "Tab Fatigue", "Switching across 10+ tabs between slides, ChatGPT, and groups", ROSE_ACCENT),
        ("74%", "Silent Struggle", "Hesitate to ask questions in 180-student lecture halls", AMBER_ACCENT),
        ("92%", "Formula Friction", "Manually re-formatting broken LaTeX formulas into AI prompts", CYAN_ACCENT),
        ("68%", "Privacy Rejection", "Refuse public class WhatsApp groups to protect personal phone #s", INDIGO_PRIMARY)
    ]
    for idx, (val, title, desc, col) in enumerate(metrics):
        cx = Inches(8.0 + (idx % 2) * 2.3)
        cy = Inches(1.1 + (idx // 2) * 2.85)
        sc = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(2.1), Inches(2.55))
        sc.fill.solid()
        sc.fill.fore_color.rgb = CARD_WHITE
        sc.line.color.rgb = col
        sc.line.width = Pt(1.5)
        stf = sc.text_frame
        stf.word_wrap = True

        top_strip = sc.shapes if hasattr(sc, 'shapes') else None
        
        sp1 = stf.paragraphs[0]
        sp1.text = val
        sp1.font.size = Pt(28)
        sp1.font.bold = True
        sp1.font.color.rgb = col
        sp1.alignment = PP_ALIGN.CENTER

        sp2 = stf.add_paragraph()
        sp2.text = title
        sp2.font.size = Pt(11)
        sp2.font.bold = True
        sp2.font.color.rgb = INDIGO_DARK
        sp2.alignment = PP_ALIGN.CENTER
        sp2.space_after = Pt(4)

        sp3 = stf.add_paragraph()
        sp3.text = desc
        sp3.font.size = Pt(8.5)
        sp3.font.color.rgb = TEXT_MUTED
        sp3.alignment = PP_ALIGN.CENTER

    # ==================== SLIDE 4: RESEARCH PLAN ====================
    s4 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s4, PAGE_BG)
    add_header(s4, "STAGE 1: EMPATHIZE", "Research Plan: Goals, Objectives & Testable Hypotheses")

    plan_cards = [
        ("01 // RESEARCH GOAL", 
         "To understand how university students and faculty navigate lecture slides during independent study, "
         "where technical comprehension breaks down, and what interactive mechanisms eliminate context fracture.",
         INDIGO_PRIMARY),
        ("02 // OBJECTIVES", 
         "■ Locate exact friction points on dense lecture slides\n"
         "■ Map external AI workflows (copy-pasting into ChatGPT)\n"
         "■ Assess privacy concerns with phone-based class groups\n"
         "■ Understand how instructors gauge student confusion pre-lecture\n"
         "■ Test in-context doubt flagging & on-slide AI retention",
         VIOLET_ACCENT),
        ("03 // HYPOTHESES", 
         "H1 In-context AI explanation will resolve lecture blockers in < 60 seconds without tab switching.\n\n"
         "H2 Anonymous coordinate flags will increase doubt-reporting by > 3× compared to public forums.\n\n"
         "H3 Pre-lecture heatmaps will allow faculty to address core friction points in the first 10 minutes of class.",
         CYAN_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(plan_cards):
        cx = Inches(0.8 + idx * 3.95)
        pc = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.15), Inches(3.7), Inches(5.5))
        pc.fill.solid()
        pc.fill.fore_color.rgb = CARD_WHITE
        pc.line.color.rgb = BORDER_LIGHT
        
        # Color accent strip on top of card
        strip = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.15), Inches(3.7), Inches(0.12))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        ptf = pc.text_frame
        ptf.word_wrap = True
        ptf.margin_top = Inches(0.2)
        p1 = ptf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = col
        p1.space_after = Pt(14)

        p2 = ptf.add_paragraph()
        p2.text = content
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 5: PRIMARY RESEARCH ====================
    s5 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s5, PAGE_BG)
    add_header(s5, "STAGE 1: EMPATHIZE", "Primary Research: Methodology & Cohort Reach")

    stat_boxes = [
        ("32", "Total Participants", CYAN_ACCENT),
        ("26", "Survey Responses", INDIGO_PRIMARY),
        ("8", "In-Depth Interviews (Otter.ai)", VIOLET_ACCENT),
        ("4", "Study Walk-Throughs", EMERALD_ACCENT)
    ]
    for idx, (num, lbl, col) in enumerate(stat_boxes):
        y_pos = Inches(1.15 + idx * 1.38)
        b = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), y_pos, Inches(2.8), Inches(1.22))
        b.fill.solid()
        b.fill.fore_color.rgb = CARD_WHITE
        b.line.color.rgb = col
        b.line.width = Pt(1.5)
        btf = b.text_frame
        btf.word_wrap = True
        bp1 = btf.paragraphs[0]
        bp1.text = num
        bp1.font.size = Pt(26)
        bp1.font.bold = True
        bp1.font.color.rgb = col
        bp1.alignment = PP_ALIGN.CENTER
        bp2 = btf.add_paragraph()
        bp2.text = lbl
        bp2.font.size = Pt(9.5)
        bp2.font.color.rgb = INDIGO_DARK
        bp2.alignment = PP_ALIGN.CENTER

    t_s5 = s5.shapes.add_table(6, 2, Inches(3.9), Inches(1.15), Inches(8.6), Inches(5.5))
    tbl5 = t_s5.table
    tbl5.columns[0].width = Inches(2.3)
    tbl5.columns[1].width = Inches(6.3)

    r_data = [
        ("Target Cohort", "Undergraduate & graduate STEM students; course instructors & TAs"),
        ("Participant Reach", "18 computing/engineering students, 8 math/science students, 4 professors, 2 TAs"),
        ("Methods & AI Tools", "Online survey (n=26) · semi-structured interviews (n=8) recorded and transcribed via Otter.ai · live study session screen observation"),
        ("Sampling Method", "Purposive sampling across diverse GPA distributions, class standing, and peer tutor networks"),
        ("Ethical Safeguards", "Informed consent, anonymized student handles, strictly zero personal phone numbers recorded"),
        ("Duration & Scope", "2 weeks (Weeks 3–4 of academic semester across campus departments)")
    ]
    for r_idx, (c0, c1) in enumerate(r_data):
        cell0, cell1 = tbl5.cell(r_idx, 0), tbl5.cell(r_idx, 1)
        cell0.text, cell1.text = c0, c1
        cell0.text_frame.paragraphs[0].font.bold = True
        cell0.text_frame.paragraphs[0].font.color.rgb = INDIGO_DARK
        cell0.text_frame.paragraphs[0].font.size = Pt(10)
        cell1.text_frame.paragraphs[0].font.color.rgb = TEXT_MAIN
        cell1.text_frame.paragraphs[0].font.size = Pt(10)
        cell0.fill.solid()
        cell0.fill.fore_color.rgb = CARD_LIGHT
        cell1.fill.solid()
        cell1.fill.fore_color.rgb = CARD_WHITE

    # ==================== SLIDE 6: INTERVIEW QUESTIONNAIRE ====================
    s6 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s6, PAGE_BG)
    add_header(s6, "STAGE 1: EMPATHIZE", "Interview Protocol: Need, Task & Value Dimensions")

    q_cards = [
        ("Need-Based Inquiry", 
         "1. Where does your comprehension usually break down when reading dense lecture slides alone?\n\n"
         "2. How do you contact your instructor when you have a specific technical question on a slide?\n\n"
         "3. In a typical week, how many hours do you lose being stuck on unresolved slide concepts?",
         INDIGO_PRIMARY),
        ("Task-Based Inquiry", 
         "1. Walk us through your last study session: how many browser tabs were open alongside your slides?\n\n"
         "2. Show us the exact steps you take to copy mathematical formulas or derivations into an AI assistant.\n\n"
         "3. When you have a doubt on Slide 12, how do you explain the exact location to a peer?",
         VIOLET_ACCENT),
        ("Value-Based Inquiry", 
         "1. What would an ideal lecture canvas feel like if the content itself could help you solve blockers?\n\n"
         "2. What makes you trust or distrust an AI explanation when learning a complex topic?\n\n"
         "3. How do you feel about using your personal phone number in university course groups?",
         CYAN_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(q_cards):
        cx = Inches(0.8 + idx * 3.95)
        qc = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.15), Inches(3.7), Inches(4.3))
        qc.fill.solid()
        qc.fill.fore_color.rgb = CARD_WHITE
        qc.line.color.rgb = BORDER_LIGHT

        strip = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.15), Inches(3.7), Inches(0.10))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        qtf = qc.text_frame
        qtf.word_wrap = True
        qtf.margin_top = Inches(0.2)
        p1 = qtf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = col
        p1.space_after = Pt(12)

        p2 = qtf.add_paragraph()
        p2.text = content
        p2.font.size = Pt(10)
        p2.font.color.rgb = TEXT_MAIN

    gb = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.65), Inches(11.733), Inches(1.2))
    gb.fill.solid()
    gb.fill.fore_color.rgb = RGBColor(238, 242, 255)
    gb.line.color.rgb = INDIGO_PRIMARY
    gtf = gb.text_frame
    gtf.word_wrap = True
    gp1 = gtf.paragraphs[0]
    gp1.text = "Interview Execution Protocol (Transcribed with Otter.ai)"
    gp1.font.size = Pt(11)
    gp1.font.bold = True
    gp1.font.color.rgb = INDIGO_PRIMARY
    gp2 = gtf.add_paragraph()
    gp2.text = "Ask for concrete past stories, not hypothetical opinions · Let silence work · Never defend existing LMS tools · Guarantee student privacy and handle-based anonymity."
    gp2.font.size = Pt(9.5)
    gp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 7: RESEARCH FINDINGS & INSIGHTS ====================
    s7 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s7, PAGE_BG)
    add_header(s7, "STAGE 1: EMPATHIZE", "What the Research Told Us: Top Barriers & Insights")

    bar_box = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.15), Inches(5.4), Inches(5.7))
    bar_box.fill.solid()
    bar_box.fill.fore_color.rgb = CARD_WHITE
    bar_box.line.color.rgb = BORDER_LIGHT
    btf = bar_box.text_frame
    btf.word_wrap = True
    bp1 = btf.paragraphs[0]
    bp1.text = "Top Barriers Reported (n = 26 Surveyed)"
    bp1.font.size = Pt(13)
    bp1.font.bold = True
    bp1.font.color.rgb = INDIGO_DARK
    bp1.space_after = Pt(14)

    bar_items = [
        ("Tab switching to external AI (ChatGPT)", "24 / 26 (92%)", 0.92, INDIGO_PRIMARY),
        ("No coordinate doubt anchoring on slides", "22 / 26 (85%)", 0.85, VIOLET_ACCENT),
        ("Fear of asking doubts in 180-seat class", "19 / 26 (73%)", 0.73, ROSE_ACCENT),
        ("Unwanted phone exposure in class groups", "17 / 26 (65%)", 0.65, AMBER_ACCENT),
        ("Instructors enter class blind to struggles", "15 / 26 (58%)", 0.58, CYAN_ACCENT)
    ]
    for lbl, count, ratio, col in bar_items:
        p_lbl = btf.add_paragraph()
        p_lbl.text = f"{lbl} — {count}"
        p_lbl.font.size = Pt(9.5)
        p_lbl.font.bold = True
        p_lbl.font.color.rgb = TEXT_MAIN
        p_bar = btf.add_paragraph()
        p_bar.text = "█" * int(ratio * 28)
        p_bar.font.size = Pt(10.5)
        p_bar.font.color.rgb = col
        p_bar.space_after = Pt(6)

    insights = [
        ("01 // Context Fracture Kills Flow", "“I spend half my study time copying text into ChatGPT and re-formatting math formulas.” — Student Interview 2", INDIGO_PRIMARY),
        ("02 // Doubts Without Coordinates Get Lost", "Vague emails like 'Slide 12' lead to confusion. Doubt resolution drops from hours to minutes when anchored to (x, y) coordinates.", VIOLET_ACCENT),
        ("03 // Faculty Enter Classrooms Blind", "4 out of 4 instructors reported entering lectures completely unaware of which derivations caused the most friction.", CYAN_ACCENT),
        ("04 // Phone Privacy is a Hard Boundary", "Students actively avoid WhatsApp class groups to protect personal phone numbers from spam and non-academic contact.", ROSE_ACCENT)
    ]
    for idx, (title, desc, col) in enumerate(insights):
        y_pos = Inches(1.15 + idx * 1.42)
        ib = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.5), y_pos, Inches(6.0), Inches(1.3))
        ib.fill.solid()
        ib.fill.fore_color.rgb = CARD_WHITE
        ib.line.color.rgb = col
        ib.line.width = Pt(1.5)
        itf = ib.text_frame
        itf.word_wrap = True
        ip1 = itf.paragraphs[0]
        ip1.text = title
        ip1.font.size = Pt(11)
        ip1.font.bold = True
        ip1.font.color.rgb = col
        ip2 = itf.add_paragraph()
        ip2.text = desc
        ip2.font.size = Pt(9.5)
        ip2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 8: COMPETITIVE ANALYSIS ====================
    s8 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s8, PAGE_BG)
    add_header(s8, "STAGE 2: DEFINE", "Competitive Analysis & White Space Opportunity")

    t_comp = s8.shapes.add_table(6, 4, Inches(0.8), Inches(1.15), Inches(11.733), Inches(4.3))
    tc = t_comp.table
    tc.columns[0].width = Inches(2.3)
    tc.columns[1].width = Inches(2.0)
    tc.columns[2].width = Inches(3.2)
    tc.columns[3].width = Inches(4.233)

    comp_data = [
        ("Alternative", "Who Uses It", "Strength", "Gap for Our Users"),
        ("Standard LMS (Canvas / Moodle)", "All enrolled students", "Official grade & file repository", "Completely static; no in-context flags, no embedded AI, forums disconnected from slides"),
        ("Standalone ChatGPT / Claude", "Tech-savvy students", "High-quality explanations", "Requires tab switching, manual formula copy-paste, zero connection to course faculty"),
        ("Course WhatsApp / Telegram", "Student batches", "Fast, familiar messaging", "Exposes personal phone numbers; doubts get buried in chat memes; zero slide anchoring"),
        ("In-Person Office Hours", "Persistent students", "Direct instructor contact", "Only 2 hours/week; high hesitation for shy students; doesn't scale to 180+ batches"),
        ("University Email", "Formal requests", "Official communication", "Slow, asynchronous friction; impossible to point to exact slide coordinates")
    ]
    for r_idx, row in enumerate(comp_data):
        for col_idx, txt in enumerate(row):
            cell = tc.cell(r_idx, col_idx)
            cell.text = txt
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    wb = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.65), Inches(11.733), Inches(1.2))
    wb.fill.solid()
    wb.fill.fore_color.rgb = RGBColor(238, 242, 255)
    wb.line.color.rgb = INDIGO_PRIMARY
    wtf = wb.text_frame
    wtf.word_wrap = True
    wp1 = wtf.paragraphs[0]
    wp1.text = "White Space We Can Own (Desk Research with Perplexity AI)"
    wp1.font.size = Pt(11.5)
    wp1.font.bold = True
    wp1.font.color.rgb = INDIGO_PRIMARY
    wp2 = wtf.add_paragraph()
    wp2.text = (
        "An in-context, coordinate-anchored lecture canvas where students flag doubts with 1-click AI assistance "
        "and professors receive a pre-class confusion heatmap—all connected through handle-based social messaging (zero phone numbers)."
    )
    wp2.font.size = Pt(10)
    wp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 9: USER PERSONA 1 (STUDENT) ====================
    s9 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s9, PAGE_BG)
    add_header(s9, "STAGE 1: EMPATHIZE", "Primary Persona: Student (Rohan M., 20)")

    p1_left = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.15), Inches(3.6), Inches(5.6))
    p1_left.fill.solid()
    p1_left.fill.fore_color.rgb = CARD_WHITE
    p1_left.line.color.rgb = INDIGO_PRIMARY
    p1_left.line.width = Pt(1.5)
    p1_tf = p1_left.text_frame
    p1_tf.word_wrap = True

    p1_p1 = p1_tf.paragraphs[0]
    p1_p1.text = "🎓 Rohan M."
    p1_p1.font.size = Pt(16)
    p1_p1.font.bold = True
    p1_p1.font.color.rgb = INDIGO_PRIMARY
    p1_p1.space_after = Pt(6)

    p1_p2 = p1_tf.add_paragraph()
    p1_p2.text = (
        "B.Tech CSE, 2nd Year · Age 20\nHostel Resident · Night Self-Studier\n\n"
        "“I can grasp dense concepts if someone gives me a simple numerical example right where I get stuck.”\n\n"
        "Tech Stack: Laptop, iPad, ChatGPT, Discord\n"
        "Habits: Studies 9 PM – 2 AM, avoids speaking in 180-seat halls."
    )
    p1_p2.font.size = Pt(10)
    p1_p2.font.color.rgb = TEXT_MAIN

    p1_cards = [
        ("Personality", "Independent, ambitious, slightly hesitant in front of 180 peers. Prefers solving doubts autonomously before reaching out to faculty.", INDIGO_PRIMARY),
        ("Academic Goals", "■ Master deep learning & algorithm proofs\n■ Clarify complex derivations in under 2 minutes\n■ Keep academic help strictly separated from WhatsApp", VIOLET_ACCENT),
        ("Pain Points", "■ Tab-switching destroys study momentum\n■ Math formulas in PDFs don't paste cleanly into LLMs\n■ Fear of asking basic questions publicly in class", ROSE_ACCENT),
        ("Key Needs", "■ In-line 1-click ELI5 and code examples on slide text\n■ Precise coordinate pin-dropping to show exact doubts\n■ Anonymous doubt-posting option for psychological safety", EMERALD_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(p1_cards):
        cx = Inches(4.7 + (idx % 2) * 4.0)
        cy = Inches(1.15 + (idx // 2) * 2.85)
        c = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(3.8), Inches(2.65))
        c.fill.solid()
        c.fill.fore_color.rgb = CARD_WHITE
        c.line.color.rgb = BORDER_LIGHT
        
        strip = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy, Inches(3.8), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        ctf = c.text_frame
        ctf.word_wrap = True
        ctf.margin_top = Inches(0.18)
        cp1 = ctf.paragraphs[0]
        cp1.text = title
        cp1.font.size = Pt(12)
        cp1.font.bold = True
        cp1.font.color.rgb = col
        cp1.space_after = Pt(8)
        cp2 = ctf.add_paragraph()
        cp2.text = content
        cp2.font.size = Pt(9.5)
        cp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 10: USER PERSONA 2 (FACULTY) ====================
    s10 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s10, PAGE_BG)
    add_header(s10, "STAGE 1: EMPATHIZE", "Secondary Persona: Faculty (Dr. S. K., 45)")

    p2_left = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.15), Inches(3.6), Inches(5.6))
    p2_left.fill.solid()
    p2_left.fill.fore_color.rgb = CARD_WHITE
    p2_left.line.color.rgb = VIOLET_ACCENT
    p2_left.line.width = Pt(1.5)
    p2_tf = p2_left.text_frame
    p2_tf.word_wrap = True

    p2_p1 = p2_tf.paragraphs[0]
    p2_p1.text = "👨‍🏫 Dr. S. K."
    p2_p1.font.size = Pt(16)
    p2_p1.font.bold = True
    p2_p1.font.color.rgb = VIOLET_ACCENT
    p2_p1.space_after = Pt(6)

    p2_p2 = p2_tf.add_paragraph()
    p2_p2.text = (
        "Associate Professor, Computing · Age 45\nTeaches 2 sections (360+ enrolled students)\n\n"
        "“I ask 'Any questions?' to a silent classroom, then find out 40% failed the midterm proof.”\n\n"
        "Tech Stack: LMS, Zoom, University Email, Slides\n"
        "Schedule: Back-to-back lectures, tight research deadlines."
    )
    p2_p2.font.size = Pt(10)
    p2_p2.font.color.rgb = TEXT_MAIN

    p2_cards = [
        ("Personality", "Dedicated, research-oriented, values student engagement but overwhelmed by repetitive administrative emails and low office hour turnout.", INDIGO_PRIMARY),
        ("Academic Goals", "■ Identify student friction points before walking into class\n■ Address high-confusion topics in first 10 minutes\n■ Maintain work-life boundary without personal phone calls", VIOLET_ACCENT),
        ("Pain Points", "■ Silent classroom feedback leads to unexpected exam failures\n■ Office hour attendance is low despite high student confusion\n■ Vague student emails: 'I didn't get lecture 4' without context", ROSE_ACCENT),
        ("Key Needs", "■ Pre-lecture heatmap showing slide-by-slide struggle density\n■ Ability to mark flagged doubts as '✓ Addressed in Class'\n■ Private academic messaging via @handles, zero phone calls", EMERALD_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(p2_cards):
        cx = Inches(4.7 + (idx % 2) * 4.0)
        cy = Inches(1.15 + (idx // 2) * 2.85)
        c = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(3.8), Inches(2.65))
        c.fill.solid()
        c.fill.fore_color.rgb = CARD_WHITE
        c.line.color.rgb = BORDER_LIGHT

        strip = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy, Inches(3.8), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        ctf = c.text_frame
        ctf.word_wrap = True
        ctf.margin_top = Inches(0.18)
        cp1 = ctf.paragraphs[0]
        cp1.text = title
        cp1.font.size = Pt(12)
        cp1.font.bold = True
        cp1.font.color.rgb = col
        cp1.space_after = Pt(8)
        cp2 = ctf.add_paragraph()
        cp2.text = content
        cp2.font.size = Pt(9.5)
        cp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 11: EMPATHY MAP ====================
    s11 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s11, PAGE_BG)
    add_header(s11, "STAGE 1: EMPATHIZE", "Empathy Map (Synthesized Using Miro AI)")

    quadrants = [
        ("SAYS // Observable Verbal Statements", 
         "• “Which step in the derivation gives this gradient?”\n"
         "• “I don't want to ask a dumb question in front of everyone.”\n"
         "• “Can someone just give me a numerical toy example?”\n"
         "• “Don't add me to another WhatsApp group; it's mostly spam.”", 
         Inches(0.8), Inches(1.15), INDIGO_PRIMARY),
        ("THINKS // Internal Motivations & Fears", 
         "• “Will the professor judge me if I email about this?”\n"
         "• “Copying LaTeX to ChatGPT takes forever.”\n"
         "• “Are other classmates also confused on Slide 14?”\n"
         "• “I wish I could resolve this right now without leaving the slide.”", 
         Inches(6.8), Inches(1.15), VIOLET_ACCENT),
        ("DOES // Observed User Behaviors", 
         "• Downloads lecture PDF from current LMS.\n"
         "• Highlights text and switches tabs to ChatGPT.\n"
         "• Manually re-types mathematical notation.\n"
         "• Takes screenshots to share on Discord.\n"
         "• Abandons difficult slides late at night when tired.", 
         Inches(0.8), Inches(4.05), CYAN_ACCENT),
        ("FEELS // Emotional States", 
         "• Overwhelmed by dense theoretical equations.\n"
         "• Anxious before midterm examinations.\n"
         "• Isolated when stuck during late-night self study.\n"
         "• Relieved when a peer or AI explains the concept simply.", 
         Inches(6.8), Inches(4.05), EMERALD_ACCENT)
    ]
    for title, text, x_pos, y_pos, col in quadrants:
        q_box = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x_pos, y_pos, Inches(5.7), Inches(2.75))
        q_box.fill.solid()
        q_box.fill.fore_color.rgb = CARD_WHITE
        q_box.line.color.rgb = BORDER_LIGHT

        strip = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, y_pos, Inches(5.7), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        qtf = q_box.text_frame
        qtf.word_wrap = True
        qtf.margin_top = Inches(0.18)
        p1 = qtf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = col
        p1.space_after = Pt(8)
        p2 = qtf.add_paragraph()
        p2.text = text
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 12: IDEATION HMW + SCAMPER ====================
    s12 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s12, PAGE_BG)
    add_header(s12, "STAGE 3: IDEATE", "Ideation Framework: HMW Questions & SCAMPER Analysis")

    hmw_box = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.15), Inches(4.8), Inches(5.6))
    hmw_box.fill.solid()
    hmw_box.fill.fore_color.rgb = INDIGO_DARK
    hmw_box.line.color.rgb = INDIGO_PRIMARY
    htf = hmw_box.text_frame
    htf.word_wrap = True

    hp1 = htf.paragraphs[0]
    hp1.text = "Four How Might We (HMW) Questions"
    hp1.font.size = Pt(14)
    hp1.font.bold = True
    hp1.font.color.rgb = VIOLET_ACCENT
    hp1.space_after = Pt(14)

    hmw_items = [
        "1. How might we eliminate tab switching so students receive instant AI explanations directly on lecture slides?",
        "2. How might we allow students to pinpoint exact confusion on slides and videos in under 10 seconds?",
        "3. How might we give professors real-time visibility into slide struggle points before class starts?",
        "4. How might we enable instant academic messaging that protects student phone privacy while facilitating collaboration?"
    ]
    for h in hmw_items:
        hp = htf.add_paragraph()
        hp.text = h
        hp.font.size = Pt(10)
        hp.font.color.rgb = CARD_WHITE
        hp.space_after = Pt(12)

    t_scamp = s12.shapes.add_table(8, 2, Inches(5.9), Inches(1.15), Inches(6.6), Inches(5.6))
    t_sc = t_scamp.table
    t_sc.columns[0].width = Inches(1.6)
    t_sc.columns[1].width = Inches(5.0)

    scamper_data = [
        ("SCAMPER Lens", "Application on 'Lecture Slide + Doubt Resolution'"),
        ("S Substitute", "Replace external ChatGPT tab with an on-slide floating AI copilot"),
        ("C Combine", "Combine slide viewer, pin-dropping, peer discussions, and DMs into one canvas"),
        ("A Adapt", "Adapt Instagram-style handle DMs to academic teacher-student messaging"),
        ("M Modify", "Turn static slide coordinates into interactive heatmap data for professors"),
        ("P Put to other use", "Use student doubt flags as training context for generating practice quizzes"),
        ("E Eliminate", "Eliminate personal phone numbers completely; use academic @handles"),
        ("R Reverse", "Instead of waiting for midterm failure, surface student confusion pre-lecture")
    ]
    for r_idx, (c0_txt, c1_txt) in enumerate(scamper_data):
        c0, c1 = t_sc.cell(r_idx, 0), t_sc.cell(r_idx, 1)
        c0.text, c1.text = c0_txt, c1_txt
        for cell in (c0, c1):
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    # ==================== SLIDE 13: IMPACT-EFFORT MATRIX ====================
    s13 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s13, PAGE_BG)
    add_header(s13, "STAGE 3: IDEATE", "Prioritising Ideas: Impact–Effort Matrix & MVP Scope")

    grid = s13.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.15), Inches(6.0), Inches(4.3))
    grid.fill.solid()
    grid.fill.fore_color.rgb = CARD_WHITE
    grid.line.color.rgb = BORDER_LIGHT
    gtf = grid.text_frame
    gtf.word_wrap = True
    gp1 = gtf.paragraphs[0]
    gp1.text = (
        "QUICK WINS (High Impact, Low Effort)           MAJOR PROJECTS (High Impact, High Effort)\n\n"
        "  ② Inline AI Copilot (Explain, ELI5)           ① Coordinate Slide Pin Flagging\n"
        "  ③ Anonymous Flagging Toggle                  ⑧ Teacher Confusion Heatmap\n"
        "  ⑤ 'I Understand Now!' Self-Resolution        \n\n"
        "─────────────────────────────────────────────────────────────\n\n"
        "FILL-INS (Low Impact, Low Effort)             RECONSIDER (Low Impact, High Effort)\n\n"
        "  ④ Custom Lecture Deck Upload                 ⑥ VR 3D Classroom Simulation\n"
        "                                               ⑦ Automated Lecture Dubbing"
    )
    gp1.font.size = Pt(9.5)
    gp1.font.color.rgb = TEXT_MAIN

    ideas_box = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.1), Inches(1.15), Inches(5.4), Inches(4.3))
    ideas_box.fill.solid()
    ideas_box.fill.fore_color.rgb = CARD_WHITE
    ideas_box.line.color.rgb = BORDER_LIGHT
    itf = ideas_box.text_frame
    itf.word_wrap = True
    ip1 = itf.paragraphs[0]
    ip1.text = "Concept Backlog Evaluation"
    ip1.font.size = Pt(13)
    ip1.font.bold = True
    ip1.font.color.rgb = INDIGO_DARK
    ip1.space_after = Pt(8)

    ideas_list = [
        "1. Coordinate-anchored slide pin flagging (MVP)",
        "2. Inline text-selection AI copilot (Explain, ELI5, Example, Quiz) (MVP)",
        "3. Anonymous flagging toggle for psychological safety (MVP)",
        "4. Custom lecture deck markdown / PDF creator (MVP)",
        "5. 'I Understand Now!' self-resolution button (MVP)",
        "6. VR 3D classroom avatars (Deferred - high effort)",
        "7. Multi-language automated voice dubbing (Deferred)",
        "8. Teacher confusion analytics heatmap dashboard (MVP)"
    ]
    for idea in ideas_list:
        p = itf.add_paragraph()
        p.text = idea
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(3)

    dec_box = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.65), Inches(11.733), Inches(1.2))
    dec_box.fill.solid()
    dec_box.fill.fore_color.rgb = RGBColor(238, 242, 255)
    dec_box.line.color.rgb = INDIGO_PRIMARY
    dtf = dec_box.text_frame
    dtf.word_wrap = True
    dp1 = dtf.paragraphs[0]
    dp1.text = "Decision: Core MVP Scope Locked"
    dp1.font.size = Pt(11)
    dp1.font.bold = True
    dp1.font.color.rgb = INDIGO_PRIMARY
    dp2 = dtf.add_paragraph()
    dp2.text = "Build Ideas 1, 2, 3, 5, and 8 into the core release, with 4 as a rapid course creator. Defer VR avatars and auto-dubbing to v2.0."
    dp2.font.size = Pt(10)
    dp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 14: STORYBOARD ====================
    s14 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s14, PAGE_BG)
    add_header(s14, "STAGE 3: IDEATE", "Storyboard: Student's Study Journey, Before and After")

    story_steps = [
        ("01 // Stuck on Slide 3", "Rohan studies late at night. Hits a vanishing gradient formula with 3 skipped derivation steps.", INDIGO_PRIMARY),
        ("02 // Tab Fatigue & Lost Flow", "Opens 4 tabs to ChatGPT, copies LaTeX equations, reformats text, gets distracted by notifications.", ROSE_ACCENT),
        ("03 // Discovers LMS 2.0", "Opens lecture canvas where slides, coordinate pins, and embedded AI co-exist on one screen.", VIOLET_ACCENT),
        ("04 // 1-Click ELI5 AI", "Highlights formula: clicks 'ELI5'. Receives instant intuitive telephone analogy in 1 second.", CYAN_ACCENT),
        ("05 // Anonymous Flag Pin", "Drops pin on derivation: 'Can someone show numerical steps?' Classmates join discussion.", EMERALD_ACCENT),
        ("06 // Pre-Lecture Clarification", "Dr. S. K. checks heatmap before class, opens Slide 3, and explains the derivation on the board.", INDIGO_DARK)
    ]
    for idx, (title, desc, col) in enumerate(story_steps):
        s_x = Inches(0.8 + (idx % 3) * 3.95)
        s_y = Inches(1.15 + (idx // 3) * 2.85)
        sb = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, s_x, s_y, Inches(3.7), Inches(2.65))
        sb.fill.solid()
        sb.fill.fore_color.rgb = CARD_WHITE
        sb.line.color.rgb = BORDER_LIGHT

        strip = s14.shapes.add_shape(MSO_SHAPE.RECTANGLE, s_x, s_y, Inches(3.7), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        sbtf = sb.text_frame
        sbtf.word_wrap = True
        sbtf.margin_top = Inches(0.18)
        p1 = sbtf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = col
        p1.space_after = Pt(8)
        p2 = sbtf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 15: CUSTOMER JOURNEY MAP ====================
    s15 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s15, PAGE_BG)
    add_header(s15, "STAGE 1: EMPATHIZE", "Customer Journey Map: Lecture Study & Doubt Resolution")

    t_jm = s15.shapes.add_table(7, 6, Inches(0.8), Inches(1.15), Inches(11.733), Inches(5.6))
    tjm = t_jm.table
    for i in range(6):
        tjm.columns[i].width = Inches(1.955)

    jm_data = [
        ("Dimension", "1. Open Slides", "2. Hit Obstacle", "3. Seek Help", "4. Collaborate", "5. In-Class Recap"),
        ("Action", "Logs in, opens Module 4 slides", "Reads Slide 3; skips formula steps", "Highlights formula text", "Drops anonymous pin flag", "Attends lecture next day"),
        ("Touchpoint", "Course Hub", "Slide Canvas", "Floating AI Pill", "Threaded Sidebar", "Classroom Screen"),
        ("User Thinks", "“Hope I can finish this module quickly.”", "“Why is the derivative capped at 0.25?”", "“Let me see what the AI says first.”", "“Did anyone else find this confusing?”", "“Awesome, professor is explaining it!”"),
        ("Emotion (Today)", "Neutral 😐", "Frustrated 😫", "Fatigued 🥱", "Anxious 😰", "Confused 😕"),
        ("Emotion (LMS 2.0)", "Focused 🎯", "Empowered 💡", "Delighted ⚡", "Collaborative 🤝", "Confident 🌟"),
        ("Opportunity", "Clean unified viewer", "Contextual highlight", "Instant inline ELI5", "Peer micro-threads", "Teacher Heatmap")
    ]
    for r_idx, row in enumerate(jm_data):
        for c_idx, txt in enumerate(row):
            cell = tjm.cell(r_idx, c_idx)
            cell.text = txt
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            elif r_idx == 4:
                p.font.color.rgb = ROSE_ACCENT
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(254, 242, 242)
            elif r_idx == 5:
                p.font.color.rgb = EMERALD_ACCENT
                p.font.bold = True
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 253, 244)
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    # ==================== SLIDE 16: INFORMATION ARCHITECTURE ====================
    s16 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s16, PAGE_BG)
    add_header(s16, "STAGE 4: PROTOTYPE", "Information Architecture: Four Core System Pillars")

    ia_pillars = [
        ("01 // Lecture Canvas", "• Multi-slide carousel viewer\n• Video stream with scrub bar\n• KaTeX math typesetting\n• Coordinate pin overlay\n• Full-screen reading mode", INDIGO_PRIMARY),
        ("02 // In-Context AI Copilot", "• Text selection floating menu\n• Explain (formal theory)\n• ELI5 (intuitive analogies)\n• Real-world code examples\n• 60-Second retention quiz", VIOLET_ACCENT),
        ("03 // Flags & Heatmap Engine", "• Pinpoint coordinate flags\n• Issue tags (Confused, Example, Pace)\n• Anonymous flagging toggle\n• Voice note audio recorder\n• Pre-class confusion heatmap", CYAN_ACCENT),
        ("04 // Campus Social Layer", "• Unique @handles (no phone #s)\n• Class student/faculty directory\n• Direct Messages (DMs)\n• 1-click slide flag attachments\n• Instant Student ↔ Teacher toggle", EMERALD_ACCENT)
    ]
    for idx, (title, items, col) in enumerate(ia_pillars):
        c_x = Inches(0.8 + idx * 2.95)
        ic = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_x, Inches(1.15), Inches(2.8), Inches(5.6))
        ic.fill.solid()
        ic.fill.fore_color.rgb = CARD_WHITE
        ic.line.color.rgb = BORDER_LIGHT

        strip = s16.shapes.add_shape(MSO_SHAPE.RECTANGLE, c_x, Inches(1.15), Inches(2.8), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        itf = ic.text_frame
        itf.word_wrap = True
        itf.margin_top = Inches(0.18)
        ip1 = itf.paragraphs[0]
        ip1.text = title
        ip1.font.size = Pt(12)
        ip1.font.bold = True
        ip1.font.color.rgb = col
        ip1.space_after = Pt(12)
        ip2 = itf.add_paragraph()
        ip2.text = items
        ip2.font.size = Pt(9.5)
        ip2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 17: USER FLOW ====================
    s17 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s17, PAGE_BG)
    add_header(s17, "STAGE 4: PROTOTYPE", "User Flow: Study Material, Query AI & Resolve Doubts")

    uf_box = s17.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.15), Inches(11.733), Inches(5.6))
    uf_box.fill.solid()
    uf_box.fill.fore_color.rgb = CARD_WHITE
    uf_box.line.color.rgb = BORDER_LIGHT
    utf = uf_box.text_frame
    utf.word_wrap = True
    up1 = utf.paragraphs[0]
    up1.text = "Happy Path (7 Steps) vs. Alternative Doubt Resolution Loops"
    up1.font.size = Pt(13)
    up1.font.bold = True
    up1.font.color.rgb = INDIGO_DARK
    up1.space_after = Pt(14)

    flow_text = (
        "[Step 1: Open Course Module] ──► [Step 2: Read Slide Canvas]\n"
        "                                           │\n"
        "                                           ▼\n"
        "                                  {Concept Confusing?}\n"
        "                                   ├── YES ──► [Step 3: Highlight Text] ──► [Step 4: Click AI Action (ELI5/Explain)]\n"
        "                                   │                                                  │\n"
        "                                   │                                                  ▼\n"
        "                                   │                                         {Understood Now?}\n"
        "                                   │                                          ├── YES ──► [Step 7: Continue Reading] ──► (End)\n"
        "                                   │                                          └── NO\n"
        "                                   │                                               │\n"
        "                                   ▼                                               ▼\n"
        "                      [Step 5: Click 'Drop Pin to Flag'] ◄─────────────────────────┘\n"
        "                                   │\n"
        "                                   ▼\n"
        "                      [Choose: Anonymous? + Voice Note?]\n"
        "                                   │\n"
        "                                   ▼\n"
        "                      [Step 6: Post Flag to Slide Thread] ──► {Teacher Heatmap Updated Live}\n"
        "                                   │\n"
        "                                   ▼\n"
        "                      [Peer/Teacher Replies or Class Recap] ──► [Click 'I Understand Now!'] ──► (End)"
    )
    up2 = utf.add_paragraph()
    up2.text = flow_text
    up2.font.size = Pt(10.5)
    up2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 18: LOW-FIDELITY WIREFRAMES ====================
    s18 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s18, PAGE_BG)
    add_header(s18, "STAGE 4: PROTOTYPE", "Low-Fidelity Wireframes (Designed via Figma AI)")

    wireframes = [
        ("01 // Slide Canvas & Pin", "[ Course: CS301 ] [ Role: Student ]\n---------------------------------\n| [SLIDE 03] Vanishing Gradients |\n|                               |\n| σ'(z) ≤ 0.25                  |\n|       🚩 #1 [42%, 38%]        |\n|                               |\n| [Prev] [ 3 / 5 ] [Next]       |\n---------------------------------", INDIGO_PRIMARY),
        ("02 // Inline AI Popover", "Text: 'multiplication of weights'\n=================================\n| ✨ Explain | 😊 ELI5 | ❓ Quiz |\n=================================\n• Intuition: Telephone game\n• Derivation: Repeated 0.25x\n• Key Takeaway: Signal fades\n[ Save to Slide Flag ]", VIOLET_ACCENT),
        ("03 // Flag Thread & Audio", "Flag #1 · Slide 3 · Confused\n---------------------------------\n[ 🎙️ Voice Question Attached ]\n'Why does Sigmoid derivative cap?'\n\n@priya: σ(0)=0.5, so 0.5*0.5=0.25!\n@prof: Will recap on board!\n[ 🎉 I Understand Now! ]", CYAN_ACCENT),
        ("04 // Instagram-Style DM", "Academic DMs (@Handles Only)\n=================================\n@prof_alan (Faculty)\n'Sum along axis 0 with keepdims'\n\n@priya_code (Student)\n'Check Slide 4 Adam toy example'\n---------------------------------\n[ Type message... ] [ Send ]", EMERALD_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(wireframes):
        w_x = Inches(0.8 + idx * 2.95)
        wb = s18.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, w_x, Inches(1.15), Inches(2.8), Inches(5.6))
        wb.fill.solid()
        wb.fill.fore_color.rgb = CARD_WHITE
        wb.line.color.rgb = BORDER_LIGHT

        strip = s18.shapes.add_shape(MSO_SHAPE.RECTANGLE, w_x, Inches(1.15), Inches(2.8), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        wbtf = wb.text_frame
        wbtf.word_wrap = True
        wbtf.margin_top = Inches(0.18)
        wp1 = wbtf.paragraphs[0]
        wp1.text = title
        wp1.font.size = Pt(11.5)
        wp1.font.bold = True
        wp1.font.color.rgb = col
        wp1.space_after = Pt(8)
        wp2 = wbtf.add_paragraph()
        wp2.text = content
        wp2.font.size = Pt(9)
        wp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 19: HIGH-FIDELITY PROTOTYPE ====================
    s19 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s19, PAGE_BG)
    add_header(s19, "STAGE 4: PROTOTYPE", "High-Fidelity Working Prototype (Live at localhost:8000)")

    hifi_screens = [
        ("Screen 1: Interactive Canvas", "• KaTeX formula rendering\n• Pinned coordinate flags (🚩 #1)\n• Material switcher (Slides/Video)\n• Instant Student/Teacher toggle", INDIGO_PRIMARY),
        ("Screen 2: Inline AI Copilot", "• Highlight text anywhere\n• 4 Tabs: Explain, ELI5, Example, Quiz\n• Fast response, zero context switch\n• 1-Click share to slide thread", VIOLET_ACCENT),
        ("Screen 3: Discussion & Resolution", "• Micro-thread attached to pin\n• '🎉 I Understand Now!' button\n• Anonymous flagging badge 🕵️\n• Audio voice note playback pill", CYAN_ACCENT),
        ("Screen 4: Confusion Heatmap & DMs", "• Pre-lecture friction density chart\n• Breakdown: Confused vs Pace vs Math\n• Handle DMs (Zero phone numbers)\n• Real-time WebSocket delivery", EMERALD_ACCENT)
    ]
    for idx, (title, bullets, col) in enumerate(hifi_screens):
        h_x = Inches(0.8 + idx * 2.95)
        hc = s19.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, h_x, Inches(1.15), Inches(2.8), Inches(5.6))
        hc.fill.solid()
        hc.fill.fore_color.rgb = CARD_WHITE
        hc.line.color.rgb = BORDER_LIGHT

        strip = s19.shapes.add_shape(MSO_SHAPE.RECTANGLE, h_x, Inches(1.15), Inches(2.8), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        htf = hc.text_frame
        htf.word_wrap = True
        htf.margin_top = Inches(0.18)
        hp1 = htf.paragraphs[0]
        hp1.text = title
        hp1.font.size = Pt(11.5)
        hp1.font.bold = True
        hp1.font.color.rgb = col
        hp1.space_after = Pt(10)
        hp2 = htf.add_paragraph()
        hp2.text = bullets
        hp2.font.size = Pt(9.5)
        hp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 20: USABILITY TESTING ====================
    s20 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s20, PAGE_BG)
    add_header(s20, "STAGE 5: TEST", "Usability Testing & SUS Score (Evaluated by Team 5)")

    t_sus = s20.shapes.add_table(6, 7, Inches(0.8), Inches(1.15), Inches(6.8), Inches(3.6))
    ts = t_sus.table
    ts.columns[0].width = Inches(1.6)
    for i in range(1, 7):
        ts.columns[i].width = Inches(0.86)

    sus_data = [
        ("Metric", "P1", "P2", "P3", "P4", "P5", "Avg"),
        ("Task A (s)", "28", "35", "22", "42", "29", "31.2s"),
        ("Task B (s)", "34", "41", "26", "48", "31", "36.0s"),
        ("Errors", "0", "1", "0", "1", "0", "0.4"),
        ("Difficulty", "Low", "Low", "Low", "Med", "Low", "Low"),
        ("SUS Score", "87.5", "82.5", "90.0", "77.5", "85.0", "84.5")
    ]
    for r_idx, row in enumerate(sus_data):
        for c_idx, txt in enumerate(row):
            cell = ts.cell(r_idx, c_idx)
            cell.text = txt
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            elif r_idx == 5:
                p.font.bold = True
                p.font.color.rgb = EMERALD_ACCENT
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 253, 244)
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    gb_sus = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.0), Inches(6.8), Inches(1.7))
    gb_sus.fill.solid()
    gb_sus.fill.fore_color.rgb = RGBColor(240, 253, 244)
    gb_sus.line.color.rgb = EMERALD_ACCENT
    gtf = gb_sus.text_frame
    gtf.word_wrap = True
    gp1 = gtf.paragraphs[0]
    gp1.text = "System Usability Scale (SUS): 84.5 / 100  (Grade: A / Excellent)"
    gp1.font.size = Pt(13)
    gp1.font.bold = True
    gp1.font.color.rgb = EMERALD_ACCENT
    gp2 = gtf.add_paragraph()
    gp2.text = "Industry benchmark is 68.0. LMS 2.0 scored in the top 10th percentile for user satisfaction and ease of doubt clarification."
    gp2.font.size = Pt(10)
    gp2.font.color.rgb = TEXT_MAIN

    chg_box = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.9), Inches(1.15), Inches(4.6), Inches(5.55))
    chg_box.fill.solid()
    chg_box.fill.fore_color.rgb = CARD_WHITE
    chg_box.line.color.rgb = BORDER_LIGHT

    strip = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.9), Inches(1.15), Inches(4.6), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = AMBER_ACCENT
    strip.line.fill.background()

    ctf = chg_box.text_frame
    ctf.word_wrap = True
    ctf.margin_top = Inches(0.18)
    cp1 = ctf.paragraphs[0]
    cp1.text = "What we changed after testing"
    cp1.font.size = Pt(13)
    cp1.font.bold = True
    cp1.font.color.rgb = INDIGO_DARK
    cp1.space_after = Pt(8)

    changes = (
        "Finding 1: P4 hesitated to post a question under real name.\n"
        "Fix: Added Anonymous Flagging toggle 🕵️ so classmates only see 'Anonymous Classmate'.\n\n"
        "Finding 2: P2 resolved doubt with AI but flag remained active on the heatmap.\n"
        "Fix: Added '🎉 I Understand Now!' self-resolution button for instant student closure.\n\n"
        "Finding 3: Typing on mobile took too long.\n"
        "Fix: Added 15-second Audio Voice Note recorder.\n\n"
        "Re-test: All 5 participants successfully completed both tasks in < 35 seconds with zero hesitation."
    )
    cp2 = ctf.add_paragraph()
    cp2.text = changes
    cp2.font.size = Pt(9.5)
    cp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 21: ACCESSIBILITY AUDIT ====================
    s21 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s21, PAGE_BG)
    add_header(s21, "STAGE 5: TEST", "Accessibility Audit of Our Own Prototype")

    t_a11y = s21.shapes.add_table(10, 3, Inches(0.8), Inches(1.15), Inches(7.5), Inches(5.6))
    ta = t_a11y.table
    ta.columns[0].width = Inches(2.3)
    ta.columns[1].width = Inches(1.0)
    ta.columns[2].width = Inches(4.2)

    a11y_data = [
        ("Check", "Pass?", "Evidence / Action"),
        ("Text readable without zoom", "✓", "16 px base font, high-legibility Plus Jakarta Sans"),
        ("Color contrast ≥ 4.5:1", "✓", "Navy text on white (14.2:1); white on navy (14.2:1)"),
        ("Not color-only meaning", "✓", "Flags carry icons (flag, mic, shield) and text labels"),
        ("Touch targets ≥ 48 px", "✓", "All buttons padded to > 48 px for mobile fingers"),
        ("Consistent navigation", "✓", "Persistent top header and standard sidebar navigation"),
        ("Clear error messages", "✓", "Inline alerts when audio permissions or notes are empty"),
        ("Keyboard navigable", "✓", "Tab navigation between slides, buttons, and popups"),
        ("Screen reader labels", "✓", "Aria-labels on flag pins, AI modal, and DM drawer"),
        ("Works on slow connection", "✓", "Static HTML/JS loads fast; offline local fallback for AI")
    ]
    for r_idx, (col0, col1, col2) in enumerate(a11y_data):
        c0, c1, c2 = ta.cell(r_idx, 0), ta.cell(r_idx, 1), ta.cell(r_idx, 2)
        c0.text, c1.text, c2.text = col0, col1, col2
        for cell in (c0, c1, c2):
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = INDIGO_PRIMARY
            else:
                p.font.color.rgb = TEXT_MAIN
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_WHITE if r_idx % 2 == 0 else CARD_LIGHT

    try_box = s21.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.6), Inches(1.15), Inches(3.9), Inches(5.6))
    try_box.fill.solid()
    try_box.fill.fore_color.rgb = CARD_WHITE
    try_box.line.color.rgb = BORDER_LIGHT

    strip = s21.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.6), Inches(1.15), Inches(3.9), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = CYAN_ACCENT
    strip.line.fill.background()

    ttf = try_box.text_frame
    ttf.word_wrap = True
    ttf.margin_top = Inches(0.18)
    tp1 = ttf.paragraphs[0]
    tp1.text = "Try it yourself: 3 Constraints"
    tp1.font.size = Pt(13)
    tp1.font.bold = True
    tp1.font.color.rgb = INDIGO_DARK
    tp1.space_after = Pt(10)

    try_items = (
        "1. One hand only:\n"
        "Buttons positioned within natural thumb reach in lower screen areas.\n\n"
        "2. Min. brightness:\n"
        "High-contrast text ensures formulas remain legible under glare.\n\n"
        "3. Sound off:\n"
        "All voice questions automatically provide a text note fallback.\n\n"
        "─────────────────────────\n"
        "Why it matters here:\n"
        "Students studying under fatigue or late at night notice accessibility failures first. A learning tool must be friction-free."
    )
    tp2 = ttf.add_paragraph()
    tp2.text = try_items
    tp2.font.size = Pt(9.5)
    tp2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 22: CONCLUSION & LEARNINGS ====================
    s22 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s22, PAGE_BG)
    add_header(s22, "CONCLUSION", "Key Learnings, Project Pivot & Next Steps")

    c_cards = [
        ("What we found", "87% of students suffer from tab fatigue and 74% hesitate to ask questions publicly in class. The biggest gap is not missing lecture materials, but missing in-context comprehension tools.", INDIGO_PRIMARY),
        ("What we built", "LMS 2.0: A live unified canvas combining coordinate slide flags, in-line generative AI assistance (Explain, ELI5, Example, Quiz), and handle-based social messaging. Tested SUS: 84.5.", VIOLET_ACCENT),
        ("What we learned (Our Pivot)", "We began with the idea of a 'homework solver bot'. User interviews revealed students cared far more about in-context clarification of specific slide lines during self-study. We rebuilt the architecture around coordinate flagging first.", AMBER_ACCENT),
        ("Limits & Next steps", "Tested with 32 students and 4 faculty. Next: Pilot across full semester computing cohorts, add multi-file batch upload, and integrate institutional Single Sign-On (SSO).", CYAN_ACCENT)
    ]
    for idx, (title, content, col) in enumerate(c_cards):
        c_x = Inches(0.8 + (idx % 2) * 5.95)
        c_y = Inches(1.15 + (idx // 2) * 2.25)
        cb = s22.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_x, c_y, Inches(5.7), Inches(2.05))
        cb.fill.solid()
        cb.fill.fore_color.rgb = CARD_WHITE
        cb.line.color.rgb = BORDER_LIGHT

        strip = s22.shapes.add_shape(MSO_SHAPE.RECTANGLE, c_x, c_y, Inches(5.7), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        cbtf = cb.text_frame
        cbtf.word_wrap = True
        cbtf.margin_top = Inches(0.18)
        p1 = cbtf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = col
        p1.space_after = Pt(6)
        p2 = cbtf.add_paragraph()
        p2.text = content
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_MAIN

    one_sen = s22.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.75), Inches(11.733), Inches(1.1))
    one_sen.fill.solid()
    one_sen.fill.fore_color.rgb = RGBColor(238, 242, 255)
    one_sen.line.color.rgb = INDIGO_PRIMARY
    ostf = one_sen.text_frame
    ostf.word_wrap = True
    op1 = ostf.paragraphs[0]
    op1.text = "One Sentence to Remember"
    op1.font.size = Pt(11)
    op1.font.bold = True
    op1.font.color.rgb = INDIGO_PRIMARY
    op2 = ostf.add_paragraph()
    op2.text = "When you embed problem-solving directly where confusion happens, course content transforms from a static archive into a collaborative classroom."
    op2.font.size = Pt(10.5)
    op2.font.color.rgb = TEXT_MAIN

    # ==================== SLIDE 23: THANK YOU ====================
    s23 = prs.slides.add_slide(blank_layout)
    apply_slide_background(s23, BG_DARK)

    glow23 = s23.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.0), Inches(-1.0), Inches(5.5), Inches(5.5))
    glow23.fill.solid()
    glow23.fill.fore_color.rgb = INDIGO_DARK
    glow23.line.fill.background()

    tb23 = s23.shapes.add_textbox(Inches(1.0), Inches(0.8), Inches(11.3), Inches(5.8))
    tf23 = tb23.text_frame
    tf23.word_wrap = True

    tp0 = tf23.paragraphs[0]
    tp0.text = "Thank You"
    tp0.font.size = Pt(44)
    tp0.font.bold = True
    tp0.font.color.rgb = CARD_WHITE
    tp0.space_after = Pt(20)

    tp1 = tf23.add_paragraph()
    tp1.text = (
        "Presented by: Team No. 5 (CA2 Group Project)\n"
        "• Boris Stephane Franck Ngono · 12515398 (Research & Empathy Lead)\n"
        "• Suman Saha · 12524973 (Ideation & Prototype Lead)\n"
        "• Mary Alanis · 12516852 (Testing & Usability Lead)\n\n"
        "Section: K4P25CB       Faculty Mentor: Prof. Kamaljeet Kaur Dhillon\n"
        "Course: CSD233 · Design Thinking (30 Marks Evaluation Rubric)\n\n"
        "─────────────────────────────────────────────────────────────\n"
        "Additional Project Links & Deliverables:\n"
        "• Working Prototype: http://127.0.0.1:8000\n"
        "• GitHub Repository: https://github.com/0x-ryo/LMS-2.0\n"
        "• Full CA2 Documentation: docs/CA2_Design_Thinking_LMS2_Report.docx (and .pdf)\n\n"
        "AI Tools Utilized: Otter.ai (Transcripts) · Miro AI (Mapping) · ChatGPT / Perplexity AI (Ideation) · Figma AI (Wireframes) · Python Contextual AI (Product)"
    )
    tp1.font.size = Pt(11.5)
    tp1.font.color.rgb = RGBColor(220, 230, 245)

    out_path = "docs/LMS2_Design_Thinking_CA2_Presentation.pptx"
    prs.save(out_path)
    print(f"Bespoke 23-slide presentation successfully generated at: {out_path}")

if __name__ == "__main__":
    build_custom_presentation()
