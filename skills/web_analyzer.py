# skills/web_analyzer.py
import requests
import re
import os
from urllib.parse import urlparse

# Белый список доменов, которым мы доверяем (чтобы не было False Positive)
WHITE_LIST = ["virustotal.com", "google.com", "github.com", "yandex.ru", "youtube.com"]

# Локальный анализ файлов разрешён ТОЛЬКО внутри этой папки —
# защита от path traversal через "file:///../../etc/passwd" и т.п.
ALLOWED_LOCAL_DIR = os.path.abspath("scan_targets")

def analyze_page_code(url):
    """Скачивает код и вырезает подозрительные строки для отчета"""
    try:
        # Проверяем, не находится ли сайт в белом списке
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.replace("www.", "")
        if domain in WHITE_LIST:
            return {"status": "trusted", "message": f"Домен {domain} находится в белом списке."}

        # Чтение локального файла — строго внутри ALLOWED_LOCAL_DIR
        if url.startswith("file:///"):
            raw_path = url.replace("file:///", "")
            candidate = os.path.abspath(os.path.join(ALLOWED_LOCAL_DIR, raw_path))

            if os.path.commonpath([ALLOWED_LOCAL_DIR, candidate]) != ALLOWED_LOCAL_DIR:
                return {
                    "status": "error",
                    "message": f"Доступ запрещён: путь выходит за пределы '{ALLOWED_LOCAL_DIR}/'"
                }

            with open(candidate, "r", encoding="utf-8") as f:
                code = f.read()
        # Чтение сайта из сети
        else:
            if not url.startswith("http"):
                url = "https://" + url
            response = requests.get(url, timeout=5, headers={"User-Agent": "Jarvis-Sec Analyzer"})
            if response.status_code != 200:
                return {"status": "error", "message": f"Код ответа: {response.status_code}"}
            code = response.text

        # Ищем опасные паттерны и СРАЗУ вытаскиваем строку, где они найдены
        suspicious_patterns = {
            "hidden_iframe": r"(<iframe[^>]*width\s*=\s*['\"]0['\"][^>]*>)", 
            "eval_usage": r"([^;\n]*eval\s*\([^)\n]*\)[^;\n]*)",                              
            "unescape_usage": r"([^;\n]*unescape\s*\([^)\n]*\)[^;\n]*)",                      
        }
        
        found_threats = {}
        # Перебираем паттерны без принудительного перевода всего кода в нижний регистр,
        # но с флагом re.IGNORECASE для гибкости
        for threat_name, pattern in suspicious_patterns.items():
            match = re.search(pattern, code, re.IGNORECASE)
            if match:
                # Сохраняем очищенный кусок найденного кода (первые 150 символов, чтобы не спамить в консоль)
                found_threats[threat_name] = match.group(1).strip()[:150]
                
        if found_threats:
            return {"status": "suspicious", "threats": found_threats}
        return {"status": "clean"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}