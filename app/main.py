import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query, Body, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .database import get_db, init_db
from .ai_service import query_ai

app = FastAPI(title="LMS 2.0 - Interactive AI Learning Platform", version="2.0.0")

# CORS middleware for open development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static assets
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# WebSocket Connection Manager for Real-Time Collaboration
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)

    async def broadcast(self, message: dict):
        for user_id, sockets in list(self.active_connections.items()):
            for socket in list(sockets):
                try:
                    await socket.send_json(message)
                except Exception:
                    pass

    async def send_personal_message(self, user_id: str, message: dict):
        if user_id in self.active_connections:
            for socket in list(self.active_connections[user_id]):
                try:
                    await socket.send_json(message)
                except Exception:
                    pass

manager = ConnectionManager()

# Global in-memory active user for the current session (default is student @alex_cs)
class UserLoginRegisterRequest(BaseModel):
    handle_or_id: str
    name: Optional[str] = None
    role: str = "student" # 'student' or 'teacher'

class DocumentFileUploadRequest(BaseModel):
    course_id: str
    title: str
    type: str = "slides" # 'slides' or 'notes'
    document_text: str # raw text, markdown, or extracted PDF text

CURRENT_SESSION_USER_ID = None

# ----------------- Models -----------------
class FlagCreateRequest(BaseModel):
    material_id: str
    page_or_timestamp: int
    x_coord: float = 50.0
    y_coord: float = 50.0
    flag_type: str = "confused" # confused, needs_example, fast_pace, question
    note: str
    is_anonymous: int = 0
    voice_note_url: Optional[str] = None
    selected_snippet: Optional[str] = None

class MaterialUploadRequest(BaseModel):
    course_id: str
    title: str
    type: str = "slides" # 'slides' or 'notes'
    slides_text: Optional[str] = None

class FlagCommentRequest(BaseModel):
    flag_id: str
    content: str

class DirectMessageRequest(BaseModel):
    receiver_id: str
    content: str
    course_id: Optional[str] = None
    flag_ref_id: Optional[str] = None

class AIQueryRequest(BaseModel):
    selected_text: str
    prompt_type: str = "explain" # explain, simplify, example, quiz, custom
    material_id: Optional[str] = None
    context_topic: Optional[str] = ""
    custom_query: Optional[str] = None

# ----------------- API Endpoints -----------------

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_file = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>LMS 2.0 Backend Running. UI template loading...</h1>")

@app.post("/api/users/login_or_register")
def login_or_register_user(req: UserLoginRegisterRequest):
    global CURRENT_SESSION_USER_ID
    raw_id = req.handle_or_id.strip()
    if not raw_id:
        raise HTTPException(status_code=400, detail="ID / Handle cannot be empty")
        
    handle = "@" + raw_id.lstrip("@").lower()
    user_id = f"u_{raw_id.lstrip('@').lower()}"
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, handle, name, role, avatar, bio, badges FROM users WHERE handle = ? OR id = ?", (handle, user_id))
    user = cursor.fetchone()
    
    if user:
        # Existing user logging in: update role/name if provided
        new_role = req.role if req.role in ["student", "teacher"] else user["role"]
        new_name = req.name.strip() if req.name and req.name.strip() else user["name"]
        if new_role != user["role"] or new_name != user["name"]:
            cursor.execute("UPDATE users SET role = ?, name = ? WHERE id = ?", (new_role, new_name, user["id"]))
            conn.commit()
            cursor.execute("SELECT id, handle, name, role, avatar, bio, badges FROM users WHERE id = ?", (user["id"],))
            user = cursor.fetchone()
            
        CURRENT_SESSION_USER_ID = user["id"]
        result = {
            "id": user["id"],
            "handle": user["handle"],
            "name": user["name"],
            "role": user["role"],
            "avatar": user["avatar"],
            "bio": user["bio"],
            "badges": json.loads(user["badges"]) if user["badges"] else []
        }
        conn.close()
        return {"status": "ok", "action": "logged_in", "user": result}
    else:
        # New user registering with their own ID without password
        name = req.name.strip() if req.name and req.name.strip() else raw_id.lstrip("@").capitalize()
        role = req.role if req.role in ["student", "teacher"] else "student"
        avatar = f"https://api.dicebear.com/7.x/bottts/svg?seed={raw_id.lstrip('@')}"
        bio = f"{'Faculty Member' if role == 'teacher' else 'Active Student'} | {handle}"
        badges = json.dumps(["Verified User", "Course Contributor"])
        
        cursor.execute("""
            INSERT INTO users (id, handle, name, role, avatar, bio, badges)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, handle, name, role, avatar, bio, badges))
        
        # Auto-enroll in existing courses
        cursor.execute("SELECT id FROM courses")
        all_courses = cursor.fetchall()
        for c in all_courses:
            cursor.execute("INSERT OR IGNORE INTO enrollments VALUES (?, ?)", (c["id"], user_id))
            
        conn.commit()
        CURRENT_SESSION_USER_ID = user_id
        conn.close()
        return {
            "status": "ok",
            "action": "registered_and_logged_in",
            "user": {
                "id": user_id,
                "handle": handle,
                "name": name,
                "role": role,
                "avatar": avatar,
                "bio": bio,
                "badges": ["Verified User", "Course Contributor"]
            }
        }

@app.post("/api/materials/upload_document")
async def upload_document_file(req: DocumentFileUploadRequest):
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    
    mat_id = f"m_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    
    # Parse uploaded document into pages/slides
    raw_text = req.document_text.strip()
    slides = []
    
    # Check if user used explicit page breaks '---' or double newlines
    if "---" in raw_text:
        sections = raw_text.split("---")
    else:
        # Auto chunk text into digestible slides of ~300-500 words
        paragraphs = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
        sections = []
        current_sec = []
        current_len = 0
        for p in paragraphs:
            current_sec.append(p)
            current_len += len(p)
            if current_len >= 500:
                sections.append("\n\n".join(current_sec))
                current_sec = []
                current_len = 0
        if current_sec:
            sections.append("\n\n".join(current_sec))
            
    if not sections:
        sections = [raw_text if raw_text else "Document Content Overview"]
        
    for i, sec in enumerate(sections):
        lines = [l.strip() for l in sec.strip().split("\n") if l.strip()]
        title = lines[0].lstrip("# ").strip() if lines else f"Page {i+1}"
        content = "\n".join(lines[1:]) if len(lines) > 1 else lines[0] if lines else "Document Notes"
        slides.append({
            "slide_num": i + 1,
            "title": title[:80],
            "content": content
        })
        
    cursor.execute("""
        INSERT INTO materials (id, course_id, title, type, slide_count_or_duration, content_json, created_at, uploader_id, file_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL)
    """, (mat_id, req.course_id, req.title, req.type, len(slides), json.dumps(slides), now, CURRENT_SESSION_USER_ID))
    
    conn.commit()
    conn.close()
    
    await manager.broadcast({
        "type": "MATERIAL_ADDED",
        "material_id": mat_id,
        "course_id": req.course_id,
        "title": req.title,
        "file_url": None
    })
    
    return {"status": "ok", "material_id": mat_id, "slides_count": len(slides), "file_url": None}

@app.post("/api/materials/upload_file")
async def upload_material_file(
    course_id: str = Form(...),
    title: str = Form(...),
    type: str = Form("slides"),
    file: UploadFile = File(...)
):
    global CURRENT_SESSION_USER_ID
    import pymupdf as fitz
    
    mat_id = f"m_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    
    uploads_dir = os.path.join(STATIC_DIR, "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    
    filename = file.filename or f"upload_{mat_id}.pdf"
    clean_name = f"{mat_id}_{filename.replace(' ', '_')}"
    file_path = os.path.join(uploads_dir, clean_name)
    file_bytes = await file.read()
    
    with open(file_path, "wb") as f_out:
        f_out.write(file_bytes)
        
    file_url = f"/static/uploads/{clean_name}"
    slides = []
    
    # Process PDF directly with PyMuPDF
    if filename.lower().endswith(".pdf"):
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_idx, page in enumerate(doc):
                page_text = page.get_text().strip()
                lines = [l.strip() for l in page_text.splitlines() if l.strip()]
                page_title = lines[0][:80] if lines else f"Slide {page_idx + 1}"
                page_content = "\n".join(lines[1:]) if len(lines) > 1 else (lines[0] if lines else f"Slide {page_idx + 1} Visual Content")
                slides.append({
                    "slide_num": page_idx + 1,
                    "title": page_title,
                    "content": page_content
                })
            doc.close()
        except Exception as e:
            print(f"[Upload] PDF extraction exception: {e}")
            
    # Process text/markdown files
    elif filename.lower().endswith((".txt", ".md", ".csv", ".json")):
        try:
            text_str = file_bytes.decode("utf-8", errors="ignore").strip()
            if "---" in text_str:
                sections = text_str.split("---")
            else:
                paragraphs = [p.strip() for p in text_str.split("\n\n") if p.strip()]
                sections = []
                curr = []
                l = 0
                for p in paragraphs:
                    curr.append(p)
                    l += len(p)
                    if l >= 500:
                        sections.append("\n\n".join(curr))
                        curr = []
                        l = 0
                if curr:
                    sections.append("\n\n".join(curr))
            if not sections:
                sections = [text_str]
            for idx, sec in enumerate(sections):
                lines = [l.strip() for l in sec.strip().splitlines() if l.strip()]
                slides.append({
                    "slide_num": idx + 1,
                    "title": (lines[0].lstrip("# ").strip())[:80] if lines else f"Page {idx + 1}",
                    "content": "\n".join(lines[1:]) if len(lines) > 1 else (lines[0] if lines else "Document Content")
                })
        except Exception as e:
            print(f"[Upload] Text extraction exception: {e}")
            
    if not slides:
        slides = [{
            "slide_num": 1,
            "title": title,
            "content": f"Uploaded File: {filename}\nDirect file view available."
        }]
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO materials (id, course_id, title, type, slide_count_or_duration, content_json, created_at, uploader_id, file_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (mat_id, course_id, title, type, len(slides), json.dumps(slides), now, CURRENT_SESSION_USER_ID, file_url))
    conn.commit()
    conn.close()
    
    await manager.broadcast({
        "type": "MATERIAL_ADDED",
        "material_id": mat_id,
        "course_id": course_id,
        "title": title,
        "file_url": file_url
    })
    
    return {
        "status": "ok",
        "material_id": mat_id,
        "title": title,
        "slides_count": len(slides),
        "file_url": file_url
    }

@app.delete("/api/materials/{material_id}")
async def delete_material(material_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, course_id, file_url FROM materials WHERE id = ?", (material_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Material not found")
        
    course_id = row["course_id"]
    file_url = row["file_url"]
    
    # Cascade delete comments, flags, interactions, and material
    cursor.execute("DELETE FROM flag_comments WHERE flag_id IN (SELECT id FROM flags WHERE material_id = ?)", (material_id,))
    cursor.execute("DELETE FROM flags WHERE material_id = ?", (material_id,))
    cursor.execute("DELETE FROM ai_interactions WHERE material_id = ?", (material_id,))
    cursor.execute("DELETE FROM materials WHERE id = ?", (material_id,))
    conn.commit()
    conn.close()
    
    # Remove file from disk if local upload
    if file_url and file_url.startswith("/static/uploads/"):
        fname = os.path.basename(file_url)
        disk_path = os.path.join(STATIC_DIR, "uploads", fname)
        if os.path.exists(disk_path):
            try:
                os.remove(disk_path)
            except Exception:
                pass
                
    await manager.broadcast({
        "type": "MATERIAL_DELETED",
        "material_id": material_id,
        "course_id": course_id
    })
    
    return {"status": "ok", "deleted_material_id": material_id}

# --- Users & Authentication ---
@app.get("/api/users")
def get_all_users():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, handle, name, role, avatar, bio, badges FROM users")
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        result.append({
            "id": r["id"],
            "handle": r["handle"],
            "name": r["name"],
            "role": r["role"],
            "avatar": r["avatar"],
            "bio": r["bio"],
            "badges": json.loads(r["badges"]) if r["badges"] else []
        })
    return result

@app.get("/api/users/current")
def get_current_user():
    global CURRENT_SESSION_USER_ID
    if not CURRENT_SESSION_USER_ID:
        return {"authenticated": False}
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, handle, name, role, avatar, bio, badges FROM users WHERE id = ?", (CURRENT_SESSION_USER_ID,))
    r = cursor.fetchone()
    conn.close()
    if not r:
        CURRENT_SESSION_USER_ID = None
        return {"authenticated": False}
    return {
        "authenticated": True,
        "id": r["id"],
        "handle": r["handle"],
        "name": r["name"],
        "role": r["role"],
        "avatar": r["avatar"],
        "bio": r["bio"],
        "badges": json.loads(r["badges"]) if r["badges"] else []
    }

@app.post("/api/users/logout")
def logout_user():
    global CURRENT_SESSION_USER_ID
    CURRENT_SESSION_USER_ID = None
    return {"status": "ok", "authenticated": False}

@app.post("/api/users/switch/{user_id}")
def switch_current_user(user_id: str):
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, handle, name, role FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    CURRENT_SESSION_USER_ID = user_id
    return {"status": "ok", "switched_to": dict(user)}

# --- Dynamic Course / Subject Creation ---
class CourseCreateRequest(BaseModel):
    code: str
    title: str
    description: Optional[str] = ""
    semester: Optional[str] = "Fall 2026"
    color: Optional[str] = "indigo"

@app.post("/api/courses")
def create_course(req: CourseCreateRequest):
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    course_id = f"c_{req.code.lower().replace(' ', '_')}_{uuid.uuid4().hex[:4]}"
    
    cursor.execute("""
        INSERT INTO courses (id, code, title, description, instructor_id, semester, color)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (course_id, req.code.upper().strip(), req.title.strip(), req.description, CURRENT_SESSION_USER_ID, req.semester, req.color))
    
    # Auto-enroll current creator
    cursor.execute("INSERT OR IGNORE INTO enrollments VALUES (?, ?)", (course_id, CURRENT_SESSION_USER_ID))
    conn.commit()
    conn.close()
    return {"status": "ok", "course_id": course_id, "code": req.code.upper(), "title": req.title}

# --- Courses & Content ---
@app.get("/api/courses")
def get_courses():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.code, c.title, c.description, c.instructor_id, c.semester, c.color,
               COALESCE(u.name, 'Course Faculty') as instructor_name,
               COALESCE(u.handle, '@faculty') as instructor_handle,
               COALESCE(u.avatar, 'https://api.dicebear.com/7.x/bottts/svg?seed=faculty') as instructor_avatar
        FROM courses c
        LEFT JOIN users u ON c.instructor_id = u.id
    """)
    courses = []
    for row in cursor.fetchall():
        courses.append({
            "id": row["id"],
            "code": row["code"],
            "title": row["title"],
            "description": row["description"],
            "semester": row["semester"],
            "color": row["color"],
            "instructor": {
                "id": row["instructor_id"],
                "name": row["instructor_name"],
                "handle": row["instructor_handle"],
                "avatar": row["instructor_avatar"]
            }
        })
    conn.close()
    return courses

@app.get("/api/courses/{course_id}")
def get_course_detail(course_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.*,
               COALESCE(u.name, 'Course Faculty') as instructor_name,
               COALESCE(u.handle, '@faculty') as instructor_handle,
               COALESCE(u.avatar, 'https://api.dicebear.com/7.x/bottts/svg?seed=faculty') as instructor_avatar,
               COALESCE(u.bio, 'Design Thinking Faculty') as instructor_bio
        FROM courses c
        LEFT JOIN users u ON c.instructor_id = u.id
        WHERE c.id = ?
    """, (course_id,))
    c = cursor.fetchone()
    if not c:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    # Fetch course materials
    cursor.execute("SELECT id, title, type, slide_count_or_duration, created_at, file_url FROM materials WHERE course_id = ?", (course_id,))
    materials = [dict(m) for m in cursor.fetchall()]

    # Fetch flag count per material
    for m in materials:
        cursor.execute("SELECT COUNT(*) FROM flags WHERE material_id = ?", (m["id"],))
        m["flag_count"] = cursor.fetchone()[0]

    conn.close()
    return {
        "id": c["id"],
        "code": c["code"],
        "title": c["title"],
        "description": c["description"],
        "semester": c["semester"],
        "color": c["color"],
        "instructor": {
            "id": c["instructor_id"],
            "name": c["instructor_name"],
            "handle": c["instructor_handle"],
            "avatar": c["instructor_avatar"],
            "bio": c["instructor_bio"]
        },
        "materials": materials
    }

@app.get("/api/materials/{material_id}")
def get_material(material_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.*, c.title as course_title, c.code as course_code, c.instructor_id
        FROM materials m
        JOIN courses c ON m.course_id = c.id
        WHERE m.id = ?
    """, (material_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Material not found")

    content_data = json.loads(row["content_json"]) if row["content_json"] else []

    # Get current user role to determine anonymous display
    cursor.execute("SELECT role FROM users WHERE id = ?", (CURRENT_SESSION_USER_ID,))
    curr_user_row = cursor.fetchone()
    curr_role = curr_user_row["role"] if curr_user_row else "student"

    # Get flags on this material
    cursor.execute("""
        SELECT f.*, u.handle as user_handle, u.name as user_name, u.avatar as user_avatar, u.role as user_role
        FROM flags f
        JOIN users u ON f.user_id = u.id
        WHERE f.material_id = ?
        ORDER BY f.created_at DESC
    """, (material_id,))
    flags = []
    for f in cursor.fetchall():
        # Get comments for flag
        cursor.execute("""
            SELECT fc.*, u.handle as user_handle, u.name as user_name, u.avatar as user_avatar, u.role as user_role
            FROM flag_comments fc
            JOIN users u ON fc.user_id = u.id
            WHERE fc.flag_id = ?
            ORDER BY fc.created_at ASC
        """, (f["id"],))
        comments = [dict(c) for c in cursor.fetchall()]
        flag_dict = dict(f)
        
        # Anonymous masking logic
        if flag_dict.get("is_anonymous") == 1:
            if curr_role == "student" and flag_dict["user_id"] != CURRENT_SESSION_USER_ID:
                flag_dict["user_handle"] = "Anonymous Classmate 🕵️"
                flag_dict["user_name"] = "Anonymous Classmate"
                flag_dict["user_avatar"] = "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150&auto=format&fit=crop&q=80"
            elif curr_role == "teacher":
                flag_dict["user_handle"] = f"Anonymous to peers ({flag_dict['user_handle']})"

        flag_dict["comments"] = comments
        flags.append(flag_dict)

    conn.close()
    return {
        "id": row["id"],
        "course_id": row["course_id"],
        "course_title": row["course_title"],
        "course_code": row["course_code"],
        "instructor_id": row["instructor_id"],
        "title": row["title"],
        "type": row["type"],
        "slide_count_or_duration": row["slide_count_or_duration"],
        "file_url": row["file_url"],
        "content": content_data,
        "flags": flags
    }

# --- Flags & In-Context Discussions ---
@app.post("/api/flags")
async def create_flag(req: FlagCreateRequest):
    global CURRENT_SESSION_USER_ID
    flag_id = f"f_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO flags (id, material_id, user_id, page_or_timestamp, x_coord, y_coord, flag_type, note, status, is_anonymous, voice_note_url, selected_snippet, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?, ?)
    """, (flag_id, req.material_id, CURRENT_SESSION_USER_ID, req.page_or_timestamp, req.x_coord, req.y_coord, req.flag_type, req.note, req.is_anonymous, req.voice_note_url, req.selected_snippet, now))
    conn.commit()

    # Retrieve user info for real-time broadcast
    cursor.execute("SELECT handle, name, avatar, role FROM users WHERE id = ?", (CURRENT_SESSION_USER_ID,))
    user_info = dict(cursor.fetchone())
    conn.close()

    broadcast_data = {
        "type": "NEW_FLAG",
        "flag": {
            "id": flag_id,
            "material_id": req.material_id,
            "user_id": CURRENT_SESSION_USER_ID,
            "user_handle": "Anonymous Classmate 🕵️" if req.is_anonymous else user_info["handle"],
            "real_handle": user_info["handle"],
            "user_name": "Anonymous Classmate" if req.is_anonymous else user_info["name"],
            "user_avatar": "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150&auto=format&fit=crop&q=80" if req.is_anonymous else user_info["avatar"],
            "user_role": user_info["role"],
            "page_or_timestamp": req.page_or_timestamp,
            "x_coord": req.x_coord,
            "y_coord": req.y_coord,
            "flag_type": req.flag_type,
            "note": req.note,
            "status": "open",
            "is_anonymous": req.is_anonymous,
            "voice_note_url": req.voice_note_url,
            "selected_snippet": req.selected_snippet,
            "created_at": now,
            "comments": []
        }
    }
    await manager.broadcast(broadcast_data)
    return broadcast_data["flag"]

@app.post("/api/flags/{flag_id}/resolve_student")
async def resolve_flag_by_student(flag_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE flags SET status = 'resolved_by_student' WHERE id = ?", (flag_id,))
    conn.commit()
    conn.close()

    await manager.broadcast({
        "type": "FLAG_STATUS_UPDATED",
        "flag_id": flag_id,
        "status": "resolved_by_student"
    })
    return {"status": "ok", "flag_id": flag_id, "new_status": "resolved_by_student"}

@app.delete("/api/flags/{flag_id}")
async def delete_flag(flag_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM flag_comments WHERE flag_id = ?", (flag_id,))
    cursor.execute("DELETE FROM flags WHERE id = ?", (flag_id,))
    conn.commit()
    conn.close()

    await manager.broadcast({
        "type": "FLAG_DELETED",
        "flag_id": flag_id
    })
    return {"status": "ok", "deleted_flag_id": flag_id}

@app.post("/api/materials/upload")
async def upload_material(req: MaterialUploadRequest):
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    
    mat_id = f"m_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    
    slides = []
    if req.slides_text:
        sections = req.slides_text.split("---")
        for i, sec in enumerate(sections):
            lines = [l.strip() for l in sec.strip().split("\n") if l.strip()]
            title = lines[0] if lines else f"Slide {i+1}"
            content = "\n".join(lines[1:]) if len(lines) > 1 else "Discussion & Concept Analysis"
            slides.append({
                "slide_num": i + 1,
                "title": title.lstrip("# ").strip(),
                "content": content
            })
    else:
        slides = [
            {"slide_num": 1, "title": req.title, "content": "Overview and primary definitions for this lecture module.\n\nUploaded by faculty via Quick Material Deck Creator."},
            {"slide_num": 2, "title": "Core Formulation", "content": "Mathematical properties, invariants, and algorithmic steps."},
            {"slide_num": 3, "title": "Case Study & Exercises", "content": "Practical application, open questions, and exercises for students to flag."}
        ]
        
    cursor.execute("""
        INSERT INTO materials (id, course_id, title, type, slide_count_or_duration, content_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (mat_id, req.course_id, req.title, req.type, len(slides), json.dumps(slides), now))
    conn.commit()
    conn.close()
    
    return {"status": "ok", "material_id": mat_id, "title": req.title, "slide_count": len(slides)}

@app.post("/api/flags/{flag_id}/comments")
async def add_flag_comment(flag_id: str, req: FlagCommentRequest):
    global CURRENT_SESSION_USER_ID
    comment_id = f"fc_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO flag_comments (id, flag_id, user_id, content, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (comment_id, flag_id, CURRENT_SESSION_USER_ID, req.content, now))
    conn.commit()

    cursor.execute("SELECT handle, name, avatar, role FROM users WHERE id = ?", (CURRENT_SESSION_USER_ID,))
    user_info = dict(cursor.fetchone())
    conn.close()

    comment_data = {
        "id": comment_id,
        "flag_id": flag_id,
        "user_id": CURRENT_SESSION_USER_ID,
        "user_handle": user_info["handle"],
        "user_name": user_info["name"],
        "user_avatar": user_info["avatar"],
        "user_role": user_info["role"],
        "content": req.content,
        "created_at": now
    }

    await manager.broadcast({
        "type": "NEW_COMMENT",
        "comment": comment_data
    })
    return comment_data

@app.patch("/api/flags/{flag_id}/status")
async def update_flag_status(flag_id: str, status: str = Body(..., embed=True)):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE flags SET status = ? WHERE id = ?", (status, flag_id))
    conn.commit()
    conn.close()

    await manager.broadcast({
        "type": "FLAG_STATUS_UPDATED",
        "flag_id": flag_id,
        "status": status
    })
    return {"status": "ok", "flag_id": flag_id, "new_status": status}

# --- Teacher Confusion Analytics & Heatmap ---
@app.get("/api/teacher/heatmap/{course_id}")
def get_teacher_heatmap(course_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    # Query all flags across all materials in this course
    cursor.execute("""
        SELECT f.id, f.material_id, f.page_or_timestamp, f.flag_type, f.status, f.note,
               m.title as material_title, m.type as material_type,
               u.handle as user_handle, u.name as user_name
        FROM flags f
        JOIN materials m ON f.material_id = m.id
        JOIN users u ON f.user_id = u.id
        WHERE m.course_id = ?
    """, (course_id,))
    
    rows = cursor.fetchall()
    
    # Aggregate by slide/timestamp
    heatmap_data = {}
    flag_type_counts = {"confused": 0, "needs_example": 0, "fast_pace": 0, "question": 0}
    
    for r in rows:
        key = f"{r['material_title']} - Page/Min {r['page_or_timestamp']}"
        if key not in heatmap_data:
            heatmap_data[key] = {
                "material_title": r["material_title"],
                "unit": r["page_or_timestamp"],
                "count": 0,
                "notes": []
            }
        heatmap_data[key]["count"] += 1
        heatmap_data[key]["notes"].append(f"{r['user_handle']}: {r['note']}")
        
        ft = r["flag_type"]
        if ft in flag_type_counts:
            flag_type_counts[ft] += 1

    conn.close()
    return {
        "course_id": course_id,
        "total_flags": len(rows),
        "flag_type_breakdown": flag_type_counts,
        "heatmap": list(heatmap_data.values())
    }

# --- Direct Messages (Instagram for Students: @handles, Zero phone numbers) ---
@app.get("/api/dms/conversations")
def get_dm_conversations():
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    
    # Get all distinct users exchanged messages with
    cursor.execute("""
        SELECT DISTINCT CASE WHEN sender_id = ? THEN receiver_id ELSE sender_id END as peer_id
        FROM direct_messages
        WHERE sender_id = ? OR receiver_id = ?
    """, (CURRENT_SESSION_USER_ID, CURRENT_SESSION_USER_ID, CURRENT_SESSION_USER_ID))
    
    peers = [r["peer_id"] for r in cursor.fetchall()]
    
    conversations = []
    for peer_id in peers:
        cursor.execute("SELECT id, handle, name, role, avatar, bio FROM users WHERE id = ?", (peer_id,))
        peer = cursor.fetchone()
        if not peer:
            continue
        
        # Get last message
        cursor.execute("""
            SELECT content, created_at, sender_id, is_read
            FROM direct_messages
            WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
            ORDER BY created_at DESC LIMIT 1
        """, (CURRENT_SESSION_USER_ID, peer_id, peer_id, CURRENT_SESSION_USER_ID))
        last_msg = cursor.fetchone()
        
        # Count unread messages from peer
        cursor.execute("""
            SELECT COUNT(*) FROM direct_messages
            WHERE sender_id = ? AND receiver_id = ? AND is_read = 0
        """, (peer_id, CURRENT_SESSION_USER_ID))
        unread_count = cursor.fetchone()[0]

        conversations.append({
            "peer": dict(peer),
            "last_message": dict(last_msg) if last_msg else None,
            "unread_count": unread_count
        })

    # Sort conversations by most recent message
    conversations.sort(key=lambda x: x["last_message"]["created_at"] if x["last_message"] else "", reverse=True)
    conn.close()
    return conversations

@app.get("/api/dms/{peer_id}")
def get_dm_messages(peer_id: str):
    global CURRENT_SESSION_USER_ID
    conn = get_db()
    cursor = conn.cursor()
    
    # Mark messages from this peer as read
    cursor.execute("""
        UPDATE direct_messages SET is_read = 1
        WHERE sender_id = ? AND receiver_id = ?
    """, (peer_id, CURRENT_SESSION_USER_ID))
    conn.commit()

    cursor.execute("""
        SELECT dm.*, s.handle as sender_handle, s.name as sender_name, s.avatar as sender_avatar
        FROM direct_messages dm
        JOIN users s ON dm.sender_id = s.id
        WHERE (dm.sender_id = ? AND dm.receiver_id = ?) OR (dm.sender_id = ? AND dm.receiver_id = ?)
        ORDER BY dm.created_at ASC
    """, (CURRENT_SESSION_USER_ID, peer_id, peer_id, CURRENT_SESSION_USER_ID))
    
    messages = [dict(m) for m in cursor.fetchall()]
    conn.close()
    return messages

@app.post("/api/dms")
async def send_dm(req: DirectMessageRequest):
    global CURRENT_SESSION_USER_ID
    dm_id = f"dm_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO direct_messages (id, sender_id, receiver_id, course_id, content, flag_ref_id, is_read, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 0, ?)
    """, (dm_id, CURRENT_SESSION_USER_ID, req.receiver_id, req.course_id, req.content, req.flag_ref_id, now))
    conn.commit()

    cursor.execute("SELECT handle, name, avatar FROM users WHERE id = ?", (CURRENT_SESSION_USER_ID,))
    sender_info = dict(cursor.fetchone())
    conn.close()

    msg_payload = {
        "id": dm_id,
        "sender_id": CURRENT_SESSION_USER_ID,
        "sender_handle": sender_info["handle"],
        "sender_name": sender_info["name"],
        "sender_avatar": sender_info["avatar"],
        "receiver_id": req.receiver_id,
        "course_id": req.course_id,
        "content": req.content,
        "flag_ref_id": req.flag_ref_id,
        "is_read": 0,
        "created_at": now
    }

    # Notify recipient via WebSocket
    await manager.send_personal_message(req.receiver_id, {
        "type": "NEW_DM",
        "message": msg_payload
    })
    # Also acknowledge back to sender
    await manager.send_personal_message(CURRENT_SESSION_USER_ID, {
        "type": "NEW_DM",
        "message": msg_payload
    })

    return msg_payload

# --- Inline AI Assistant ---
@app.post("/api/ai/query")
async def handle_ai_query(req: AIQueryRequest):
    global CURRENT_SESSION_USER_ID
    ai_response = await query_ai(req.selected_text, req.prompt_type, req.context_topic or "", req.custom_query or "")
    
    # Store AI interaction history in DB
    interaction_id = f"ai_{uuid.uuid4().hex[:8]}"
    now = datetime.now().isoformat()
    active_uid = CURRENT_SESSION_USER_ID or "u_anonymous"
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ai_interactions (id, user_id, material_id, selected_text, prompt_type, response_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (interaction_id, active_uid, req.material_id, req.selected_text, req.prompt_type, json.dumps(ai_response), now))
    conn.commit()
    conn.close()

    return {
        "id": interaction_id,
        "selected_text": req.selected_text,
        "prompt_type": req.prompt_type,
        "result": ai_response
    }

# --- WebSocket Channel ---
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Heartbeat / ping-pong support
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
