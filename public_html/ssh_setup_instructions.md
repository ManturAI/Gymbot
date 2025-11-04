# 🔐 Установка через SSH на Beget

## Шаг 1: Подключение к SSH

### Windows (PowerShell или CMD):
```bash
ssh ваш_логин@ssh.beget.com
# или
ssh ваш_логин@raivprsu.beget.tech
```

### Альтернативно через PuTTY:
- Host: `ssh.beget.com`
- Port: `22`
- Username: ваш логин от панели Beget
- Password: ваш пароль от панели Beget

## Шаг 2: Навигация к папке сайта

```bash
# Переходим в папку вашего домена
cd public_html

# Проверяем, что файлы загружены
ls -la
```

Вы должны увидеть файлы:
- bot.py
- requirements.txt
- .env
- и другие файлы проекта

## Шаг 3: Проверка Python

```bash
# Проверяем доступные версии Python
python3 --version
python --version

# Проверяем pip
pip3 --version
pip --version
```

## Шаг 4: Установка зависимостей

```bash
# Устанавливаем зависимости из requirements.txt
pip3 install --user -r requirements.txt

# Если pip3 не работает, попробуйте:
python3 -m pip install --user -r requirements.txt

# Или для локального пользователя:
pip install --user -r requirements.txt
```

## Шаг 5: Проверка установки

```bash
# Проверяем, что модули установились
python3 -c "import flask; print('Flask OK')"
python3 -c "import telebot; print('pyTelegramBotAPI OK')"
python3 -c "import mysql.connector; print('MySQL connector OK')"
```

## Шаг 6: Запуск бота (тест)

```bash
# Тестовый запуск (остановите через Ctrl+C)
python3 bot.py
```

## Возможные проблемы и решения:

### Ошибка: "pip: command not found"
```bash
# Попробуйте:
python3 -m ensurepip --user
python3 -m pip install --user -r requirements.txt
```

### Ошибка: "Permission denied"
```bash
# Используйте флаг --user для установки в домашнюю папку
pip3 install --user -r requirements.txt
```

### Ошибка: "Python not found"
```bash
# Проверьте доступные версии:
which python
which python3
ls /usr/bin/python*
```

### Если Python недоступен через SSH:
- Обратитесь в техподдержку Beget
- Возможно, нужно использовать веб-интерфейс для Python приложений
- Рассмотрите PHP версию бота

## Настройка автозапуска (если нужно):

```bash
# Создаем скрипт автозапуска
nano start_bot.sh

# Содержимое файла:
#!/bin/bash
cd /home/ваш_логин/public_html
python3 bot.py

# Делаем исполняемым:
chmod +x start_bot.sh
```

## Проверка логов:

```bash
# Просмотр логов бота
tail -f bot.log

# Просмотр последних 50 строк
tail -n 50 bot.log
```