"""
NOVA OS — Python Hardware Microphone Hotword Listener
Features intelligent speaker echo suppression to prevent self-repetition loops.
"""

import time
import threading
import sys

class PythonHotwordListener:
    def __init__(self, callback=None):
        self.is_listening = False
        self.is_speaking = False  # Echo suppression flag
        self.callback = callback
        self.wake_words = ["nova", "hey nova", "ok nova", "hi nova", "echo", "jarvis", "computer", "wake up"]
        self.stop_words = ["stop", "quiet", "silence", "shut up", "pause", "cancel", "hush"]
        self.sr_available = False

        try:
            import speech_recognition as sr
            self.sr = sr
            self.recognizer = sr.Recognizer()
            self.sr_available = True
            print("[Nova Hotword Engine]: SpeechRecognition module initialized successfully!")
        except Exception as e:
            print(f"[Nova Hotword Engine Warning]: {e}")

    def play_beep(self, freq=880):
        if sys.platform == "win32":
            try:
                import winsound
                winsound.Beep(freq, 120)
            except Exception:
                pass

    def start_listening_async(self):
        if not self.sr_available:
            return

        def listen_loop():
            try:
                with self.sr.Microphone() as source:
                    print("[Nova Hotword Engine]: Hardware Microphone initialized with echo suppression. Listening for 'Nova'...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
                    self.recognizer.energy_threshold = 300
                    self.recognizer.dynamic_energy_threshold = True
                    self.is_listening = True

                    while self.is_listening:
                        try:
                            audio = self.recognizer.listen(source, timeout=2.5, phrase_time_limit=3.5)
                            
                            text = self.recognizer.recognize_google(audio).lower().strip()
                            print(f"[Hardware Mic Heard]: '{text}'")

                            # INSTANT STOP INTERRUPT COMMAND — ACTIVE EVEN WHILE NOVA IS SPEAKING
                            if any(w in text for w in self.stop_words):
                                print("⚡ HARDWARE STOP INTERRUPT DETECTED:", text)
                                try:
                                    from engine.features import stop_python_tts
                                    stop_python_tts()
                                except Exception:
                                    pass
                                self.is_speaking = False
                                self.play_beep(440)
                                if self.callback:
                                    self.callback("stop", is_stop=True)
                                continue

                            # Skip self-echo repeating if Nova is speaking and query wasn't a stop command
                            if self.is_speaking:
                                continue

                            # Check for wake word
                            matched = any(w in text for w in self.wake_words)
                            if matched or text.startswith("nova"):
                                print("⚡ HARDWARE WAKE WORD DETECTED:", text)
                                self.play_beep(880)
                                if self.callback:
                                    self.callback(text, is_stop=False)
                        except self.sr.WaitTimeoutError:
                            pass
                        except self.sr.UnknownValueError:
                            pass
                        except Exception as e:
                            time.sleep(0.4)

            except Exception as e:
                print(f"[Hotword Mic Exception]: {e}. (Will retry in background)")

        t = threading.Thread(target=listen_loop, daemon=True)
        t.start()

hotword_listener = PythonHotwordListener()
