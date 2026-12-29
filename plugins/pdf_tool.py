import os, time
from pypdf import PdfReader
from fpdf import FPDF
from core.brain import ask_gemini
from core.prompt_engine import build_prompt

DOWNLOAD_DIR = "/sdcard/Download"

def read_pdf(path, question="Is PDF ka clear Hinglish summary aur key points batao."):
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return f"File nahi mili: {path}"
    reader = PdfReader(path)
    text = "\n".join((p.extract_text() or "") for p in reader.pages[:15]).strip()
    if not text:
        return "Is PDF mein readable text nahi mila (shayad image-based PDF hai)."
    sys_p, p = build_prompt(f"PDF Text:\n{text[:15000]}\n\nQuestion: {question}", role="ORION-PDF")
    return ask_gemini(p, system_prompt=sys_p, use_search=False, temp=0.2)

def save_pdf(title, content, filename=None):
    if not filename:
        filename = f"nova_report_{int(time.time())}.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 9, title.encode("latin-1", "ignore").decode("latin-1") or "NOVA Report")
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 11)
    safe = content.encode("latin-1", "ignore").decode("latin-1")
    pdf.multi_cell(0, 7, safe)
    out_dir = DOWNLOAD_DIR if os.path.exists(DOWNLOAD_DIR) else os.path.expanduser("~/nova-os-agent/data")
    out_path = os.path.join(out_dir, filename)
    pdf.output(out_path)
    return out_path
