import threading

import pythoncom
import speech_recognition as sr
import win32com.client
from speech_recognition import RequestError, UnknownValueError

from core.memory import get_profile_value


voice_lock = threading.Lock()
stop_speech_event = threading.Event()
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.4


def _map_voice_rate(rate_value):
    try:
        rate_value = int(rate_value)
    except Exception:
        rate_value = 200

    mapped = round((rate_value - 200) / 20)
    return max(-10, min(10, mapped))


def list_voices():
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        voices = speaker.GetVoices()
        return [voices.Item(index).GetDescription() for index in range(voices.Count)]
    finally:
        pythoncom.CoUninitialize()


def _select_voice(speaker):
    selected_voice = str(get_profile_value("voice_name", "")).strip()
    if not selected_voice:
        return

    voices = speaker.GetVoices()
    for index in range(voices.Count):
        voice = voices.Item(index)
        if voice.GetDescription() == selected_voice:
            speaker.Voice = voice
            return


def _speak_offline(text):
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Rate = _map_voice_rate(get_profile_value("voice_rate", 200))
        _select_voice(speaker)
        speaker.Speak(str(text), 1)
        while not speaker.WaitUntilDone(100):
            if stop_speech_event.is_set():
                speaker.Speak("", 2)
                break
    finally:
        pythoncom.CoUninitialize()


def speak(text, on_start=None, on_end=None):
    cleaned_text = str(text).strip()
    if not cleaned_text:
        if on_end:
            on_end()
        return

    if on_start:
        on_start()

    try:
        with voice_lock:
            stop_speech_event.clear()
            _speak_offline(cleaned_text)
    except Exception as offline_error:
        print(f"Offline voice failed: {offline_error}")
        raise
    finally:
        if on_end:
            on_end()


def stop_speaking():
    stop_speech_event.set()


def listen():
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.4)

        for attempt in range(2):
            try:
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=8)
                command = recognizer.recognize_google(audio)  # type: ignore
                print("You:", command)
                return command.lower()
            except sr.WaitTimeoutError:
                print("No voice detected.")
                return ""
            except UnknownValueError:
                print("Could not understand. Listening one more time...")
                if attempt == 0:
                    continue
                return ""
            except RequestError as exc:
                print(f"Speech recognition service error: {exc}")
                return ""
            except Exception as exc:
                print(f"Unexpected error: {exc}")
                return ""

    return ""
