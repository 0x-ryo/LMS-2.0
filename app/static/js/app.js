// LMS 2.0 - Core Frontend Application Controller

let state = {
  currentUser: null,
  allUsers: [],
  courses: [],
  currentCourse: null,
  currentMaterial: null,
  currentSlideIndex: 0,
  pinMode: false,
  viewMode: 'interactive', // 'interactive' or 'direct'
  selectedTextForAI: "",
  activeDMRecipient: null,
  pendingFlagCoords: { x: 50, y: 50 },
  pendingFlagAttachment: null,
  pendingUploadFile: null,
  socket: null,
  isRecordingVoice: false,
  recordedVoiceUrl: null,
  voiceTimer: null,
  voiceSeconds: 0
};

// Initialize Application on Page Load
document.addEventListener("DOMContentLoaded", async () => {
  await loadCurrentUser();
  await loadAllUsers();
  await loadCourses();
  initWebSocket();
  initTextSelectionListener();
  lucide.createIcons();
});

// --- Real-time WebSocket ---
function initWebSocket() {
  if (!state.currentUser) return;
  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const wsUrl = `${protocol}//${window.location.host}/ws/${state.currentUser.id}`;
  
  state.socket = new WebSocket(wsUrl);
  
  state.socket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.type === "NEW_FLAG") {
        handleIncomingFlag(data.flag);
      } else if (data.type === "NEW_COMMENT") {
        handleIncomingComment(data.comment);
      } else if (data.type === "NEW_DM") {
        handleIncomingDM(data.message);
      } else if (data.type === "FLAG_STATUS_UPDATED") {
        handleFlagStatusUpdate(data.flag_id, data.status);
      }
    } catch (e) {
      console.error("WS error:", e);
    }
  };

  state.socket.onclose = () => {
    setTimeout(initWebSocket, 3000); // Reconnect
  };
}

// --- User Management & Role Switching ---
async function loadCurrentUser() {
  const res = await fetch("/api/users/current");
  const data = await res.json();
  if (data && data.authenticated) {
    state.currentUser = data;
    hideLoginOverlay();
    renderUserHeader();
    applyRoleBasedPrivileges();
  } else {
    state.currentUser = null;
    showLoginOverlay();
  }
}

function showLoginOverlay() {
  const modal = document.getElementById("loginModal");
  if (modal) {
    modal.classList.remove("hidden");
    const closeBtn = document.getElementById("loginModalCloseBtn");
    if (closeBtn) closeBtn.classList.add("hidden"); // Enforce login first!
  }
}

function hideLoginOverlay() {
  const modal = document.getElementById("loginModal");
  if (modal) modal.classList.add("hidden");
}

function applyRoleBasedPrivileges() {
  if (!state.currentUser) return;
  const isTeacher = state.currentUser.role === "teacher";

  // Elements strictly for Teachers
  const teacherOnlyElements = document.querySelectorAll(".teacher-only");
  teacherOnlyElements.forEach(el => {
    if (isTeacher) el.classList.remove("hidden");
    else el.classList.add("hidden");
  });

  // Elements strictly for Students
  const studentOnlyElements = document.querySelectorAll(".student-only");
  studentOnlyElements.forEach(el => {
    if (!isTeacher) el.classList.remove("hidden");
    else el.classList.add("hidden");
  });

  // Dynamic Dashboard Tag
  const dashBadge = document.getElementById("dashboardModeBadge");
  if (dashBadge) {
    dashBadge.textContent = isTeacher ? "FACULTY DASHBOARD" : "STUDENT WORKSPACE";
    dashBadge.className = isTeacher 
      ? "text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-500 text-white"
      : "text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-600 text-white";
  }
}

async function logout() {
  await fetch("/api/users/logout", { method: "POST" });
  state.currentUser = null;
  if (state.socket) state.socket.close();
  showLoginOverlay();
}

async function loadAllUsers() {
  const res = await fetch("/api/users");
  state.allUsers = await res.json();
  renderClassDirectory();
}

async function switchUserRole(userId) {
  await fetch(`/api/users/switch/${userId}`, { method: "POST" });
  await loadCurrentUser();
  if (state.socket) state.socket.close();
  initWebSocket();
  await loadMaterialDetail(state.currentMaterial.id);
  loadDMConversations();
}

function renderUserHeader() {
  const u = state.currentUser;
  if (!u) return;
  const avatarEl = document.getElementById("currentAvatar");
  if (avatarEl) avatarEl.src = u.avatar;
  const nameEl = document.getElementById("currentName");
  if (nameEl) nameEl.textContent = u.name;
  const handleEl = document.getElementById("currentHandle");
  if (handleEl) handleEl.textContent = u.handle;
  const badgeEl = document.getElementById("currentRoleBadge");
  if (badgeEl) {
    badgeEl.textContent = u.role.toUpperCase();
    badgeEl.className = u.role === "teacher" 
      ? "text-[9px] px-1.5 py-0.2 rounded font-bold uppercase bg-amber-100 text-amber-800 border border-amber-200"
      : "text-[9px] px-1.5 py-0.2 rounded font-bold uppercase bg-indigo-50 text-indigo-700 border border-indigo-100";
  }

  // Update dynamic login button text
  const loginBtnText = document.getElementById("activeLoginBtnText");
  if (loginBtnText) {
    loginBtnText.textContent = `${u.name.split(' ')[0]} (${u.role === 'teacher' ? 'Faculty' : 'Student'})`;
  }
}

// Custom ID Login & Registration Modal handlers
function openLoginModal() {
  const modal = document.getElementById("loginModal");
  if (modal) {
    modal.classList.remove("hidden");
    const closeBtn = document.getElementById("loginModalCloseBtn");
    if (closeBtn) {
      if (state.currentUser) closeBtn.classList.remove("hidden");
      else closeBtn.classList.add("hidden");
    }
    if (typeof lucide !== "undefined") lucide.createIcons();
  }
}

function closeLoginModal() {
  const modal = document.getElementById("loginModal");
  if (modal) modal.classList.add("hidden");
}

async function handleCustomLogin(e) {
  if (e && e.preventDefault) e.preventDefault();
  
  const idEl = document.getElementById("customLoginId");
  const nameEl = document.getElementById("customLoginName");
  
  if (!idEl) return;
  const handleOrId = idEl.value.trim();
  const name = nameEl ? nameEl.value.trim() : "";
  
  const roleRadios = document.getElementsByName("customRole");
  let role = "student";
  for (const r of roleRadios) {
    if (r.checked) {
      role = r.value;
      break;
    }
  }

  if (!handleOrId) {
    showToast("Please enter an ID or Username", "error");
    return;
  }

  try {
    const res = await fetch("/api/users/login_or_register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ handle_or_id: handleOrId, name: name, role: role })
    });
    const data = await res.json();
    if (res.ok && data.user) {
      closeLoginModal();
      await loadCurrentUser();
      if (state.socket) state.socket.close();
      initWebSocket();
      await loadAllUsers();
      if (state.currentMaterial) {
        await loadMaterialDetail(state.currentMaterial.id);
      }
      loadDMConversations();
      showToast(`Welcome ${data.user.name}! Logged in as ${data.user.role.toUpperCase()}.`, "success");
    } else {
      showToast(data.detail || "Login failed", "error");
    }
  } catch (err) {
    console.error("Login error:", err);
    showToast("Error connecting to server", "error");
  }
}

// Document Upload Modal Handlers
function openDocUploadModal() {
  const modal = document.getElementById("docUploadModal");
  modal.classList.remove("hidden");
  state.pendingUploadFile = null;
  const filePicker = document.getElementById("localFilePicker");
  if (filePicker) filePicker.value = "";
  const fileInfoBadge = document.getElementById("selectedFileInfoBadge");
  if (fileInfoBadge) fileInfoBadge.classList.add("hidden");
  const docContent = document.getElementById("docUploadContent");
  if (docContent) docContent.value = "";
  const titleInput = document.getElementById("docUploadTitle");
  if (titleInput) titleInput.value = "";
  
  const courseSel = document.getElementById("docUploadCourseSelect");
  courseSel.innerHTML = "";
  if (state.courses) {
    state.courses.forEach(c => {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = `${c.code}: ${c.title}`;
      if (state.currentCourse && state.currentCourse.id === c.id) {
        opt.selected = true;
      }
      courseSel.appendChild(opt);
    });
  }
  if (typeof lucide !== "undefined") lucide.createIcons();
}

function closeDocUploadModal() {
  state.pendingUploadFile = null;
  document.getElementById("docUploadModal").classList.add("hidden");
}

function readLocalFile(e) {
  const file = e.target.files[0];
  if (!file) return;
  
  state.pendingUploadFile = file;
  const titleInput = document.getElementById("docUploadTitle");
  if (titleInput && !titleInput.value) {
    titleInput.value = file.name.replace(/\.[^/.]+$/, "");
  }
  
  const fileInfoBadge = document.getElementById("selectedFileInfoBadge");
  const fileNameText = document.getElementById("selectedFileNameText");
  const fileSizeText = document.getElementById("selectedFileSizeText");
  
  if (fileInfoBadge && fileNameText && fileSizeText) {
    fileNameText.textContent = file.name;
    const sizeKB = (file.size / 1024).toFixed(1);
    fileSizeText.textContent = sizeKB > 1024 ? `${(sizeKB / 1024).toFixed(2)} MB` : `${sizeKB} KB`;
    fileInfoBadge.classList.remove("hidden");
  }
  
  // If it's a plain text/markdown file, preview in textarea
  if (file.type === "text/plain" || file.name.endsWith(".txt") || file.name.endsWith(".md")) {
    const reader = new FileReader();
    reader.onload = function(event) {
      const docContent = document.getElementById("docUploadContent");
      if (docContent) docContent.value = event.target.result;
    };
    reader.readAsText(file);
  } else {
    // For PDF files, do not read as text (prevents binary gibberish!)
    const docContent = document.getElementById("docUploadContent");
    if (docContent) docContent.value = `[Document: ${file.name}] Attached for direct parsing and interactive slide generation.`;
  }
  
  showToast(`Attached ${file.name}!`, "success");
  if (typeof lucide !== "undefined") lucide.createIcons();
}

function clearSelectedUploadFile() {
  state.pendingUploadFile = null;
  const filePicker = document.getElementById("localFilePicker");
  if (filePicker) filePicker.value = "";
  const fileInfoBadge = document.getElementById("selectedFileInfoBadge");
  if (fileInfoBadge) fileInfoBadge.classList.add("hidden");
  const docContent = document.getElementById("docUploadContent");
  if (docContent) docContent.value = "";
}

async function handleDocumentUpload(e) {
  e.preventDefault();
  const courseId = document.getElementById("docUploadCourseSelect").value;
  const title = document.getElementById("docUploadTitle").value.trim();
  const docContent = document.getElementById("docUploadContent").value.trim();
  const typeRadios = document.getElementsByName("docType");
  let type = "slides";
  for (const r of typeRadios) {
    if (r.checked) {
      type = r.value;
      break;
    }
  }

  if (!title) {
    showToast("Please enter a document title", "error");
    return;
  }

  const submitBtn = e.target.querySelector('button[type="submit"]');
  const originalBtnText = submitBtn ? submitBtn.innerHTML : "Upload";
  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = `<span class="flex items-center gap-1.5"><div class="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin"></div> Processing & Uploading...</span>`;
  }

  try {
    let res, data;
    if (state.pendingUploadFile) {
      const formData = new FormData();
      formData.append("course_id", courseId);
      formData.append("title", title);
      formData.append("type", type);
      formData.append("file", state.pendingUploadFile);

      res = await fetch("/api/materials/upload_file", {
        method: "POST",
        body: formData
      });
      data = await res.json();
    } else {
      if (!docContent) {
        showToast("Please attach a file or enter document content", "error");
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalBtnText;
        }
        return;
      }
      res = await fetch("/api/materials/upload_document", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          course_id: courseId,
          title: title,
          type: type,
          document_text: docContent
        })
      });
      data = await res.json();
    }

    if (res.ok) {
      closeDocUploadModal();
      showToast(`Document uploaded successfully (${data.slides_count || 1} pages)!`, "success");
      // Immediately select the course and the newly created material with NO REFRESH!
      await selectCourse(courseId, data.material_id);
    } else {
      showToast(data.detail || "Upload failed", "error");
    }
  } catch (err) {
    console.error("Upload error:", err);
    showToast("Error uploading document", "error");
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnText;
    }
  }
}

function openCreateSubjectModal() {
  document.getElementById("createSubjectModal").classList.remove("hidden");
}

function closeCreateSubjectModal() {
  document.getElementById("createSubjectModal").classList.add("hidden");
}

async function handleCreateSubject(e) {
  e.preventDefault();
  const code = document.getElementById("subjectCodeInput").value.trim();
  const title = document.getElementById("subjectTitleInput").value.trim();
  const desc = document.getElementById("subjectDescInput").value.trim();

  if (!code || !title) return;

  try {
    const res = await fetch("/api/courses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: code, title: title, description: desc })
    });
    const data = await res.json();
    if (res.ok) {
      closeCreateSubjectModal();
      showToast(`Subject ${data.code} created successfully!`, "success");
      await loadCourses();
      await selectCourse(data.course_id);
    } else {
      showToast(data.detail || "Failed to create subject", "error");
    }
  } catch (err) {
    showToast("Error creating subject", "error");
  }
}

function renderClassDirectory() {
  const container = document.getElementById("classmatesList");
  container.innerHTML = "";

  state.allUsers.forEach(u => {
    if (u.id === state.currentUser.id) return;
    const isTeacher = u.role === "teacher";
    
    const div = document.createElement("div");
    div.className = "flex items-center justify-between p-1.5 rounded-lg hover:bg-slate-50 transition group";
    div.innerHTML = `
      <div class="flex items-center gap-2">
        <img src="${u.avatar}" class="w-6 h-6 rounded-full object-cover">
        <div>
          <p class="text-[11px] font-bold text-slate-700 leading-none">${u.handle}</p>
          <span class="text-[9px] ${isTeacher ? 'text-indigo-600 font-bold' : 'text-slate-400'}">${isTeacher ? 'Faculty' : 'Student'}</span>
        </div>
      </div>
      <button onclick="startDMWith('${u.id}')" class="opacity-0 group-hover:opacity-100 text-slate-400 hover:text-indigo-600 p-1 transition" title="Message ${u.handle}">
        <i data-lucide="send" class="w-3.5 h-3.5"></i>
      </button>
    `;
    container.appendChild(div);
  });
  lucide.createIcons();
}

// --- Courses & Materials ---
async function loadCourses() {
  const res = await fetch("/api/courses");
  state.courses = await res.json();
  
  const select = document.getElementById("courseSelect");
  select.innerHTML = "";
  state.courses.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = `${c.code}: ${c.title}`;
    select.appendChild(opt);
  });

  if (state.courses.length > 0) {
    await selectCourse(state.courses[0].id);
  }
}

async function onCourseChange() {
  const select = document.getElementById("courseSelect");
  await selectCourse(select.value);
}

async function selectCourse(courseId, targetMaterialId = null) {
  const res = await fetch(`/api/courses/${courseId}`);
  state.currentCourse = await res.json();

  document.getElementById("courseCodeBadge").textContent = state.currentCourse.code;
  document.getElementById("courseTitleHeader").textContent = state.currentCourse.title;
  document.getElementById("courseInstructorHandle").querySelector("span").textContent = 
    `Instructor: ${state.currentCourse.instructor.name} (${state.currentCourse.instructor.handle})`;

  renderMaterialsList();
  if (state.currentCourse.materials.length > 0) {
    const matToSelect = (targetMaterialId && state.currentCourse.materials.some(m => m.id === targetMaterialId))
      ? targetMaterialId
      : state.currentCourse.materials[0].id;
    await selectMaterial(matToSelect);
  } else {
    state.currentMaterial = null;
    document.getElementById("activeMaterialTitle").textContent = "No Materials Added";
    document.getElementById("slideHeadline").textContent = "No materials available";
    document.getElementById("slideBody").innerHTML = `<p class="text-slate-400 text-sm py-12 text-center">Click <b>Upload Document</b> above to add lecture slides or reading materials.</p>`;
  }
}

function renderMaterialsList() {
  const container = document.getElementById("materialsList");
  container.innerHTML = "";

  state.currentCourse.materials.forEach(m => {
    const isSelected = state.currentMaterial && state.currentMaterial.id === m.id;
    const item = document.createElement("div");
    item.className = `group w-full flex items-center justify-between p-2 rounded-xl text-xs font-semibold transition cursor-pointer ${
      isSelected ? 'bg-indigo-50 text-indigo-700 shadow-xs' : 'text-slate-600 hover:bg-slate-50'
    }`;
    item.onclick = () => selectMaterial(m.id);

    const isPdf = m.file_url && m.file_url.toLowerCase().endsWith(".pdf");
    const iconName = isPdf ? "file-text" : m.type === "slides" ? "presentation" : "file-text";

    item.innerHTML = `
      <div class="flex items-center gap-2 truncate flex-1 min-w-0 pr-1">
        <i data-lucide="${iconName}" class="w-4 h-4 shrink-0 ${isSelected ? 'text-indigo-600' : 'text-slate-400'}"></i>
        <span class="truncate" title="${m.title}">${m.title}</span>
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        ${m.flag_count > 0 ? `<span class="px-1.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-100 text-rose-700 shrink-0 flex items-center gap-0.5"><i data-lucide="flag" class="w-2.5 h-2.5"></i>${m.flag_count}</span>` : ''}
        <button onclick="deleteMaterial('${m.id}', '${m.title.replace(/'/g, "\\'")}', event)" class="opacity-0 group-hover:opacity-100 p-1 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded-lg transition" title="Delete Material">
          <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
        </button>
      </div>
    `;
    container.appendChild(item);
  });
  lucide.createIcons();
}

async function deleteMaterial(materialId, title, e) {
  if (e) e.stopPropagation();
  if (!confirm(`Are you sure you want to delete "${title}"? This will permanently delete this document and all its flags.`)) {
    return;
  }
  try {
    const res = await fetch(`/api/materials/${materialId}`, { method: "DELETE" });
    if (res.ok) {
      showToast(`Deleted "${title}"`, "info");
      if (state.currentCourse) {
        state.currentCourse.materials = state.currentCourse.materials.filter(m => m.id !== materialId);
        renderMaterialsList();
        if (state.currentMaterial && state.currentMaterial.id === materialId) {
          if (state.currentCourse.materials.length > 0) {
            await selectMaterial(state.currentCourse.materials[0].id);
          } else {
            state.currentMaterial = null;
            document.getElementById("activeMaterialTitle").textContent = "No Materials";
            document.getElementById("slideHeadline").textContent = "No materials available in this subject";
            document.getElementById("slideBody").innerHTML = `<p class="text-slate-400 text-sm py-12 text-center">Click <b>Upload Document</b> above to add lecture slides or reading materials.</p>`;
          }
        }
      }
    } else {
      showToast("Failed to delete material", "error");
    }
  } catch (err) {
    showToast("Error deleting material", "error");
  }
}

async function selectMaterial(materialId) {
  await loadMaterialDetail(materialId);
}

async function loadMaterialDetail(materialId) {
  const res = await fetch(`/api/materials/${materialId}`);
  state.currentMaterial = await res.json();
  state.selectedTextForAI = "";

  document.getElementById("activeMaterialTitle").textContent = state.currentMaterial.title;
  document.getElementById("materialTypeBadge").textContent = state.currentMaterial.type;

  // Setup Direct File Viewer Controls if file_url exists
  const toggleGroup = document.getElementById("fileViewToggleGroup");
  const directIframe = document.getElementById("directDocIframe");
  const directLink = document.getElementById("directDocExternalLink");
  const directTitle = document.getElementById("directDocTitle");

  if (state.currentMaterial.file_url) {
    if (toggleGroup) toggleGroup.classList.remove("hidden");
    if (directIframe) directIframe.src = state.currentMaterial.file_url;
    if (directLink) directLink.href = state.currentMaterial.file_url;
    if (directTitle) directTitle.textContent = state.currentMaterial.title;
  } else {
    if (toggleGroup) toggleGroup.classList.add("hidden");
    state.viewMode = "interactive";
  }

  state.currentSlideIndex = 0;
  renderMaterialsList();
  setViewMode(state.viewMode || "interactive");
  renderFlagsSidebar();
  updateHeaderHeatmapCount();
}

function setViewMode(mode) {
  state.viewMode = mode;
  const slideCard = document.getElementById("slideCanvasCard");
  const directCard = document.getElementById("directFileViewerCard");
  const interactiveBtn = document.getElementById("viewInteractiveBtn");
  const directBtn = document.getElementById("viewDirectBtn");
  const slideControls = document.getElementById("slideControls");
  const pinModeBtn = document.getElementById("pinModeBtn");

  if (mode === "direct" && state.currentMaterial && state.currentMaterial.file_url) {
    if (slideCard) slideCard.classList.add("hidden");
    if (directCard) directCard.classList.remove("hidden");
    if (slideControls) slideControls.classList.add("hidden");
    if (pinModeBtn) pinModeBtn.classList.add("hidden");
    if (interactiveBtn) interactiveBtn.className = "px-2.5 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 flex items-center gap-1 transition";
    if (directBtn) directBtn.className = "px-2.5 py-1 text-xs font-bold rounded-md bg-white text-indigo-700 shadow-xs flex items-center gap-1 transition";
  } else {
    if (slideCard) slideCard.classList.remove("hidden");
    if (directCard) directCard.classList.add("hidden");
    if (slideControls) slideControls.classList.remove("hidden");
    if (pinModeBtn) pinModeBtn.classList.remove("hidden");
    if (interactiveBtn) interactiveBtn.className = "px-2.5 py-1 text-xs font-bold rounded-md bg-white text-indigo-700 shadow-xs flex items-center gap-1 transition";
    if (directBtn) directBtn.className = "px-2.5 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 flex items-center gap-1 transition";
    renderCurrentSlide();
  }
  if (typeof lucide !== "undefined") lucide.createIcons();
}

// --- Viewer Stage Controller (Slides & Reading Docs) ---
function renderViewerStage() {
  setViewMode(state.viewMode || "interactive");
}

function renderVideoStage() {
  const content = state.currentMaterial.content;
  const titleDisplay = document.getElementById("videoTitleDisplay");
  if (titleDisplay && state.currentMaterial) {
    titleDisplay.textContent = state.currentMaterial.title;
  }
  // Render timeline flag markers on video scrub bar
  renderVideoTimelineMarkers();
  renderFlags();
}

let isVideoPlaying = false;
let videoCurrentSec = 210; // 03:30
const videoTotalSec = 360; // 06:00

function toggleVideoPlay() {
  isVideoPlaying = !isVideoPlaying;
  showToast(isVideoPlaying ? "▶ Playing lecture recording..." : "⏸ Video paused", "info");
}

function seekVideo(e) {
  const bar = e.currentTarget;
  const rect = bar.getBoundingClientRect();
  const clickX = e.clientX - rect.left;
  const fraction = Math.max(0, Math.min(1, clickX / rect.width));
  videoCurrentSec = Math.round(fraction * videoTotalSec);
  updateVideoProgressUI();
}

function updateVideoProgressUI() {
  const mins = Math.floor(videoCurrentSec / 60);
  const secs = videoCurrentSec % 60;
  const timeStr = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  const timeEl = document.getElementById("videoCurrentTime");
  if (timeEl) timeEl.textContent = timeStr;
  const progBar = document.getElementById("videoProgressBar");
  if (progBar) progBar.style.width = `${(videoCurrentSec / videoTotalSec) * 100}%`;
}

function openFlagModalForVideo() {
  const mins = Math.floor(videoCurrentSec / 60);
  const secs = videoCurrentSec % 60;
  const timestampStr = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  state.pendingFlagCoords = { x: 50, y: 50 };
  state.pendingFlagTimestamp = videoCurrentSec;
  document.getElementById("flagModal").classList.remove("hidden");
  document.getElementById("flagLocationText").textContent = `Video Timestamp • ${timestampStr}`;
  const noteInput = document.getElementById("flagNoteInput");
  if (noteInput) noteInput.value = "";
}

function renderVideoTimelineMarkers() {
  const container = document.getElementById("videoTimelineMarkers");
  if (!container || !state.flags) return;
  container.innerHTML = "";
  state.flags.forEach(f => {
    if (f.material_id === state.currentMaterial.id) {
      const sec = parseInt(f.page_or_timestamp) || 0;
      const pct = Math.min(100, Math.max(0, (sec / videoTotalSec) * 100));
      const dot = document.createElement("div");
      dot.className = "absolute top-0 bottom-0 w-1.5 bg-rose-400 rounded-full cursor-pointer hover:bg-rose-300";
      dot.style.left = `${pct}%`;
      dot.title = `${f.title} (${sec}s)`;
      dot.onclick = (e) => {
        e.stopPropagation();
        videoCurrentSec = sec;
        updateVideoProgressUI();
        scrollToFlagInSidebar(f.id);
      };
      container.appendChild(dot);
    }
  });
}

function renderCurrentSlide() {
  const content = state.currentMaterial.content;
  if (!content || content.length === 0) return;

  const slide = content[state.currentSlideIndex];
  const slideNum = state.currentSlideIndex + 1;

  document.getElementById("slideBadgeNumber").textContent = `SLIDE ${String(slideNum).padStart(2, '0')}`;
  document.getElementById("slideIndicator").textContent = `${slideNum} / ${content.length}`;
  document.getElementById("slideHeadline").textContent = slide.title;
  const courseSub = document.getElementById("courseLectureSubtitle");
  if (courseSub && state.currentCourse) {
    courseSub.textContent = `${state.currentCourse.code} · ${state.currentCourse.title}`;
  }

  const bodyEl = document.getElementById("slideBody");
  // Render content with simple paragraphs and math formatting
  let rawContent = slide.content;

  // Highlight any text flagged on this slide
  const currentSlideNum = state.currentSlideIndex + 1;
  if (state.currentMaterial && state.currentMaterial.flags) {
    state.currentMaterial.flags.forEach(f => {
      if (f.page_or_timestamp === currentSlideNum && f.selected_snippet && f.selected_snippet.trim().length > 3) {
        const snippet = f.selected_snippet.trim();
        if (rawContent.includes(snippet)) {
          rawContent = rawContent.split(snippet).join(`<mark class="bg-amber-200/80 text-amber-950 px-1 py-0.5 rounded cursor-pointer border-b-2 border-amber-400 hover:bg-amber-300 transition" onclick="scrollToFlagInSidebar('${f.id}')" title="Flagged: ${f.note}">${snippet}</mark>`);
        }
      }
    });
  }

  const paragraphs = rawContent.split('\n\n').map(p => `<p class="leading-relaxed">${p.replace(/\n/g, '<br>')}</p>`).join('');
  bodyEl.innerHTML = paragraphs;

  // Re-run KaTeX auto-render on slide text
  if (window.renderMathInElement) {
    renderMathInElement(bodyEl, {
      delimiters: [
        {left: '$$', right: '$$', display: true},
        {left: '$', right: '$', display: false}
      ],
      throwOnError: false
    });
  }

  renderCanvasPins();
}

function prevSlide() {
  if (state.currentSlideIndex > 0) {
    state.currentSlideIndex--;
    state.selectedTextForAI = "";
    const menu = document.getElementById("selectionMenu");
    if (menu) menu.classList.add("hidden");
    renderCurrentSlide();
    renderFlagsSidebar();
  }
}

function nextSlide() {
  if (state.currentSlideIndex < state.currentMaterial.content.length - 1) {
    state.currentSlideIndex++;
    state.selectedTextForAI = "";
    const menu = document.getElementById("selectionMenu");
    if (menu) menu.classList.add("hidden");
    renderCurrentSlide();
    renderFlagsSidebar();
  }
}

// --- Coordinate Pin Flagging on Slide Canvas ---
function togglePinMode() {
  state.pinMode = !state.pinMode;
  const btn = document.getElementById("pinModeBtn");
  if (state.pinMode) {
    btn.className = "flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-bold transition border border-rose-300 bg-rose-50 text-rose-700 shadow-sm";
    btn.querySelector("span").textContent = "Click on slide to drop flag...";
    document.getElementById("slideCanvasCard").style.cursor = "crosshair";
  } else {
    btn.className = "flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition border border-slate-300 bg-white hover:bg-slate-50 text-slate-700";
    btn.querySelector("span").textContent = "Drop Pin to Flag";
    document.getElementById("slideCanvasCard").style.cursor = "default";
  }
}

function handleCanvasClick(e) {
  // If user is just selecting text, don't drop a pin
  const sel = window.getSelection();
  if (sel && sel.toString().trim().length > 0) return;

  const card = document.getElementById("slideCanvasCard");
  const rect = card.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100;
  const y = ((e.clientY - rect.top) / rect.height) * 100;

  if (state.pinMode) {
    openFlagModalAt(x, y);
    togglePinMode();
  }
}

function renderCanvasPins() {
  const overlay = document.getElementById("canvasPinsOverlay");
  overlay.innerHTML = "";

  if (!state.currentMaterial || !state.currentMaterial.flags) return;
  const currentSlideNum = state.currentSlideIndex + 1;

  // Deduplicate flags by ID so pins never duplicate!
  const seenFlagIds = new Set();
  const flagsOnThisSlide = [];
  for (const f of state.currentMaterial.flags) {
    if (f.page_or_timestamp === currentSlideNum && !seenFlagIds.has(f.id)) {
      seenFlagIds.add(f.id);
      flagsOnThisSlide.push(f);
    }
  }

  flagsOnThisSlide.forEach((f, idx) => {
    const pin = document.createElement("div");
    pin.className = `pin-flag ${f.flag_type} pointer-events-auto`;
    pin.style.left = `${f.x_coord}%`;
    pin.style.top = `${f.y_coord}%`;
    pin.title = `${f.user_handle}: ${f.note}`;
    pin.onclick = (e) => {
      e.stopPropagation();
      scrollToFlagInSidebar(f.id);
    };

    pin.innerHTML = `
      <div class="relative flex flex-col items-center">
        <div class="px-1.5 py-0.5 rounded-full text-[10px] font-bold text-white shadow-md flex items-center gap-0.5 ${
          f.flag_type === 'confused' ? 'bg-rose-600' : f.flag_type === 'needs_example' ? 'bg-amber-500' : 'bg-indigo-600'
        }">
          <i data-lucide="flag" class="w-2.5 h-2.5"></i>
          <span>#${idx + 1}</span>
        </div>
        <div class="w-1.5 h-2 bg-slate-800 -mt-0.5 rounded-b"></div>
      </div>
    `;
    overlay.appendChild(pin);
  });
  lucide.createIcons();
}

// --- Text Selection & Floating Tooltip Listener ---
function initTextSelectionListener() {
  const menu = document.getElementById("selectionMenu");

  document.addEventListener("mouseup", (e) => {
    if (menu && menu.contains(e.target)) return;

    setTimeout(() => {
      const sel = window.getSelection();
      const text = sel ? sel.toString().trim() : "";
      
      const viewer = document.getElementById("viewerContainer");
      const isInsideViewer = viewer && (viewer.contains(sel.anchorNode) || viewer.contains(sel.focusNode));

      if (text.length >= 2 && isInsideViewer) {
        state.selectedTextForAI = text;
        const oRange = sel.getRangeAt(0);
        const oRect = oRange.getBoundingClientRect();

        // Position fixed floating menu directly above user selection
        const leftPos = Math.max(120, Math.min(window.innerWidth - 120, oRect.left + (oRect.width / 2)));
        const topPos = Math.max(65, oRect.top - 8);

        menu.style.left = `${leftPos}px`;
        menu.style.top = `${topPos}px`;
        menu.classList.remove("hidden");
        if (typeof lucide !== "undefined") lucide.createIcons();
      } else {
        if (menu && !menu.contains(e.target)) {
          menu.classList.add("hidden");
        }
      }
    }, 60);
  });
}

// --- Inline AI Assistant Actions ---
function triggerAIFromSelection(promptType) {
  const selMenu = document.getElementById("selectionMenu");
  if (selMenu) selMenu.classList.add("hidden");
  openAIModal(state.selectedTextForAI, promptType);
}

function openAIModal(selectedText, promptType = "explain") {
  const selMenu = document.getElementById("selectionMenu");
  if (selMenu) selMenu.classList.add("hidden");

  // If no text provided, grab current slide's topic & content
  if (!selectedText || selectedText.trim().length === 0) {
    if (state.currentMaterial && state.currentMaterial.content && state.currentMaterial.content[state.currentSlideIndex]) {
      const curSlide = state.currentMaterial.content[state.currentSlideIndex];
      selectedText = `${curSlide.title}\n\n${curSlide.content}`;
    } else if (state.currentMaterial) {
      selectedText = state.currentMaterial.title;
    } else {
      selectedText = "Lecture Module Overview";
    }
  }

  state.selectedTextForAI = selectedText.trim();
  const modal = document.getElementById("aiModal");
  if (modal) modal.classList.remove("hidden");
  
  const textDisplay = document.getElementById("aiModalSelectedText");
  if (textDisplay) {
    const preview = state.selectedTextForAI.length > 120 
      ? state.selectedTextForAI.slice(0, 120) + "..." 
      : state.selectedTextForAI;
    textDisplay.textContent = `"${preview}"`;
  }

  const questionInput = document.getElementById("aiCustomQuestionInput");
  if (questionInput) questionInput.value = "";

  fetchAIExplanation(promptType);
}

function openAIModalForCurrentSlide() {
  let contextText = "";
  if (state.currentMaterial && state.currentMaterial.content && state.currentMaterial.content[state.currentSlideIndex]) {
    const curSlide = state.currentMaterial.content[state.currentSlideIndex];
    contextText = `${curSlide.title}\n\n${curSlide.content}`;
  } else if (state.currentMaterial) {
    contextText = state.currentMaterial.title;
  } else {
    contextText = "Lecture Module Overview";
  }
  state.selectedTextForAI = contextText;
  openAIModal(contextText, "explain");
}

function handleAIQuestionKeydown(e) {
  if (e.key === "Enter") {
    e.preventDefault();
    submitAICustomQuestion();
  }
}

async function submitAICustomQuestion() {
  const input = document.getElementById("aiCustomQuestionInput");
  if (!input) return;
  const question = input.value.trim();
  if (!question) {
    showToast("Please type a question for the AI assistant", "info");
    return;
  }
  fetchAIExplanation("custom", question);
}

function closeAIModal() {
  const modal = document.getElementById("aiModal");
  if (modal) modal.classList.add("hidden");
}

async function fetchAIExplanation(promptType, customQuery = "") {
  // Update Tab Styling
  const tabs = ["explain", "simplify", "example", "quiz"];
  tabs.forEach(t => {
    const tabEl = document.getElementById(`aiTab${t.charAt(0).toUpperCase() + t.slice(1)}`);
    if (tabEl) {
      if (t === promptType && !customQuery) {
        tabEl.className = "pb-2.5 border-b-2 border-indigo-600 text-indigo-600 font-bold flex items-center gap-1";
      } else {
        tabEl.className = "pb-2.5 border-b-2 border-transparent text-slate-500 hover:text-slate-800 flex items-center gap-1";
      }
    }
  });

  const contentEl = document.getElementById("aiModalContent");
  contentEl.innerHTML = `
    <div class="flex flex-col items-center justify-center py-12 text-slate-400 gap-2">
      <div class="w-6 h-6 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
      <span class="text-xs font-medium">${customQuery ? 'Synthesizing tailored answer...' : `Generating in-context ${promptType}...`}</span>
    </div>
  `;

  try {
    const res = await fetch("/api/ai/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        selected_text: state.selectedTextForAI,
        prompt_type: promptType,
        material_id: state.currentMaterial ? state.currentMaterial.id : null,
        context_topic: state.currentCourse ? state.currentCourse.title : "Design Thinking & Innovation",
        custom_query: customQuery
      })
    });
    const data = await res.json();
    const result = data.result;

    contentEl.innerHTML = marked.parse(result.content);
    document.getElementById("aiKeyTakeaway").textContent = `💡 ${result.key_takeaway || 'Inline AI assistance'}`;

    if (window.renderMathInElement) {
      renderMathInElement(contentEl, {
        delimiters: [
          {left: '$$', right: '$$', display: true},
          {left: '$', right: '$', display: false}
        ],
        throwOnError: false
      });
    }
    if (typeof lucide !== "undefined") lucide.createIcons();
  } catch (err) {
    contentEl.innerHTML = `<p class="text-xs text-rose-600">Failed to generate AI explanation. Please try again.</p>`;
  }
}

function shareAIToFlagDiscussion() {
  closeAIModal();
  openFlagModalAt(50, 50, `AI Insight for: "${state.selectedTextForAI.slice(0, 40)}..."`);
}

// --- Flags Sidebar & Threaded Discussion ---
function renderFlagsSidebar() {
  const container = document.getElementById("flagsContainer");
  container.innerHTML = "";

  if (!state.currentMaterial || !state.currentMaterial.flags) return;
  const currentSlideNum = state.currentSlideIndex + 1;
  const isVideo = state.currentMaterial.type === "video";

  // Filter flags for current slide or all for video, deduplicated by ID
  const seenFlagIds = new Set();
  const relevantFlags = [];
  const rawFlags = isVideo 
    ? state.currentMaterial.flags 
    : state.currentMaterial.flags.filter(f => f.page_or_timestamp === currentSlideNum);

  for (const f of rawFlags) {
    if (!seenFlagIds.has(f.id)) {
      seenFlagIds.add(f.id);
      relevantFlags.push(f);
    }
  }

  document.getElementById("activeSlideFlagCount").textContent = `${relevantFlags.length} Flag${relevantFlags.length === 1 ? '' : 's'}`;
  document.getElementById("flagsHeaderSubtitle").textContent = isVideo ? "Flags across video" : `Flags on Slide ${currentSlideNum}`;

  if (relevantFlags.length === 0) {
    container.innerHTML = `
      <div class="text-center py-10 px-4 text-slate-400">
        <i data-lucide="check-circle-2" class="w-8 h-8 mx-auto mb-2 text-slate-300"></i>
        <p class="text-xs font-bold text-slate-600">No flags on this slide</p>
        <p class="text-[11px] text-slate-400 mt-1">If something is confusing, click anywhere on the slide to flag it for the instructor.</p>
      </div>
    `;
    lucide.createIcons();
    return;
  }

  relevantFlags.forEach(f => {
    const card = document.createElement("div");
    card.id = `flagCard_${f.id}`;
    card.className = "p-3.5 bg-slate-50 hover:bg-slate-100/70 rounded-xl border border-slate-200 transition space-y-2.5";

    const isResolved = f.status === "resolved" || f.status === "addressed_in_class" || f.status === "resolved_by_student";
    const isTeacher = state.currentUser.role === "teacher";
    const isAuthor = f.user_id === state.currentUser.id;

    card.innerHTML = `
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <img src="${f.user_avatar}" class="w-6 h-6 rounded-full object-cover">
          <div>
            <span class="text-xs font-bold text-slate-800 leading-tight">${f.user_handle}</span>
            <span class="text-[10px] text-slate-400 ml-1">• ${isVideo ? `${f.page_or_timestamp}s` : `Slide ${f.page_or_timestamp}`}</span>
          </div>
        </div>
        <span class="text-[10px] font-bold px-2 py-0.5 rounded-full ${
          f.status === 'resolved_by_student' ? 'bg-emerald-100 text-emerald-800' :
          f.status === 'addressed_in_class' ? 'bg-blue-100 text-blue-800' : 'bg-rose-100 text-rose-700'
        }">${
          f.status === 'resolved_by_student' ? '🎉 Understood!' :
          f.status === 'addressed_in_class' ? '✓ Addressed in Class' : f.flag_type
        }</span>
      </div>

      <!-- Flagged Text Snippet Highlight in Sidebar -->
      ${f.selected_snippet ? `
        <div class="p-2 bg-amber-50/90 border border-amber-200/80 rounded-lg text-[11px] text-amber-950 flex items-start gap-1.5 font-medium">
          <i data-lucide="highlighter" class="w-3.5 h-3.5 text-amber-600 shrink-0 mt-0.5"></i>
          <span class="italic line-clamp-2">"${f.selected_snippet}"</span>
        </div>
      ` : ''}

      <p class="text-xs text-slate-700 leading-relaxed font-medium">${f.note}</p>

      <!-- Voice Note Player (if attached) -->
      ${f.voice_note_url ? `
        <div class="flex items-center justify-between p-2 bg-indigo-50/80 border border-indigo-150 rounded-xl text-indigo-800 text-[11px] font-semibold">
          <div class="flex items-center gap-2">
            <button type="button" onclick="playVoiceAudio('${f.id}')" id="voicePlayBtn_${f.id}" class="w-6 h-6 rounded-full bg-indigo-600 hover:bg-indigo-700 text-white flex items-center justify-center transition shadow-xs">
              <i data-lucide="play" class="w-3 h-3 ml-0.5"></i>
            </button>
            <span>Voice Question (0:08)</span>
          </div>
          <div class="flex items-center gap-1 opacity-70">
            <span class="w-1 h-2.5 bg-indigo-500 rounded-full animate-pulse"></span>
            <span class="w-1 h-4 bg-indigo-700 rounded-full"></span>
            <span class="w-1 h-2 bg-indigo-400 rounded-full"></span>
            <span class="w-1 h-3.5 bg-indigo-600 rounded-full"></span>
          </div>
        </div>
      ` : ''}

      <!-- Resolution & Teacher Actions -->
      <div class="flex items-center justify-between pt-1 border-t border-slate-200/60">
        <div class="flex items-center gap-1.5">
          ${!isTeacher && !isResolved ? `
            <button onclick="resolveFlagByStudent('${f.id}')" class="text-[10px] font-bold px-2 py-1 bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 rounded-lg transition flex items-center gap-1 shadow-2xs">
              <i data-lucide="check-circle" class="w-3 h-3 text-emerald-600"></i>
              <span>I Understand Now!</span>
            </button>
          ` : ''}
          ${isTeacher ? `
            <button onclick="updateFlagStatus('${f.id}', 'addressed_in_class')" class="text-[10px] font-bold px-2 py-1 bg-blue-50 text-blue-700 hover:bg-blue-100 rounded-lg transition">
              ✓ In Lecture
            </button>
            <button onclick="updateFlagStatus('${f.id}', 'resolved')" class="text-[10px] font-bold px-2 py-1 bg-slate-200 text-slate-700 hover:bg-slate-300 rounded-lg transition">
              Resolve
            </button>
          ` : ''}
        </div>
        <div class="flex items-center gap-1">
          ${f.is_anonymous ? '<span class="text-[9px] font-bold text-slate-400 flex items-center gap-0.5"><i data-lucide="shield" class="w-3 h-3 text-indigo-400"></i> Anon</span>' : ''}
          <button onclick="deleteFlag('${f.id}')" class="text-slate-400 hover:text-rose-600 p-1 rounded-md hover:bg-rose-50 transition" title="Delete / Remove this flag">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
          </button>
        </div>
      </div>

      <!-- Comments Thread -->
      <div class="space-y-1.5 pt-1 border-t border-slate-200/60">
        ${f.comments.map(c => `
          <div class="text-[11px] bg-white p-2 rounded-lg border border-slate-150 flex items-start gap-1.5">
            <span class="font-bold ${c.user_role === 'teacher' ? 'text-indigo-600' : 'text-slate-800'} shrink-0">${c.user_handle}:</span>
            <span class="text-slate-600">${c.content}</span>
          </div>
        `).join('')}
      </div>

      <!-- Add Reply Input -->
      <form onsubmit="submitFlagComment(event, '${f.id}')" class="flex items-center gap-1.5 pt-1">
        <input type="text" placeholder="Reply to flag..." required class="flex-1 text-[11px] bg-white border border-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500">
        <button type="submit" class="p-1.5 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 text-xs font-bold transition">
          <i data-lucide="corner-down-left" class="w-3.5 h-3.5"></i>
        </button>
      </form>
    `;
    container.appendChild(card);
  });
  lucide.createIcons();
}

function scrollToFlagInSidebar(flagId) {
  const card = document.getElementById(`flagCard_${flagId}`);
  if (card) {
    card.scrollIntoView({ behavior: 'smooth', block: 'center' });
    card.classList.add("ring-2", "ring-indigo-500");
    setTimeout(() => card.classList.remove("ring-2", "ring-indigo-500"), 2000);
  }
}

// --- Create Flag Modal Flow ---
function openFlagModalAt(x, y, initialNote = "", selectedSnippet = null) {
  state.pendingFlagCoords = { x, y };
  state.pendingFlagSnippet = selectedSnippet;
  document.getElementById("flagModal").classList.remove("hidden");
  document.getElementById("flagLocationText").textContent = `Slide ${state.currentSlideIndex + 1} • Position: ${Math.round(x)}%, ${Math.round(y)}%`;
  
  const snippetBox = document.getElementById("flagSnippetPreviewContainer");
  const snippetText = document.getElementById("flagSnippetPreviewText");
  if (selectedSnippet && snippetBox && snippetText) {
    snippetBox.classList.remove("hidden");
    snippetText.textContent = `"${selectedSnippet}"`;
  } else if (snippetBox) {
    snippetBox.classList.add("hidden");
  }

  const noteInput = document.getElementById("flagNoteInput");
  noteInput.value = initialNote;
  clearVoiceRecording();
  document.getElementById("flagAnonymousToggle").checked = false;
  noteInput.focus();
  if (typeof lucide !== "undefined") lucide.createIcons();
}

function openFlagModalFromSelection() {
  document.getElementById("selectionMenu").classList.add("hidden");
  const snippet = state.selectedTextForAI ? state.selectedTextForAI.trim() : null;
  openFlagModalAt(50, 50, `Question regarding this section:`, snippet);
}

function closeFlagModal() {
  clearVoiceRecording();
  document.getElementById("flagModal").classList.add("hidden");
}

function toggleVoiceRecording() {
  const icon = document.getElementById("voiceRecIcon");
  const status = document.getElementById("voiceRecStatus");
  const btnLabel = document.getElementById("voiceRecBtnLabel");
  const preview = document.getElementById("voicePreviewArea");

  if (!state.isRecordingVoice) {
    state.isRecordingVoice = true;
    state.voiceSeconds = 0;
    icon.className = "w-7 h-7 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center animate-pulse";
    status.textContent = "Recording your voice... (Speak now)";
    btnLabel.textContent = "Stop (0:00)";
    
    state.voiceTimer = setInterval(() => {
      state.voiceSeconds++;
      const secStr = String(state.voiceSeconds).padStart(2, '0');
      btnLabel.textContent = `Stop (0:${secStr})`;
      if (state.voiceSeconds >= 15) {
        toggleVoiceRecording();
      }
    }, 1000);
  } else {
    state.isRecordingVoice = false;
    clearInterval(state.voiceTimer);
    icon.className = "w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center";
    status.textContent = `Recorded (${state.voiceSeconds}s audio attached)`;
    btnLabel.textContent = "Re-Record";
    state.recordedVoiceUrl = `simulated_voice_note_${Date.now()}.wav`;
    preview.classList.remove("hidden");
    preview.querySelector("span span").textContent = `Audio Attached (0:${String(state.voiceSeconds).padStart(2, '0')})`;
  }
  lucide.createIcons();
}

function clearVoiceRecording() {
  state.isRecordingVoice = false;
  state.recordedVoiceUrl = null;
  if (state.voiceTimer) clearInterval(state.voiceTimer);
  const icon = document.getElementById("voiceRecIcon");
  const status = document.getElementById("voiceRecStatus");
  const btnLabel = document.getElementById("voiceRecBtnLabel");
  const preview = document.getElementById("voicePreviewArea");

  if (icon) icon.className = "w-7 h-7 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center";
  if (status) status.textContent = "Attach audio question for quick speaking";
  if (btnLabel) btnLabel.textContent = "Record Audio";
  if (preview) preview.classList.add("hidden");
}

function playVoiceAudio(flagId) {
  const btn = document.getElementById(`voicePlayBtn_${flagId}`);
  if (btn) {
    btn.innerHTML = `<i data-lucide="volume-2" class="w-3 h-3 text-emerald-300"></i>`;
    lucide.createIcons();
    setTimeout(() => {
      btn.innerHTML = `<i data-lucide="play" class="w-3 h-3 ml-0.5"></i>`;
      lucide.createIcons();
    }, 2500);
  }
}

async function resolveFlagByStudent(flagId) {
  await fetch(`/api/flags/${flagId}/resolve_student`, { method: "POST" });
  const flag = state.currentMaterial.flags.find(f => f.id === flagId);
  if (flag) {
    flag.status = "resolved_by_student";
    renderFlagsSidebar();
    updateHeaderHeatmapCount();
  }
}

async function deleteFlag(flagId) {
  if (!confirm("Are you sure you want to remove this flag?")) return;
  try {
    const res = await fetch(`/api/flags/${flagId}`, { method: "DELETE" });
    if (res.ok) {
      if (state.currentMaterial && state.currentMaterial.flags) {
        state.currentMaterial.flags = state.currentMaterial.flags.filter(f => f.id !== flagId);
        renderCurrentSlide();
        renderCanvasPins();
        renderFlagsSidebar();
        updateHeaderHeatmapCount();
      }
      showToast("Flag removed successfully", "info");
    } else {
      showToast("Could not remove flag", "error");
    }
  } catch (err) {
    showToast("Error deleting flag", "error");
  }
}

async function submitNewFlag(e) {
  e.preventDefault();
  const form = e.target;
  const flagType = form.flag_type.value;
  const note = document.getElementById("flagNoteInput").value;
  const isAnonymous = document.getElementById("flagAnonymousToggle").checked ? 1 : 0;

  const submitBtn = form.querySelector('button[type="submit"]');
  const originalText = submitBtn ? submitBtn.innerText : "Post Flag";
  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerText = "Posting...";
  }

  const payload = {
    material_id: state.currentMaterial.id,
    page_or_timestamp: state.currentSlideIndex + 1,
    x_coord: state.pendingFlagCoords.x,
    y_coord: state.pendingFlagCoords.y,
    flag_type: flagType,
    note: note,
    is_anonymous: isAnonymous,
    voice_note_url: state.recordedVoiceUrl,
    selected_snippet: state.pendingFlagSnippet || null
  };

  try {
    const res = await fetch("/api/flags", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const createdFlag = await res.json();
    closeFlagModal();
    
    if (state.currentMaterial && state.currentMaterial.flags) {
      if (!state.currentMaterial.flags.some(f => f.id === createdFlag.id)) {
        state.currentMaterial.flags.unshift(createdFlag);
        renderCanvasPins();
        renderFlagsSidebar();
        updateHeaderHeatmapCount();
      }
    }
  } catch (err) {
    console.error("Flag error:", err);
    showToast("Error creating flag", "error");
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerText = originalText;
    }
  }
}

// --- Upload / Create Material Deck Flow ---
function openUploadMaterialModal() {
  document.getElementById("uploadMaterialModal").classList.remove("hidden");
  document.getElementById("uploadDeckTitle").focus();
}

function closeUploadMaterialModal() {
  document.getElementById("uploadMaterialModal").classList.add("hidden");
}

async function handleUploadMaterial(e) {
  e.preventDefault();
  const title = document.getElementById("uploadDeckTitle").value.trim();
  const type = document.getElementById("uploadDeckType").value;
  const content = document.getElementById("uploadDeckContent").value.trim();

  if (!title) return;

  const res = await fetch("/api/materials/upload", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      course_id: state.currentCourse.id,
      title: title,
      type: type,
      slides_text: content || null
    })
  });

  const createdMat = await res.json();
  closeUploadMaterialModal();

  // Reload current course to show new deck
  await selectCourse(state.currentCourse.id);
  await selectMaterial(createdMat.material_id);
}

async function submitFlagComment(e, flagId) {
  e.preventDefault();
  const input = e.target.querySelector("input");
  const content = input.value.trim();
  if (!content) return;

  const res = await fetch(`/api/flags/${flagId}/comments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ flag_id: flagId, content: content })
  });
  const newComment = await res.json();
  input.value = "";

  // Append locally
  const flag = state.currentMaterial.flags.find(f => f.id === flagId);
  if (flag) {
    flag.comments.push(newComment);
    renderFlagsSidebar();
  }
}

async function updateFlagStatus(flagId, newStatus) {
  await fetch(`/api/flags/${flagId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newStatus })
  });
  const flag = state.currentMaterial.flags.find(f => f.id === flagId);
  if (flag) {
    flag.status = newStatus;
    renderFlagsSidebar();
  }
}

// --- Instagram-Style Direct Messaging (Zero Phone Numbers!) ---
function toggleDMDrawer() {
  const drawer = document.getElementById("dmDrawer");
  const backdrop = document.getElementById("dmDrawerBackdrop");

  if (drawer.classList.contains("closed")) {
    drawer.classList.remove("closed");
    backdrop.classList.remove("hidden");
    loadDMConversations();
  } else {
    drawer.classList.add("closed");
    backdrop.classList.add("hidden");
  }
}

async function loadDMConversations() {
  const res = await fetch("/api/dms/conversations");
  const conversations = await res.json();

  const container = document.getElementById("dmConversationsList");
  container.innerHTML = "";

  if (conversations.length === 0) {
    container.innerHTML = `
      <div class="text-center py-16 px-4 text-slate-400">
        <i data-lucide="message-square" class="w-8 h-8 mx-auto mb-2 text-slate-300"></i>
        <p class="text-xs font-bold text-slate-600">No active message threads</p>
        <p class="text-[11px] text-slate-400 mt-1">Start a private chat with any student or professor directly from the Class Directory.</p>
      </div>
    `;
    lucide.createIcons();
    return;
  }

  conversations.forEach(c => {
    const item = document.createElement("div");
    item.onclick = () => openDMChat(c.peer);
    item.className = "p-3 hover:bg-slate-50 cursor-pointer flex items-center justify-between transition";

    item.innerHTML = `
      <div class="flex items-center gap-3">
        <img src="${c.peer.avatar}" class="w-10 h-10 rounded-full object-cover">
        <div>
          <p class="text-xs font-bold text-slate-800">${c.peer.name}</p>
          <p class="text-[11px] text-indigo-600 font-semibold">${c.peer.handle}</p>
          <p class="text-[11px] text-slate-400 truncate max-w-[180px] mt-0.5">${c.last_message ? c.last_message.content : 'Started chat'}</p>
        </div>
      </div>
      ${c.unread_count > 0 ? `<span class="w-5 h-5 rounded-full bg-indigo-600 text-white text-[10px] font-bold flex items-center justify-center">${c.unread_count}</span>` : ''}
    `;
    container.appendChild(item);
  });
  lucide.createIcons();
}

function startDMWith(userId) {
  const user = state.allUsers.find(u => u.id === userId);
  if (!user) return;
  toggleDMDrawer();
  openDMChat(user);
}

async function openDMChat(peerUser) {
  state.activeDMRecipient = peerUser;
  document.getElementById("dmConversationsList").classList.add("hidden");
  document.getElementById("dmChatView").classList.remove("hidden");

  document.getElementById("chatPeerAvatar").src = peerUser.avatar;
  document.getElementById("chatPeerName").textContent = peerUser.name;
  document.getElementById("chatPeerHandle").textContent = peerUser.handle;
  document.getElementById("chatPeerRole").textContent = peerUser.role === "teacher" ? "Faculty" : "Student";

  await loadDMMessages(peerUser.id);
}

function backToDMList() {
  state.activeDMRecipient = null;
  document.getElementById("dmChatView").classList.add("hidden");
  document.getElementById("dmConversationsList").classList.remove("hidden");
  loadDMConversations();
}

async function loadDMMessages(peerId) {
  const res = await fetch(`/api/dms/${peerId}`);
  const messages = await res.json();

  const stream = document.getElementById("dmMessagesStream");
  stream.innerHTML = "";

  messages.forEach(m => {
    const isMe = m.sender_id === state.currentUser.id;
    const div = document.createElement("div");
    div.className = `flex ${isMe ? 'justify-end' : 'justify-start'}`;

    div.innerHTML = `
      <div class="max-w-[75%] rounded-2xl px-3.5 py-2 text-xs shadow-xs ${
        isMe ? 'bg-indigo-600 text-white rounded-br-xs' : 'bg-white text-slate-800 border border-slate-200 rounded-bl-xs'
      }">
        <p class="leading-relaxed">${m.content}</p>
        <span class="text-[9px] block text-right mt-1 opacity-70">${new Date(m.created_at).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
      </div>
    `;
    stream.appendChild(div);
  });
  stream.scrollTop = stream.scrollHeight;
}

async function handleSendDM(e) {
  e.preventDefault();
  const input = document.getElementById("dmInput");
  const content = input.value.trim();
  if (!content || !state.activeDMRecipient) return;

  const payload = {
    receiver_id: state.activeDMRecipient.id,
    content: content,
    course_id: state.currentCourse ? state.currentCourse.id : null,
    flag_ref_id: state.pendingFlagAttachment
  };

  input.value = "";
  removeDMAttachment();

  const res = await fetch("/api/dms", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const sentMsg = await res.json();
  
  // Render immediately in chat stream
  const stream = document.getElementById("dmMessagesStream");
  const div = document.createElement("div");
  div.className = "flex justify-end";
  div.innerHTML = `
    <div class="max-w-[75%] rounded-2xl px-3.5 py-2 text-xs shadow-xs bg-indigo-600 text-white rounded-br-xs">
      <p class="leading-relaxed">${sentMsg.content}</p>
      <span class="text-[9px] block text-right mt-1 opacity-70">Just now</span>
    </div>
  `;
  stream.appendChild(div);
  stream.scrollTop = stream.scrollHeight;
}

function removeDMAttachment() {
  state.pendingFlagAttachment = null;
  document.getElementById("dmFlagAttachmentPreview").classList.add("hidden");
}

// --- Teacher Confusion Heatmap Modal ---
async function openHeatmapModal() {
  if (!state.currentCourse) return;
  document.getElementById("heatmapModal").classList.remove("hidden");

  const res = await fetch(`/api/teacher/heatmap/${state.currentCourse.id}`);
  const data = await res.json();

  // Metrics Row
  const metricsRow = document.getElementById("heatmapMetricsRow");
  metricsRow.innerHTML = `
    <div class="p-3 bg-slate-50 rounded-xl border border-slate-200">
      <span class="text-[10px] font-bold uppercase text-slate-400">Total Flags</span>
      <p class="text-xl font-extrabold text-slate-800">${data.total_flags}</p>
    </div>
    <div class="p-3 bg-rose-50 rounded-xl border border-rose-100">
      <span class="text-[10px] font-bold uppercase text-rose-500">Confused</span>
      <p class="text-xl font-extrabold text-rose-700">${data.flag_type_breakdown.confused || 0}</p>
    </div>
    <div class="p-3 bg-amber-50 rounded-xl border border-amber-100">
      <span class="text-[10px] font-bold uppercase text-amber-500">Need Example</span>
      <p class="text-xl font-extrabold text-amber-700">${data.flag_type_breakdown.needs_example || 0}</p>
    </div>
    <div class="p-3 bg-purple-50 rounded-xl border border-purple-100">
      <span class="text-[10px] font-bold uppercase text-purple-500">Fast Pace</span>
      <p class="text-xl font-extrabold text-purple-700">${data.flag_type_breakdown.fast_pace || 0}</p>
    </div>
  `;

  // Bars per slide
  const barsContainer = document.getElementById("heatmapBarsContainer");
  barsContainer.innerHTML = "";

  data.heatmap.forEach(h => {
    const percentage = Math.min(100, h.count * 35);
    const div = document.createElement("div");
    div.className = "p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-1.5";
    div.innerHTML = `
      <div class="flex items-center justify-between text-xs">
        <span class="font-bold text-slate-800">${h.material_title} (Slide/Minute ${h.unit})</span>
        <span class="font-bold text-rose-600">${h.count} students flagged</span>
      </div>
      <div class="w-full bg-slate-200 h-2 rounded-full overflow-hidden">
        <div class="bg-rose-500 h-full rounded-full" style="width: ${percentage}%"></div>
      </div>
      <p class="text-[10px] text-slate-400 truncate">Recent: ${h.notes.join(" • ")}</p>
    `;
    barsContainer.appendChild(div);
  });
}

function closeHeatmapModal() {
  document.getElementById("heatmapModal").classList.add("hidden");
}

function updateHeaderHeatmapCount() {
  if (state.currentMaterial && state.currentMaterial.flags) {
    document.getElementById("headerFlagCount").textContent = state.currentMaterial.flags.length;
  }
}

// --- WebSocket Event Handlers ---
function handleIncomingFlag(flag) {
  if (state.currentMaterial && state.currentMaterial.id === flag.material_id) {
    if (!state.currentMaterial.flags) state.currentMaterial.flags = [];
    if (!state.currentMaterial.flags.some(f => f.id === flag.id)) {
      state.currentMaterial.flags.unshift(flag);
      renderCanvasPins();
      renderFlagsSidebar();
      updateHeaderHeatmapCount();
    }
  }
}

function handleIncomingComment(comment) {
  if (state.currentMaterial && state.currentMaterial.flags) {
    const flag = state.currentMaterial.flags.find(f => f.id === comment.flag_id);
    if (flag) {
      flag.comments.push(comment);
      renderFlagsSidebar();
    }
  }
}

function handleIncomingDM(msg) {
  if (state.activeDMRecipient && (msg.sender_id === state.activeDMRecipient.id || msg.receiver_id === state.activeDMRecipient.id)) {
    loadDMMessages(state.activeDMRecipient.id);
  } else {
    document.getElementById("dmUnreadBadge").classList.remove("hidden");
  }
}

function handleFlagStatusUpdate(flagId, status) {
  if (state.currentMaterial && state.currentMaterial.flags) {
    const flag = state.currentMaterial.flags.find(f => f.id === flagId);
    if (flag) {
      flag.status = status;
      renderFlagsSidebar();
    }
  }
}
