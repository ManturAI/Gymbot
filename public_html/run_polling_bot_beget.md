# 🚀 Запуск Polling бота на сервере Beget

## 🎯 Быстрый старт (РЕКОМЕНДУЕТСЯ)

Polling бот работает **БЕЗ webhook и БЕЗ SSL** - это самое простое решение!

### Шаг 1: Подготовка файлов

Убедитесь, что на сервере есть эти файлы:
- ✅ `bot_polling.py` (основной файл бота)
- ✅ `.env` (с токеном бота)
- ✅ `requirements.txt` (зависимости)

### Шаг 2: Подключение к серверу

```bash
# Подключиться по SSH
ssh raivprsu@ssh.beget.com

# Перейти в директорию сайта
cd ~/raivprsu.beget.tech/public_html/public_html
```

### Шаг 3: Установка зависимостей

```bash
# Установить Python библиотеки
pip3 install --user -r requirements.txt

# Или установить вручную
pip3 install --user python-telegram-bot python-dotenv
```

### Шаг 4: Проверка файлов

```bash
# Проверить, что файлы на месте
ls -la

# Проверить содержимое .env
cat .env

# Должно быть:
# BOT_TOKEN=ваш_токен_бота
# WEBHOOK_URL=https://raivprsu.beget.tech
```

### Шаг 5: Запуск бота

```bash
# Запустить polling бота
python3 bot_polling.py

# Если нужно запустить в фоне:
nohup python3 bot_polling.py > bot.log 2>&1 &

# Проверить, что бот работает
ps aux | grep bot_polling
```

## 🔧 Управление ботом

### Запуск в фоне

```bash
# Запустить в фоне с логированием
nohup python3 bot_polling.py > bot.log 2>&1 &

# Получить PID процесса
echo $!

# Сохранить PID для остановки
echo $! > bot.pid
```

### Остановка бота

```bash
# Найти процесс бота
ps aux | grep bot_polling

# Остановить по PID
kill $(cat bot.pid)

# Или остановить все процессы Python
pkill -f bot_polling.py
```

### Просмотр логов

```bash
# Просмотр логов в реальном времени
tail -f bot.log

# Просмотр последних 50 строк
tail -n 50 bot.log

# Поиск ошибок в логах
grep -i error bot.log
```

## 🔄 Автоматический перезапуск

### Создание скрипта автозапуска

```bash
# Создать скрипт запуска
cat > start_bot.sh << 'EOF'
#!/bin/bash
cd ~/raivprsu.beget.tech/public_html/public_html
python3 bot_polling.py
EOF

# Сделать исполняемым
chmod +x start_bot.sh
```

### Настройка cron для автозапуска

```bash
# Открыть crontab
crontab -e

# Добавить строку для запуска каждые 5 минут (если бот упал)
*/5 * * * * /bin/bash ~/raivprsu.beget.tech/public_html/public_html/check_bot.sh

# Создать скрипт проверки
cat > check_bot.sh << 'EOF'
#!/bin/bash
if ! pgrep -f "bot_polling.py" > /dev/null; then
    cd ~/raivprsu.beget.tech/public_html/public_html
    nohup python3 bot_polling.py > bot.log 2>&1 &
fi
EOF

chmod +x check_bot.sh
```

## 🐛 Решение проблем

### Проблема 1: "python3: command not found"

```bash
# Проверить доступные версии Python
which python
which python3
python --version

# Использовать полный путь
/usr/bin/python3 bot_polling.py
```

### Проблема 2: "ModuleNotFoundError: No module named 'telegram'"

```bash
# Установить библиотеки для пользователя
pip3 install --user python-telegram-bot

# Проверить установку
python3 -c "import telegram; print('OK')"
```

### Проблема 3: "Permission denied"

```bash
# Проверить права на файлы
ls -la bot_polling.py

# Дать права на выполнение
chmod +x bot_polling.py

# Проверить права на директорию
ls -la ../
```

### Проблема 4: Бот не отвечает

```bash
# Проверить логи
tail -f bot.log

# Проверить токен бота
cat .env

# Проверить интернет соединение
curl -I https://api.telegram.org

# Тестовый запрос к Telegram API
curl "https://api.telegram.org/bot<ВАШ_ТОКЕН>/getMe"
```

## 📊 Мониторинг бота

### Проверка статуса

```bash
# Создать скрипт проверки статуса
cat > bot_status.sh << 'EOF'
#!/bin/bash
echo "=== Bot Status ==="
if pgrep -f "bot_polling.py" > /dev/null; then
    echo "✅ Bot is RUNNING"
    echo "PID: $(pgrep -f bot_polling.py)"
else
    echo "❌ Bot is STOPPED"
fi

echo ""
echo "=== Last 10 log lines ==="
tail -n 10 bot.log

echo ""
echo "=== Memory usage ==="
ps aux | grep bot_polling | grep -v grep
EOF

chmod +x bot_status.sh

# Запустить проверку
./bot_status.sh
```

### Создание простого веб-интерфейса для мониторинга

```bash
# Создать простую страницу статуса
cat > status.php << 'EOF'
<?php
$botRunning = shell_exec('pgrep -f "bot_polling.py"');
$lastLogs = shell_exec('tail -n 20 bot.log');

echo "<h1>Gym Diary Bot Status</h1>";
echo "<p>Status: " . ($botRunning ? "✅ RUNNING (PID: " . trim($botRunning) . ")" : "❌ STOPPED") . "</p>";
echo "<h2>Last logs:</h2>";
echo "<pre>" . htmlspecialchars($lastLogs) . "</pre>";

if (!$botRunning) {
    echo "<p><a href='?restart=1'>🔄 Restart Bot</a></p>";
}

if (isset($_GET['restart']) && !$botRunning) {
    shell_exec('cd ~/raivprsu.beget.tech/public_html/public_html && nohup python3 bot_polling.py > bot.log 2>&1 &');
    echo "<p>✅ Bot restart initiated!</p>";
    echo "<script>setTimeout(() => location.reload(), 3000);</script>";
}
?>
EOF
```

## 🎉 Финальная проверка

После запуска бота:

1. **Проверьте процесс:**
   ```bash
   ps aux | grep bot_polling
   ```

2. **Проверьте логи:**
   ```bash
   tail -f bot.log
   ```

3. **Протестируйте в Telegram:**
   - Отправьте `/start` боту
   - Попробуйте добавить тренировку
   - Проверьте команды

4. **Проверьте автозапуск:**
   ```bash
   # Остановить бота
   pkill -f bot_polling.py
   
   # Подождать 5 минут
   # Проверить, что cron перезапустил
   ps aux | grep bot_polling
   ```

## 🆘 Экстренные команды

```bash
# Полная остановка всех процессов бота
pkill -9 -f bot_polling.py

# Очистка логов
> bot.log

# Перезапуск с чистыми логами
nohup python3 bot_polling.py > bot.log 2>&1 &

# Проверка всех Python процессов
ps aux | grep python
```

**🎯 ГЛАВНОЕ: Polling бот работает БЕЗ SSL и webhook - это самое надежное решение для вашего случая!**