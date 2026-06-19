# skills/voice.py
import winsound
import os

def play_phrase(filename):
    """Находит аудиофайл в папке sounds в корне проекта и воспроизводит его асинхронно"""
    # Вычисляем путь к корню проекта (на уровень выше папки skills)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sound_path = os.path.join(base_dir, "sounds", filename)
    
    if os.path.exists(sound_path):
        # Побитовое ИЛИ (SND_FILENAME | SND_ASYNC) запускает звук в фоне,
        # благодаря чему Джарвис не зависает во время речи
        winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    else:
        print(f"[!] Голосовой файл не найден по пути: {sound_path}")