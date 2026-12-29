import os, sqlite3, time

DB_PATH = os.path.expanduser("~/nova-os-agent/data/nova_memory.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS knowledge (id INTEGER PRIMARY KEY, topic TEXT, content TEXT, ts REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS failures (id INTEGER PRIMARY KEY, task TEXT, mistake TEXT, lesson TEXT, ts REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS queue (id INTEGER PRIMARY KEY, mode TEXT, task TEXT, status TEXT, result TEXT, ts REAL)")
    con.commit(); con.close()

def save_knowledge(topic, content):
    init_db()
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT INTO knowledge (topic, content, ts) VALUES (?, ?, ?)", (topic[:120], content[:3000], time.time()))
    con.commit(); con.close()

def save_failure(task, mistake, lesson):
    init_db()
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT INTO failures (task, mistake, lesson, ts) VALUES (?, ?, ?, ?)", (task[:120], mistake[:500], lesson[:500], time.time()))
    con.commit(); con.close()

def get_context(limit=4):
    init_db()
    con = sqlite3.connect(DB_PATH)
    k = con.execute("SELECT topic, content FROM knowledge ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    f = con.execute("SELECT task, lesson FROM failures ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    out = []
    if k:
        out.append("RECENT KNOWLEDGE:\n" + "\n".join(f"- {t}: {c[:220]}" for t, c in k))
    if f:
        out.append("PAST FAILURE LESSONS (DO NOT REPEAT):\n" + "\n".join(f"- {t}: {l}" for t, l in f))
    return "\n\n".join(out)
