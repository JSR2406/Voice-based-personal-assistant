"""Local, one-shot voice assistant. Typed mode is private by default."""
import argparse
from pathlib import Path
import os
import sys

from commands import handle_command
from recognizer import listen_once

LOCK_FILE = Path(__file__).resolve().parent / ".voice_lock"


def acquire_lock():
    # Windows only: never request elevation or install global keyboard hooks.
    if os.name != "nt":
        return None
    import msvcrt
    try:
        fh = LOCK_FILE.open("a+b")
    except OSError:
        return None
    try:
        fh.seek(0, os.SEEK_END)
        if fh.tell() == 0:
            fh.write(b"0")
            fh.flush()
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        fh.close()
        return None
    return fh


def release_lock(fh):
    import msvcrt
    try:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    finally:
        fh.close()
    # Keep lock inode stable so concurrent start/stop cannot bypass the lock.


def run_loop(*, cloud_requested=False, read=input, output=print,
             listener=listen_once, router=handle_command, executor=None):
    cloud_consent = False
    output("Voice Automation: typed mode by default; no microphone or speech provider.")
    try:
        if cloud_requested:
            output("Optional cloud speech: a short audio clip is sent to Google's recognition service. "
                   "The app does not save audio/transcripts. Provider retention is not controlled by this app.")
            cloud_consent = read("Type ENABLE CLOUD SPEECH to opt in for this session: ") == "ENABLE CLOUD SPEECH"
            if cloud_consent:
                output("Cloud speech enabled for this session: type /mic to record one short command. "
                       "No background or continuous listening. Type /private to disable cloud speech.")
            else:
                output("Cloud speech not enabled.")
        while True:
            text = read("Command (type help or exit): ").strip()
            if text.lower() == "/private":
                cloud_consent = False
                output("Cloud speech off.")
                continue
            if text.lower() == "/mic":
                if not cloud_consent:
                    output("Microphone disabled; use typed mode.")
                    continue
                text = listener("Recording one short command now…", cloud_consent=True,
                                active=lambda: cloud_consent, output=output)
                if not text:
                    continue
            # Separate typed confirmation; the microphone is closed before
            # every action, so audio cannot approve a command.
            if not router(text, executor=executor, confirm_reader=read, output=output):
                break
    except (KeyboardInterrupt, EOFError):
        output("Assistant stopped; no pending command executed.")
    finally:
        cloud_consent = False


def main():
    cli = argparse.ArgumentParser(description="Local typed/opt-in one-shot cloud speech assistant")
    cli.add_argument("--cloud-speech", action="store_true", help="Offer explicit consent to Google speech for this session.")
    args = cli.parse_args()
    if os.name != "nt":
        print("This desktop launcher requires Windows; offline tests work on other platforms.")
        return 1
    lock = acquire_lock()
    if lock is None:
        print("Assistant already running or lock unavailable. Do not run as administrator.")
        return 1
    try:
        run_loop(cloud_requested=args.cloud_speech)
    finally:
        release_lock(lock)
    return 0


if __name__ == "__main__":
    sys.exit(main())
