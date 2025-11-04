#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Telegram Bot для дневника тренировок - БЕЗОПАСНАЯ ВЕРСИЯ
Упрощенная версия с дополнительными проверками
"""

import logging
import os
import sys
from dotenv import load_dotenv
import telebot
from telebot import types

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_safe.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Инициализация бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не найден в переменных окружения!")
    sys.exit(1)

try:
    bot = telebot.TeleBot(BOT_TOKEN)
    logger.info("Бот успешно инициализирован")
except Exception as e:
    logger.error(f"Ошибка создания бота: {e}")
    sys.exit(1)

# Инициализация базы данных (с защитой от ошибок)
db = None
try:
    from database import DatabaseManager
    db = DatabaseManager()
    if db.connect():
        db.create_tables()
        logger.info("База данных успешно инициализирована")
    else:
        logger.warning("Не удалось подключиться к базе данных, работаем без БД")
        db = None
except Exception as e:
    logger.error(f"Ошибка инициализации базы данных: {e}")
    logger.warning("Работаем без базы данных")
    db = None

# Состояния пользователей
user_states = {}

def create_main_keyboard():
    """Создание основной клавиатуры"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("📝 Добавить тренировку", "📊 Мои тренировки")
    keyboard.add("📈 Статистика")
    return keyboard

@bot.message_handler(commands=['start'])
def start_command(message):
    """Обработчик команды /start"""
    try:
        if not message or not message.from_user:
            logger.warning("Получено сообщение без пользователя")
            return
            
        user_id = message.from_user.id
        username = getattr(message.from_user, 'username', None) or getattr(message.from_user, 'first_name', None) or "Пользователь"
        first_name = getattr(message.from_user, 'first_name', None) or "Пользователь"
        
        # Регистрируем пользователя в базе данных (если доступна)
        if db:
            try:
                db.add_user(user_id, username)
                logger.info(f"Пользователь {username} ({user_id}) зарегистрирован в БД")
            except Exception as e:
                logger.error(f"Ошибка регистрации пользователя в БД: {e}")
        
        welcome_text = f"""
🏋️‍♂️ Добро пожаловать в Дневник Тренировок!

Привет, {first_name}! 

Этот бот поможет тебе:
• 📝 Записывать тренировки
• 📊 Отслеживать прогресс
• 📈 Анализировать статистику

Выбери действие из меню ниже:
        """
        
        bot.send_message(
            message.chat.id, 
            welcome_text, 
            reply_markup=create_main_keyboard()
        )
        
        # Дополнительно: инлайн-кнопка для открытия Telegram WebApp (Mini App)
        try:
            webapp_base = os.getenv('WEBAPP_URL') or os.getenv('WEBHOOK_URL')
            webapp_url = (webapp_base.rstrip('/') + '/index.html') if webapp_base else 'https://raivprsu.beget.tech/index.html'
            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton('🧩 Открыть WebApp', web_app=types.WebAppInfo(url=webapp_url)))
            bot.send_message(
                message.chat.id,
                "Открой Mini App для быстрого ввода и статистики:",
                reply_markup=kb
            )
        except Exception as ie:
            logger.error(f"Ошибка добавления кнопки WebApp: {ie}")

        logger.info(f"Пользователь {username} ({user_id}) запустил бота")
        
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        try:
            bot.send_message(
                message.chat.id, 
                "❌ Произошла ошибка. Попробуйте позже."
            )
        except:
            pass

@bot.message_handler(func=lambda message: message and message.text and message.text == "📝 Добавить тренировку")
def add_workout_start(message):
    """Начало добавления тренировки"""
    try:
        if not message or not message.from_user:
            return
            
        bot.send_message(
            message.chat.id,
            "💪 Функция добавления тренировок временно недоступна.\nВедется техническое обслуживание.",
            reply_markup=create_main_keyboard()
        )
        logger.info(f"Пользователь {message.from_user.id} попытался добавить тренировку")
    except Exception as e:
        logger.error(f"Ошибка в add_workout_start: {e}")

@bot.message_handler(func=lambda message: message and message.text and message.text == "📊 Мои тренировки")
def show_workouts(message):
    """Показать тренировки пользователя"""
    try:
        if not message or not message.from_user:
            return
            
        if not db:
            bot.send_message(
                message.chat.id,
                "❌ База данных недоступна. Попробуйте позже.",
                reply_markup=create_main_keyboard()
            )
            return
            
        bot.send_message(
            message.chat.id,
            "📊 Функция просмотра тренировок временно недоступна.\nВедется техническое обслуживание.",
            reply_markup=create_main_keyboard()
        )
        logger.info(f"Пользователь {message.from_user.id} запросил свои тренировки")
    except Exception as e:
        logger.error(f"Ошибка в show_workouts: {e}")

@bot.message_handler(func=lambda message: message and message.text and message.text == "📈 Статистика")
def show_stats(message):
    """Показать статистику тренировок"""
    try:
        if not message or not message.from_user:
            return
            
        if not db:
            bot.send_message(
                message.chat.id,
                "❌ База данных недоступна. Попробуйте позже.",
                reply_markup=create_main_keyboard()
            )
            return
            
        bot.send_message(
            message.chat.id,
            "📈 Функция статистики временно недоступна.\nВедется техническое обслуживание.",
            reply_markup=create_main_keyboard()
        )
        logger.info(f"Пользователь {message.from_user.id} запросил статистику")
    except Exception as e:
        logger.error(f"Ошибка в show_stats: {e}")

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    """Обработка всех остальных сообщений"""
    try:
        if not message or not message.text or not message.from_user:
            return
            
        bot.send_message(
            message.chat.id,
            "🤖 Используйте кнопки меню для навигации.",
            reply_markup=create_main_keyboard()
        )
        logger.info(f"Пользователь {message.from_user.id} отправил: {message.text}")
    except Exception as e:
        logger.error(f"Ошибка в handle_all_messages: {e}")

def main():
    """Основная функция запуска бота"""
    logger.info("🚀 Запуск БЕЗОПАСНОЙ версии бота в режиме polling...")
    
    try:
        # Проверяем работоспособность бота
        me = bot.get_me()
        logger.info(f"Бот запущен: @{me.username}")
        
        # Удаляем webhook если он был установлен
        bot.remove_webhook()
        logger.info("Webhook удален")
        
        # Запускаем polling
        bot.infinity_polling(
            timeout=10, 
            long_polling_timeout=5,
            none_stop=True,
            interval=1
        )
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()