# Voice Automation

Windows 11 local command assistant with structured intent routing. The safe default is typed input; microphone access is disabled until the user explicitly opts into one short cloud-recognition request at a time.

## Supported commands and boundaries

- Open an exact allowlisted website: `open youtube`, `open github`, `open chatgpt`.
- Search a named service: `search google for Python tutorials`, `search github repos for Flask`, `search linkedin jobs for intern`. The displayed query is sent to the named website only after confirmation. YouTube searches navigate to search results; the assistant does not fetch, download or play music.
- Open a specifically configured app or allowed local document/folder, and use fixed single media/volume key actions.
- Type `help` for examples and `exit` to stop.

Every external/device action shows the exact allowlisted destination or query and requires typing a fresh one-time confirmation within 30 seconds. Voice cannot confirm. Wrong, stale, cancelled, unknown, ambiguous and unsupported commands take no action. There is no execution of voice-derived shell strings, arbitrary paths or process arguments. Device execution is Windows-only. Site/app names are exact; speech aliases require the explicit `open` command.

The old blind active-window close/typing/clipboard/screenshot/terminal/run-code/shortcut actions were removed because spoken text cannot identify the affected window or authorize destructive changes. Confirmation cannot enable those operations; perform them manually when intended. The assistant never asks for administrator rights and no global keyboard hook is installed.

## Setup

```bat
python -m venv venv
venv\Scripts\activate
pip install SpeechRecognition PyAudio pyautogui
python main.py
```

Typed mode needs no microphone dependency unless cloud speech is selected. The optional voice mode is launched with `python main.py --cloud-speech`, then you must type `ENABLE CLOUD SPEECH` to consent for that session. Type `/mic` to record one command (wait limit 4 s, phrase limit 6 s, recognition I/O timeout 5 s); the microphone is closed before confirmation. Type `/private` to revoke speech consent. No background listening, audio file or transcript log is created by the application. Opted-in speech audio is sent to Google Speech Recognition; internet access and provider privacy terms apply. This is not an offline speech model. A user may still see a command preview in their own terminal before confirming; do not speak or type confidential search queries.

### Local destination configuration

Website allowlists are defined in `commands.py`. App and file paths are disabled until explicitly configured by the operator through process environment variables, for example:

- `VOICE_APP_CHROME`: absolute local path to `chrome.exe`.
- `VOICE_APP_VS_CODE`: absolute local path to `Code.exe`.
- `VOICE_FILE_RESUME`: absolute local path to the specific PDF or DOCX.

The launcher checks matching app basenames and permitted document suffixes. Standard folders are resolved against the current Windows user's home directory. No absolute, relative or executable path may come from spoken command text; no arbitrary command arguments are accepted. Keep operator configuration trusted. Non-Windows launcher exits without executing device actions.

## Offline verification

```shell
python -m unittest discover -s tests -v
```

Tests use only mocked microphones/recognition, typed input, a no-op command executor, and source checks; no microphone capture, cloud provider request, browser navigation, device actions or user files are accessed. Real Windows driver/hotkey-free console, app resolution, provider availability and privacy/latency checks remain separate release gates. This is a local, single-user prototype, not authenticated multi-user voice control.
