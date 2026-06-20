// ── State ──────────────────────────────────────────────────
let recognition = null;
let isListening  = false;

// ── Init ───────────────────────────────────────────────────
window.onload = () => {
  recognition = setupSpeechRecognition();
  window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
  loadHistory();
};

// ── Speech Recognition ─────────────────────────────────────
function setupSpeechRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    document.getElementById('micHint').textContent = '⚠️ Voice not supported. Use Chrome or Edge.';
    document.getElementById('micBtn').disabled = true;
    return null;
  }
  const rec = new SR();
  rec.lang = 'en-US';
  rec.continuous = false;
  rec.interimResults = false;
  rec.onresult = e => {
    document.getElementById('userInput').value = e.results[0][0].transcript;
    stopListening();
    sendMessage();
  };
  rec.onerror = () => { stopListening(); updateMicHint('❌ Could not hear. Try again.'); };
  rec.onend   = () => stopListening();
  return rec;
}

function toggleMic() {
  if (isListening) { stopListening(); return; }
  if (!recognition) return;
  isListening = true;
  recognition.start();
  document.getElementById('micBtn').classList.add('listening');
  document.getElementById('micBtn').textContent = '⏹';
  updateMicHint('🔴 Listening... speak now');
}

function stopListening() {
  isListening = false;
  try { if (recognition) recognition.stop(); } catch(e){}
  document.getElementById('micBtn').classList.remove('listening');
  document.getElementById('micBtn').textContent = '🎤';
  updateMicHint('Click 🎤 to speak');
}

function updateMicHint(msg) {
  document.getElementById('micHint').textContent = msg;
}

// ── Text-to-Speech ─────────────────────────────────────────
function speak(text) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();
  const clean = text.replace(/[*#`🕐📅▶️🌐✅❌🧹🤓😄]/g, '').trim();
  const utt = new SpeechSynthesisUtterance(clean);
  utt.rate = 1.05; utt.pitch = 1.0; utt.volume = 1.0;
  const voices = window.speechSynthesis.getVoices();
  const v = voices.find(v => v.name.includes('Zira') || v.name.includes('Google UK') ||
    (v.lang === 'en-US' && v.name.includes('Google')));
  if (v) utt.voice = v;
  window.speechSynthesis.speak(utt);
}

// ── Chat UI ────────────────────────────────────────────────
function addMessage(role, text) {
  const box    = document.getElementById('chatBox');
  const div    = document.createElement('div');
  div.className = `message ${role}`;

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = role === 'aria' ? 'A' : 'You';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerHTML = text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>');

  div.appendChild(avatar);
  div.appendChild(bubble);
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function showTyping() {
  const box = document.getElementById('chatBox');
  const div = document.createElement('div');
  div.className = 'message aria typing';
  div.id = 'typingIndicator';
  div.innerHTML = `<div class="avatar">A</div>
    <div class="bubble"><div class="dots">
      <span></span><span></span><span></span>
    </div></div>`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function removeTyping() {
  const el = document.getElementById('typingIndicator');
  if (el) el.remove();
}

// ── Send Message ───────────────────────────────────────────
async function sendMessage() {
  const input   = document.getElementById('userInput');
  const sendBtn = document.querySelector('.send-btn');
  const message = input.value.trim();
  if (!message) return;

  addMessage('user', message);
  input.value = '';
  sendBtn.disabled = true;
  showTyping();

  try {
    const res  = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });
    const data = await res.json();
    removeTyping();
    addMessage('aria', data.reply);
    speak(data.reply);
    loadHistory(); // Refresh history list after each message
  } catch(err) {
    removeTyping();
    addMessage('aria', '❌ Server error. Is app.py running?');
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

// ── Quick Commands ─────────────────────────────────────────
function sendQuick(text) {
  document.getElementById('userInput').value = text;
  sendMessage();
}

// ── New Chat ───────────────────────────────────────────────
async function newChat() {
  await fetch('/clear', { method: 'POST' });
  const box = document.getElementById('chatBox');
  box.innerHTML = '';
  document.getElementById('chatTitle').textContent = 'Aria is online';
  addMessage('aria', "Started a new chat! How can I help you?");
  loadHistory();
}

// ── Clear Current Chat ─────────────────────────────────────
async function clearChat() {
  await fetch('/clear', { method: 'POST' });
  const box = document.getElementById('chatBox');
  box.innerHTML = '';
  addMessage('aria', "🧹 Chat cleared! Starting fresh.");
  loadHistory();
}

// ── Chat History ───────────────────────────────────────────
async function loadHistory() {
  try {
    const res  = await fetch('/history');
    const data = await res.json();
    renderHistoryList(data.sessions || []);
  } catch(e) {}
}

function renderHistoryList(sessions) {
  const list = document.getElementById('historyList');
  if (!sessions.length) {
    list.innerHTML = '<p class="no-history">No chats yet</p>';
    return;
  }
  list.innerHTML = sessions.map(s => `
    <div class="history-item" onclick="loadSession('${s.id}')">
      <div class="history-item-content">
        <div class="history-title">${escapeHtml(s.title)}</div>
        <div class="history-date">${s.date}</div>
      </div>
      <button class="delete-btn" onclick="deleteSession(event,'${s.id}')" title="Delete">🗑</button>
    </div>
  `).join('');
}

async function loadSession(sessionId) {
  try {
    const res  = await fetch(`/history/${sessionId}`);
    const data = await res.json();
    showModal(data);
  } catch(e) {}
}

function showModal(session) {
  document.getElementById('modalTitle').textContent = session.title || 'Chat Session';
  const body = document.getElementById('modalBody');
  body.innerHTML = `<p class="modal-date">📅 ${session.date}</p>` +
    (session.messages || []).map(m => `
      <div class="modal-message ${m.role}">
        <span class="modal-role">${m.role === 'user' ? '👤 You' : '🤖 Aria'}</span>
        <span class="modal-text">${escapeHtml(m.content)}</span>
      </div>
    `).join('');
  document.getElementById('historyModal').classList.remove('hidden');
}

function closeModal() {
  document.getElementById('historyModal').classList.add('hidden');
}

async function deleteSession(event, sessionId) {
  event.stopPropagation();
  if (!confirm('Delete this chat?')) return;
  await fetch(`/history/${sessionId}`, { method: 'DELETE' });
  loadHistory();
}

function escapeHtml(text) {
  return (text || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
