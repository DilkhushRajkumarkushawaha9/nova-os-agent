import re, subprocess, time

APPS = {
    "youtube": "com.google.android.youtube",
    "whatsapp": "com.whatsapp",
    "chrome": "com.android.chrome",
    "instagram": "com.instagram.android",
    "settings": "com.android.settings",
    "telegram": "org.telegram.messenger",
}

def adb_shell(cmd):
    res = subprocess.run(f"adb shell {cmd}", shell=True, capture_output=True, text=True)
    return (res.stdout or res.stderr).strip()

def adb_ready():
    res = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    lines = [l for l in res.stdout.splitlines() if "\tdevice" in l]
    return len(lines) > 0

def open_app(name):
    if not adb_ready():
        return "ADB connected nahi hai. Pehle Wireless Debugging se `adb connect IP:PORT` karein."
    pkg = APPS.get(name.lower().strip())
    if not pkg:
        return f"Available apps: {', '.join(APPS.keys())}"
    adb_shell(f"monkey -p {pkg} -c android.intent.category.LAUNCHER 1")
    return f"{name} khol diya hai."

def scroll_youtube(times=5, delay=4):
    if not adb_ready():
        return "ADB connected nahi hai. Pehle `adb connect IP:PORT` karein."
    open_app("youtube")
    time.sleep(2)
    for _ in range(times):
        adb_shell("input swipe 500 1500 500 400 300")
        time.sleep(delay)
    return f"YouTube par {times} baar scroll complete ho gaya."

def tap(x, y):
    if not adb_ready():
        return "ADB connected nahi hai."
    adb_shell(f"input tap {x} {y}")
    return f"Tapped ({x}, {y})"

def read_screen_texts():
    if not adb_ready():
        return "ADB connected nahi hai."
    adb_shell("uiautomator dump /sdcard/ui_dump.xml")
    xml = adb_shell("cat /sdcard/ui_dump.xml")
    texts = re.findall(r'text="([^"]+)"', xml)
    return [t for t in texts if t.strip()][:40]
