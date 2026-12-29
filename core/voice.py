import os, re, asyncio, subprocess, edge_tts

CURRENT_VOICE = "hi-IN-SwaraNeural"
VOICE_RATE = "+8%"
VOICE_PITCH = "+10Hz"
AUDIO_FILE = os.path.expanduser("~/nova-os-agent/data/reply.mp3")

async def _gen(text, voice=None):
    clean = re.sub(r"```.*?```", "", text, flags=re.S)
    clean = re.sub(r"[*#_`>|~\[\]]", "", clean)[:450].strip()
    if not clean:
        return
    await edge_tts.Communicate(
        clean, voice or CURRENT_VOICE, rate=VOICE_RATE, pitch=VOICE_PITCH
    ).save(AUDIO_FILE)

def speak(text, voice=None):
    try:
        os.makedirs(os.path.dirname(AUDIO_FILE), exist_ok=True)
        asyncio.run(_gen(text, voice))
        res = subprocess.run(["termux-media-player", "play", AUDIO_FILE], capture_output=True)
        if res.returncode != 0:
            subprocess.run(["mpv", "--no-video", "--really-quiet", AUDIO_FILE], check=False)
    except Exception as e:
        print(f"[Voice Error] {e}")

def listen():
    print("Bolna shuru karein...")
    res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True)
    return res.stdout.strip()

def notify(title, content):
    subprocess.run(["termux-notification", "--title", title[:60], "--content", content[:180]], check=False)
