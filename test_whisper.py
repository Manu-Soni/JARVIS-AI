
import os
import wave
import pyaudio
from groq import Groq

# Groq AI client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Audio settings
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
CHUNK = 1024
RECORD_SECONDS = 8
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

print(f"Speak now! Recording for {RECORD_SECONDS} seconds...")

frames = []

for _ in range(int(RATE / CHUNK * RECORD_SECONDS)):
    frames.append(
        stream.read(CHUNK, exception_on_overflow=False)
    )

print("Recording completed!")

stream.stop_stream()
stream.close()
audio.terminate()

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
        model="whisper-large-v3-turbo",
        language="en",
        response_format="json",
        temperature=0.0
    )

print("\nWHISPER TRANSCRIPTION:")
print(result.text)

print("\nVoice Engine test completed!")
