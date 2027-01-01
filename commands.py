"""Structured, exact-match command routing with one-shot local confirmation.

Speech is untrusted input. Only allowlisted destinations can be executed, and a
separate typed confirmation is required before each external/device action.
Unknown or unsafe actions are never executable, even with confirmation.
"""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote_plus
import os
import secrets
import time
import unicodedata
import webbrowser

MAX_COMMAND = 240
MAX_QUERY = 160
CONFIRM_SECONDS = 30.0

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

    # Design / notes
    "figma": "https://www.figma.com/",
    "notebooklm": "https://notebooklm.google.com/",
}


# Explicit operator-defined app paths only; no caller-supplied path or arguments.
APP_NAMES = {
    "chrome": "chrome.exe", "vs code": "code.exe", "pycharm": "pycharm64.exe",
    "whatsapp": "whatsapp.exe", "spotify": "spotify.exe", "comet": "comet.exe",
    "opera": "launcher.exe", "antigravity": "antigravity.exe",
}
FOLDER_NAMES = {"downloads": "Downloads", "documents": "Documents",
                "desktop": "Desktop", "notes": "Documents/Notes", "projects": "Projects"}
FILE_EXTENSIONS = {"timetable": {".pdf"}, "cgpa": {".xlsx"}, "resume": {".pdf", ".docx"}}
MEDIA = {"volume up": "volumeup", "volume down": "volumedown",
         "mute toggle": "volumemute", "play pause": "playpause",
         "next track": "nexttrack", "previous track": "prevtrack"}

# Only explicit "open" aliases; no ordinary conversation becomes a command.
ALIASES = {
    "open lead code": "open leetcode", "open leet code": "open leetcode",
    "open litcode": "open leetcode", "open chat gpt": "open chatgpt",
    "open git hub": "open github", "open get hub": "open github",
    "open you tube": "open youtube", "open g mail": "open mail",
    "open gmail": "open mail", "open google drive": "open drive",
    "open yt music": "open youtube music", "open geeks for geeks": "open geeksforgeeks",
    "open stack over flow": "open stack overflow", "open stackoverflow": "open stack overflow",
    "open notebook l m": "open notebooklm", "open code": "open vs code",
    "open browser": "open chrome", "open anti gravity": "open antigravity",
    "open antigravity app": "open antigravity",
    "next song": "next track", "previous song": "previous track",
}
SEARCH_PREFIXES = {
    "search youtube music for ": "youtube music",
    "search on youtube music for ": "youtube music",
    "search youtube for ": "youtube",
    "search on youtube for ": "youtube",
    "youtube search ": "youtube",
    "search github repos for ": "github repos",
    "github repos ": "github repos",
    "search github for ": "github",
    "github search ": "github",
    "search linkedin jobs for ": "linkedin jobs",
    "search google for ": "google",
    "google search ": "google",
    "search stack overflow for ": "stack overflow",
    "search leetcode for ": "leetcode",
}
SEARCH_URLS = {
    "google": "https://www.google.com/search?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
    "youtube music": "https://music.youtube.com/search?q=",
    "github": "https://github.com/search?q=",
    "github repos": "https://github.com/search?type=repositories&q=",
    "linkedin jobs": "https://www.linkedin.com/jobs/search/?keywords=",
    "stack overflow": "https://stackoverflow.com/search?q=",
    "leetcode": "https://leetcode.com/search/?q=",
}
STOP = {"exit", "quit", "stop", "stop listening", "exit now"}
BLOCKED_PREFIXES = ("close ", "delete ", "remove ", "shutdown", "restart", "run ", "execute ",
                    "new terminal", "open terminal", "open command prompt", "open powershell",
                    "type ", "paste", "cut", "copy", "save ", "replace ", "format ", "screenshot",
                    "take screenshot", "lock screen", "find ", "search in ", "search figma for ",
                    "search notebooklm for ", "search for ", "reload", "refresh")


@dataclass(frozen=True)
class Intent:
    kind: str
    target: str = ""
    query: str = ""
    reason: str = ""


def _clean(value, limit):
    if not isinstance(value, str) or len(value) > limit:
        return None
    if any(unicodedata.category(char).startswith("C") for char in value):
        return None
    value = " ".join(value.strip().split())
    return value or None


def parse_command(text):
    clean = _clean(text, MAX_COMMAND)
    if clean is None:
        return Intent("unknown", reason="Empty, invalid or oversized command.")
    lower = clean.lower()
    lower = ALIASES.get(lower, lower)
    if lower in STOP:
        return Intent("exit")
    if lower == "help":
        return Intent("help")
    # Prefix rules apply only to explicitly named search services, not arbitrary
    # foreground-app hotkeys or a catch-all voice-to-web fallback.
    for prefix, target in SEARCH_PREFIXES.items():
        if lower.startswith(prefix):
            query = _clean(clean[len(prefix):], MAX_QUERY)
            return Intent("search", target, query) if query else Intent("unknown", reason="Invalid search query.")
    if lower.startswith("open "):
        target = lower[5:]
        if target in SITES:
            return Intent("site", target)
        if target in APP_NAMES:
            return Intent("app", target)
        if target in FOLDER_NAMES:
            return Intent("folder", target)
        if target in FILE_EXTENSIONS:
            return Intent("file", target)
    if lower in MEDIA:
        return Intent("media", lower)
    if lower.startswith(BLOCKED_PREFIXES):
        return Intent("blocked", reason="Unsafe or context-dependent action; perform it manually if intended.")
    return Intent("unknown", reason="No exact allowlisted command; clarify using help.")


def _approved_intent(intent):
    if not isinstance(intent, Intent) or intent.reason:
        return False
    if intent.kind == "search":
        return intent.target in SEARCH_URLS and _clean(intent.query, MAX_QUERY) == intent.query and bool(intent.query)
    if intent.query:
        return False
    mapping = {"site": SITES, "app": APP_NAMES, "folder": FOLDER_NAMES,
               "file": FILE_EXTENSIONS, "media": MEDIA}
    return intent.kind in mapping and intent.target in mapping[intent.kind]


def _description(intent):
    if intent.kind == "search":
        return f"Search {intent.target} for: {intent.query} (sent to that website)"
    if intent.kind == "site":
        return f"Open {intent.target} ({SITES[intent.target]})"
    return f"{intent.kind}: {intent.target}"


def _env_key(kind, target):
    return "VOICE_" + kind.upper() + "_" + target.upper().replace(" ", "_")


class LocalExecutor:
    """Only fixed destinations. Never executes a command line or arbitrary keys."""
    def execute(self, intent):
        if not _approved_intent(intent):
            raise ValueError("Action not allowlisted.")
        if intent.kind in ("site", "search"):
            url = SITES[intent.target] if intent.kind == "site" else SEARCH_URLS[intent.target] + quote_plus(intent.query)
            if not webbrowser.open(url):
                raise RuntimeError("Browser unavailable.")
            return
        if os.name != "nt":
            raise RuntimeError("Device actions require Windows.")
        if intent.kind == "media":
            import pyautogui
            pyautogui.press(MEDIA[intent.target], presses=1)
            return
        if intent.kind == "folder":
            path = Path.home() / FOLDER_NAMES[intent.target]
        else:
            configured = os.environ.get(_env_key(intent.kind, intent.target), "")
            if not configured:
                raise ValueError("This destination is not configured.")
            path = Path(configured)
        if not path.is_absolute() or path.drive.startswith("\\\\"):
            raise ValueError("Destination must be an absolute local path.")
        path = path.resolve(strict=True)
        if path.drive.startswith("\\\\"):
            raise ValueError("Network destinations are not supported.")
        if intent.kind == "app":
            if not path.is_file() or path.name.lower() != APP_NAMES[intent.target]:
                raise ValueError("Configured app executable does not match its allowlist entry.")
        elif intent.kind == "file":
            if not path.is_file() or path.suffix.lower() not in FILE_EXTENSIONS[intent.target]:
                raise ValueError("Configured document type is not allowlisted.")
        elif not path.is_dir():
            raise ValueError("Configured folder unavailable.")
        # Only configured local files/folders and matched app names; no shell
        # strings, untrusted arguments, terminal program or arbitrary keyboard shortcuts.
        os.startfile(str(path))


def handle_command(text, *, executor=None, confirm_reader=input, output=print, clock=time.monotonic, active=lambda: True):
    """Compatibility: return False only to end the assistant. No pending replay."""
    intent = parse_command(text)
    if intent.kind == "exit":
        return False
    if intent.kind == "help":
        output("Use 'open <site/app/folder/file>', 'search <service> for <query>', 'volume up', 'volume down', 'mute toggle', or 'exit'.")
        return True
    if not _approved_intent(intent):
        output(f"No action: {intent.reason or 'not allowlisted'}")
        return True
    # A fresh token is bound to this immutable intent and expires. Voice
    # recognition is not active during the separate keyboard confirmation.
    token = secrets.token_hex(3)
    deadline = clock() + CONFIRM_SECONDS
    try:
        approval = confirm_reader(f"{_description(intent)}. Type CONFIRM {token} within 30 seconds to continue: ")
    except (EOFError, KeyboardInterrupt):
        output("Cancelled.")
        return True
    if approval != f"CONFIRM {token}" or clock() >= deadline or not active():
        output("Cancelled; no action taken.")
        return True
    try:
        (executor if executor is not None else LocalExecutor()).execute(intent)
        output("Requested action dispatched.")
    except Exception:
        # Avoid raw provider/device errors and local paths in logs.
        output("Action could not be completed. Check the configured destination.")
    return True
