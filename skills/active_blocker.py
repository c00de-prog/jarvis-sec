# skills/active_blocker.py
import pydirectinput
import pygetwindow as gw
import time

def close_dangerous_tab():
    """Ювелирно активирует окно браузера и аппаратно закрывает ТОЛЬКО текущую вкладку"""
    try:
        browser_keywords = ["chrome", "edge", "opera", "yandex", "brave", "firefox"]
        browser_window = None

        # Ищем наше вредоносное окно
        for window in gw.getAllWindows():
            window_title = window.title.lower()
            if any(keyword in window_title for keyword in browser_keywords):
                if "атака" in window_title or "danger" in window_title:
                    browser_window = window
                    break

        if browser_window:
            # Разворачиваем, если свернут
            if browser_window.isMinimized:
                browser_window.restore()
            
            # Намертво цепляем фокус Windows на это окно
            browser_window.activate()
            time.sleep(0.2) # Даем 200 мс на переключение фокуса
            
            # Зажимаем Ctrl, жмем W, отпускаем Ctrl (аппаратный уровень)
            pydirectinput.keyDown('ctrl')
            pydirectinput.press('w')
            pydirectinput.keyUp('ctrl')
            
            return f"Фокус наведен на '{browser_window.title}'. Вкладка деликатно закрыта."
        else:
            return "Активное окно угрозы не найдено."

    except Exception as e:
        return f"Ошибка деликатного блокировщика: {str(e)}"