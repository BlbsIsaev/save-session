# hh-save-session

Автономная CLI-утилита для сохранения авторизованной сессии **hh.ru** в JSON-файл с куками.  
Работает идентично встроенной команде `hh-scraper save-session` из основного парсера.

---

## Установка

### 1. Создайте виртуальное окружение

```bash
python -m venv .venv
```

Активируйте его:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **Windows (bash/Git Bash):** `source .venv/Scripts/activate`
- **Linux / macOS:** `source .venv/bin/activate`

### 2. Установите пакет

```bash
pip install -e .
```

### 3. Установите браузер Playwright (один раз)

```bash
playwright install chromium
```

---

## Использование

```bash
save-session <имя_файла.json>
```

### Примеры

```bash
# Сохранить сессию в файл cookies.json (в текущей папке)
save-session cookies.json

# Сохранить в произвольное место
save-session ~/sessions/my_account.json
```

### Что происходит при запуске

1. Открывается браузер Chromium (видимый, не headless).
2. Загружается страница входа `https://hh.ru/account/login`.
3. **Вы вручную** вводите логин и пароль (или используете вход через телефон/соцсеть).
4. После успешной авторизации возвращаетесь в терминал и нажимаете **Enter**.
5. Скрипт сохраняет все куки текущей сессии в указанный JSON-файл и закрывает браузер.

### Пример вывода

```
🌐 Открываем браузер для авторизации на hh.ru...
   Войдите в аккаунт вручную, затем нажмите Enter в терминале.

Нажмите Enter после успешной авторизации...

✅ Сессия сохранена в: cookies.json
   Теперь можно использовать этот файл в hh-scraper apply --cookies
```

---

## Использование файла в hh-scraper

Полученный файл куков передаётся в основной парсер:

```bash
hh-scraper apply --keyword "Python" --cookies cookies.json
```

---

## Требования

| Компонент | Версия |
|---|---|
| Python | ≥ 3.11 |
| playwright | ≥ 1.44 |
| Chromium | устанавливается через `playwright install chromium` |
