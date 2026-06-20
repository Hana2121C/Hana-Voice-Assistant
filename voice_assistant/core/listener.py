import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
import sounddevice as sd
import numpy as np
import io
import speech_recognition as sr
import soundfile as sf


class Listener:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.sample_rate = 16000
        self.channels = 1
        try:
            test = sd.query_devices(kind='input')
            print(f"🎤 Microphone found: {test['name']}")
            print("🎤 Listener ready! (using sounddevice)")
        except Exception as e:
            raise RuntimeError(f"No microphone found: {e}")

    def listen(self):
        print("👂 Listening... (speak now)")
        try:
            duration = config.PHRASE_TIME_LIMIT
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='int16'
            )
            sd.wait()

            wav_buffer = io.BytesIO()
            sf.write(wav_buffer, recording, self.sample_rate, format='WAV')
            wav_buffer.seek(0)

            with sr.AudioFile(wav_buffer) as source:
                audio = self.recognizer.record(source)

            print("🔄 Processing speech...")
            text = self.recognizer.recognize_google(
                audio, language=config.LANGUAGE
            )
            print(f"👤 You said: '{text}'")
            return text.lower()

        except sr.UnknownValueError:
            print("❓ Could not understand what you said.")
            return None
        except sr.RequestError as e:
            print(f"🌐 Google STT error: {e}")
            return None
        except Exception as e:
            print(f"❌ Listener error: {e}")
            return None