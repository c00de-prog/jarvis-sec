# skills/ctc_shield.py
import base64
import requests
import os
from dotenv import load_dotenv

load_dotenv()
VT_API_KEY = os.getenv("VT_API_KEY")  # без fallback — ключ ТОЛЬКО из .env, никогда не хардкодим в коде

def check_link(url):
    """Проверяет URL через базы VirusTotal. Возвращает статус."""
    if not VT_API_KEY:
        return {
            "status": "error",
            "message": "API-ключ не найден. Создай файл .env (см. .env.example) и добавь VT_API_KEY=твой_ключ"
        }

    # Кодируем URL в формат, который требует VirusTotal
    url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
    api_url = f"https://www.virustotal.com/api/v3/urls/{url_id}"
    headers = {"x-apikey": VT_API_KEY}

    try:
        response = requests.get(api_url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            stats = data['data']['attributes']['last_analysis_stats']
            malicious = stats.get('malicious', 0)
            suspicious = stats.get('suspicious', 0)
            
            if malicious > 0 or suspicious > 0:
                return {"status": "danger", "malicious": malicious, "suspicious": suspicious}
            return {"status": "safe"}
            
        elif response.status_code == 429:
            return {"status": "limit"}
        else:
            return {"status": "unknown"}
            
    except Exception:
        return {"status": "unknown"}