import re, subprocess, sys
from core.brain import ask_gemini
from core.memory import save_failure

def run_sandbox_python(code):
    try:
        res = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True, timeout=10
        )
        out = (res.stdout or "").strip()
        err = (res.stderr or "").strip()
        return {"ok": res.returncode == 0, "stdout": out[:1000], "stderr": err[:600]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "stdout": "", "stderr": "Timeout (10s exceeded)"}
    except Exception as e:
        return {"ok": False, "stdout": "", "stderr": str(e)}

def extract_python_block(text):
    m = re.search(r"```python\s*(.*?)```", text, re.S | re.I)
    return m.group(1).strip() if m else ""

def verify_5_gates(task, candidate, sandbox_result=None):
    sb_info = ""
    if sandbox_result:
        sb_info = f"\nSANDBOX EXECUTION:\nOK={sandbox_result['ok']}\nSTDOUT={sandbox_result['stdout']}\nSTDERR={sandbox_result['stderr']}\n"

    prompt = f"""Tum VERA (Strict 5-Gate Red-Team Verifier) ho.
Task: {task}

Candidate Solution:
{candidate}
{sb_info}

Is solution ko 5 gates par 0-20 marks (Total 100) do:
1. Logic & Math Soundness (0-20)
2. Live Evidence & Accuracy (0-20)
3. Sandbox / Execution Proof (0-20)
4. Red-Team Edge-Case Stress Test (0-20)
5. Practical Feasibility (0-20)

Format strictly:
SCORE: <number 0-100>
FLAWS: <specific weak points / errors>
FIX_INSTRUCTION: <exact mutation or formula change to raise success rate>"""

    audit = ask_gemini(prompt, use_search=False, temp=0.1)
    m = re.search(r"SCORE:\s*(\d{1,3})", audit)
    score = min(100, int(m.group(1))) if m else 60
    if score < 85:
        save_failure(task, candidate[:300], audit[:400])
    return score, audit
