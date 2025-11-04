#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Отладочный скрипт для диагностики проблем запуска бота
"""

import logging
import os
import sys
from dotenv import load_dotenv

print("=== ОТЛАДКА ЗАПУСКА БОТА ===")

# Шаг 1: Проверка загрузки переменных окружения
print("1. Загружаем переменные окружения...")
try:
    load_dotenv()
    print("✅ .env файл загружен")
except Exception as e:
    print(f"❌ Ошибка загрузки .env: {e}")
    sys.exit(1)

# Шаг 2: Проверка BOT_TOKEN
print("2. Проверяем BOT_TOKEN...")
BOT_TOKEN = os.getenv('BOT_TOKEN')
if BOT_TOKEN:
    print(f"✅ BOT_TOKEN найден: {BOT_TOKEN[:10]}...")
else:
    print("❌ BOT_TOKEN не найден!")
    sys.exit(1)

# Шаг 3: Проверка импорта telebot
print("3. Импортируем telebot...")
try:
    import telebot
    print("✅ telebot импортирован")
except Exception as e:
    print(f"❌ Ошибка импорта telebot: {e}")
    sys.exit(1)

# Шаг 4: Создание экземпляра бота
print("4. Создаем экземпляр бота...")
try:
    bot = telebot.TeleBot(BOT_TOKEN)
    print("✅ Бот создан")
except Exception as e:
    print(f"❌ Ошибка создания бота: {e}")
    sys.exit(1)

# Шаг 5: Проверка импорта database
print("5. Импортируем database...")
try:
    from database import DatabaseManager
    print("✅ DatabaseManager импортирован")
except Exception as e:
    print(f"❌ Ошибка импорта DatabaseManager: {e}")
    sys.exit(1)

# Шаг 6: Создание экземпляра DatabaseManager
print("6. Создаем экземпляр DatabaseManager...")
try:
    db = DatabaseManager()
    print("✅ DatabaseManager создан")
except Exception as e:
    print(f"❌ Ошибка создания DatabaseManager: {e}")
    sys.exit(1)

# Шаг 7: Подключение к базе данных
print("7. Подключаемся к базе данных...")
try:
    result = db.connect()
    if result:
        print("✅ Подключение к БД успешно")
    else:
        print("❌ Не удалось подключиться к БД")
        sys.exit(1)
except Exception as e:
    print(f"❌ Ошибка подключения к БД: {e}")
    sys.exit(1)

# Шаг 8: Создание таблиц
print("8. Создаем таблицы...")
try:
    db.create_tables()
    print("✅ Таблицы созданы/проверены")
except Exception as e:
    print(f"❌ Ошибка создания таблиц: {e}")
    sys.exit(1)

# Шаг 9: Проверка API бота
print("9. Проверяем API бота...")
try:
    me = bot.get_me()
    if me:
        print(f"✅ Бот работает: @{me.username}")
    else:
        print("❌ Не удалось получить информацию о боте")
        sys.exit(1)
except Exception as e:
    print(f"❌ Ошибка API бота: {e}")
    sys.exit(1)

print("\n🎉 ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ УСПЕШНО!")
print("Бот должен запускаться без проблем.")

# Закрываем соединение с БД
try:
    db.disconnect()
    print("✅ Соединение с БД закрыто")
except:
    pass