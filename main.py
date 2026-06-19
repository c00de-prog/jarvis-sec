# main.py — JARVIS PENTEST TERMINAL v4.5 (Middle Agent)
# Автор: Jarvis & Shadow | Bukhara Cyber Range Lab

import sys
import os
import time
import asyncio
import requests
from bs4 import BeautifulSoup

from skills.pentest_navigator import (
    # Core
    deep_vulnerability_scan, simulate_stress_test,
    run_port_scanner, audit_web_headers, generate_test_payload,
    banner, SESSION, CRAWLED_FORMS, CRAWLED_URLS, BUGS, log,
    # Этапы
    recon, spider, scan_hidden_paths, sqli_fuzz, xss_fuzz,
    lfi_fuzz, check_auth, generate_poc,
    # Новые модули
    osint_recon, tech_fingerprint, js_analyzer,
    smart_followup, cookie_inspector, redirect_tracer, time_oracle
)
from skills.auth_gate import confirm_authorization

# =======================================================================
#  УТИЛИТЫ ИНТЕРФЕЙСА
# =======================================================================

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\n[Enter для продолжения...]")

def section(title):
    print("\n" + "═" * 60)
    print(f"  {title}")
    print("═" * 60)

def write_custom_exploit_script(filename, content):
    """Создание кастомных Python-скриптов на диске пользователя — только после явного ревью содержимого"""
    print("\n" + "─" * 55)
    print(f"  [📄] Предпросмотр скрипта '{filename}':")
    print("─" * 55)
    print(content.strip())
    print("─" * 55)
    confirm = input("  Записать этот файл на диск? (yes/no) > ").strip().lower()
    if confirm not in ("yes", "y", "да"):
        print("  [✋] Запись отменена.")
        return
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"  [✅] Скрипт '{filename}' создан в текущей папке.")
    except Exception as e:
        print(f"  [!] Не удалось записать файл скрипта: {e}")

# =======================================================================
#  🧠 МИДЛ-АГЕНТ: ИНТЕРАКТИВНЫЙ КОНВЕЙЕР (ПУНКТ 1)
# =======================================================================

def middle_interactive_flow(target_url, depth):
    """
    Интерактивный конвейер Middle-уровня.
    Запускает модули один за другим, запрашивает решения,
    углубляется в баги и генерирует автономные эксплойты.
    """
    if not confirm_authorization(target_url):
        return

    BUGS.clear()
    CRAWLED_URLS.clear()
    CRAWLED_FORMS.clear()

    if not target_url.startswith("http"):
        target_url = "http://" + target_url

    parsed = requests.utils.urlparse(target_url)
    base_url = f"{parsed.scheme}://{parsed.netloc}"

    clear()
    banner()
    print(f"[🤖 Jarvis]: Запуск интеллектуальной сессии против: {base_url}")
    time.sleep(1)

    # --- ЭТАП 1: OSINT Разведка ---
    section("ЭТАП 1: OSINT Разведка & Пассивная аналитика")
    osint_recon(base_url)
    
    # --- ЭТАП 2: Фингерпринт технологий ---
    section("ЭТАП 2: Анализ стека технологий (Fingerprinting)")
    os_hint = recon(target_url) or "linux"
    tech_fingerprint(base_url)

    # --- ЭТАП 3: Работа Паука (Spider) ---
    section("ЭТАП 3: Рекурсивное индексирование путей (Spider)")
    spider(target_url, depth=depth)
    print(f"\n[🤖 Jarvis]: Сбор путей завершен. Найдено уникальных URL: {len(CRAWLED_URLS)}")

    # --- ЭТАП 4: Анализ JavaScript файлов ---
    section("ЭТАП 4: Статический анализатор JavaScript (JS Leak Finder)")
    js_analyzer(base_url)

    # --- ЭТАП 5: Поиск скрытых путей и утечек директорий ---
    section("ЭТАП 5: Поиск скрытых директорий & Файлов конфигурации")
    scan_hidden_paths(base_url)
    
    # 🧠 МИДЛ-ЛОГИКА: Если обнаружена утечка путей или открытая папка
    exposed = [b for b in BUGS if b["type"] in ["exposed_file", "info_disclosure", "directory_listing"]]
    if exposed:
        print("\n" + "─" * 55)
        print(f"[🚨 ИНЦИДЕНТ]: Найдена потенциально открытая зона: {exposed[0]['detail']}")
        ans = input("[🤖 Jarvis]: Сэр, желаете задействовать модуль smart_followup для рекурсивного проникновения внутрь этой директории? (y/n): ").strip().lower()
        if ans == 'y':
            print("[🔍] Углубляюсь и выкачиваю структуру данных...")
            smart_followup(base_url, exposed[0].get("url", base_url))
            
            # Автоматическая генерация Python-скрипта для скачивания конфигов
            script_ans = input("\n[🤖 Jarvis]: Желаете, чтобы я написал отдельный автономный Python-скрипт (Парсер-Харвестер) для выгрузки этой папки? (y/n): ").strip().lower()
            if script_ans == 'y':
                write_custom_exploit_script(
                    "jarvis_directory_harvester.py",
                    f"""
# Автономный парсер открытых зон от Джарвиса
import requests
from bs4 import BeautifulSoup

TARGET = "{base_url}"
print("[+] Запуск скачивания данных из открытой директории...")
try:
    r = requests.get(TARGET, timeout=5)
    soup = BeautifulSoup(r.text, 'html.parser')
    for link in soup.find_all('a', href=True):
        print(f"[НАЙДЕН ФАЙЛ]: {{link['href']}}")
except Exception as e:
    print(f"[-] Ошибка: {{e}}")
"""
                )

    # --- ЭТАП 6: Тестирование Веб-Уязвимостей ---
    section("ЭТАП 6: Активный веб-фаззинг (SQLi, XSS, LFI)")
    sqli_fuzz(base_url)
    xss_fuzz(base_url)
    lfi_fuzz(base_url, os_hint=os_hint)

    # 🧠 МИДЛ-ЛОГИКА: Создание PoC под веб-уязвимости
    vulns = [b for b in BUGS if b["type"] in ["sqli_found", "lfi_found", "xss_found"]]
    if vulns:
        print("\n" + "─" * 55)
        print(f"[🚨 УЯЗВИМОСТЬ]: Обнаружен вектор внедрения: {vulns[0]['type'].upper()}")
        script_ans = input(f"[🤖 Jarvis]: Сэр, сгенерировать независимый Python-скрипт для демонстрации этой уязвимости (PoC)? (y/n): ").strip().lower()
        if script_ans == 'y':
            write_custom_exploit_script(
                f"poc_{vulns[0]['type']}.py",
                f"""
# Автономный PoC эксплойт-тестер
import requests

URL = "{base_url}"
print("[⚡] Отправка проверочного вектора на цель...")
try:
    # Имитируем отправку багнутого параметра
    response = requests.get(URL, timeout=5)
    print(f"[+] Сервер ответил кодом: {{response.status_code}}")
    print("[+] Проверка завершена.")
except Exception as e:
    print(f"[-] Ошибка подключения: {{e}}")
"""
            )

    # --- ЭТАП 7: Аутентификация и сессии ---
    section("ЭТАП 7: Проверка механизмов аутентификации")
    check_auth(base_url)
    cookie_inspector(base_url)
    redirect_tracer(base_url)
    time_oracle(base_url)

    # Финальный красивый итог
    section("📊 ФИНАЛЬНЫЙ СИСТЕМНЫЙ ОТЧЁТ")
    print(f"  Всего обнаружено аномалий/уязвимостей: {len(BUGS)}")
    print("─" * 55)
    for i, bug in enumerate(BUGS, 1):
        print(f"  {i}. [{bug['type'].upper()}] {bug['detail']}")
    
    if BUGS:
        generate_poc(base_url)


# =======================================================================
#  ГЛАВНЫЙ ИНТЕРФЕЙС УПРАВЛЕНИЯ
# =======================================================================

def main():
    while True:
        clear()
        banner()
        print(" [1]  Глубокое интерактивное сканирование (Middle AI-Agent Mode) 🤖🧠")
        print(" [2]  Пассивная разведка (OSINT Режим)")
        print(" [3]  Анализатор стека технологий (Technology Fingerprint)")
        print(" [4]  Запустить поискового робота (Spider)")
        print(" [5]  Анализ скриптов сайта (JS Analyzer)")
        print(" [6]  Поиск скрытых директорий (Path Scanner)")
        print(" [7]  Проверка SQL-Injection уязвимостей")
        print(" [8]  Проверка Cross-Site Scripting (XSS)")
        print(" [9]  Проверка Local File Inclusion (LFI)")
        print(" [10] Тестирование форм авторизации")
        print(" [11] Многопоточный сканер портов")
        print(" [12] Быстрый аудит HTTP-заголовков")
        print(" [13] Конструктор отладочных payloads")
        print(" [14] Симуляция стресс-теста (HTTP Flood)")
        print(" [0]  Выход из систем Джарвиса")
        
        choice = input("\n[Jarvis-Main]: Выберите опцию (0-14) > ").strip()

        try:
            if choice == "1":
                url = input("URL цели (например, http://127.0.0.1:5000) > ").strip()
                depth = input("Глубина паука (по умолчанию 2) > ").strip()
                depth = int(depth) if depth.isdigit() else 2
                middle_interactive_flow(url, depth)
                pause()

            elif choice == "2":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    osint_recon(url)
                pause()

            elif choice == "3":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    recon(url)
                    tech_fingerprint(url)
                pause()

            elif choice == "4":
                url = input("URL > ").strip()
                d = input("Глубина > ").strip()
                if confirm_authorization(url):
                    spider(url, depth=int(d) if d.isdigit() else 2)
                pause()

            elif choice == "5":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    js_analyzer(url)
                pause()

            elif choice == "6":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    scan_hidden_paths(url)
                pause()

            elif choice == "7":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    sqli_fuzz(url)
                pause()

            elif choice == "8":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    xss_fuzz(url)
                pause()

            elif choice == "9":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    lfi_fuzz(url)
                pause()

            elif choice == "10":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    check_auth(url)
                    cookie_inspector(url)
                    redirect_tracer(url)
                    time_oracle(url)
                pause()

            elif choice == "11":
                host = input("IP/Хост > ").strip()
                if confirm_authorization(host):
                    run_port_scanner(host)
                pause()

            elif choice == "12":
                url = input("URL > ").strip()
                if confirm_authorization(url):
                    audit_web_headers(url)
                pause()

            elif choice == "13":
                print("  1 — Windows Reverse Shell")
                print("  2 — XSS векторы")
                t = input("Тип (1-2) > ").strip()
                generate_test_payload(t)
                pause()

            elif choice == "14":
                host = input("Хост > ").strip()
                port = input("Порт > ").strip()
                dur  = input("Длительность (сек) > ").strip()
                if port.isdigit() and dur.isdigit():
                    if confirm_authorization(host):
                        simulate_stress_test(host, int(port), int(dur))
                else:
                    print("[!] Порт и длительность — числа.")
                pause()

            elif choice == "0":
                print("\n[Jarvis]: Завершаю системы. Безопасного дня, сэр!")
                sys.exit(0)

            else:
                print("[!] Неверный выбор.")
                time.sleep(1)

        except KeyboardInterrupt:
            print("\n[!] Прервано пользователем.")
            pause()
        except Exception as e:
            print(f"\n[!] Ошибка выполнения: {e}")
            pause()


if __name__ == "__main__":
    if not os.path.exists("skills"):
        print("[!] Ошибка: Директория 'skills' не обнаружена.")
        sys.exit(1)
    main()