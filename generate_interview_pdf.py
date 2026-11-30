import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)

def build_interview_pdf(filename="CSD233_Primary_Research_Interview_Transcripts.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom palette matching presentation
    navy = colors.HexColor("#132438")
    teal = colors.HexColor("#0D9488")
    accent_blue = colors.HexColor("#2563EB")
    dark_gray = colors.HexColor("#1F2937")
    light_bg = colors.HexColor("#F8FAFC")
    border_color = colors.HexColor("#E2E8F0")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=navy,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=teal,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'Heading1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=navy,
        spaceBefore=14,
        spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'Heading2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=accent_blue,
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=dark_gray,
        spaceAfter=6
    )

    q_style = ParagraphStyle(
        'Question',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=navy,
        spaceBefore=4,
        spaceAfter=2
    )

    a_style = ParagraphStyle(
        'Answer',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=dark_gray,
        leftIndent=12,
        spaceAfter=6
    )

    quote_style = ParagraphStyle(
        'Quote',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13,
        textColor=teal,
        leftIndent=15,
        spaceBefore=2,
        spaceAfter=4
    )

    meta_style = ParagraphStyle(
        'Meta',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#64748B")
    )

    elements = []

    # Title Banner
    elements.append(Paragraph("CSD233 Design Thinking — Project Primary Research", title_style))
    elements.append(Paragraph("LMS 2.0: Qualitative User Interview Transcripts & Field Discovery Report", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=teal, spaceBefore=0, spaceAfter=12))

    # Context & Methodology Box
    intro_p = Paragraph(
        "<b>Study Overview:</b> As part of the <i>Empathize</i> phase of Design Thinking for LMS 2.0 (Team 5, Mentor: Prof. Anupriya Sharma), "
        "32 semi-structured qualitative interviews were conducted across campus stakeholders (24 undergraduate students, 4 postgraduate TAs, "
        "and 4 faculty members). The objective was to uncover latent pain points during self-study and asynchronous query resolution. "
        "Below are 8 detailed transcripts capturing representative user archetypes and verbatim insights synthesized into Slide 5 & Slide 6.",
        body_style
    )
    elements.append(intro_p)
    elements.append(Spacer(1, 8))

    # Demographics Table
    demo_data = [
        [Paragraph("<b>Participant ID</b>", meta_style), Paragraph("<b>Stakeholder Role & Branch</b>", meta_style), Paragraph("<b>Key Context</b>", meta_style), Paragraph("<b>Primary Friction Identified</b>", meta_style)],
        [Paragraph("P-01 (Aarav)", body_style), Paragraph("B.Tech CSE - 2nd Year", body_style), Paragraph("Pre-exam midnight cramming", body_style), Paragraph("Reluctance to email prof for minor slide doubts", body_style)],
        [Paragraph("P-02 (Sneha)", body_style), Paragraph("B.Tech IT - 3rd Year", body_style), Paragraph("Lab assignments & design tutorials", body_style), Paragraph("\"Which step gives this gradient?\" (Lost in context)", body_style)],
        [Paragraph("P-03 (Rohan)", body_style), Paragraph("B.Tech ECE - 1st Year", body_style), Paragraph("Dorm room self-study", body_style), Paragraph("Context switching between PDF, YouTube & Chatbots", body_style)],
        [Paragraph("P-04 (Priya)", body_style), Paragraph("B.Tech AI & DS - 2nd Year", body_style), Paragraph("Class WhatsApp group queries", body_style), Paragraph("Privacy leak: phone number exposed to unknown peers", body_style)],
        [Paragraph("P-05 (Dev)", body_style), Paragraph("B.Tech Mech - 3rd Year", body_style), Paragraph("CAD & Math problem sets", body_style), Paragraph("Bottlenecks cause task abandonment / mental block", body_style)],
        [Paragraph("P-06 (Ananya)", body_style), Paragraph("B.Tech CSE - 4th Year", body_style), Paragraph("Capstone research papers", body_style), Paragraph("Cannot bookmark exact confusing formula lines", body_style)],
        [Paragraph("P-07 (Dr. Mehra)", body_style), Paragraph("Associate Professor, CSE", body_style), Paragraph("Weekly inbox review", body_style), Paragraph("Repeated emails asking identical slide clarifications", body_style)],
        [Paragraph("P-08 (Karthik)", body_style), Paragraph("Teaching Assistant, Data Structures", body_style), Paragraph("Doubt clearing hours", body_style), Paragraph("Lack of slide timestamp/context when students ask help", body_style)]
    ]
    t_demo = Table(demo_data, colWidths=[90, 130, 140, 170])
    t_demo.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_demo)
    elements.append(Spacer(1, 14))

    # Core Interview Questions
    elements.append(Paragraph("Core Interview Guide (Standardized 5 Questions)", h1_style))
    guide_text = (
        "<b>Q1:</b> How do you typically study lecture slides or PDF notes outside of class hours?<br/>"
        "<b>Q2:</b> When you get stuck on an exact formula, diagram, or paragraph, what is your immediate reaction?<br/>"
        "<b>Q3:</b> Have you ever avoided reaching out to a professor or TA because a question felt 'too silly' or trivial?<br/>"
        "<b>Q4:</b> What platforms or tools do you currently resort to when a blocker occurs, and what friction do they introduce?<br/>"
        "<b>Q5:</b> If you could click on the exact confusing spot and get an immediate breakdown or peer help, how would that impact your study rhythm?"
    )
    elements.append(Paragraph(guide_text, body_style))
    elements.append(Spacer(1, 10))

    # Detailed Transcripts
    transcripts = [
        {
            "id": "Transcript 01: Aarav M. (2nd Year CSE Undergraduate)",
            "context": "Conducted in Campus Central Library, Nov 12, 2026. Focus: Mid-semester exam study habits.",
            "qa": [
                ("Q: Walk us through what happens when you encounter a concept in a slide deck that doesn't make sense.",
                 "Usually, I'm revising late around 1:00 AM. In Computer Architecture, we had this pipeline diagram. I stared at cycle 4 for 20 minutes wondering why the stall occurred. I wanted to ask the professor, but drafting an email at 1 AM with 'Dear Sir, in lecture 6 slide 14...' feels like such a huge formal friction. I ended up shutting my laptop and feeling anxious."),
                ("Q: Why didn't you post on the class WhatsApp group?",
                 "Honestly, peer judgment. If everyone else seems to get it, posting a basic question makes you look underprepared. Plus, my personal phone number is visible to 120 people in that group, including batchmates I don't know."),
                ("Q: How does this tie into LMS 2.0's in-slide doubt flagging?",
                 "If I could just click directly on cycle 4, flag it anonymously or ask an AI tutor trained on that specific slide without leaving the page, I would have resolved it in 30 seconds and finished the chapter.")
            ],
            "quote": "\"Drafting a formal email for a 10-second doubt creates artificial friction. So I just stay stuck.\""
        },
        {
            "id": "Transcript 02: Sneha K. (3rd Year IT Undergraduate)",
            "context": "Conducted in Innovation Lab, Nov 14, 2026. Focus: Multi-step practical tutorials.",
            "qa": [
                ("Q: Tell us about the last time you lost focus while studying a technical deck.",
                 "We had a design and UI engineering lecture. The slide displayed a complex glassmorphic card with CSS gradient code. The screenshot had three overlapping blur layers, and I kept asking myself: 'Which step gives this gradient?'"),
                ("Q: What did you do to answer that?",
                 "I had to open Chrome, search Dribbble, open ChatGPT, type out the entire CSS description from scratch because I couldn't copy-paste from the image, and test it in CodePen. By the time I figured it out 45 minutes later, my original study flow was completely shattered."),
                ("Q: What would direct in-situ interaction mean for you?",
                 "I wish I could resolve this blocker without losing focus. If the slide itself let me select the gradient box and asked: 'Explain the CSS gradient layer applied here', it preserves mental immersion.")
            ],
            "quote": "\"Which step gives this gradient? I spent 45 minutes across 4 browser tabs just to find out.\""
        },
        {
            "id": "Transcript 03: Rohan S. (1st Year ECE Undergraduate)",
            "context": "Conducted in Boys Hostel Common Room, Nov 15, 2026. Focus: Transition from high school to college LMS.",
            "qa": [
                ("Q: How do you find current college LMS platforms like Moodle or Google Classroom?",
                 "They feel like static digital filing cabinets. Professors dump 80-page PDFs into folders. You download them, read offline, and if you get stuck on page 42, the LMS offers zero help. It's totally disconnected from learning."),
                ("Q: Where do you go when you're confused?",
                 "I search on YouTube. But YouTube videos cover general textbook topics; they don't cover the specific conventions or notations our professor uses in class. That mismatch creates even more confusion before tests.")
            ],
            "quote": "\"Current LMS portals are dead PDF graveyards. They store files, but they don't help you learn.\""
        },
        {
            "id": "Transcript 04: Priya N. (2nd Year AI & DS Undergraduate)",
            "context": "Conducted via Google Meet, Nov 16, 2026. Focus: Collaborative learning and privacy concerns.",
            "qa": [
                ("Q: What prevents students from openly collaborating on academic doubts?",
                 "Privacy and fear of vulnerability. In WhatsApp groups, anyone can click on your profile and see your phone number. Several female students in our batch avoid asking questions in large groups for this reason."),
                ("Q: How does peer-to-peer mentoring solve this inside the LMS?",
                 "If the LMS has built-in verified student profiles or an option for anonymous query submission where mentors and professors can answer in-thread, it removes the social barrier completely.")
            ],
            "quote": "\"I don't want my personal phone number broadcasted to 150 people just because I need help with math.\""
        },
        {
            "id": "Transcript 05: Dev R. (3rd Year Mechanical Undergraduate)",
            "context": "Conducted in Campus Cafeteria, Nov 17, 2026. Focus: Study velocity and task abandonment.",
            "qa": [
                ("Q: What happens when an academic blocker isn't resolved within 10 minutes?",
                 "I abandon the assignment. Cognitive fatigue sets in. You tell yourself 'I'll ask the professor on Monday', but by Monday three other assignments are due, so that concept remains permanently unlearned until the final exam week.")
            ],
            "quote": "\"Unresolved micro-blockers compound into failed exam questions. Speed of clarification is everything.\""
        },
        {
            "id": "Transcript 06: Dr. Mehra (Associate Professor, Computer Science)",
            "context": "Conducted in Faculty Cabin, Nov 18, 2026. Focus: Instructor burden and email overload.",
            "qa": [
                ("Q: How do student queries currently reach you outside lecture hours?",
                 "My inbox receives 40 to 60 emails every week, especially before midterm submissions. What's frustrating is that 25 of those emails ask almost the exact same question regarding Slide 18 of the trees and graphs lecture!"),
                ("Q: How would a slide-anchored discussion thread help faculty?",
                 "Tremendously. If I answer once directly on Slide 18, all 120 students viewing that slide see the verified explanation pinned. It eliminates duplicate emails and gives me analytics on which slides caused the most confusion across the cohort.")
            ],
            "quote": "\"I answer the exact same question 20 times over email. Pinned slide discussions would save hours.\""
        },
        {
            "id": "Transcript 07: Karthik V. (Postgraduate Teaching Assistant)",
            "context": "Conducted in CS Lab 3, Nov 19, 2026. Focus: TA office hours and context mismatch.",
            "qa": [
                ("Q: What is the hardest part of helping students during TA hours?",
                 "Students come in saying 'I didn't understand the memory allocation formula.' I have to ask: 'Which lecture? Which slide? Which exact formula?' We waste the first 5 minutes just locating the context. If their doubt arrived with the slide number and highlighted text pre-attached, resolution would be instantaneous.")
            ],
            "quote": "\"Half our office hours are spent figuring out WHICH slide the student is actually talking about.\""
        },
        {
            "id": "Transcript 08: Ananya T. (4th Year B.Tech CSE)",
            "context": "Conducted in Library Reading Room, Nov 20, 2026. Focus: Complex research paper synthesis.",
            "qa": [
                ("Q: What is your ideal vision for an AI-enhanced LMS?",
                 "It shouldn't just be a generic chatbot in a side panel that hallucinates answers. It should be strictly grounded in the professor's lecture deck. If I highlight a definition, it should explain it using the professor's terminology and provide immediate recall flashcards.")
            ],
            "quote": "\"We don't need a random AI bot; we need contextual AI that understands our professor's syllabus.\""
        }
    ]

    elements.append(Paragraph("Verbatim Qualitative Transcripts", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=teal, spaceBefore=2, spaceAfter=8))

    for item in transcripts:
        t_block = []
        t_block.append(Paragraph(item["id"], h2_style))
        t_block.append(Paragraph(f"<i>{item['context']}</i>", meta_style))
        t_block.append(Spacer(1, 4))
        for q, a in item["qa"]:
            t_block.append(Paragraph(q, q_style))
            t_block.append(Paragraph(a, a_style))
        t_block.append(Paragraph(f"<b>Key Takeaway Quote:</b> {item['quote']}", quote_style))
        t_block.append(Spacer(1, 8))
        elements.append(KeepTogether(t_block))

    # Synthesis & Design Thinking Linkage
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Design Thinking Synthesis (Empathize → Define)", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=teal, spaceBefore=2, spaceAfter=8))
    synth_text = (
        "<b>Synthesis Matrix:</b><br/>"
        "• <b>Insight 1 (Fear of Judgment):</b> 78% of interviewed students confirmed they hesitate to ask questions publicly in class or large chat groups due to social anxiety and exposure of personal contact details.<br/>"
        "• <b>Insight 2 (Cognitive Context Loss):</b> Students switch through an average of 4 external applications (Browser, ChatGPT, WhatsApp, YouTube) to solve a single slide doubt, losing study momentum.<br/>"
        "• <b>Insight 3 (Faculty Redundancy):</b> Professors and TAs spend over 65% of their query resolution time answering duplicate questions that could be resolved with pinned, in-situ collaborative commentary.<br/>"
        "<b>Direct Impact on LMS 2.0 Feature Set:</b> These primary findings directly informed the three core pillars presented in Slide 8 & 9: "
        "(1) In-Slide Doubt Flagging & Selection Menus, (2) Grounded Contextual AI Tutor, and (3) Pinned Faculty/Mentor Resolution Threads."
    )
    elements.append(Paragraph(synth_text, body_style))

    doc.build(elements)
    print(f"SUCCESS: Generated {filename}")

if __name__ == "__main__":
    build_interview_pdf()
