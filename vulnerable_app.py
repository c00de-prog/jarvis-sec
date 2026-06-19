# vulnerable_app.py
from flask import Flask, request, render_template_string, make_response

app = Flask(__name__)

# ЭТАП 1: Имитируем раскрытие технологий и уязвимый CORS
@app.after_request
def add_custom_headers(response):
    response.headers["Server"] = "Werkzeug/3.1.8 Python/3.11.9 (DEBUG-VERSION)"
    response.headers["X-Powered-By"] = "Flask-Core/Backend"
    response.headers["Access-Control-Allow-Origin"] = "*" # Опасный CORS
    return response

# Главная страница с дебаг-комментарием
@app.route('/')
def index():
    html = """
    <html>
        <head><title>SecureCorp Local Mainframe</title></head>
        <body>
            <h1>Добро пожаловать в локальную систему управления!</h1>
            <p>Статус систем: <span style="color: green;">ONLINE</span></p>
            <!-- FIXME: Удалить перед деплоем! Ключ шифрования сессий: 91b10167-test-key-2026 -->
            <p>Используйте меню Джарвиса для проведения безопасного аудита.</p>
        </body>
    </html>
    """
    return render_template_string(html)

# ЭТАП 2: Скрытые критические пути
@app.route('/.env')
def dotenv_leak():
    return "DB_HOST=127.0.0.1\nDB_USER=admin\nDB_PASS=SuperSecretPassword2026!\nJWT_SECRET=JarvisTokenKey"

@app.route('/admin/')
def admin_panel():
    return "<h1>Панель Администратора (Доступ открыт)</h1><p>Кнопка: Сбросить базу данных.</p>"

# ЭТАП 4: Имитация уязвимостей для фаззинга
@app.route('/login')
def login_route():
    username = request.args.get('username', '')
    # Если в запросе есть кавычка, имитируем падение СУБД для проверки SQLi
    if "'" in username or '"' in username:
        return "Internal Server Error: mysql_fetch_array() expects parameter 1 to be resource, boolean given in /var/www/db.py on line 42", 500
    return "Форма авторизации: пользователь не найден."

@app.route('/search')
def search_route():
    q = request.args.get('q', '')
    # Возвращаем строку обратно в чистом виде (XSS)
    return f"<h1>Результаты поиска для: {q}</h1><p>Ничего не найдено.</p>"

if __name__ == '__main__':
    print("[🔥 LAB SITE]: Запуск тестового уязвимого стенда на http://127.0.0.1:5000")
    app.run(port=5000, debug=True)