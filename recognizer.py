""" 
Voice Automation – Speech recognizer module.
Uses microphone + Google Speech Recognition to convert voice to text.
"""

import speech_recognition as sr

recognizer = sr.Recognizer()

def listen_once(prompt: str = "Say a command...") -> str | None:
    """Capture a single voice command and return lowercased text."""
    with sr.Microphone() as source:
        print(prompt)
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        text = text.lower().strip()
        print("Heard:", text)
        return text
    except sr.UnknownValueError:
        print("Didn't catch that.")
    except sr.RequestError as e:
        print("Speech API error:", e)
    return None
