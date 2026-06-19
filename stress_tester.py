# stress_tester.py
import pyperclip
import time

def main():
    print("=" * 50)
    print(" СИСТЕМНЫЙ ПОЛИГОН: СТРЕСС-ТЕСТ ДЛЯ ДЖАРВИСА")
    print("=" * 50)
    print("1 - Обман через '@' (Браузер улетит на фейк, но в начале ссылки 'youtube.com')")
    print("2 - Хитрый поддомен (Оригинальный бренд зашит глубоко внутрь ссылки)")
    print("3 - Открытый редирект (Ссылка ведет на реальный Google, но скрыто перенаправляет)")
    print("-" * 50)
    
    choice = input("Выберите тип хакерского обмана (1, 2 или 3): ").strip()
    
    # Наш оригинальный бренд, который мы защищаем, и фейковый сервер атакующего
    secure_brand = "youtube.com"
    fake_server = "shoxi-pc-evil-server.uz"
    
    generated_url = ""
    
    if choice == "1":
        generated_url = f"https://{secure_brand}@{fake_server}/login-secure-page"
        print(f"\n[!] Сгенерирован обман через @.")
        
    elif choice == "2":
        generated_url = f"https://{secure_brand}.account.verification-secure.{fake_server}/auth"
        print(f"\n[!] Сгенерирован сложный поддомен.")
        
    elif choice == "3":
        generated_url = f"https://google.com/url?q=https://{fake_server}/payload.exe"
        print(f"\n[!] Сгенерирован открытый редирект через Google.")
        
    else:
        print("Неверный выбор, сэр.")
        return

    print(f"[Ссылка]: {generated_url}")
    print("-" * 50)
    print("[Полигон]: Копирую эту ссылку в буфер обмена ПК...")
    
    # Копируем ссылку в память компьютера
    pyperclip.copy(generated_url)
    
    print("[Полигон]: Ссылка успешно закинута в буфер! Ждем реакцию Джарвиса...")
    time.sleep(2)

if __name__ == "__main__":
    main()