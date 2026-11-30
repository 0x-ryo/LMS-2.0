// LMS 2.0 - Core Frontend Application Controller

let state = {
  currentUser: null,
  allUsers: [],
  courses: [],
  currentCourse: null,
  currentMaterial: null,
  currentSlideIndex: 0,
  pinMode: false,
  selectedTextForAI: "",
  activeDMRecipient: null,
  pendingFlagCoords: { x: 50, y: 50 },
  pendingFlagAttachment: null,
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
  state.currentUser = await res.json();
  renderUserHeader();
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
  document.getElementById("currentAvatar").src = u.avatar;
  document.getElementById("currentName").textContent = u.name;
  document.getElementById("currentHandle").textContent = `${u.handle} (${u.role})`;

  const studentBtn = document.getElementById("switchStudentBtn");
  const teacherBtn = document.getElementById("switchTeacherBtn");

  if (u.role === "student") {
    studentBtn.className = "px-2.5 py-1 rounded-lg bg-white text-indigo-700 shadow-xs font-bold";
    teacherBtn.className = "px-2.5 py-1 rounded-lg text-slate-500 hover:text-slate-800 font-medium";
  } else {
    teacherBtn.className = "px-2.5 py-1 rounded-lg bg-white text-indigo-700 shadow-xs font-bold";
    studentBtn.className = "px-2.5 py-1 rounded-lg text-slate-500 hover:text-slate-800 font-medium";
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

async function selectCourse(courseId) {
  const res = await fetch(`/api/courses/${courseId}`);
  state.currentCourse = await res.json();

  document.getElementById("courseCodeBadge").textContent = state.currentCourse.code;
  document.getElementById("courseTitleHeader").textContent = state.currentCourse.title;
  document.getElementById("courseInstructorHandle").querySelector("span").textContent = 
    `Instructor: ${state.currentCourse.instructor.name} (${state.currentCourse.instructor.handle})`;

  renderMaterialsList();
  if (state.currentCourse.materials.length > 0) {
    await selectMaterial(state.currentCourse.materials[0].id);
  }
}

function renderMaterialsList() {
  const container = document.getElementById("materialsList");
  container.innerHTML = "";

  state.currentCourse.materials.forEach(m => {
    const isSelected = state.currentMaterial && state.currentMaterial.id === m.id;
    const btn = document.createElement("button");
    btn.onclick = () => selectMaterial(m.id);
    btn.className = `w-full text-left p-2.5 rounded-xl text-xs font-semibold flex items-center justify-between transition ${
      isSelected ? 'bg-indigo-50 text-indigo-700 shadow-xs' : 'text-slate-600 hover:bg-slate-50'
    }`;

    const iconName = m.type === "slides" ? "presentation" : m.type === "video" ? "video" : "file-text";

    btn.innerHTML = `
      <div class="flex items-center gap-2 truncate">
        <i data-lucide="${iconName}" class="w-4 h-4 shrink-0 text-indigo-500"></i>
        <span class="truncate">${m.title}</span>
      </div>
      ${m.flag_count > 0 ? `<span class="px-1.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-100 text-rose-700 shrink-0 flex items-center gap-0.5"><i data-lucide="flag" class="w-2.5 h-2.5"></i>${m.flag_count}</span>` : ''}
    `;
    container.appendChild(btn);
  });
  lucide.createIcons();
}

async function selectMaterial(materialId) {
  await loadMaterialDetail(materialId);
}

async function loadMaterialDetail(materialId) {
  const res = await fetch(`/api/materials/${materialId}`);
  state.currentMaterial = await res.json();

  document.getElementById("activeMaterialTitle").textContent = state.currentMaterial.title;
  document.getElementById("materialTypeBadge").textContent = state.currentMaterial.type;

  state.currentSlideIndex = 0;
  renderMaterialsList();
  renderViewerStage();
  renderFlagsSidebar();
  updateHeaderHeatmapCount();
}

// --- Viewer Stage Controller (Slides vs Video) ---
function renderViewerStage() {
  const slideCard = document.getElementById("slideCanvasCard");
  const videoCard = document.getElementById("videoContainerCard");
  const slideControls = document.getElementById("slideControls");

  if (state.currentMaterial.type === "slides" || state.currentMaterial.type === "notes") {
    slideCard.classList.remove("hidden");
    videoCard.classList.add("hidden");
    slideControls.classList.remove("hidden");
    renderCurrentSlide();
  } else if (state.currentMaterial.type === "video") {
    slideCard.classList.add("hidden");
    videoCard.classList.remove("hidden");
    slideControls.classList.add("hidden");
    renderVideoStage();
  }
}

function renderCurrentSlide() {
  const content = state.currentMaterial.content;
  if (!content || content.length === 0) return;

  const slide = content[state.currentSlideIndex];
  const slideNum = state.currentSlideIndex + 1;

  document.getElementById("slideBadgeNumber").textContent = `SLIDE ${String(slideNum).padStart(2, '0')}`;
  document.getElementById("slideIndicator").textContent = `${slideNum} / ${content.length}`;
  document.getElementById("slideHeadline").textContent = slide.title;

  const bodyEl = document.getElementById("slideBody");
  // Render content with simple paragraphs and math formatting
  const paragraphs = slide.content.split('\n\n').map(p => `<p class="leading-relaxed">${p.replace(/\n/g, '<br>')}</p>`).join('');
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
    renderCurrentSlide();
    renderFlagsSidebar();
  }
}

function nextSlide() {
  if (state.currentSlideIndex < state.currentMaterial.content.length - 1) {
    state.currentSlideIndex++;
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

  const flagsOnThisSlide = state.currentMaterial.flags.filter(f => f.page_or_timestamp === currentSlideNum);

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
    setTimeout(() => {
      const sel = window.getSelection();
      const text = sel ? sel.toString().trim() : "";
      
      const viewer = document.getElementById("viewerContainer");
      if (text.length > 3 && viewer.contains(sel.anchorNode)) {
        state.selectedTextForAI = text;
        const oRange = sel.getRangeAt(0);
        const oRect = oRange.getBoundingClientRect();

        menu.style.left = `${oRect.left + (oRect.width / 2)}px`;
        menu.style.top = `${oRect.top + window.scrollY - 10}px`;
        menu.classList.remove("hidden");
        lucide.createIcons();
      } else {
        if (!menu.contains(e.target)) {
          menu.classList.add("hidden");
        }
      }
    }, 50);
  });
}

// --- Inline AI Assistant Actions ---
function triggerAIFromSelection(promptType) {
  document.getElementById("selectionMenu").classList.add("hidden");
  openAIModal(state.selectedTextForAI, promptType);
}

function openAIModal(selectedText, promptType = "explain") {
  document.getElementById("aiModal").classList.remove("hidden");
  document.getElementById("aiModalSelectedText").textContent = `"${selectedText}"`;
  fetchAIExplanation(promptType);
}

function closeAIModal() {
  document.getElementById("aiModal").classList.add("hidden");
}

async function fetchAIExplanation(promptType) {
  // Update Tab Styling
  const tabs = ["explain", "simplify", "example", "quiz"];
  tabs.forEach(t => {
    const tabEl = document.getElementById(`aiTab${t.charAt(0).toUpperCase() + t.slice(1)}`);
    if (t === promptType) {
      tabEl.className = "pb-2.5 border-b-2 border-indigo-600 text-indigo-600 font-bold";
    } else {
      tabEl.className = "pb-2.5 border-b-2 border-transparent text-slate-500 hover:text-slate-800";
    }
  });

  const contentEl = document.getElementById("aiModalContent");
  contentEl.innerHTML = `
    <div class="flex flex-col items-center justify-center py-12 text-slate-400 gap-2">
      <div class="w-6 h-6 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
      <span class="text-xs font-medium">Generating in-context ${promptType}...</span>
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
        context_topic: state.currentCourse ? state.currentCourse.title : ""
      })
    });
    const data = await res.json();
    const result = data.result;

    contentEl.innerHTML = marked.parse(result.content);
    document.getElementById("aiKeyTakeaway").textContent = `💡 ${result.key_takeaway || 'Inline AI assistance'}`;

    // Render Math in AI modal
    if (window.renderMathInElement) {
      renderMathInElement(contentEl, {
        delimiters: [
          {left: '$$', right: '$$', display: true},
          {left: '$', right: '$', display: false}
        ],
        throwOnError: false
      });
    }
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

  // Filter flags for current slide or all for video
  const relevantFlags = isVideo 
    ? state.currentMaterial.flags 
    : state.currentMaterial.flags.filter(f => f.page_or_timestamp === currentSlideNum);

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
        ${f.is_anonymous ? '<span class="text-[9px] font-bold text-slate-400 flex items-center gap-0.5"><i data-lucide="shield" class="w-3 h-3 text-indigo-400"></i> Anon</span>' : ''}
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
function openFlagModalAt(x, y, initialNote = "") {
  state.pendingFlagCoords = { x, y };
  document.getElementById("flagModal").classList.remove("hidden");
  document.getElementById("flagLocationText").textContent = `Slide ${state.currentSlideIndex + 1} • Position: ${Math.round(x)}%, ${Math.round(y)}%`;
  const noteInput = document.getElementById("flagNoteInput");
  noteInput.value = initialNote;
  clearVoiceRecording();
  document.getElementById("flagAnonymousToggle").checked = false;
  noteInput.focus();
}

function openFlagModalFromSelection() {
  document.getElementById("selectionMenu").classList.add("hidden");
  openFlagModalAt(50, 50, `Confused about: "${state.selectedTextForAI}"`);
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

async function submitNewFlag(e) {
  e.preventDefault();
  const form = e.target;
  const flagType = form.flag_type.value;
  const note = document.getElementById("flagNoteInput").value;
  const isAnonymous = document.getElementById("flagAnonymousToggle").checked ? 1 : 0;

  const payload = {
    material_id: state.currentMaterial.id,
    page_or_timestamp: state.currentSlideIndex + 1,
    x_coord: state.pendingFlagCoords.x,
    y_coord: state.pendingFlagCoords.y,
    flag_type: flagType,
    note: note,
    is_anonymous: isAnonymous,
    voice_note_url: state.recordedVoiceUrl
  };

  const res = await fetch("/api/flags", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const createdFlag = await res.json();
  closeFlagModal();
  
  state.currentMaterial.flags.unshift(createdFlag);
  renderCanvasPins();
  renderFlagsSidebar();
  updateHeaderHeatmapCount();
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
    state.currentMaterial.flags.unshift(flag);
    renderCanvasPins();
    renderFlagsSidebar();
    updateHeaderHeatmapCount();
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
