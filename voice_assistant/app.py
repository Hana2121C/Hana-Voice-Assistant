
import sys, os, glob, json
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify
from core.brain import Brain
import config, webbrowser, subprocess, urllib.parse

app = Flask(__name__)
brain = Brain()

HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_history")
os.makedirs(HISTORY_DIR, exist_ok=True)

current_session_id = None
current_session_messages = []


def new_session():
    global current_session_id, current_session_messages
    current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    current_session_messages = []
    return current_session_id


def save_session():
    """Save current session to a JSON file."""
    if not current_session_messages:
        return
    path = os.path.join(HISTORY_DIR, f"{current_session_id}.json")
    data = {
        "id":       current_session_id,
        "title":    _make_title(),
        "date":     datetime.now().strftime("%B %d, %Y %I:%M %p"),
        "messages": current_session_messages
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _make_title():
    """Auto-generate title from first user message."""
    for m in current_session_messages:
        if m["role"] == "user":
            title = m["content"][:40]
            return title + ("..." if len(m["content"]) > 40 else "")
    return "New Chat"


def load_all_sessions():
    """Load all saved sessions sorted by newest first."""
    sessions = []
    for path in sorted(glob.glob(os.path.join(HISTORY_DIR, "*.json")), reverse=True):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                sessions.append({
                    "id":    data.get("id",""),
                    "title": data.get("title","Chat"),
                    "date":  data.get("date",""),
                })
        except:
            pass
    return sessions


def load_session(session_id):
    """Load a specific session by ID."""
    path = os.path.join(HISTORY_DIR, f"{session_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


APP_MAP = {
    "notepad":        "notepad.exe",
    "calculator":     "calc.exe",
    "paint":          "mspaint.exe",
    "wordpad":        "wordpad.exe",
    "cmd":            "cmd.exe",
    "command prompt": "cmd.exe",
    "powershell":     "powershell.exe",
    "task manager":   "taskmgr.exe",
    "control panel":  "control.exe",
    "file explorer":  "explorer.exe",
    "explorer":       "explorer.exe",
    "snipping tool":  "snippingtool.exe",
    "snip":           "snippingtool.exe",
    "settings":       "ms-settings:",
    "clock":          "ms-clock:",
    "camera":         "microsoft.windows.camera:",
    "chrome":         r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "google chrome":  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge":           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "firefox":        r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "word":           r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "excel":          r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
    "powerpoint":     r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
    "vs code":        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
    "vscode":         os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
    "telegram":       os.path.expandvars(r"%APPDATA%\Telegram Desktop\Telegram.exe"),
    "whatsapp":       os.path.expandvars(r"%LOCALAPPDATA%\WhatsApp\WhatsApp.exe"),
    "discord":        os.path.expandvars(r"%LOCALAPPDATA%\Discord\app-*\Discord.exe"),
    "zoom":           os.path.expandvars(r"%APPDATA%\Zoom\bin\Zoom.exe"),
    "spotify":        os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
    "vlc":            r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "steam":          r"C:\Program Files (x86)\Steam\steam.exe",
    "notepad++":      r"C:\Program Files\Notepad++\notepad++.exe",
    "winrar":         r"C:\Program Files\WinRAR\WinRAR.exe",
    "7zip":           r"C:\Program Files\7-Zip\7zFM.exe",
}


def find_exe(pattern):
    if "*" in pattern:
        matches = glob.glob(pattern)
        return sorted(matches)[-1] if matches else None
    return pattern if os.path.exists(pattern) else None


def smart_open(app_name, exe_path):
    if exe_path.endswith(":") or exe_path.startswith("ms-"):
        subprocess.Popen(f"start {exe_path}", shell=True)
        return f"✅ Opening {app_name.title()}!"
    resolved = find_exe(exe_path)
    if resolved:
        try:
            subprocess.Popen([resolved], shell=False)
            return f"✅ Opening {app_name.title()}!"
        except:
            pass
    try:
        subprocess.Popen(os.path.basename(exe_path), shell=True)
        return f"✅ Opening {app_name.title()}!"
    except:
        pass
    return f"❌ Could not open {app_name.title()}. Is it installed?"


def handle_special_commands(text):
    t = text.lower().strip()

    # Time
    if any(x in t for x in ["what time","current time","tell me the time","what's the time"]):
        now = datetime.now()
        h = now.strftime("%I").lstrip("0") or "12"
        return f"🕐 It's {h}:{now.strftime('%M')} {now.strftime('%p')}"

    # Date
    if any(x in t for x in ["what day","today's date","today date","what date",
                              "what's today","whats today","current date",
                              "what is today","tell me the date","date today","what is the date"]):
        return f"📅 Today is {datetime.now().strftime('%A, %B %d, %Y')}"

    
    if "youtube" in t:
        q = t.replace("youtube","").replace("play","").replace("search","") \
             .replace("find","").replace("open","").replace("watch","").strip()
        if q:
            webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q))
            return f"▶️ Searching YouTube for: {q}"
        webbrowser.open("https://www.youtube.com")
        return "▶️ Opening YouTube!"

    if any(x in t for x in ["search for","search","google","look up"]):
        q = t.replace("search for","").replace("search","") \
             .replace("google","").replace("look up","").strip()
        if q:
            webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(q))
            return f"🌐 Searching Google for: {q}"

    if "open" in t and any(x in t for x in [".com",".org",".net",".io",".gov",".edu"]):
        for word in t.split():
            if any(x in word for x in [".com",".org",".net",".io",".gov",".edu"]):
                url = word if word.startswith("http") else "https://" + word
                webbrowser.open(url)
                return f"🌐 Opening {word}"

    if any(x in t for x in ["open","launch","start","run"]):
        for app_name in sorted(APP_MAP.keys(), key=len, reverse=True):
            if app_name in t:
                return smart_open(app_name, APP_MAP[app_name])
        query = t
        for w in ["open","launch","start","run","the","app","application"]:
            query = query.replace(w,"").strip()
        if query:
            try:
                subprocess.Popen(query, shell=True)
                return f"✅ Trying to open {query.title()}..."
            except:
                return f"❌ Could not find '{query}'."

    return None


@app.route("/")
def index():
    new_session()
    return render_template("index.html", assistant_name=config.ASSISTANT_NAME)


@app.route("/chat", methods=["POST"])
def chat():
    global current_session_messages
    data = request.get_json()
    user_message = data.get("message","").strip()
    if not user_message:
        return jsonify({"reply": "I didn't catch that. Please try again."})

    current_session_messages.append({"role": "user", "content": user_message})

    if any(x in user_message.lower() for x in ["clear memory","forget everything","start over","reset"]):
        brain.clear_memory()
        reply = "🧹 Memory cleared! Starting fresh."
        current_session_messages.append({"role": "assistant", "content": reply})
        save_session()
        return jsonify({"reply": reply})

    special = handle_special_commands(user_message)
    if special:
        current_session_messages.append({"role": "assistant", "content": special})
        save_session()
        return jsonify({"reply": special})

    reply = brain.think(user_message)
    current_session_messages.append({"role": "assistant", "content": reply})
    save_session()
    return jsonify({"reply": reply})


@app.route("/clear", methods=["POST"])
def clear():
    new_session()
    brain.clear_memory()
    return jsonify({"status": "cleared"})


@app.route("/history", methods=["GET"])
def get_history():
    """Return list of all past chat sessions."""
    return jsonify({"sessions": load_all_sessions()})


@app.route("/history/<session_id>", methods=["GET"])
def get_session(session_id):
    """Return messages of a specific session."""
    session = load_session(session_id)
    if session:
        return jsonify(session)
    return jsonify({"error": "Session not found"}), 404


@app.route("/history/<session_id>", methods=["DELETE"])
def delete_session(session_id):
    """Delete a specific session."""
    path = os.path.join(HISTORY_DIR, f"{session_id}.json")
    if os.path.exists(path):
        os.remove(path)
        return jsonify({"status": "deleted"})
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    print("\n" + "="*45)
    print(f"  🎙️  {config.ASSISTANT_NAME} — Offline Voice Assistant")
    print("="*45)
    print("  ✅ No API key needed — fully offline!")
    print("  ✅ Chat history enabled!")
    print("  ✅ Open browser at: http://127.0.0.1:5000")
    print("  Press Ctrl+C to stop")
    print("="*45 + "\n")
    app.run(debug=False, host="127.0.0.1", port=5000)
