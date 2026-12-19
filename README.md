# 🎙️ Voice Automation

A Python-based voice automation system for Windows 11 that listens to your microphone, converts speech to text using Google Speech Recognition, and maps voice commands to real system actions.

## Features

- **Open websites** — YouTube, Google, GitHub, LinkedIn, Perplexity, ChatGPT, Gemini, Figma, NotebookLM, LeetCode, GFG, Drive, Gmail, and more
- **Smart search** — "search YouTube for lo-fi beats", "search GitHub repos for flask", "search LinkedIn jobs for intern"
- **Play music** — "play Shape of You on YouTube Music" → opens YTM search instantly
- **Open/close apps** — VS Code, Chrome, Spotify, WhatsApp, PyCharm, Notepad
- **Close tabs/windows** — "close github" (Ctrl+W), "close chrome" (Alt+F4)
- **System controls** — volume, mute, media keys, lock screen, screenshots (region & file)
- **Window management** — snap, minimize, maximize, virtual desktops
- **Browser controls** — new tab, close tab, back, forward, zoom
- **Text editing** — copy, cut, paste, undo, redo, save, find, replace, format (VS Code)
- **Coding helpers** — comment line, run code, new terminal, global search
- **Speech aliases** — handles common mis-recognitions (e.g. "publicity" → Perplexity, "lead code" → LeetCode)

## Project Structure

```
voice_automation/
├── main.py          # Entry point — hotkey loop (Ctrl+Shift+V to toggle)
├── recognizer.py    # Microphone capture + Google Speech-to-Text
├── commands.py      # Full command router, helpers, SITES/APPS/ALIASES config
├── run_assistant.bat# One-click launcher (edit path inside before use)
└── .gitignore
```

## Setup

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install SpeechRecognition PyAudio pyautogui keyboard

# 3. Run
python main.py
```

> **Toggle listening:** `Ctrl+Shift+V`  
> **Stop assistant:** say `"exit"` or `"quit"`

## Configuration

Edit the top section of `commands.py` to set your own paths:

| Variable | What to update |
|---|---|
| `APPS` | Paths to Chrome, VS Code, Spotify, WhatsApp, etc. |
| `FOLDERS` | Your Downloads, Documents, Desktop, Projects paths |
| `FILES` | Your timetable, resume, CGPA file paths |
| `SITES["college portal"]` | Your college portal URL |
| `SITES["antigravity"]` | Your Antigravity URL |

## Requirements

- Python 3.10+
- Windows 11
- Working microphone
- Internet connection (Google Speech API)

## Engineering review

| Implementation area | Code or documentation |
| --- | --- |
| Assistant entry | [`main.py`](main.py) |
| Voice input | [`recognizer.py`](recognizer.py) |
| Desktop command mapping | [`commands.py`](commands.py) |
| Windows launcher | [`run_assistant.bat`](run_assistant.bat) |

Use an isolated local workspace and review recognized commands before allowing actions. Document microphone and OS assumptions.

For code review, open a scoped [issue](https://github.com/JSR2406/Voice-based-personal-assistant/issues) or [pull request](https://github.com/JSR2406/Voice-based-personal-assistant/pulls) with a reproducible case and the relevant verification result.
