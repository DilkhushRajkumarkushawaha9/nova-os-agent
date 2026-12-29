import os, sys, time, sqlite3
sys.path.insert(0, os.path.expanduser("~/nova-os-agent"))

from core.memory import DB_PATH, init_db
from core.evolve_engine import run_task
from core.voice import notify, speak
from plugins.pdf_tool import save_pdf

def add_bg_task(task, mode="evolve"):
    init_db()
    con = sqlite3.connect(DB_PATH)
    cur = con.execute(
        "INSERT INTO queue (mode, task, status, result, ts) VALUES (?, ?, 'PENDING', '', ?)",
        (mode, task, time.time())
    )
    tid = cur.lastrowid
    con.commit(); con.close()
    return tid

def list_bg_tasks(limit=5):
    init_db()
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT id, mode, status, task, result FROM queue ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    return rows

def daemon_loop():
    init_db()
    notify("NOVA OS Daemon Active", "Background worker chal raha hai (ORION + VERA ready).")
    while True:
        try:
            con = sqlite3.connect(DB_PATH)
            row = con.execute("SELECT id, mode, task FROM queue WHERE status='PENDING' ORDER BY id ASC LIMIT 1").fetchone()
            if row:
                tid, mode, task = row
                con.execute("UPDATE queue SET status='RUNNING' WHERE id=?", (tid,))
                con.commit(); con.close()

                notify(f"ORION Working #{tid}", f"{task[:90]}")
                result = run_task(task, mode=mode)
                pdf_path = save_pdf(f"NOVA BG Task #{tid}: {task[:60]}", result)

                con = sqlite3.connect(DB_PATH)
                con.execute("UPDATE queue SET status='DONE', result=? WHERE id=?", (f"{result}\n\n[PDF: {pdf_path}]", tid))
                con.commit(); con.close()

                notify(f"NOVA Done #{tid}", f"PDF saved: {os.path.basename(pdf_path)}")
                speak(f"Aapka background task number {tid} poora ho gaya hai aur PDF Download folder mein save kar diya hai.")
            else:
                con.close()
        except Exception as e:
            print(f"[Daemon Error] {e}")
        time.sleep(5)

if __name__ == "__main__":
    daemon_loop()
