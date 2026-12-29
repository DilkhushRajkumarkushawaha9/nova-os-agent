from core.brain import ask_gemini
from core.prompt_engine import build_prompt
from core.memory import save_knowledge
from plugins.verifier import extract_python_block, run_sandbox_python, verify_5_gates

def run_task(task, mode="deep", max_rounds=3):
    mode = mode.lower().strip()
    if mode == "fast":
        sys_p, p = build_prompt(task, role="NOVA-FAST", extra_rules="Short, direct Hinglish jawab do.")
        ans = ask_gemini(p, system_prompt=sys_p, use_search=False, temp=0.3)
        return ans

    if mode == "deep":
        print("[ORION] Live Google Search + Deep Analysis...")
        sys_p, p = build_prompt(
            task, role="ORION-DEEP",
            extra_rules="Live Google Search use karo. Constraint break karke 2-3 solid angles aur verified facts ke saath structured Hinglish report do."
        )
        draft = ask_gemini(p, system_prompt=sys_p, use_search=True, temp=0.25)
        print("[VERA] 5-Gate Verification chal raha hai...")
        score, audit = verify_5_gates(task, draft)
        if score >= 85:
            save_knowledge(task, draft)
            return f"[VERA Score: {score}/100]\n\n{draft}"
        refine_p = f"Task: {task}\nDraft:\n{draft}\n\nVERA Audit:\n{audit}\n\nSaari kamiyan theek karke final crisp Hinglish answer do."
        final = ask_gemini(refine_p, system_prompt=sys_p, use_search=False, temp=0.2)
        save_knowledge(task, final)
        return f"[VERA Initial: {score}/100 -> Refined]\n\n{final}"

    # EVOLVE / BREAKTHROUGH MODE (6-Stage Iterative Loop)
    best_ans, best_score, feedback = "", 0, ""
    for r in range(1, max_rounds + 1):
        print(f"\n[EVOLVE Round {r}/{max_rounds}] ORION Multi-Formula + Live Research...")
        rules = (
            "1. Hard Laws vs Breakable Assumptions alag karo.\n"
            "2. 3 alag Formulas/Branches banao (A: First-Principles, B: Cross-Domain, C: Hybrid Workaround).\n"
            "3. Best branch select karo. Agar math/logic/code test ho sake, toh chhota sa ```python ... ``` verification script bhi likho."
        )
        if feedback:
            rules += f"\n4. PICHLE ROUND KA VERA FEEDBACK (ISKO SUDHARO):\n{feedback}"

        sys_p, p = build_prompt(task, role=f"ORION-EVOLVE-R{r}", extra_rules=rules)
        candidate = ask_gemini(p, system_prompt=sys_p, use_search=True, temp=0.35)

        code = extract_python_block(candidate)
        sb_res = None
        if code:
            print("[VERA] Termux Python Sandbox mein formula test kar raha hoon...")
            sb_res = run_sandbox_python(code)
            print(f"[Sandbox] OK={sb_res['ok']} | {sb_res['stdout'][:120] or sb_res['stderr'][:120]}")

        print("[VERA] 5-Gate Red-Team Scoring...")
        score, audit = verify_5_gates(task, candidate, sb_res)
        print(f"[VERA Score] {score}/100")

        if score >= best_score:
            best_score, best_ans = score, candidate
        if score >= 85:
            break
        feedback = audit

    save_knowledge(task, best_ans)
    return f"[EVOLVE Final VERA Score: {best_score}/100]\n\n{best_ans}"
