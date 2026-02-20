"""
Voice Automation – Main entrypoint.
Runs hotkey-controlled loop that listens and routes commands.
Single-instance lock prevents duplicate processes.
"""

import time
import sys
import os
import msvcrt

try:
    import keyboard
except ImportError:
    print("[ERROR] 'keyboard' package not found. Run: pip install keyboard")
    sys.exit(1)

from recognizer import listen_once
from commands import handle_command

# ── Single-instance lock ──────────────────────────────────────────────────────
LOCK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".voice_lock")

def acquire_lock():
    """Open (or create) a lock file and lock it exclusively. Returns the file handle."""
    fh = open(LOCK_FILE, "w")
    try:
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        fh.close()
        return None
    return fh

def release_lock(fh):
    try:
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    fh.close()
    try:
        os.remove(LOCK_FILE)
    except OSError:
        pass

# ── Listening state ───────────────────────────────────────────────────────────
listening = False

def toggle_listening():
    global listening
    listening = not listening
    state = "ON  🎤" if listening else "OFF 🔇"
    print(f"\n[Voice Assistant] Listening: {state}")

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    lock_handle = acquire_lock()
    if lock_handle is None:
        print("[ERROR] Another instance of Voice Assistant is already running.")
        print("        Close the existing window first, then try again.")
        input("Press Enter to exit...")
        sys.exit(1)

    try:
        keyboard.add_hotkey("ctrl+shift+v", toggle_listening)
    except Exception as e:
        print(f"[ERROR] Could not register hotkey: {e}")
        print("        Try running this script as Administrator.")
        release_lock(lock_handle)
        sys.exit(1)

    print("=" * 45)
    print("   Voice Automation System - Ready")
    print("=" * 45)
    print("  Ctrl+Shift+V  →  Toggle listening ON/OFF")
    print("  Say 'exit' or 'quit' to stop the loop.")
    print("=" * 45)
    print()

    try:
        while True:
            if not listening:
                time.sleep(0.2)
                continue

            text = listen_once("Say a command...")
            if text is None:
                continue

            if not handle_command(text):
                print("\n[Voice Assistant] Goodbye!")
                break
    except KeyboardInterrupt:
        print("\n[Voice Assistant] Interrupted (Ctrl+C).")
    finally:
        keyboard.unhook_all_hotkeys()
        release_lock(lock_handle)

if __name__ == "__main__":
    main()
