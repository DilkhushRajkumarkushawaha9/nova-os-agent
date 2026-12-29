import os, time, requests

ENV_PATH = os.path.expanduser("~/nova-os-agent/.env")
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

def load_api_key():
    if os.path.exists(ENV_PATH):
        for line in open(ENV_PATH, encoding="utf-8"):
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GEMINI_API_KEY", "")

def ask_gemini(prompt, system_prompt="", use_search=False, temp=0.3):
    key = load_api_key()
    if not key:
        return "[ERROR] .env mein GEMINI_API_KEY missing hai."
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temp},
    }
    if system_prompt:
        payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
    if use_search:
        payload["tools"] = [{"google_search": {}}]

    last_err = ""
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        for attempt in range(2):
            try:
                r = requests.post(url, json=payload, timeout=60)
                if r.status_code == 200:
                    parts = r.json()["candidates"][0]["content"]["parts"]
                    return "\n".join(p.get("text", "") for p in parts if "text" in p).strip()
                last_err = f"[{model} {r.status_code}] {r.text[:220]}"
                if r.status_code == 429:
                    time.sleep(4 * (attempt + 1))
                    continue
                break
            except Exception as e:
                last_err = f"[Network Error] {e}"
                time.sleep(2)
    return last_err or "[Rate Limit] Thodi der baad try karein."
