# skills/process_digger.py
import psutil
import time
import os

# По умолчанию Джарвис ТОЛЬКО предупреждает о подозрительном процессе.
# Принудительное уничтожение — опасное действие (может убить легитимный
# процесс по ложному срабатыванию), поэтому включается явно:
# в .env установи JARVIS_AUTO_KILL=true
AUTO_KILL = os.getenv("JARVIS_AUTO_KILL", "false").strip().lower() == "true"

def scan_running_processes():
    """Фоновый мониторинг с эвристическим анализом странного поведения процессов"""
    # Отслеживаемые оболочки
    monitored_apps = ["cmd.exe", "powershell.exe"]
    
    # Хакерские маркеры в аргументах командной строки
    danger_triggers = [
        "/c", "-c", "-encodedcommand", "-enc",  # Скрытый запуск команд без открытия окна
        "echo", "downloadstring", "wget", "curl", # Попытки скачать файлы или передать скрытый текст
        "payload", "virus", "hack", "exploit",    # Очевидные хакерские ключевые слова
        "rmdir", "del /f", "format"               # Попытки деструктивных действий
    ]
    
    already_warned_pids = set()
    
    # Собираем процессы, запущенные ДО старта Джарвиса
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            already_warned_pids.add(proc.info['pid'])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    while True:
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    pid = proc.info['pid']
                    name = proc.info['name'].lower()
                    
                    if pid not in already_warned_pids and name in monitored_apps:
                        
                        # Перехватываем путь и аргументы запуска
                        try:
                            exe_path = proc.exe()
                            cmd_line_list = proc.cmdline()
                            cmd_line_str = " ".join(cmd_line_list).lower()
                        except psutil.AccessDenied:
                            # Если права ограничены, на всякий случай не трогаем системные процессы админа
                            already_warned_pids.add(pid)
                            continue
                        
                        # Проверяем: это просто запуск чистой консоли или там есть странные аргументы?
                        # Если длина cmdline больше 1 (значит переданы флаги) и там есть опасные триггеры
                        is_strange_behavior = any(trigger in cmd_line_str for trigger in danger_triggers)
                        
                        if is_strange_behavior:
                            already_warned_pids.add(pid)
                            
                            print(f"\n\n[Process-Digger]: 🔥 АЛЕРТ: АНОМАЛЬНОЕ ПОВЕДЕНИЕ ПРОЦЕССА {name.upper()}!")
                            print("-" * 50)
                            print(f"[PID]: {pid}")
                            print(f"[Файл]: {exe_path}")
                            print(f"[Подозрительная команда]: {' '.join(cmd_line_list)}")
                            print("-" * 50)
                            
                            print(f"[Process-Digger]: 🛡️ Подозрительная активность обнаружена.")
                            if AUTO_KILL:
                                try:
                                    proc.kill()
                                    print(f"[Process-Digger]: 💥 Процесс принудительно уничтожен (JARVIS_AUTO_KILL=true).")
                                except psutil.NoSuchProcess:
                                    pass
                            else:
                                print(f"[Process-Digger]: ⚠️  Авто-уничтожение выключено. Установи JARVIS_AUTO_KILL=true в .env, чтобы включить.")
                            
                            print("\n[Вы]: ", end="", flush=True)
                        else:
                            # Если cmd запущен «чистым» (ты просто открыл консоль для себя), 
                            # Джарвис его запоминает и не трогает, давая тебе спокойно работать.
                            already_warned_pids.add(pid)
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
            time.sleep(0.5) # Высокая частота опроса для мгновенной реакции
        except Exception:
            time.sleep(0.5)
            continue