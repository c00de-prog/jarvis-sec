# skills/auth_gate.py
"""
Подтверждение авторизации перед сканированием цели.

JARVIS Sec — инструмент для белого пентеста и образовательных целей.
Перед запуском любого сканирования/фаззинга он ОБЯЗАН спросить
подтверждение, что у пользователя есть разрешение тестировать цель,
и зафиксировать это в локальном логе (authorized_targets.txt).

Это не "защита от хакера" — это защита самого пользователя инструмента:
если кто-то скопирует репозиторий и запустит его на чужом сайте без
понимания последствий, у него хотя бы будет явный стоп-сигнал и след
в логе.
"""

import os
from datetime import datetime
from urllib.parse import urlparse

LOG_FILE = "authorized_targets.txt"


def _extract_host(target: str) -> str:
    """Достаёт хост/IP из произвольной строки, переданной как цель."""
    candidate = target if "://" in target else "http://" + target
    parsed = urlparse(candidate)
    return parsed.netloc or parsed.path or target


def confirm_authorization(target: str) -> bool:
    """
    Спрашивает явное подтверждение и логирует факт согласия.
    Возвращает True, если можно продолжать сканирование.
    """
    host = _extract_host(target)

    print("\n" + "─" * 60)
    print(f"  [⚠️  АВТОРИЗАЦИЯ ТРЕБУЕТСЯ]   Цель: {host}")
    print("  Сканирование/тестирование систем без письменного разрешения")
    print("  владельца — нарушение закона в большинстве стран.")
    print("─" * 60)

    answer = input(
        f"  У тебя есть разрешение тестировать '{host}'? (yes/no) > "
    ).strip().lower()

    if answer not in ("yes", "y", "да"):
        print("  [✋] Сканирование отменено — авторизация не подтверждена.\n")
        return False

    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat()} | {host} | подтверждено пользователем\n")
    except OSError as e:
        print(f"  [!] Не удалось записать лог авторизации: {e}")

    print(f"  [✅] Подтверждено. Запись добавлена в {LOG_FILE}.\n")
    return True
