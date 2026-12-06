
# ==========================================
# PROJECT: J.A.R.V.I.S.
# DAY 4: Voice Recognition Enabled Assistant
# ==========================================

from datetime import datetime
import subprocess
from unittest import result
import speech_recognition as sr
import webbrowser
import os
from groq import Groq
from urllib.parse import quote_plus
import psutil
from ctypes import cast, POINTER
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyaudio
import numpy as np
import wave
import json
import io
from web_intelligence import research_web



# JARVIS SPEAKING FUNCTION
def speak(text):
    print("JARVIS:", text)

    safe_text = text.replace("'", "''")

    powershell_script = f"""
    Add-Type -AssemblyName System.Speech
    $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $voice.Rate = 0
    $voice.Volume = 100
    $voice.Speak('{safe_text}')
    $voice.Dispose()
    """

    subprocess.run(
        ["powershell", "-NoProfile", "-Command", powershell_script],
        check=False,
        creationflags=subprocess.CREATE_NO_WINDOW
    )


# BROWSER CONTROL
def open_website(website):
    webbrowser.open(website)



# APPLICATION CONTROL
def open_application(app_name):

    if app_name == "notepad":
        subprocess.Popen(["notepad.exe"])

    elif app_name == "calculator":
        subprocess.Popen(["calc.exe"])

    elif app_name == "vscode":
        vscode_path = r"C:\Users\Asus\AppData\Local\Programs\Microsoft VS Code\Code.exe"

        subprocess.Popen([vscode_path])

# SYSTEM VOLUME CONTROL

def increase_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    current_volume = volume.GetMasterVolumeLevelScalar()
    new_volume = min(current_volume + 0.10, 1.0)

    volume.SetMasterVolumeLevelScalar(new_volume, None)
    speak("Volume increased.")

def decrease_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    current_volume = volume.GetMasterVolumeLevelScalar()
    new_volume = max(current_volume - 0.10, 0.0)

    volume.SetMasterVolumeLevelScalar(new_volume, None)
    speak("Volume decreased.")

def mute_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    volume.SetMute(1, None)
    speak("Volume muted.")

def unmute_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    volume.SetMute(0, None)
    speak("Volume unmuted.")

def check_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    current_volume = volume.GetMasterVolumeLevelScalar()
    volume_percent = round(current_volume * 100)

    speak(f"The current volume is {volume_percent} percent.")
    


# BATTERY STATUS
def battery_status():

    battery = psutil.sensors_battery()

    if battery is None:
        speak("Sorry, I cannot detect a battery.")
        return

    percentage = battery.percent

    if battery.power_plugged:
        speak(f"Your laptop is plugged in. Battery is at {percentage} percent.")
    else:
        speak(f"Your laptop battery is at {percentage} percent.")


def system_status():
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")
    battery = psutil.sensors_battery()

    free_gb = disk.free / (1024 ** 3)

    print("\n----- SYSTEM STATUS -----")
    print(f"CPU Usage: {cpu_usage}%")
    print(f"RAM Usage: {memory.percent}%")
    print(f"C Drive Free: {free_gb:.1f} GB")

    if battery is not None:
        print(f"Battery: {battery.percent}%")
        if battery.power_plugged:
            print("Power: Plugged in")
        else:
            print("Power: Not plugged in")
    else:
        print("Battery: Not detected")

    speak(
        f"System status. CPU usage is {cpu_usage} percent. "
        f"Memory usage is {memory.percent} percent. "
        f"Your C drive has {free_gb:.1f} gigabytes free."
    )

    if battery is not None:
        if battery.power_plugged:
            speak(f"Battery is at {battery.percent} percent and the laptop is plugged in.")
        else:
            speak(f"Battery is at {battery.percent} percent and the laptop is not plugged in.")


def check_running_apps():
    running_processes = []

    for process in psutil.process_iter(["name", "memory_info"]):
        try:
            name = process.info["name"]
            memory_info = process.info["memory_info"]

            if name and memory_info:
                memory_mb = memory_info.rss / (1024 ** 2)
                running_processes.append((name, memory_mb))

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    running_processes.sort(key=lambda item: item[1], reverse=True)
    top_processes = running_processes[:10]

    print("\n----- TOP RUNNING PROCESSES -----")

    for name, memory_mb in top_processes:
        print(f"{name} â€” {memory_mb:.1f} MB")

    if top_processes:
        app_names = [name for name, _ in top_processes[:3]]
        speak("Here are some of the apps using the most memory: " + ", ".join(app_names))
    else:
        speak("Sorry, I couldn't retrieve the running processes.")


# FIND AN APP BEFORE CLOSING IT
def request_close_app(app_name):
    global pending_close_process

    app_processes = {
        "notepad": ["notepad.exe"],
        "calculator": ["calculator.exe", "calc.exe"],
        "vscode": ["code.exe"],
        "chrome": ["chrome.exe"],
        "edge": ["msedge.exe"],
        "firefox": ["firefox.exe"]
    }

    app_name = app_name.lower().strip()

    if app_name not in app_processes:
        speak("I don't know how to close that app yet.")
        return

    matching_processes = []

    for process in psutil.process_iter(["name", "pid"]):
        try:
            process_name = process.info["name"]

            if process_name and process_name.lower() in app_processes[app_name]:
                matching_processes.append(process)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not matching_processes:
        speak(f"I couldn't find {app_name} running.")
        return

    pending_close_process = matching_processes[0].pid
    speak(f"I found {app_name}. Are you sure you want me to close it? Say yes please to confirm, or say no thanks or cancel to cancel.")

# INTRODUCTION
def introduce_jarvis():
    print("=" * 45)
    print("       J.A.R.V.I.S. AI ASSISTANT")
    print("=" * 45)

    speak("Hello! I am online. How can I help you?")



# ==========================================
# SMART COMMAND PROCESSOR
# DAY 7
# ==========================================

def get_brightness():
    command = (
        "(Get-CimInstance -Namespace root/WMI "
        "-ClassName WmiMonitorBrightness).CurrentBrightness"
    )

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    if result.returncode != 0 or not result.stdout.strip():
        speak("Sorry, I couldn't read the brightness.")
        return None

    return int(result.stdout.strip())


def set_brightness(level):
    level = max(0, min(100, level))

    command = (
        "$monitor = Get-CimInstance -Namespace root/WMI "
        "-ClassName WmiMonitorBrightnessMethods; "
        f"Invoke-CimMethod -InputObject $monitor "
        f"-MethodName WmiSetBrightness "
        f"-Arguments @{{ Timeout = 1; Brightness = {level} }}"
    )

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        speak(f"Brightness set to {level} percent.")
    else:
        speak("Sorry, I couldn't change the brightness.")


def increase_brightness():
    current = get_brightness()
    if current is not None:
        set_brightness(min(100, current + 10))


def decrease_brightness():
    current = get_brightness()
    if current is not None:
        set_brightness(max(0, current - 10))


def check_brightness():
    current = get_brightness()
    if current is not None:
        speak(f"Brightness is at {current} percent.")


def check_wifi_status():
    command = (
        "Get-NetConnectionProfile | "
        "Select-Object -First 1 -Property Name, IPv4Connectivity | "
        "ForEach-Object { \"$($_.Name)|$($_.IPv4Connectivity)\" }"
    )

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    output = result.stdout.strip()

    if result.returncode != 0 or not output:
        speak("I couldn't find an active network connection.")
        return

    network_name, connectivity = output.split("|", 1)

    if connectivity.lower() == "internet":
        speak(f"You are connected to {network_name}. Internet access is available.")
    else:
        speak(f"You are connected to {network_name}, but internet access may be unavailable.")


def lock_computer():
    speak("Locking your computer.")
    subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])

def open_folder(folder_name):
    if folder_name.lower() == "desktop":
        folder_path = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
    else:
        folder_path = os.path.join(os.path.expanduser("~"), folder_name)

    if os.path.exists(folder_path):
        speak(f"Opening {folder_name}.")
        os.startfile(folder_path)
    else:
        speak(f"I couldn't find the {folder_name} folder.")

def take_screenshot():
    try:
        from PIL import ImageGrab

        pictures_folder = os.path.join(
        os.path.expanduser("~"), "OneDrive", "Pictures")  
        os.makedirs(pictures_folder, exist_ok=True)

        filename = datetime.now().strftime("JARVIS_Screenshot_%Y-%m-%d_%H-%M-%S.png")
        screenshot_path = os.path.join(pictures_folder, filename)

        screenshot = ImageGrab.grab()
        screenshot.save(screenshot_path)

        speak("Screenshot captured and saved in your Pictures folder.")
        print(f"Screenshot saved to: {screenshot_path}")

    except Exception as error:
        print("Screenshot error:", error)
        speak("Sorry, I couldn't take the screenshot.")

pending_power_action = None
pending_close_process = None

def check_cpu_usage():
    cpu_usage = psutil.cpu_percent(interval=1)
    speak(f"Your CPU usage is {cpu_usage} percent.")
    print(f"CPU Usage: {cpu_usage}%")

def check_memory_usage():
    memory = psutil.virtual_memory()
    memory_used = memory.percent
    speak(f"Your memory usage is {memory_used} percent.")
    print(f"Memory Usage: {memory_used}%")

def check_disk_space():
    disk = psutil.disk_usage("C:\\")

    total_gb = disk.total / (1024 ** 3)
    used_gb = disk.used / (1024 ** 3)
    free_gb = disk.free / (1024 ** 3)

    speak(f"Your C drive has {free_gb:.1f} gigabytes free.")
    print(f"C Drive Total: {total_gb:.1f} GB")
    print(f"C Drive Used: {used_gb:.1f} GB")
    print(f"C Drive Free: {free_gb:.1f} GB")
    print(f"Disk Usage: {disk.percent}%")


MEMORY_FILE = "jarvis_memory.json"
MAX_HISTORY_MESSAGES = 10

def load_conversation_history():
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "r", encoding="utf-8") as file:
                history = json.load(file)

            if isinstance(history, list):
                return [
                    message for message in history
                    if isinstance(message, dict)
                    and message.get("role") in ("user", "assistant")
                    and isinstance(message.get("content"), str)
                ][-MAX_HISTORY_MESSAGES:]

    except (json.JSONDecodeError, OSError) as error:
        print("Memory loading error:", error)

    return []


conversation_history = load_conversation_history()


def save_conversation_history():
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as file:
            json.dump(
                conversation_history,
                file,
                indent=4,
                ensure_ascii=False
            )

    except OSError as error:
        print("Memory saving error:", error)


def ask_groq(question):
    try:
        client = Groq(api_key=os.environ["GROQ_API_KEY"])

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are JARVIS, an intelligent personal AI assistant. "
                        "Be natural, helpful, confident, and conversational. "
                        "Understand follow-up questions using conversation history. "
                        "Answer briefly in 2 to 4 simple sentences by default. "
                        "Avoid unnecessary headings and long paragraphs. "
                        "Give more detail when requested. "
                        "Never claim to perform an action unless it was actually performed."
                    )
                }
            ] + conversation_history + [
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        answer = response.choices[0].message.content

        if not answer:
            return "I couldn't generate a response. Please try again."

        answer = answer.strip()

        conversation_history.extend([
            {
                "role": "user",
                "content": question
            },
            {
                "role": "assistant",
                "content": answer
            }
        ])

        conversation_history[:] = conversation_history[-MAX_HISTORY_MESSAGES:]

        save_conversation_history()

        return answer

    except Exception as error:
        print("Groq error:", error)
        return "Sorry, I couldn't get an answer from my AI service right now."



def process_command(command):

    global pending_power_action, pending_close_process

    command = command.lower().strip()
    command = command.replace("-", " ")

    # Remove JARVIS wake word
    command = command.replace("jarvis", "", 1).strip(" ,.!?")

    # Remove leftover "jar" from speech recognition
    if command.endswith(" jar"):
        command = command[:-4].strip()

    # Remove common polite phrases
    prefixes = [
        "hey can you ",
        "can you ",
        "could you ",
        "would you ",
        "please ",
        "tell me ",
        "hey "
    ]

    # Keep removing prefixes until none match
    while True:
        found = False

        for prefix in prefixes:
            if command.startswith(prefix):
                command = command[len(prefix):].strip()
                found = True
                break

        if not found:
            break

            # Normalize common speech variations
    command = command.replace("r u", "are you")
    command = command.replace("how r you", "how are you")
    command = command.replace("hu r u", "how are you")
    command = command.replace("how r u", "how are you")


    # CLOSE-APP CONFIRMATION
    if pending_close_process is not None:
        if command in ["yes", "yes please", "confirm", "do it"]:
            try:
                process = psutil.Process(pending_close_process)
                process.terminate()
                process.wait(timeout=5)
                speak("The app has been closed.")
            except psutil.NoSuchProcess:
                speak("That app is no longer running.")
            except psutil.AccessDenied:
                speak("I don't have permission to close that app.")
            except psutil.TimeoutExpired:
                speak("The app did not close in time. I did not force it to close.")
            finally:
                pending_close_process = None

            return True

        elif command in ["no", "no thanks", "cancel", "cancel it", "no cancel it"]:
            pending_close_process = None
            speak("Cancelled. I won't close the app.")
            return True

        else:
            speak("Please say yes to confirm, or no to cancel.")
            return True

        
    # SHUTDOWN / RESTART CONFIRMATION
    if pending_power_action is not None:
        if command in ["yes", "yes please", "confirm", "do it"]:
            if pending_power_action == "shutdown":
                speak("Confirmed. Your computer will shut down in 30 seconds.")
                subprocess.run(["shutdown", "/s", "/t", "30"])
            elif pending_power_action == "restart":
                speak("Confirmed. Your computer will restart in 30 seconds.")
                subprocess.run(["shutdown", "/r", "/t", "30"])

            pending_power_action = None
            return True

        elif command in ["no", "no thanks", "cancel", "cancel it", "no cancel it"]:
            speak("Cancelled. Nothing will happen.")
            pending_power_action = None
            return True

        else:
            speak("Please say yes to confirm, or say no thanks or cancel to cancel.")
            return True
      # POWER COMMANDS
    elif command in ["shut down computer", "shutdown computer", "shut down pc", "shutdown pc"]:
        pending_power_action = "shutdown"
        speak("Are you sure you want me to shut down your computer? Say yes to confirm, or say no thanks or cancel to cancel.")
        return True

    elif command in ["restart computer", "restart pc", "reboot computer", "reboot pc"]:
        pending_power_action = "restart"
        speak("Are you sure you want me to restart your computer? Say yes to confirm, or say no thanks or cancel to cancel.")
        return True

    elif command in ["cancel shutdown", "abort shutdown"]:
        subprocess.run(["shutdown", "/a"])
        pending_power_action = None
        speak("I attempted to cancel any scheduled shutdown.")
        return True

        
    # GREETINGS


    if command in ["hello", "hi", "hey"]:
        speak("Hello! Nice to see you.")

    # CONVERSATION
    elif command in [
        "how are you",
        "how are you doing",
        "hows everything going",
        "how everything going",
        "house everything going",
        "are you doing okay",
        "are you doing ok",
        "are you okay",
        "are you ok",
        "how are things"
    ]:
        speak("All systems are working perfectly!")

    elif command in ["who are you", "what are you"]:
        speak("I am JARVIS, your personal AI assistant.")

    elif command in ["what is your name", "your name"]:
        speak("My name is JARVIS!")

    # TIME
    elif command in [
        "time",
        "what time is it",
        "tell me the time",
        "what is the current time",
        "current time",
        "tell me the current time",
        "is the current time"
    ]:
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}.")

    # DATE
    elif command in ["date", "what is the date", "tell me the date", "today's date"]:
        current_date = datetime.now().strftime("%d %B %Y")
        speak(f"Today's date is {current_date}.")

    # HELP
    elif command in ["help", "show commands", "what can you do"]:
        speak("Here are some things I can do.")

        print("\nAVAILABLE COMMANDS")
        print("------------------")
        print("Hello")
        print("How are you")
        print("What time is it")
        print("What is the date")
        print("Open Google")
        print("Open YouTube")
        print("Open ChatGPT")
        print("Search for something")
        print("Open Notepad")
        print("Open Calculator")
        print("Open VS Code")
        print("Battery status")
        print("Exit")
        print("Increase brightness")
        print("Decrease brightness")
        print("Check brightness")
        print("Set brightness to 50 percent")
        print("Check CPU usage")
        print("Check RAM / memory usage")
        print("Check disk space / storage")

    # EXIT
    elif command in ["exit", "quit", "shutdown jarvis", "stop"]:
        speak("Shutting down. Goodbye!")
        return False

    # WEBSITE CONTROL
    elif command in ["open google", "google"]:
        speak("Opening Google.")
        open_website("https://www.google.com")

    elif command in ["open youtube", "youtube"]:
        speak("Opening YouTube.")
        open_website("https://www.youtube.com")

    elif command in ["open chatgpt", "chatgpt"]:
        speak("Opening ChatGPT.")
        open_website("https://chatgpt.com")

    elif command.startswith(("research ", "search the web for ", "look up online ")):
        if command.startswith("research "):
            query = command[len("research "):].strip()
        elif command.startswith("search the web for "):
            query = command[len("search the web for "):].strip()
        else:
            query = command[len("look up online "):].strip()

        if not query:
            speak("What would you like me to research?")
        else:
            speak("Searching the web and checking sources. Please wait.")
            result = research_web(query)

            if result.get("error"):
                print("JARVIS RESEARCH ERROR:", result["error"])
                speak("I couldn't complete the research. Please try again.")
            else:
                print("\nJARVIS RESEARCH REPORT\n")
                print(result.get("report", ""))

                print("\nSOURCES")
                for source in result.get("sources", []):
                    print(f"[Source {source.get('number', '')}] {source.get('title', '')}")
                    print(source.get('url', ''))

            if "report has been withheld" in result.get("report", "").lower():
                speak("Research finished, but I couldn't verify all claims. I've withheld the report to avoid inaccurate information.")
            else:
                speak("Research is complete. I've displayed the findings and source links.")

                
    # GOOGLE SEARCH
    elif command.startswith(("search google for ", "search for ", "search ")):
        if command.startswith("search google for "):
            query = command[len("search google for "):].strip()
        elif command.startswith("search for "):
            query = command[len("search for "):].strip()
        else:
            query = command[len("search "):].strip()

        if query:
            speak(f"Searching Google for {query}")
            search_url = "https://www.google.com/search?q=" + quote_plus(query)
            open_website(search_url)
        else:
            speak("What would you like me to search for?")


    # APPLICATION CONTROL
    elif command in ["open notepad", "start notepad", "launch notepad"]:
        speak("Opening Notepad.")
        open_application("notepad")

    elif command in ["open calculator", "start calculator", "launch calculator"]:
        speak("Opening Calculator.")
        open_application("calculator")

    elif command in [
        "open vscode",
        "open vs code",
        "open visual studio code",
        "start vscode",
        "launch vscode"
    ]:
        speak("Opening Visual Studio Code.")
        open_application("vscode")

    # BATTERY STATUS
    elif command in [
    "battery",
    "battery status",
    "check battery",
    "how much battery is left",
    "what's my battery",
    "what is my battery",
    "what's my battery level",
    "what is my battery level"
]:
        battery_status()

        # CPU USAGE
    elif command in [
        "cpu usage",
        "check cpu",
        "check cpu usage",
        "cpu status",
        "how much cpu is being used",
        "let me check my cpu usage",
        "what is my cpu usage"
    ]:
        check_cpu_usage()

        # MEMORY / RAM USAGE
    elif command in [
        "memory usage",
        "check memory",
        "check memory usage",
        "ram usage",
        "check ram",
        "check ram usage",
        "memory status",
        "check my ram usage",
        "let me check my ram usage",
        "what is my ram usage"
    ]:
        check_memory_usage()

        # DISK SPACE
    elif command in [
        "disk space",
        "check disk space",
        "storage status",
        "check storage",
        "check c drive",
        "c drive space"
    ]:
        check_disk_space()

    elif command in ["system status", "check system status", "computer status"]:
        system_status()

    elif command in ["what's running", "what is running", "show running apps", "check running apps"]:
        check_running_apps()

    elif command.startswith("close "):
        app_name = command.replace("close ", "", 1).strip()
        request_close_app(app_name)


    # UNKNOWN COMMAND
    # SYSTEM VOLUME CONTROL
    elif command in [
    "increase volume",
    "volume up",
    "raise volume"
]:
         increase_volume()

    elif command in [
    "decrease volume",
    "volume down",
    "lower volume"
]:
      decrease_volume()

    elif command in [
    "mute",
    "mute volume"
]:
     mute_volume()

    elif command in [
    "unmute",
    "unmute volume"
]:
     unmute_volume()

    elif command in [
        "check volume",
        "volume status",
        "what is the volume"
    ]:
        check_volume()

        # SCREEN BRIGHTNESS CONTROL
    elif command in ["increase brightness", "brightness up", "raise brightness"]:
        increase_brightness()

    elif command in ["decrease brightness", "brightness down", "lower brightness"]:
        decrease_brightness()

    elif command in ["check brightness", "brightness status", "what is the brightness"]:
        check_brightness()

    elif command.startswith("set brightness to "):
        value = command.replace("set brightness to ", "", 1)
        value = value.replace(" percent", "").replace("%", "").strip()
        if value.isdigit():
            set_brightness(int(value))
        else:
            speak("Please tell me a brightness level from 0 to 100.")

    elif command in [
        "wifi status",
        "check wifi",
        "check wi fi",
        "am i connected to wifi",
        "network status",
        "wi fi status",
        "active wifi",
        "active wi fi",
        "am i connected to wi fi",
        "are we connected to wi fi",
        "internet status",
        "mi connected to wi fi",
        "what is my internet status",
        "check my internet status"
    ]:
        check_wifi_status()

    elif command in [
        "lock computer",
        "lock my computer",
        "lock pc",
        "lock my pc",
        "lock it",
        "lock this computer",
        "lock this pc",
        "lock my screen",
        "lock the screen",
        "lock the pc",
        "secure my computer",
        "secure the pc",
        "bye bye pc",
        "bye bye chhammo",
    ]:
        lock_computer()

    elif command in ["open downloads", "open my downloads"]:
        open_folder("Downloads")

    elif command in ["open documents", "open my documents"]:
        open_folder("Documents")

    elif command in ["open desktop", "open my desktop"]:
        open_folder("Desktop")

    elif command in [
        "take screenshot",
        "take a screenshot",
        "capture screen",
        "capture screenshot",
        "screenshot"
    ]:
        take_screenshot()

# UNKNOWN COMMAND
   # UNKNOWN COMMAND â€” ASK GEMINI
    else:
        answer = ask_groq(command)
        speak(answer)

    return True


# VOICE RECOGNITION
def listen():
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100
    CHUNK = 1024

    SILENCE_LIMIT = 2.0
    NO_SPEECH_LIMIT = 5.0
    MAX_RECORD_SECONDS = 30
    SPEECH_THRESHOLD = 500
    DEVICE_INDEX = 1

    audio = pyaudio.PyAudio()
    stream = None
    frames = []

    try:
        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            input_device_index=DEVICE_INDEX,
            frames_per_buffer=CHUNK
        )

        print("\nJARVIS: Listening...")

        speech_started = False
        silence_duration = 0
        recorded_duration = 0
        no_speech_duration = 0
        

        while recorded_duration < MAX_RECORD_SECONDS:
            data = stream.read(
                CHUNK,
                exception_on_overflow=False
            )

            audio_data = np.frombuffer(data, dtype=np.int16)
            volume = np.sqrt(
                np.mean(audio_data.astype(float) ** 2)
            )

            if volume > SPEECH_THRESHOLD:
                speech_started = True
                silence_duration = 0
                frames.append(data)

            elif speech_started:
                frames.append(data)
                silence_duration += CHUNK / RATE

            else:
                no_speech_duration += CHUNK / RATE

            if not speech_started and no_speech_duration >= NO_SPEECH_LIMIT:
                break

            if speech_started:
                recorded_duration += CHUNK / RATE

                if silence_duration >= SILENCE_LIMIT:
                    break

    except Exception as error:
        print("JARVIS: Recording error:", error)
        speak("There is a problem recording your voice.")
        return ""

    finally:
        if stream is not None:
            stream.stop_stream()
            stream.close()

        audio.terminate()

    if not speech_started:
        print("JARVIS: No speech detected.")
        return ""

    print("JARVIS: Recording completed. Processing...")

    try:
        wav_buffer = io.BytesIO()

        with wave.open(wav_buffer, "wb") as wav_file:
            wav_file.setnchannels(CHANNELS)
            wav_file.setsampwidth(2)
            wav_file.setframerate(RATE)
            wav_file.writeframes(b"".join(frames))

        wav_buffer.seek(0)
        wav_buffer.name = "recording.wav"

        client = Groq(
            api_key=os.environ["GROQ_API_KEY"]
        )

        result = client.audio.transcriptions.create(
            file=("recording.wav", wav_buffer.read(), "audio/wav"),
            model="whisper-large-v3",
            language="en",
            response_format="json",
            temperature=0.0
        )

        command = result.text.strip()

        print("YOU:", command)

        return command.lower()

    except Exception as error:
        print("JARVIS: Whisper transcription error:", error)
        speak("Sorry, I couldn't process your voice. Please try again.")
        return ""
# MAIN PROGRAM
def main():

    introduce_jarvis()

    speak("Whisper voice engine is starting.")

    running = True

    while running:

        print("\nJARVIS: Say a command...")

        command = listen()

        if command:
            running = process_command(command)

        else:
            print("JARVIS: Waiting for your next command...")


if __name__ == "__main__":
    main()



