# skills/network_lock.py
import os
import ctypes

def is_admin():
    """Проверяет, запущен ли скрипт с правами администратора"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def emergency_disconnect():
    """Мгновенно отключает Wi-Fi и Ethernet на Windows"""
    if not is_admin():
        return "Ошибка: Требуются права администратора!"
        
    # Системные команды Windows для отключения адаптеров
    os.system("netsh interface set interface name=\"Wi-Fi\" admin=disabled")
    os.system("netsh interface set interface name=\"Ethernet\" admin=disabled")
    return "Сетевой периметр полностью изолирован. Угроза локализована."


def restore_network():
    """Включает обратно Wi-Fi и Ethernet после emergency_disconnect()"""
    if not is_admin():
        return "Ошибка: Требуются права администратора!"

    os.system("netsh interface set interface name=\"Wi-Fi\" admin=enabled")
    os.system("netsh interface set interface name=\"Ethernet\" admin=enabled")
    return "Сетевой периметр восстановлен. Соединение возвращено."