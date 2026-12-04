
import os
import wave
import pyaudio
import numpy as np
from groq import Groq

# Groq AI client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Audio settings
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
CHUNK = 1024
SILENCE_LIMIT = 2.0
MAX_RECORD_SECONDS = 30
MIN_RECORD_SECONDS = 0.5
SPEECH_THRESHOLD = 150
DEVICE_INDEX = 1

print("JARVIS VOICE ENGINE 2.0")
print("-----------------------")

audio = pyaudio.PyAudio()

stream = audio.open(
    format=FORMAT,
    channels=CHANNELS,
    rate=RATE,
    input=True,
    input_device_index=DEVICE_INDEX,
    frames_per_buffer=CHUNK
)

print("Listening... Speak whenever you're ready.")

frames = []
speech_started = False
silence_duration = 0
recorded_duration = 0

while recorded_duration < MAX_RECORD_SECONDS:

    data = stream.read(CHUNK, exception_on_overflow=False)
    audio_data = np.frombuffer(data, dtype=np.int16)

    volume = np.sqrt(np.mean(audio_data.astype(float) ** 2))

    if volume > SPEECH_THRESHOLD:
        speech_started = True
        silence_duration = 0
        frames.append(data)

    elif speech_started:
        frames.append(data)
        silence_duration += CHUNK / RATE

    if speech_started:
        recorded_duration += CHUNK / RATE

        if silence_duration >= SILENCE_LIMIT:
            break

stream.stop_stream()
stream.close()
audio.terminate()

if not speech_started or recorded_duration < MIN_RECORD_SECONDS:
    print("No speech detected. Please try again.")
    exit()

print("Recording completed!")

# Save WAV recording
with wave.open("whisper_test.wav", "wb") as file:
    file.setnchannels(CHANNELS)
    file.setsampwidth(2)
    file.setframerate(RATE)
    file.writeframes(b"".join(frames))

print("Sending audio to Groq Whisper...")

# Transcribe audio
with open("whisper_test.wav", "rb") as audio_file:
    result = client.audio.transcriptions.create(
        file=audio_file,
        model="whisper-large-v3",
        language="en",
        response_format="json",
        temperature=0.0
    )

print("\nWHISPER TRANSCRIPTION:")
print(result.text)

print("\nVoice Engine test completed!")
