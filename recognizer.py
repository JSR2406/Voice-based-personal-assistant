"""One-shot microphone capture, explicitly opted into Google cloud speech.

Default mode never opens a microphone. Audio is not saved by this module and
recognized text is not logged. Google receives opted-in audio for recognition.
"""
CAPTURE_WAIT_SECONDS = 4
PHRASE_LIMIT_SECONDS = 6
NETWORK_TIMEOUT_SECONDS = 5
MAX_TRANSCRIPT = 240


def listen_once(prompt="Press Enter to record a short command.",
                *, cloud_consent=False, active=lambda: True,
                speech_module=None, recognizer_factory=None, microphone_factory=None,
                output=print):
    if not cloud_consent or not active():
        return None
    try:
        if speech_module is None:
            import speech_recognition as speech_module
        recognizer = (recognizer_factory or speech_module.Recognizer)()
        recognizer.operation_timeout = NETWORK_TIMEOUT_SECONDS
        with (microphone_factory or speech_module.Microphone)() as source:
            output(prompt)
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            audio = recognizer.listen(source, timeout=CAPTURE_WAIT_SECONDS,
                                      phrase_time_limit=PHRASE_LIMIT_SECONDS)
        # Recheck consent/cancellation after the bounded capture, before upload.
        if not active():
            return None
        text = recognizer.recognize_google(audio, language="en-IN")
        if not active() or not isinstance(text, str) or len(text) > MAX_TRANSCRIPT:
            return None
        return text.strip() or None
    except (KeyboardInterrupt, EOFError):
        return None
    except Exception:
        # No transcripts, audio, credentials, raw provider or device exception.
        output("Speech capture or recognition unavailable. Try again or type a command.")
        return None
