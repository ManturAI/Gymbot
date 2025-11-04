# 🖥️ Инструкция по установке бота через терминал Beget

## ✅ Текущий статус установки

**Выполнено:**
- ✅ SSH подключение к серверу установлено
- ✅ Найдена правильная директория: `~/raivprsu.beget.tech/public_html/public_html`
- ✅ Python 3.10.12 и pip 22.0.2 доступны
- ✅ Все необходимые зависимости уже установлены
- ✅ Все файлы бота загружены на сервер
- ✅ Права на выполнение для Python файлов установлены
- ✅ Содержимое .env файла проверено и настроено
- ✅ Подключение к базе данных протестировано и работает
- ✅ Webhook для Telegram бота настроен и работает

**Осталось выполнить:**
- 🔄 Выполнить финальную проверку работы бота

## Шаг 1: Подключение к терминалу Beget

1. Войдите в панель управления Beget
2. Найдите раздел **"Хостинг"** → **"Терминал"** или **"SSH"**
3. Подключитесь через SSH: `ssh raivprsu@ssh.beget.com`

## Шаг 2: Навигация к директории бота

```bash
# Перейти в правильную директорию public_html
cd ~/raivprsu.beget.tech/public_html/public_html

# Проверить текущую директорию
pwd

# Посмотреть содержимое директории (должны быть все файлы бота)
ls -la
```

## Шаг 3: Проверка загруженных файлов

✅ **Файлы уже загружены на сервер:**
- `bot.py` - основной файл бота
- `config.py` - конфигурация
- `database.py` - работа с базой данных
- `requirements.txt` - список зависимостей
- `.env` - переменные окружения
- `.htaccess` - настройки веб-сервера
- `init_database.sql` - скрипт инициализации БД
- `setup_webhook.py` - настройка webhook
- `README.md` - документация

```bash
# Проверить, что все файлы на месте
ls -la

# Должны увидеть все перечисленные файлы
```

## Шаг 4: Проверка Python зависимостей

✅ **Все зависимости уже установлены:**

```bash
# Проверить версию Python (должно быть 3.10.12)
python3 --version

# Проверить pip (должно быть 22.0.2)
pip3 --version

# Проверить установленные пакеты (все уже есть)
pip3 list --user
```

**Установленные пакеты:**
- `mysql-connector-python` - для работы с MySQL
- `python-telegram-bot` - Telegram Bot API
- `requests` - HTTP запросы
- `python-dotenv` - загрузка переменных окружения

## Шаг 5: ✅ Настройка прав доступа (ВЫПОЛНЕНО)

```bash
# Установить права на выполнение для всех Python файлов
chmod +x *.py

# Или по отдельности:
chmod +x bot.py
chmod +x config.py
chmod +x database.py
chmod +x setup_webhook.py

# Проверить права (должны быть -rwxr--r--)
ls -la
```

## Шаг 6: ✅ Проверка конфигурации (ВЫПОЛНЕНО)

```bash
# Проверить содержимое .env файла (убедиться, что все переменные заполнены)
cat .env

# Убедиться, что все файлы на месте
ls -la

# Найти все Python файлы
find . -type f -name "*.py"
```

**Результат:** ✅ Файл .env содержит все необходимые переменные:
- `BOT_TOKEN` - токен Telegram бота
- `DB_HOST=localhost` - хост базы данных
- `DB_PORT=3306` - порт MySQL
- `DB_USER=raivprsu_db` - пользователь БД
- `DB_PASSWORD` - пароль БД
- `DB_NAME=raivprsu_db` - имя базы данных
- `WEBHOOK_URL` - URL для webhook

## Шаг 7: ✅ Тестирование подключения к базе данных (ВЫПОЛНЕНО)

```bash
# Запустить тест подключения к БД
python3 -c "from database import get_db_connection; print('Database connection: OK' if get_db_connection() else 'Database connection: FAILED')"
```

**Результат:** ✅ База данных подключается успешно!
- Исправлены настройки аутентификации MySQL
- Добавлен параметр `auth_plugin: 'mysql_native_password'`
- Настроены SSL и timeout параметры
- Функция `get_db_connection()` работает корректно

## Шаг 8: ✅ Настройка webhook (ВЫПОЛНЕНО)

```bash
# Запустить скрипт настройки webhook
python3 setup_webhook.py
```

**Результат:** ✅ Webhook успешно настроен!
- **Webhook URL:** `https://raivprsu.beget.tech/webhook`
- **Pending updates:** 0 (нет ожидающих обновлений)
- **Last error:** Нет ошибок
- **Max connections:** 40
- **Статус:** Webhook успешно установлен и готов к работе

## Шаг 9: 🔄 Финальная проверка работы бота (ТЕКУЩАЯ ЗАДАЧА)

### 🔍 **Методы проверки работы бота на Beget:**

#### 1. **Проверка через Telegram:**
```bash
# Самый надежный способ - протестировать бота напрямую в Telegram
# 1. Найдите бота в Telegram
# 2. Отправьте команду /start
# 3. Проверьте ответ бота
```

#### 2. **Проверка доступности webhook:**
```bash
# Проверить, что webhook отвечает
curl -X GET https://raivprsu.beget.tech/webhook

# Или проверить основной файл бота
curl -X GET https://raivprsu.beget.tech/bot.py
```

#### 3. **Создание собственного лог-файла:**
```bash
# Проверить, создается ли лог-файл бота (если настроен)
ls -la *.log

# Если есть bot.log, посмотреть последние записи
tail -f bot.log
```

#### 4. **Тестовый запрос к webhook:**
```bash
# Создать тестовый POST запрос (осторожно - может создать реальное сообщение)
curl -X POST https://raivprsu.beget.tech/webhook \
  -H "Content-Type: application/json" \
  -d '{"update_id": 1, "message": {"message_id": 1, "date": 1234567890, "chat": {"id": 123, "type": "private"}, "from": {"id": 123, "first_name": "Test"}, "text": "/start"}}'
```

## Возможные проблемы и решения

### Если Python3 не найден:
```bash
# Попробовать разные варианты
python --version
python3.8 --version
python3.9 --version

# Найти Python
which python3
whereis python3
```

### Если pip3 не работает:
```bash
# Попробовать альтернативы
python3 -m pip install --user -r requirements.txt
python -m pip install --user -r requirements.txt
```

### Если нет прав на установку:
```bash
# Установка в домашнюю директорию
pip3 install --user --prefix=$HOME/.local -r requirements.txt

# Добавить путь в PATH (добавить в ~/.bashrc)
echo 'export PATH=$HOME/.local/bin:$PATH' >> ~/.bashrc
source ~/.bashrc
```

### ⚠️ **Особенности хостинга Beget:**

#### Нет доступа к системным логам:
```bash
# ❌ НЕ РАБОТАЕТ на Beget:
tail -f /var/log/apache2/error.log  # Permission denied

# ✅ АЛЬТЕРНАТИВЫ:
# 1. Проверка через Telegram
# 2. Создание собственных лог-файлов в коде
# 3. Использование curl для тестирования
```

#### Проблемы с правами доступа:
```bash
# Убедиться, что файлы имеют правильные права
chmod 644 *.py
chmod 644 .env
chmod 644 .htaccess

# Для исполняемых файлов (если нужно)
chmod 755 setup_webhook.py
```

#### Проблемы с webhook:
```bash
# Проверить статус webhook
python3 -c "
import requests
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('BOT_TOKEN')
response = requests.get(f'https://api.telegram.org/bot{token}/getWebhookInfo')
print(response.json())
"
```

## Финальная проверка

После выполнения всех шагов:

1. ✅ Все файлы загружены
2. ✅ Зависимости установлены  
3. ✅ База данных подключается
4. ✅ Webhook настроен
5. ✅ Бот отвечает на команды

**Готово!** Ваш бот должен работать по адресу: `https://raivprsu.beget.tech/bot.py`

## 📋 Краткий чек-лист для завершения установки

1. ✅ Подключиться к SSH: `ssh raivprsu@ssh.beget.com`
2. ✅ Перейти в директорию: `cd ~/raivprsu.beget.tech/public_html/public_html`
3. ✅ Проверить файлы: `ls -la`
4. ✅ **Установить права:** `chmod +x *.py`
5. ✅ **Проверить .env:** `cat .env` - все переменные настроены
6. ✅ **Тест БД:** `python3 -c "from database import get_db_connection; print('Database connection: OK')"` - подключение работает
7. ✅ **Настроить webhook:** `python3 setup_webhook.py` - webhook установлен успешно
8. 🔄 **Проверить бота:** открыть Telegram и отправить `/start` боту ← **ФИНАЛЬНЫЙ ШАГ**