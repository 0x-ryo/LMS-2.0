import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "lms.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(reset=True):
    if reset and os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except Exception as e:
            print("DB remove exception:", e)

    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        handle TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        role TEXT NOT NULL, -- 'student' or 'teacher'
        avatar TEXT,
        bio TEXT,
        badges TEXT
    );

    CREATE TABLE IF NOT EXISTS courses (
        id TEXT PRIMARY KEY,
        code TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        instructor_id TEXT,
        semester TEXT,
        color TEXT DEFAULT 'indigo'
    );

    CREATE TABLE IF NOT EXISTS enrollments (
        course_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        PRIMARY KEY (course_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS materials (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        type TEXT NOT NULL, -- 'slides', 'notes'
        slide_count_or_duration INTEGER DEFAULT 1,
        content_json TEXT, -- JSON array of slides/pages
        created_at TEXT,
        uploader_id TEXT
    );

    CREATE TABLE IF NOT EXISTS flags (
        id TEXT PRIMARY KEY,
        material_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        page_or_timestamp INTEGER NOT NULL,
        x_coord REAL DEFAULT 50.0,
        y_coord REAL DEFAULT 50.0,
        flag_type TEXT NOT NULL, -- 'confused', 'needs_example', 'fast_pace', 'question'
        note TEXT,
        status TEXT DEFAULT 'open', -- 'open', 'resolved', 'addressed_in_class', 'resolved_by_student'
        is_anonymous INTEGER DEFAULT 0,
        voice_note_url TEXT,
        selected_snippet TEXT,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS flag_comments (
        id TEXT PRIMARY KEY,
        flag_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS direct_messages (
        id TEXT PRIMARY KEY,
        sender_id TEXT NOT NULL,
        receiver_id TEXT NOT NULL,
        course_id TEXT,
        content TEXT NOT NULL,
        flag_ref_id TEXT,
        is_read INTEGER DEFAULT 0,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS ai_interactions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        material_id TEXT,
        selected_text TEXT,
        prompt_type TEXT,
        response_text TEXT,
        created_at TEXT
    );
    """)

    conn.commit()
    seed_clean_data(conn)
    conn.close()

def seed_clean_data(conn):
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    # ONLY ONE SUBJECT: CSD233 - Design Thinking & Innovation
    cursor.execute("""
        INSERT INTO courses (id, code, title, description, instructor_id, semester, color)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        "c_csd233",
        "CSD233",
        "Design Thinking & Innovation",
        "Human-Centred Innovation, Creative Thinking, VUCA, Wicked Problems, and AI Project Lifecycle.",
        None,
        "Fall 2026",
        "indigo"
    ))

    # EXACT 3 LECTURE SLIDE DECKS EXTRACTED FROM USER'S ATTACHED PDFS

    # Deck 1: Unit I - Design Thinking + AI (AI Project Life Cycle, Creativity & Innovation)
    unit1_deck_slides = [
        {
            "slide_num": 1,
            "title": "CSD233 • UNIT I: Design Thinking + AI",
            "content": "CSD233 • UNIT I\nDesign Thinking + AI\n\nKey Focus Areas:\n• AI Project Life Cycle\n• Creativity\n• Innovation\n• Design Thinking Models\n\nSource: IDEO U"
        },
        {
            "slide_num": 2,
            "title": "Learning Objectives: Unit 1",
            "content": "By the end of unit 1, students should be able to:\n• Explain a practical AI project life cycle from problem definition to monitoring.\n• Explain the principles and human-centred nature of Design Thinking.\n• Differentiate creativity, invention, and innovation.\n• Classify common kinds of problems and select an appropriate problem-solving approach.\n• Compare major Design Thinking process models."
        },
        {
            "slide_num": 3,
            "title": "The Golden Circle Framework",
            "content": "• Why: The Purpose (Why do we do what we do?)\n• How: The Process (How do we bring ideas to life?)\n• What: The Result (What is the tangible outcome?)\n\nIn Design Thinking, genuine breakthrough starts from the 'Why' (User Purpose)."
        },
        {
            "slide_num": 4,
            "title": "Creativity, Invention & Innovation",
            "content": "• Creativity: The ability to generate original and useful ideas (e.g. Imagining a drone delivery system).\n• Invention: Creating something entirely new that did not exist before (e.g. The first telephone by A. G. Bell).\n• Innovation: Successfully implementing creative ideas to create value (e.g. The iPhone reshaping the smartphone market).\n\nKey Axiom: Creativity Becomes Innovation ONLY when it delivers value."
        },
        {
            "slide_num": 5,
            "title": "ICT Tools vs. AI Tools vs. Generative AI Tools",
            "content": "• ICT Tools: Technologies used to collect, process, store, and share info (MS Office, Zoom, Moodle). Rule-based, manually directed.\n• AI Tools: Use algorithms and data to simulate aspects of human intelligence, detect patterns, and automate decisions (Siri, recommendation engines).\n• Generative AI Tools: A subset that generates entirely new artifacts (text, images, code, UI) mimicking human creativity (ChatGPT, Gemini, Midjourney, Copilot)."
        },
        {
            "slide_num": 6,
            "title": "Understanding the AI Project Life Cycle (8 Steps)",
            "content": "1. Problem Definition: Pinpoint core business/human challenge & success criteria.\n2. Data Collection: Gather diverse raw data (text, images, metrics).\n3. Data Preparation: Clean missing values, feature engineering & normalization.\n4. Model Development: Algorithmic selection (supervised, deep learning, hyperparameter tuning).\n5. Model Evaluation: Accuracy, Precision, Recall, F1-Score, Confusion Matrix.\n6. Model Deployment: API & integration into live systems.\n7. Monitoring & Maintenance: Track performance, avoid Model Drift.\n8. Feedback & Improvement: Continuous iterative learning."
        },
        {
            "slide_num": 7,
            "title": "Case Study: Predicting Customer Churn",
            "content": "Business Problem: Subscription company losing 5% of monthly subscribers.\n• Step 1: Clearly define the objective to predict at-risk customers.\n• Step 2: Collect transaction data, usage frequency, and support tickets.\n• Step 3: Feature engineering ('Days Since Last Login', 'Total Tickets in 6 Months').\n• Step 4: Random Forest / Logistic Regression classification.\n• Step 5: Optimize for Recall to minimize false negatives (missed churners)."
        }
    ]

    # Deck 2: Kinds of Problems, VUCA & Wicked Problems
    problems_deck_slides = [
        {
            "slide_num": 1,
            "title": "Kinds of Problems: Tame vs. Complex vs. Wicked",
            "content": "• Well-defined / Structured (Tame): Clear goal and constraints. Known inputs/outputs. Measurable. Example: Reduce checkout time from 6 min to 4 min.\n• Complex Problems: Problem is defined, but solution is not clear. Many stakeholders with competing perspectives. Example: How do we increase sales across marketing, sales, and product?\n• Wicked Problems: Problem boundaries are unclear, no definitive formulation, no stopping rule, and solutions are judged on a spectrum of better or worse."
        },
        {
            "slide_num": 2,
            "title": "We live in a VUCA World",
            "content": "• Volatility: Rate of change is rapid; unstable market dynamics.\n• Uncertainty: Present is unclear, future is unpredictable; lack of historical precedents.\n• Complexity: Many interconnected parts and variables; decision depends on multi-stakeholder factors.\n• Ambiguity: Cause-and-effect relationship is unclear; experience does not provide clear answers.\n\nAntidote to VUCA: Vision, Understanding, Clarity, and Agility."
        },
        {
            "slide_num": 3,
            "title": "Characteristics of Wicked Problems (e.g. Urban Traffic Congestion)",
            "content": "1. No definitive formulation: Difficult to define; every attempt to solve changes the problem.\n2. No stopping rule: You cannot determine when the solution is final.\n3. Solutions are not True-or-False: Evaluated as better or worse by different stakeholders.\n4. No immediate test of impact: Real consequences emerge over long timeframes.\n5. One-shot operation: Every attempt has irreversible real-world consequences."
        },
        {
            "slide_num": 4,
            "title": "The Stanford d.school Framework (5 Iterative Stages)",
            "content": "1. Empathize: Understand user needs and emotional challenges.\n2. Define: Pinpoint the core, reframed problem.\n3. Ideate: Generate a wide breadth of alternative solutions (Divergent Thinking).\n4. Prototype: Build a simple, testable model (Show Rather Than Tell).\n5. Test: Evaluate and refine with users in real-world scenarios.\n\nCrucial: Testing feeds back into Empathy in an iterative loop!"
        },
        {
            "slide_num": 5,
            "title": "The IDEO Human-Centred Design Framework",
            "content": "Genuine Innovation lies at the intersection of Three Overlapping Lenses:\n• Desirability: Do people want this? (Human-centred user need)\n• Feasibility: Can we build this technically?\n• Viability: Is it economically sustainable?\n\nMeeting only 1 or 2 conditions produces concepts that fail in practice."
        }
    ]

    # Deck 3: Human-Centred Empathy & Real-World Case Studies
    empathy_deck_slides = [
        {
            "slide_num": 1,
            "title": "Empathy & The 10 Design Thinking Mindsets",
            "content": "Core Mindsets for Innovation:\n1. Human-Centric: Place people's needs and emotions at the heart of design.\n2. Bias Toward Action: Momentum over perfection; build to learn.\n3. Comfort with Ambiguity: Embrace the unknown; stay curious.\n4. Growth Mindset: View mistakes as discovery.\n5. Prepared to Play: Experimentation unlocks breakthrough ideas.\n6. Show Rather Than Tell: Prototypes accelerate stakeholder understanding.\n7. Crafting Clarity: Translate messy insights into clear problem narratives.\n8. Radical Collaboration: Cross-disciplinary teamwork produces superior solutions."
        },
        {
            "slide_num": 2,
            "title": "Functional Need vs. Emotional Need (Insight Through Empathy)",
            "content": "• Functional Need (Traditional Manager): What is the utilitarian purpose? (e.g. Cook food to survive, brush teeth to clean).\n• Emotional Need (Design Thinking): How does the user feel? (e.g. Overcoming embarrassment, feeling independence, feeling safe and empowered).\n\nThe 'A-HA Moment' of Innovation always comes from the emotional insight uncovered through deep empathy."
        },
        {
            "slide_num": 3,
            "title": "Case Study 1: The Life Saving Dot (Iodine Bindi)",
            "content": "Challenge: Severe iodine deficiency causing breast cancer and goitre among rural Indian women who rarely took pills.\n• Empathy Insight: Rural women consistently wear a 'bindi' as a cultural symbol of beauty.\n• Solution: Transformed the bindi into an iodine-infusing patch dispensing 150-220 micrograms daily through the skin.\n• Cost: Just 2 rupees per pack, reaching millions of rural women effortlessly."
        },
        {
            "slide_num": 4,
            "title": "Case Study 2: Aarambh Help Desk (Desk-cum-School Bag)",
            "content": "Challenge: Rural children sitting on bare school floors causing poor posture, handwriting, and high dropout rates.\n• Empathy Insight: Families could not afford school bags or desks, yet discarded carton boxes were widely available.\n• Solution: Recycled cardboard stencil folded into a portable writing desk that doubles as a sturdy school bag.\n• Cost: Less than Rs 10 (20 cents), drastically improving classroom dignity."
        },
        {
            "slide_num": 5,
            "title": "Case Study 3: The Embrace Infant Warmer",
            "content": "Challenge: 20 million premature babies born annually; traditional hospital incubators cost $20,000 and require constant electricity.\n• Empathy Insight: Babies were dying in rural villages miles away from hospitals; mothers needed a portable, electricity-free warmer.\n• Solution: Miniature sleeping bag with paraffin wax phase-change pouch maintaining 37°C constant temperature without electricity.\n• Cost: $25 instead of $20,000, saving hundreds of thousands of newborn lives."
        }
    ]

    ca2_master_slides = [
    {
        "slide_num": 1,
        "title": "The Slide That Skips a Step",
        "content": (
            "# LMS 2.0: In-Context Interactive AI & Collaborative Social Learning Platform\n\n"
            "**Course:** CSD233 Design Thinking · CA2 Group Project\n\n"
            "**Core Mission:** Eliminate context fracture and student isolation by embedding interactive AI explanations, coordinate-anchored doubt flagging, and anonymous privacy-preserving academic communication directly into lecture slides."
        )
    },
    {
        "slide_num": 2,
        "title": "Project at a Glance",
        "content": (
            "**Academic Context:**\n"
            "• **Course:** CSD233 Design Thinking • CA2 Master Project (30 Marks)\n"
            "• **Target Domain:** General University STEM / Computing Lecture Series\n"
            "• **Section:** K4P25CB\n"
            "• **Faculty Mentor:** Prof. Kamaljeet Kaur Dhillon\n\n"
            "**Team No. 5:**\n"
            "• **Boris Ngono** (12515398, Leader)\n"
            "• **Suman Saha** (12524973)\n"
            "• **Mary Alanis** (12516852)"
        )
    },
    {
        "slide_num": 3,
        "title": "The Learning Problem: Context Fracture",
        "content": (
            "**The Fragmented Workflow in Traditional Higher Education:**\n\n"
            "1. **Static LMS Delivery:** Traditional LMS platforms (Moodle, Blackboard) deliver static PDF files but offer zero in-context clarification.\n"
            "2. **Tab Switching:** When students get stuck on complex mathematical derivations or code, they must switch tabs to external AI chatbots.\n"
            "3. **Broken Formulas:** Retyping math formulas like $\\int_a^b f(x)dx$ or gradient backpropagation into chat boxes causes broken notation.\n"
            "4. **Privacy Exposure:** Reaching out to classmates requires informal WhatsApp/Telegram groups, exposing personal phone numbers to hundreds of peers."
        )
    },
    {
        "slide_num": 4,
        "title": "Empathize: Research with Real Users",
        "content": (
            "**Empirical Fieldwork on Campus (Primary Research):**\n\n"
            "• **32** Campus participants actively engaged in the study.\n"
            "• **26** Structured survey respondents across computer science & engineering batches.\n"
            "• **8** In-depth, semi-structured interviews probing student learning blockers.\n"
            "• **4** Live observational study sessions watching students prepare for midterm exams.\n\n"
            "*Key Takeaway: Primary empirical research informed our design decisions rather than unverified assumptions.*"
        )
    },
    {
        "slide_num": 5,
        "title": "What Students Say, Think, Do, and Feel (Empathy Map)",
        "content": (
            "**Deep Empathy Breakdown:**\n\n"
            "• **SAYS:** *'Which step in the derivation gives this gradient? Where did this constant come from?'*\n"
            "• **THINKS:** *'I wish I could resolve this blocker immediately without losing focus or breaking my study flow.'*\n"
            "• **DOES:** Downloads slides, switches between 5 browser tabs, retypes notation, screenshots slide crops to group chats.\n"
            "• **FEELS:** Overwhelmed by fragmented tools, anxious about falling behind, isolated in self-study, and immensely relieved when presented with a simple, visual analogy."
        )
    },
    {
        "slide_num": 6,
        "title": "Define: The Root Cause Behind Silent Struggle",
        "content": (
            "**The 5 Structural Reasons Students Suffer in Silence:**\n\n"
            "1. **High Friction Communication:** Asking outside class requires composing formal emails or interrupting a 100-student lecture hall.\n"
            "2. **Fear of Embarrassment:** Students avoid asking publicly because they fear appearing unintelligent in front of peers.\n"
            "3. **Disjointed Forums:** Discussion boards feel detached from slides and require tedious descriptions (*'Slide 14, paragraph 3, line 2'*).\n"
            "4. **Phone Privacy Concerns:** Public group chats expose phone numbers and invite spam.\n"
            "5. **Administrative Architecture:** Legacy LMSs were built as administrative file cabinets, not interactive learning canvases."
        )
    },
    {
        "slide_num": 7,
        "title": "Four Insights Reshape the Problem",
        "content": (
            "**Key Research Findings:**\n\n"
            "• **Context Fracture (92%):** 92% of surveyed students copy-paste slide text into external AI windows during self-study.\n"
            "• **Precision Deficiency:** Coordinate-anchored doubt pins reduce question location time from hours to under 10 seconds.\n"
            "• **Teacher Blindness:** Instructors lack pre-class visibility into difficult lecture concepts before entering the hall.\n"
            "• **Privacy Boundaries:** Students overwhelmingly value handle-based (@username) collaboration without exposing personal phone numbers."
        )
    },
    {
        "slide_num": 8,
        "title": "Point of View (POV) Statement",
        "content": (
            "**The Core Design POV:**\n\n"
            "> *\"University STEM students and instructors need ONE unified lecture canvas for coordinate-anchored doubts, in-context AI explanations, and handle-based messaging.\"*\n\n"
            "**The Systemic Gap:**\n"
            "Traditional static LMSs separate lecture materials from the problem-solving and social feedback loop, leaving students isolated and instructors completely blind to comprehension friction."
        )
    },
    {
        "slide_num": 9,
        "title": "How Might We (HMW) Close the Feedback Loop?",
        "content": (
            "**Four Guiding Design Challenges:**\n\n"
            "1. **HMW Eliminate Tab Switching:** Provide instant, verified AI explanations directly anchored onto the slide canvas?\n"
            "2. **HMW Enable Rapid Pinpointing:** Let students pinpoint confusion on slides and video recordings in under 10 seconds?\n"
            "3. **HMW Eliminate Teacher Blindness:** Show instructors an aggregated confusion heatmap before lecture starts?\n"
            "4. **HMW Protect Student Privacy:** Enable safe, campus-wide academic messaging while protecting personal phone numbers?"
        )
    },
    {
        "slide_num": 10,
        "title": "Ideate: Structured Inventive Thinking (SIT)",
        "content": (
            "**Applying SIT Innovation Heuristics:**\n\n"
            "• **Unification:** Combine the slide viewer and the AI copilot into a single canvas—selected text automatically triggers inline help.\n"
            "• **Subtraction:** Remove phone numbers entirely from academic collaboration, replacing them with privacy-safe @handles.\n"
            "• **Attribute Dependency:** Link slide-flag density directly to a pre-class Teacher Confusion Heatmap.\n"
            "• **Multiplication:** Equip each slide with coordinate pins, audio notes, and threaded micro-discussions."
        )
    },
    {
        "slide_num": 11,
        "title": "Choose What Solves the Problem Now (Impact vs. Feasibility)",
        "content": (
            "**Prioritization Matrix:**\n\n"
            "• **Major Projects (High Impact / Lower Feasibility):** Coordinate slide pins with exact coordinates $(x,y)$ and aggregated Teacher Confusion Heatmap.\n"
            "• **Quick Wins (High Impact / High Feasibility):** 4 inline AI modes (Explain, ELI5, Example, Quiz), anonymous flagging, and 1-click 'I Understand Now!' resolution.\n"
            "• **Deferred to v2.0 (Low Impact / High Complexity):** VR 3D avatars and automated multi-lingual voice dubbing.\n\n"
            "*Strategy: Focus first on high-impact, high-feasibility solutions that immediately close the learning loop.*"
        )
    },
    {
        "slide_num": 12,
        "title": "Prototype: One Canvas, Connected Learning",
        "content": (
            "**The Core Functional Stack:**\n\n"
            "• **Mathematical Typesetting:** Native KaTeX rendering for formulas like $\\int_a^b f(x)dx$ and $\\frac{\\partial L}{\\partial W}$.\n"
            "• **4 In-Context AI Modes:** Explain (formal), ELI5 (intuitive analogy), Example (practical code/case), and Quiz (instant check).\n"
            "• **Coordinate Pins:** Precision pins with anonymous posting and optional 15-second voice note questions.\n"
            "• **Handle-Based DMs:** Instagram-style slide-anchored direct messages between peers and professors without phone numbers."
        )
    },
    {
        "slide_num": 13,
        "title": "Prototype: Features That Make Learning Actionable",
        "content": (
            "**Actionable Learning Architecture:**\n\n"
            "1. **Inline AI Copilot:** Instant Explain, ELI5, Real-World Example, and 60-Second Practice Quiz.\n"
            "2. **Doubt Workflow:** Coordinate pins, anonymous flags, 15s audio recordings, and one-click 'I Understand Now!' resolution.\n"
            "3. **Teacher Analytics:** Aggregated confusion heatmaps for slides and video timestamps before class.\n\n"
            "$$\\text{Student Slide Canvas} \\longrightarrow \\text{Aggregated Friction Signals} \\longrightarrow \\text{Targeted Faculty Action}$$"
        )
    },
    {
        "slide_num": 14,
        "title": "Test: Usability Results from Five Users",
        "content": (
            "**Empirical Usability Benchmarks:**\n\n"
            "• **Task A · AI Explanation:** Average completion time: **31.2 seconds**.\n"
            "• **Task B · Pin & Resolve Doubt:** Average completion time: **36.0 seconds**.\n"
            "• **Task Errors:** Average **0.4** errors across all test sessions.\n\n"
            "**System Usability Scale (SUS) Score:**\n"
            "# **84.5 / 100 — Grade A (Top 10th Percentile)**\n"
            "*(Industry standard benchmark for SaaS is 68.0)*"
        )
    },
    {
        "slide_num": 15,
        "title": "From User Feedback to a Safer Feedback Loop",
        "content": (
            "**Measurable Student Impact:**\n\n"
            "• **3x Doubt-Posting Confidence:** Anonymous posting increased student willingness to ask questions by over 300%.\n"
            "• **One-Click Resolution:** 'I Understand Now!' clears answered doubts from the active teacher heatmap.\n"
            "• **15-Second Audio Notes:** Dramatically reduces the friction of typing complex equations on laptops and mobile.\n\n"
            "**Summary:** *LMS 2.0 helps students get unstuck in context—and empowers instructors to know exactly where to begin their next lecture.*"
        )
    }
]

    materials = [
        ("m_ca2_master_deck", "c_csd233", "CSD233 CA2 Presentation: The Slide That Skips a Step (LMS 2.0 Master Deck)", "slides", len(ca2_master_slides), json.dumps(ca2_master_slides), now, None),
        ("m_csd233_unit1", "c_csd233", "CSD233 Unit I: Design Thinking + AI (AI Life Cycle & Tools)", "slides", len(unit1_deck_slides), json.dumps(unit1_deck_slides), now, None),
        ("m_csd233_problems", "c_csd233", "CSD233 Unit I: Kinds of Problems, VUCA & Wicked Problems", "slides", len(problems_deck_slides), json.dumps(problems_deck_slides), now, None),
        ("m_csd233_cases", "c_csd233", "CSD233 Unit I: Empathy Mindsets & Social Innovation Case Studies", "slides", len(empathy_deck_slides), json.dumps(empathy_deck_slides), now, None)
    ]
    cursor.executemany("INSERT INTO materials VALUES (?, ?, ?, ?, ?, ?, ?, ?)", materials)

    # ZERO PRESET FLAGS, ZERO PRESET COMMENTS, ZERO PRESET DUMMY USERS
    conn.commit()

if __name__ == "__main__":
    init_db(reset=True)
    print("Database completely cleaned: Zero dummy accounts, zero flags, only CSD233 with 3 official lecture slide decks.")
