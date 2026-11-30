import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "lms.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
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
        instructor_id TEXT NOT NULL,
        semester TEXT,
        color TEXT,
        FOREIGN KEY (instructor_id) REFERENCES users (id)
    );

    CREATE TABLE IF NOT EXISTS enrollments (
        course_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        PRIMARY KEY (course_id, user_id),
        FOREIGN KEY (course_id) REFERENCES courses (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    );

    CREATE TABLE IF NOT EXISTS materials (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        type TEXT NOT NULL, -- 'slides', 'video', 'notes'
        slide_count_or_duration INTEGER DEFAULT 1,
        content_json TEXT, -- Slide titles, text per slide, or video cue points
        created_at TEXT,
        FOREIGN KEY (course_id) REFERENCES courses (id)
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
        is_anonymous INTEGER DEFAULT 0, -- Anonymous flagging support
        voice_note_url TEXT, -- Voice note question audio recording
        created_at TEXT,
        FOREIGN KEY (material_id) REFERENCES materials (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    );

    CREATE TABLE IF NOT EXISTS flag_comments (
        id TEXT PRIMARY KEY,
        flag_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT,
        FOREIGN KEY (flag_id) REFERENCES flags (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    );

    CREATE TABLE IF NOT EXISTS direct_messages (
        id TEXT PRIMARY KEY,
        sender_id TEXT NOT NULL,
        receiver_id TEXT NOT NULL,
        course_id TEXT,
        content TEXT NOT NULL,
        flag_ref_id TEXT,
        is_read INTEGER DEFAULT 0,
        created_at TEXT,
        FOREIGN KEY (sender_id) REFERENCES users (id),
        FOREIGN KEY (receiver_id) REFERENCES users (id)
    );

    CREATE TABLE IF NOT EXISTS ai_interactions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        material_id TEXT,
        selected_text TEXT,
        prompt_type TEXT,
        response_text TEXT,
        created_at TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    );
    """)

    # Safe migration for existing DB
    try:
        cursor.execute("ALTER TABLE flags ADD COLUMN is_anonymous INTEGER DEFAULT 0")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE flags ADD COLUMN voice_note_url TEXT")
    except Exception:
        pass

    conn.commit()
    seed_data(conn)
    conn.close()

def seed_data(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        return  # Already seeded

    now = datetime.now().isoformat()

    # Seed Users (No phone numbers! Instagram-style handles and profiles)
    users = [
        ("u_student_1", "@alex_cs", "Alex Rivera", "student", "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80", "CS Sophomore | Neural Net Enthusiast | @alex_cs", json.dumps(["Quick Learner", "Top Helper"])),
        ("u_student_2", "@priya_code", "Priya Sharma", "student", "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=150&auto=format&fit=crop&q=80", "Algorithms geek & open-source contributor", json.dumps(["Peer Mentor", "Flag Master"])),
        ("u_student_3", "@dev_marcus", "Marcus Chen", "student", "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?w=150&auto=format&fit=crop&q=80", "Data Science enthusiast & Coffee lover", json.dumps(["Active Questioner"])),
        ("u_teacher_1", "@prof_alan", "Prof. Alan Turing", "teacher", "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80", "Instructor: CS301 Machine Learning & Algorithms. Office hours: Tue/Thu 3-5PM", json.dumps(["Verified Faculty", "Course Lead"])),
        ("u_teacher_2", "@dr_meera", "Dr. Meera Patel", "teacher", "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150&auto=format&fit=crop&q=80", "Associate Professor, Distributed Systems & Database Architecture", json.dumps(["Verified Faculty", "Research Fellow"]))
    ]
    cursor.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)", users)

    # Seed Courses
    courses = [
        ("c_cs301", "CS301", "Deep Learning & Neural Networks", "Comprehensive foundation of gradient descent, backpropagation, CNNs, and attention architectures.", "u_teacher_1", "Fall 2026", "indigo"),
        ("c_cs204", "CS204", "Data Structures & Advanced Algorithms", "Balanced trees, graph theory, dynamic programming, and complexity bounds.", "u_teacher_1", "Fall 2026", "emerald"),
        ("c_cs402", "CS402", "Distributed Cloud Systems", "Consensus protocols (Raft/Paxos), sharding, CAP theorem, and event-driven architectures.", "u_teacher_2", "Fall 2026", "purple")
    ]
    cursor.executemany("INSERT INTO courses VALUES (?, ?, ?, ?, ?, ?, ?)", courses)

    # Seed Enrollments
    enrollments = [
        ("c_cs301", "u_student_1"),
        ("c_cs301", "u_student_2"),
        ("c_cs301", "u_student_3"),
        ("c_cs204", "u_student_1"),
        ("c_cs204", "u_student_2"),
        ("c_cs402", "u_student_1"),
    ]
    cursor.executemany("INSERT INTO enrollments VALUES (?, ?)", enrollments)

    # Seed Materials (Slides & Video)
    cs301_slides = [
        {
            "slide_num": 1,
            "title": "Module 4: Backpropagation & Computational Graphs",
            "content": "Deep Learning Fundamentals - Lecture 04\nInstructor: Prof. Alan Turing\nTopics: Chain Rule, Forward Pass, Backward Pass, Matrix Gradients.",
            "diagram": "graph"
        },
        {
            "slide_num": 2,
            "title": "The Multivariate Chain Rule",
            "content": "If z = f(u, v) and u = g(x, y), v = h(x, y):\n\n∂z/∂x = (∂z/∂u) * (∂u/∂x) + (∂z/∂v) * (∂v/∂x)\n\nIn neural networks with vectorized representations, Jacobian matrices J are multiplied along reverse topological paths.",
            "highlight": "Jacobian matrices J are multiplied along reverse topological paths."
        },
        {
            "slide_num": 3,
            "title": "Vanishing & Exploding Gradients Problem",
            "content": "For deep architectures with L layers using Sigmoid activation:\nσ'(x) = σ(x)(1 - σ(x)) ≤ 0.25.\n\nRepeated multiplication of weights W and derivative values < 0.25 leads to exponentially decaying gradients: lim_{L→∞} ∂L/∂W_1 ≈ 0.\n\nSolution: ReLU activation, Residual skip connections, Batch Normalization.",
            "highlight": "Repeated multiplication of weights W and derivative values < 0.25 leads to exponentially decaying gradients"
        },
        {
            "slide_num": 4,
            "title": "Adam Optimizer: Adaptive Moment Estimation",
            "content": "Combines momentum with RMSProp.\nm_t = β_1 * m_{t-1} + (1 - β_1) * g_t  (First moment - mean)\nv_t = β_2 * v_{t-1} + (1 - β_2) * g_t^2 (Second moment - uncentered variance)\n\nBias corrected estimates:\nm̂_t = m_t / (1 - β_1^t),  v̂_t = v_t / (1 - β_2^t)\nParameter update: θ_t = θ_{t-1} - α * m̂_t / (sqrt(v̂_t) + ε)",
            "highlight": "Combines momentum with RMSProp"
        },
        {
            "slide_num": 5,
            "title": "Summary & Homework 3 Preview",
            "content": "• Always check gradient dimensions (shape matching)\n• Use gradient checking in Unit Tests\n• Homework 3: Implement 2-layer MLP backprop from scratch in NumPy.",
            "highlight": "Homework 3: Implement 2-layer MLP backprop from scratch in NumPy."
        }
    ]

    materials = [
        ("m_cs301_slides", "c_cs301", "Lecture 04 - Backpropagation & Gradients (Slides)", "slides", 5, json.dumps(cs301_slides), now),
        ("m_cs301_video", "c_cs301", "Lecture 04 Recording - Video Walkthrough", "video", 360, json.dumps([
            {"time": 45, "title": "Chain Rule Basics"},
            {"time": 120, "title": "Computational Graph Walkthrough"},
            {"time": 210, "title": "Vanishing Gradients Deep-Dive"},
            {"time": 300, "title": "Adam Optimizer Derivation"}
        ]), now),
        ("m_cs204_notes", "c_cs204", "Red-Black Trees & AVL Balance Invariants (Notes)", "notes", 3, json.dumps([
            {"slide_num": 1, "title": "Tree Rotation Properties", "content": "Left and Right rotations preserve in-order traversal keys while altering subtree depth."},
            {"slide_num": 2, "title": "Coloring Rules in Red-Black Trees", "content": "1. Every node is red or black.\n2. Root is always black.\n3. No two consecutive red nodes on any path.\n4. Every simple path has the same number of black nodes."}
        ]), now)
    ]
    cursor.executemany("INSERT INTO materials VALUES (?, ?, ?, ?, ?, ?, ?)", materials)

    # Seed Sample Flags
    flags = [
        ("f_1", "m_cs301_slides", "u_student_1", 3, 42.5, 38.0, "confused", "Why does the derivative of Sigmoid cap at 0.25? Can someone show the step-by-step math?", "open", 0, None, now),
        ("f_2", "m_cs301_slides", "u_student_2", 4, 60.0, 52.0, "needs_example", "Would love a numerical toy example of beta_1 and beta_2 updates in Adam.", "addressed_in_class", 0, None, now),
        ("f_3", "m_cs301_video", "u_student_3", 210, 50.0, 50.0, "fast_pace", "Prof was speaking quite fast on the eigenvalue decay intuition around minute 3:30.", "open", 1, None, now),
    ]
    cursor.executemany("INSERT INTO flags VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", flags)

    # Seed Flag Comments
    flag_comments = [
        ("fc_1", "f_1", "u_student_2", "Since σ(x) = 1/(1+e^-x), its derivative is σ(x)(1-σ(x)). The max value occurs at x=0 where σ(0)=0.5, so 0.5 * 0.5 = 0.25!", now),
        ("fc_2", "f_1", "u_teacher_1", "Great explanation @priya_code! I will also write this out explicitly on the board in Thursday's class recap.", now),
        ("fc_3", "f_2", "u_teacher_1", "Added a Python Jupyter cell demo in the course files demonstrating beta_1=0.9 and beta_2=0.999.", now),
    ]
    cursor.executemany("INSERT INTO flag_comments VALUES (?, ?, ?, ?, ?)", flag_comments)

    # Seed Direct Messages (Instagram-style Student ↔ Teacher DMs)
    dms = [
        ("dm_1", "u_student_1", "u_teacher_1", "c_cs301", "Hello Prof. Turing! Regarding Homework 3 question 2, should we vectorize the bias gradient or can we sum along axis 0?", None, 1, now),
        ("dm_2", "u_teacher_1", "u_student_1", "c_cs301", "Hi Alex! Always sum along axis 0 with keepdims=True so the shape remains (1, hidden_dim).", None, 1, now),
        ("dm_3", "u_student_2", "u_teacher_1", "c_cs301", "Prof. Turing, I flagged Slide 4 on Adam optimizer - your extra Jupyter notebook was super helpful, thanks!", "f_2", 0, now),
    ]
    cursor.executemany("INSERT INTO direct_messages VALUES (?, ?, ?, ?, ?, ?, ?, ?)", dms)

    conn.commit()

if __name__ == "__main__":
    init_db()
    print("Database initialized and updated successfully.")
