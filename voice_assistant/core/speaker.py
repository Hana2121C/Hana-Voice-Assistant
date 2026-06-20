
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
import pyttsx3


class Speaker:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate',   config.TTS_RATE)
        self.engine.setProperty('volume', config.TTS_VOLUME)
        # Pick best available voice
        voices = self.engine.getProperty('voices')
        if voices:
            for v in voices:
                if 'zira' in v.name.lower() or 'female' in v.name.lower():
                    self.engine.setProperty('voice', v.id)
                    break
            else:
                self.engine.setProperty('voice', voices[0].id)
        print("🔊 Speaker ready!")

    def speak(self, text: str):
        if not text or not text.strip():
            return
        print(f"🔊 {config.ASSISTANT_NAME}: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
