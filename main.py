import os, sys
sys.path.insert(0, os.path.expanduser("~/nova-os-agent"))

from core.memory import init_db
from core.evolve_engine import run_task
from core.voice import speak, listen
from core.daemon import add_bg_task, list_bg_tasks
from plugins.pdf_tool import read_pdf, save_pdf
from plugins.phone_adb import open_app, scroll_youtube, read_screen_texts

def main():
    init_db()
    mode = "deep"
    last_out = ""
    print("\n======================================")
    print("  NOVA OS AGENT v1.0 (ORION + VERA + NOVA)")
    print("======================================")
    print("Modes   : /mode fast | /mode deep | /mode evolve")
    print("Commands: voice | bg <task> | bglist | pdfread <path> | pdfsave")
    print("Phone   : open <app> | ytscroll <n> | screen | exit\n")
    speak("Namaste! NOVA, ORION aur VERA ready hain. Batayein kya kaam karna hai?")

    while True:
        try:
            cmd = input(f"\n[{mode.upper()}] You > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not cmd:
            continue
        low = cmd.lower()
        if low == "exit":
            speak("Bye! Background daemon apna kaam karta rahega.")
            break
        if low == "voice":
            cmd = listen()
            print(f"Heard > {cmd}")
            if not cmd:
                continue
            low = cmd.lower()

        if low.startswith("/mode "):
            m = low.split(" ", 1)[1].strip()
            if m in ("fast", "deep", "evolve"):
                mode = m
                print(f"Mode changed to: {mode.upper()}")
                speak(f"Thinking mode {mode} par set kar diya hai.")
            else:
                print("Use: /mode fast | /mode deep | /mode evolve")
        elif low.startswith("bg "):
            tid = add_bg_task(cmd[3:].strip(), mode=mode)
            msg = f"Background task #{tid} queue mein daal diya hai ({mode} mode). Aap phone par koi bhi kaam kar sakte hain."
            print(msg); speak(msg)
        elif low == "bglist":
            for tid, m, st, t, res in list_bg_tasks():
                print(f"#{tid} [{st}] ({m}) {t[:60]}")
                if st == "DONE":
                    last_out = res
        elif low.startswith("pdfread "):
            last_out = read_pdf(cmd[8:].strip())
            print("\n" + last_out); speak(last_out)
        elif low == "pdfsave":
            if last_out:
                p = save_pdf("NOVA OS Research Report", last_out)
                print(f"Saved: {p}"); speak("PDF Download folder mein save ho gaya hai.")
            else:
                print("Pehle koi research ya chat output banayein.")
        elif low.startswith("open "):
            msg = open_app(cmd[5:].strip())
            print(msg); speak(msg)
        elif low.startswith("ytscroll"):
            parts = low.split()
            n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 5
            msg = scroll_youtube(n)
            print(msg); speak(msg)
        elif low == "screen":
            print("Screen texts:", read_screen_texts())
        else:
            last_out = run_task(cmd, mode=mode)
            print("\n" + last_out)
            speak(last_out)

if __name__ == "__main__":
    main()
