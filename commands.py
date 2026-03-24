""" 
Voice Automation – Command router.
Maps recognized text to actions (web, apps, Antigravity, system, coding).
"""

import os
import time
import webbrowser
import pyautogui
from urllib.parse import quote_plus


# ========== CONFIG: EDIT THESE FOR YOUR LAPTOP ==========

SITES = {
    # General / study
    "google": "https://www.google.com/",
    "youtube": "https://www.youtube.com/",
    "youtube music": "https://music.youtube.com/",
    "wikipedia": "https://www.wikipedia.org/",
    "classroom": "https://classroom.google.com/",
    "mail": "https://mail.google.com/",
    "drive": "https://drive.google.com/",
    "calendar": "https://calendar.google.com/",
    "college portal": "https://your-college-portal.example.com",

    # AI / coding
    "perplexity": "https://www.perplexity.ai/",
    "chatgpt": "https://chat.openai.com/",
    "gemini": "https://gemini.google.com/app",
    "github": "https://github.com/",
    "stack overflow": "https://stackoverflow.com/",
    "leetcode": "https://leetcode.com/",
    "geeksforgeeks": "https://www.geeksforgeeks.org/",
    "python docs": "https://docs.python.org/3/",

    # Professional
    "linkedin": "https://www.linkedin.com/feed/",
    "linkedin jobs": "https://www.linkedin.com/jobs/",

    # Special tool – ANTIGRAVITY (EDIT URL LATER)
    "antigravity": "https://<your-antigravity-url>/",

    # Design / notes
    "figma": "https://www.figma.com/",
    "notebooklm": "https://notebooklm.google.com/",
}

# ========== SPEECH ALIASES (fix common mis-recognitions) ==========
# Maps what Google Speech often hears → what we actually mean.
# Include BOTH bare form AND "open X" form so either triggers correctly.
ALIASES = {
    # LeetCode
    "lead code":              "open leetcode",
    "open lead code":         "open leetcode",
    "leet code":              "open leetcode",
    "open leet code":         "open leetcode",
    "lead code.com":          "open leetcode",
    "litcode":                "open leetcode",
    "open litcode":           "open leetcode",
    "light code":             "open leetcode",
    "open light code":        "open leetcode",

    # Perplexity (many mis-hearings)
    "publicity":              "open perplexity",
    "open publicity":         "open perplexity",
    "complexity":             "open perplexity",
    "open complexity":        "open perplexity",
    "perfect perplexity pro": "open perplexity",
    "perplexity pro":         "open perplexity",
    "open perplexity pro":    "open perplexity",
    "plexity":                "open perplexity",
    "open plexity":           "open perplexity",
    "perplex":                "open perplexity",
    "open perplex":           "open perplexity",

    # ChatGPT
    "chat gpt":               "open chatgpt",
    "open chat gpt":          "open chatgpt",
    "chatbot":                "open chatgpt",
    "open chatbot":           "open chatgpt",
    "chat g p t":             "open chatgpt",
    "gpt":                    "open chatgpt",
    "open gpt":               "open chatgpt",

    # Gemini
    "jimmy":                  "open gemini",
    "open jimmy":             "open gemini",
    "jiminy":                 "open gemini",
    "open jiminy":            "open gemini",
    "jemini":                 "open gemini",
    "open jemini":            "open gemini",

    # GeeksForGeeks
    "geeks for geeks":        "open geeksforgeeks",
    "open geeks for geeks":   "open geeksforgeeks",
    "geeks 4 geeks":          "open geeksforgeeks",
    "g4g":                    "open geeksforgeeks",
    "open g4g":               "open geeksforgeeks",

    # Stack Overflow
    "stack over flow":        "open stack overflow",
    "stackoverflow":          "open stack overflow",
    "open stackoverflow":     "open stack overflow",

    # YouTube
    "you tube":               "open youtube",
    "utube":                  "open youtube",
    "open you tube":          "open youtube",

    # GitHub
    "git hub":                "open github",
    "get hub":                "open github",
    "open git hub":           "open github",
    "open get hub":           "open github",

    # Gmail / Drive
    "g mail":                 "open mail",
    "open g mail":            "open mail",
    "google drive":           "open drive",
    "open google drive":      "open drive",
    "gdrive":                 "open drive",
    "g drive":                "open drive",

    # YouTube Music
    "youtube music":          "open youtube music",
    "yt music":               "open youtube music",
    "open yt music":          "open youtube music",

    # Antigravity (fix typos)
    "anitgraivty":            "open antigravity",
    "open anitgraivty":       "open antigravity",
    "anti gravity":           "open antigravity",
    "open anti gravity":      "open antigravity",
    "close anitgraivty":      "close antigravity",
    "close anti gravity":     "close antigravity",
    "stop antigravity":       "stop",
    "stop anti gravity":      "stop",
}

APPS = {
    # update Janmejay Singh and paths as needed
    "chrome": r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "vs code": r"C:\\Users\\Janmejay Singh\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
    "pycharm": r"C:\\Program Files\\JetBrains\\PyCharm Community Edition 2024.1\\bin\\pycharm64.exe",
    "whatsapp": r"C:\\Users\\Janmejay Singh\\AppData\\Local\\WhatsApp\\WhatsApp.exe",
    "spotify": r"C:\\Users\\Janmejay Singh\\AppData\\Roaming\\Spotify\\Spotify.exe",
    # Comet browser (Opera-based) – update path if needed
    "comet": r"C:\\Users\\Janmejay Singh\\AppData\\Local\\Programs\\Comet\\Comet.exe",
    "opera": r"C:\\Users\\Janmejay Singh\\AppData\\Local\\Programs\\Opera\\launcher.exe",
    # Desktop Antigravity client (optional). If not installed I will remove it.
    "antigravity": r"C:\\Program Files\\Antigravity\\Antigravity.exe",
}

FOLDERS = {
    "downloads": r"C:\\Users\\Janmejay Singh\\Downloads",
    "documents": r"C:\\Users\\Janmejay Singh\\Documents",
    "desktop":   r"C:\\Users\\Janmejay Singh\\Desktop",
    "notes":     r"C:\\Users\\Janmejay Singh\\Documents\\Notes",
    "projects":  r"C:\\Users\\Janmejay Singh\\Projects",
}

FILES = {
    "timetable": r"C:\\Users\\Janmejay Singh\\Documents\\College\\timetable.pdf",
    "cgpa":      r"C:\\Users\\Janmejay Singh\\Documents\\College\\cgpa.xlsx",
    "resume":    r"C:\\Users\\Janmejay Singh\\Documents\\resume.pdf",
}


# ========== HELPERS ==========

def apply_aliases(text: str) -> str:
    """Replace known mis-recognitions with the intended command."""
    return ALIASES.get(text.strip(), text)

def open_site(key: str):
    url = SITES.get(key)
    if url:
        print(f"Opening {key}: {url}")
        webbrowser.open(url)
    else:
        print("Unknown site key:", key)

def open_app_by_path(path: str):
    try:
        os.startfile(path)
    except Exception as e:
        print("Failed to open app:", e)

def open_folder(key: str):
    path = FOLDERS.get(key)
    if path:
        os.startfile(path)
    else:
        print("Unknown folder key:", key)

def open_file(key: str):
    path = FILES.get(key)
    if path:
        os.startfile(path)
    else:
        print("Unknown file key:", key)

def google_search(query: str):
    url = "https://www.google.com/search?q=" + quote_plus(query)
    webbrowser.open(url)

def youtube_search(query: str):
    url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
    webbrowser.open(url)

def stackoverflow_search(query: str):
    url = "https://stackoverflow.com/search?q=" + quote_plus(query)
    webbrowser.open(url)

def github_search(query: str):
    url = "https://github.com/search?q=" + quote_plus(query)
    webbrowser.open(url)

def github_search_repos(query: str):
    url = "https://github.com/search?type=repositories&q=" + quote_plus(query)
    webbrowser.open(url)

def youtube_music_search(query: str):
    url = "https://music.youtube.com/search?q=" + quote_plus(query)
    webbrowser.open(url)

def play_on_youtube(query: str):
    """Search YouTube for a song/artist and open first result via search."""
    url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
    webbrowser.open(url)
    print(f"Playing on YouTube: {query}")

def play_on_youtube_music(query: str):
    """Search YouTube Music for a song/artist."""
    url = "https://music.youtube.com/search?q=" + quote_plus(query)
    webbrowser.open(url)
    print(f"Playing on YouTube Music: {query}")

def leetcode_search(query: str):
    url = "https://leetcode.com/search/?q=" + quote_plus(query)
    webbrowser.open(url)

def extract_after_prefix(text: str, prefix: str) -> str | None:
    """Return the part of text after prefix (stripped), or None if prefix not found."""
    if text.startswith(prefix):
        return text[len(prefix):].strip() or None
    return None

def search_youtube(query: str):
    """Open YouTube search results for query."""
    webbrowser.open("https://www.youtube.com/results?search_query=" + quote_plus(query))

def search_youtube_music(query: str):
    """Open YouTube Music search for query."""
    webbrowser.open("https://music.youtube.com/search?q=" + quote_plus(query))

def search_github_repos(query: str, username: str = "JSR2406"):
    """Search GitHub repositories scoped to your account."""
    q = quote_plus(query) + "+user%3A" + username
    webbrowser.open(f"https://github.com/search?q={q}&type=repositories")

def search_figma(query: str):
    """Trigger Figma Quick Actions (Ctrl+/) and type query."""
    print(f"Searching Figma for: {query}")
    pyautogui.hotkey("ctrl", "/")
    time.sleep(0.3)
    pyautogui.typewrite(query, interval=0.05)
    pyautogui.press("enter")

def search_notebooklm(query: str):
    """In-page search in NotebookLM (Ctrl+F)."""
    print(f"Searching NotebookLM for: {query}")
    pyautogui.hotkey("ctrl", "f")
    time.sleep(0.3)
    pyautogui.typewrite(query, interval=0.05)

def search_vscode(query: str):
    """Global search across all files in VS Code (Ctrl+Shift+F)."""
    print(f"VS Code global search: {query}")
    pyautogui.hotkey("ctrl", "shift", "f")
    time.sleep(0.4)
    pyautogui.typewrite(query, interval=0.05)
    pyautogui.press("enter")

def volume_up(steps: int = 5):
    for _ in range(steps):
        pyautogui.press("volumeup")

def volume_down(steps: int = 5):
    for _ in range(steps):
        pyautogui.press("volumedown")

def mute_toggle():
    pyautogui.press("volumemute")

def media_play_pause():
    pyautogui.press("playpause")

def media_next():
    pyautogui.press("nexttrack")

def media_prev():
    pyautogui.press("prevtrack")

def screenshot_clip():
    pyautogui.hotkey("win", "shift", "s")

def screenshot_to_file():
    shot = pyautogui.screenshot()
    save_path = os.path.join(FOLDERS.get("downloads", "."), "voice_screenshot.png")
    shot.save(save_path)
    print("Screenshot saved:", save_path)

def antigravity_reload():
    pyautogui.hotkey("ctrl", "r")

def antigravity_new_tab():
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.2)
    pyautogui.typewrite(SITES["antigravity"])
    pyautogui.press("enter")

def start_antigravity_workflow():
    """Open Antigravity and run a basic workflow (customize later)."""
    open_site("antigravity")
    time.sleep(5)
    # Placeholder – I will customize the key sequence later.
    # pyautogui.hotkey("ctrl", "shift", "n")

def in_app_search(query: str):
    """Open in-app search bar (Ctrl+F) and type the query."""
    print(f"Searching in app for: {query}")
    pyautogui.hotkey("ctrl", "f")
    time.sleep(0.4)
    pyautogui.hotkey("ctrl", "a")   # clear any existing search text
    time.sleep(0.1)
    pyautogui.typewrite(query, interval=0.05)

def type_text(text: str):
    """Type arbitrary text into the focused element."""
    print(f"Typing: {text}")
    pyautogui.typewrite(text, interval=0.05)

def scroll_up(clicks: int = 5):
    pyautogui.scroll(clicks)

def scroll_down(clicks: int = 5):
    pyautogui.scroll(-clicks)

def new_browser_tab():
    pyautogui.hotkey("ctrl", "t")

def close_browser_tab():
    pyautogui.hotkey("ctrl", "w")

def go_back():
    pyautogui.hotkey("alt", "left")

def go_forward():
    pyautogui.hotkey("alt", "right")

def reload_page():
    pyautogui.hotkey("ctrl", "r")

def zoom_in():
    pyautogui.hotkey("ctrl", "+")

def zoom_out():
    pyautogui.hotkey("ctrl", "-")

def zoom_reset():
    pyautogui.hotkey("ctrl", "0")

def close_current_window():
    """Close whatever app window is currently active (standard Windows shortcut)."""
    pyautogui.hotkey("alt", "f4")

def close_current_tab():
    """Close the current browser/app tab."""
    pyautogui.hotkey("ctrl", "w")


# ========== MAIN ROUTER: ALL COMMANDS I NEED ==========

def handle_command(text: str) -> bool:
    if not text:
        return True

    text = text.lower().strip()

    # ----- Apply speech aliases first (fix mis-recognitions) -----
    text = apply_aliases(text)
    print("Command:", text)

    # ----- Exit -----
    if text in ("exit", "quit", "stop", "close antigravity assistant") or "stop listening" in text or "exit now" in text:
        print("Exiting on request.")
        return False

    # ----- Voice-search block (immediately after exit) -----
    # Priority order: most specific prefix first.
    if q := extract_after_prefix(text, "search youtube music for "):
        search_youtube_music(q)
    elif q := extract_after_prefix(text, "search on youtube music for "):
        search_youtube_music(q)
    elif q := extract_after_prefix(text, "search youtube for ") or extract_after_prefix(text, "youtube search "):
        search_youtube(q)
    elif q := extract_after_prefix(text, "search on youtube for "):
        search_youtube(q)
    elif q := extract_after_prefix(text, "search github repos for ") or extract_after_prefix(text, "github repos "):
        search_github_repos(q)
    elif q := extract_after_prefix(text, "search github for ") or extract_after_prefix(text, "github search "):
        github_search(q)
    elif q := extract_after_prefix(text, "search linkedin jobs for "):
        webbrowser.open("https://www.linkedin.com/jobs/search/?keywords=" + quote_plus(q))
    elif q := extract_after_prefix(text, "search google for ") or extract_after_prefix(text, "google search "):
        google_search(q)
    elif q := extract_after_prefix(text, "search figma for "):
        search_figma(q)
    elif q := extract_after_prefix(text, "search notebook l m for ") or extract_after_prefix(text, "search notebooklm for "):
        search_notebooklm(q)
    elif q := extract_after_prefix(text, "search in code for ") or extract_after_prefix(text, "search vs code for "):
        search_vscode(q)
    elif q := extract_after_prefix(text, "search stack overflow for "):
        stackoverflow_search(q)
    elif q := extract_after_prefix(text, "search leetcode for "):
        leetcode_search(q)
    elif q := extract_after_prefix(text, "search for "):
        in_app_search(q)
    # Smart bare fallback: "search X" → Google
    elif q := extract_after_prefix(text, "search "):
        google_search(q)

    # ----- In-app find (Ctrl+F) -----
    elif q := extract_after_prefix(text, "find "):
        if not text.startswith("find file"):
            in_app_search(q)

    # ----- Core web (YouTube, Google, YouTube Music) -----
    elif "open youtube music" in text or "open yt music" in text:
        open_site("youtube music")
    elif "open youtube" in text:
        open_site("youtube")
    elif "open google" in text or "open google search" in text:
        open_site("google")

    # ----- AI / coding / study tools -----
    elif "open perplexity" in text or "perplexity" == text:
        open_site("perplexity")
    elif "open chatgpt" in text or "chatgpt" == text:
        open_site("chatgpt")
    elif "open gemini" in text or "gemini" == text:
        open_site("gemini")
    elif "open github" in text:
        open_site("github")
    elif "open stack overflow" in text:
        open_site("stack overflow")
    elif "open leetcode" in text:
        open_site("leetcode")
    elif "open geeks for geeks" in text or "open geeksforgeeks" in text:
        open_site("geeksforgeeks")
    elif "open drive" in text or "open google drive" in text:
        open_site("drive")
    elif "open classroom" in text:
        open_site("classroom")
    elif "open mail" in text or "open gmail" in text:
        open_site("mail")
    elif "open calendar" in text:
        open_site("calendar")
    elif "open python docs" in text:
        open_site("python docs")
    elif "open college portal" in text:
        open_site("college portal")
    elif "open figma" in text:
        open_site("figma")
    elif "open notebook l m" in text or "open notebooklm" in text:
        open_site("notebooklm")

    # ----- LinkedIn + jobs -----
    elif "open linkedin jobs" in text or "jobs apply" in text or "open jobs" in text:
        open_site("linkedin jobs")
    elif "open linkedin" in text:
        open_site("linkedin")

    # ----- Antigravity (web, app, workflow) -----
    elif "open antigravity website" in text or "open antigravity web" in text:
        print("Opening Antigravity Website...")
        open_site("antigravity")
    elif "open antigravity app" in text or "start antigravity app" in text:
        print("Starting Antigravity Desktop App...")
        open_app_by_path(APPS["antigravity"])
    elif "open antigravity" in text:
        print("Initializing Antigravity...")
        try:
            open_app_by_path(APPS["antigravity"])
        except Exception:
            open_site("antigravity")
    elif "close antigravity" in text:
        print("Closing Antigravity...")
        # Try closing both app and tab
        close_current_window()
        time.sleep(0.1)
        close_current_tab()
    elif "reload antigravity" in text or "refresh antigravity" in text:
        print("Reloading Antigravity...")
        antigravity_reload()
    elif "open antigravity in new tab" in text:
        print("Opening Antigravity in new tab...")
        antigravity_new_tab()
    elif "start antigravity workflow" in text:
        print("Starting Antigravity workflow...")
        start_antigravity_workflow()

    # ----- Play commands (YouTube / YouTube Music) -----
    elif text.startswith("play ") and "on youtube music" in text:
        query = text.replace("play ", "", 1).replace("on youtube music", "").strip()
        play_on_youtube_music(query)
    elif text.startswith("play ") and "on youtube" in text:
        query = text.replace("play ", "", 1).replace("on youtube", "").strip()
        play_on_youtube(query)
    elif text.startswith("play "):
        query = text.replace("play ", "", 1).strip()
        play_on_youtube_music(query)

    # ----- Type anything -----
    elif text.startswith("type "):
        words = text.replace("type ", "", 1).strip()
        type_text(words)

    # ----- Apps -----
    elif "open chrome" in text or "open browser" in text:
        open_app_by_path(APPS["chrome"])
    elif "open comet" in text or "open comet browser" in text:
        open_app_by_path(APPS["comet"])
    elif "open opera" in text:
        open_app_by_path(APPS["opera"])
    elif "open vs code" in text or "open code" in text:
        open_app_by_path(APPS["vs code"])
    elif "open pycharm" in text:
        open_app_by_path(APPS["pycharm"])
    elif "open whatsapp" in text:
        open_app_by_path(APPS["whatsapp"])
    elif "open spotify" in text:
        open_app_by_path(APPS["spotify"])
    elif "open notepad" in text:
        pyautogui.hotkey("win", "r")
        time.sleep(0.2)
        pyautogui.typewrite("notepad")
        pyautogui.press("enter")

    # ----- Folders / files -----
    elif "open downloads" in text:
        open_folder("downloads")
    elif "open documents" in text:
        open_folder("documents")
    elif "open desktop" in text:
        open_folder("desktop")
    elif "open notes" in text:
        open_folder("notes")
    elif "open projects" in text:
        open_folder("projects")
    elif "open timetable" in text:
        open_file("timetable")
    elif "open cgpa" in text:
        open_file("cgpa")
    elif "open resume" in text:
        open_file("resume")

    # ----- Window management -----
    elif "show desktop" in text:
        pyautogui.hotkey("win", "d")
    elif "switch window" in text or "next app" in text:
        pyautogui.hotkey("alt", "tab")

    # Generic close-app phrases (Alt+F4)
    elif "close app" in text or "close application" in text or "close this" in text:
        close_current_window()

    # Browser-tab sites: Ctrl+W (close active tab)
    elif "close github" in text:
        close_current_tab()
    elif "close figma" in text:
        close_current_tab()
    elif "close perplexity" in text:
        close_current_tab()
    elif "close gemini" in text:
        close_current_tab()
    elif "close chatgpt" in text or "close chat gpt" in text:
        close_current_tab()
    elif "close notebook l m" in text or "close notebooklm" in text:
        close_current_tab()
    elif "close youtube music" in text:
        close_current_tab()
    elif "close youtube" in text:
        close_current_tab()
    elif "close drive" in text or "close google drive" in text:
        close_current_tab()
    elif "close linkedin jobs" in text or "close linkedin" in text:
        close_current_tab()
    elif "close stack overflow" in text:
        close_current_tab()
    elif "close leetcode" in text:
        close_current_tab()
    elif "close geeksforgeeks" in text or "close geeks for geeks" in text:
        close_current_tab()
    elif "close classroom" in text:
        close_current_tab()
    elif "close mail" in text or "close gmail" in text:
        close_current_tab()
    elif "close calendar" in text:
        close_current_tab()

    # Desktop apps: Alt+F4 (close window)
    elif "close window" in text:
        close_current_window()
    elif "close vs code" in text or "close code" in text:
        close_current_window()
    elif "close chrome" in text or "close browser" in text:
        close_current_window()
    elif "close pycharm" in text:
        close_current_window()
    elif "close whatsapp" in text:
        close_current_window()
    elif "close spotify" in text or "close music" in text:
        close_current_window()
    elif "close notepad" in text:
        close_current_window()
    elif "close comet" in text or "close opera" in text:
        close_current_window()

    elif "minimize window" in text:
        pyautogui.hotkey("win", "down")
    elif "maximize window" in text:
        pyautogui.hotkey("win", "up")
    elif "snap left" in text:
        pyautogui.hotkey("win", "left")
    elif "snap right" in text:
        pyautogui.hotkey("win", "right")
    elif "new desktop" in text:
        pyautogui.hotkey("win", "ctrl", "d")
    elif "switch desktop left" in text:
        pyautogui.hotkey("win", "ctrl", "left")
    elif "switch desktop right" in text:
        pyautogui.hotkey("win", "ctrl", "right")
    elif "open task manager" in text:
        pyautogui.hotkey("ctrl", "shift", "esc")
    elif "open settings" in text:
        pyautogui.hotkey("win", "i")
    elif "open file explorer" in text or "open explorer" in text:
        pyautogui.hotkey("win", "e")

    # ----- System / media -----
    elif "volume up" in text:
        volume_up()
    elif "volume down" in text:
        volume_down()
    elif "mute" in text or "unmute" in text:
        mute_toggle()
    elif "play pause" in text or "pause music" in text:
        media_play_pause()
    elif "next song" in text or "next track" in text:
        media_next()
    elif "previous song" in text or "previous track" in text:
        media_prev()
    elif "lock screen" in text:
        pyautogui.hotkey("win", "l")
    elif "notification center" in text or "open notifications" in text:
        pyautogui.hotkey("win", "a")
    elif "screenshot clip" in text:
        screenshot_clip()
    elif "screenshot" in text or "take screenshot" in text:
        screenshot_to_file()

    # ----- Text editing / coding -----
    elif "copy" in text:
        pyautogui.hotkey("ctrl", "c")
    elif "cut" in text:
        pyautogui.hotkey("ctrl", "x")
    elif "paste" in text:
        pyautogui.hotkey("ctrl", "v")
    elif "undo" in text:
        pyautogui.hotkey("ctrl", "z")
    elif "redo" in text:
        pyautogui.hotkey("ctrl", "y")
    elif "select all" in text:
        pyautogui.hotkey("ctrl", "a")
    elif "save file" in text or "save this" in text:
        pyautogui.hotkey("ctrl", "s")
    elif "find" in text:
        pyautogui.hotkey("ctrl", "f")
    elif "replace" in text:
        pyautogui.hotkey("ctrl", "h")
    elif "comment line" in text:
        pyautogui.hotkey("ctrl", "/")
    elif "run code" in text:
        pyautogui.hotkey("ctrl", "f5")
    elif "format code" in text:
        pyautogui.hotkey("shift", "alt", "f")
    elif "new terminal" in text:
        pyautogui.hotkey("win", "x")
        time.sleep(0.2)
        pyautogui.press("i")

    # ----- Browser / navigation -----
    elif "new tab" in text or "open new tab" in text:
        new_browser_tab()
    elif "close tab" in text:
        close_browser_tab()
    elif "go back" in text or "back" == text:
        go_back()
    elif "go forward" in text or "forward" == text:
        go_forward()
    elif "reload" in text or "refresh" in text:
        reload_page()
    elif "zoom in" in text:
        zoom_in()
    elif "zoom out" in text:
        zoom_out()
    elif "zoom reset" in text or "reset zoom" in text:
        zoom_reset()

    # ----- Scroll -----
    elif "scroll up" in text:
        scroll_up()
    elif "scroll down" in text:
        scroll_down()

    else:
        print("No mapped action for:", text)

    return True
