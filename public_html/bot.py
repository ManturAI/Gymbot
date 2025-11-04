#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cgi
import cgitb
import json
import logging
import os
import re
import sys
from urllib.parse import parse_qs
import telebot
from telebot import types
from database import DatabaseManager
from config import BOT_TOKEN, WEBHOOK_URL, WEBHOOK_PATH, LOGGING_CONFIG
import logging.config

# Включаем отладку CGI
cgitb.enable()

# Настройка логирования
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

# Инициализация базы данных
db = DatabaseManager()
# Подключаемся к базе данных при запуске
if not db.connect():
    logger.error("Не удалось подключиться к базе данных!")
else:
    # Создаем таблицы если их нет
    db.create_tables()

# Словарь для хранения состояний пользователей
user_states = {}

class UserState:
    WAITING_EXERCISE = "waiting_exercise"
    WAITING_SETS_REPS = "waiting_sets_reps"
    WAITING_WEIGHT = "waiting_weight"

def create_main_keyboard():
    """Создание основной клавиатуры"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        types.KeyboardButton("📝 Добавить тренировку"),
        types.KeyboardButton("📊 Мои тренировки")
    )
    keyboard.add(
        types.KeyboardButton("📈 Статистика"),
        types.KeyboardButton("ℹ️ Помощь")
    )
    return keyboard

def parse_workout_input(text):
    """Парсинг ввода тренировки в формате: упражнение подходы повторения [вес]"""
    pattern = r'^(.+?)\s+(\d+)\s+(\d+)(?:\s+(\d+(?:\.\d+)?))?\s*(?:кг|kg)?$'
    match = re.match(pattern, text.strip(), re.IGNORECASE)
    
    if match:
        exercise = match.group(1).strip()
        sets = int(match.group(2))
        reps = int(match.group(3))
        weight = float(match.group(4)) if match.group(4) else None
        return exercise, sets, reps, weight
    return None

@bot.message_handler(commands=['start'])
def start_command(message):
    """Обработчик команды /start"""
    try:
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name

        # Регистрируем пользователя в базе данных
        db.register_user(user_id, username)
        
        welcome_text = f"""
🏋️‍♂️ Добро пожаловать в Дневник Тренировок!

Привет, {username}! Я помогу тебе вести учет твоих тренировок.

📝 Что я умею:
• Записывать твои тренировки
• Показывать историю тренировок
• Вести статистику прогресса

🎯 Как добавить тренировку:
Просто напиши: "Жим лежа 3 10 80"
(упражнение, подходы, повторения, вес в кг)

Используй кнопки ниже для навигации! 👇
"""

        bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_keyboard())
        logger.info(f"Пользователь {user_id} ({username}) запустил бота")

        # Дополнительно: кнопка для открытия WebApp
        try:
            # Берем явный WEBAPP_URL, иначе используем домен из WEBHOOK_URL,
            # чтобы не оставлять заглушку вида <ваш-домен>
            webapp_base = os.getenv('WEBAPP_URL') or os.getenv('WEBHOOK_URL') or 'https://raivprsu.beget.tech'
            try:
                from urllib.parse import urlparse
                p = urlparse(webapp_base)
                base_root = f"{p.scheme}://{p.netloc}" if p.scheme and p.netloc else webapp_base
            except Exception:
                base_root = webapp_base

            webapp_url = base_root.rstrip('/') + '/index.html'

            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton('🧩 Открыть WebApp', web_app=types.WebAppInfo(url=webapp_url)))
            bot.send_message(message.chat.id, "Открой Mini App для быстрого ввода и статистики:", reply_markup=kb)
        except Exception as ie:
            logger.error(f"Ошибка добавления кнопки WebApp: {ie}")
        
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        bot.send_message(message.chat.id, "Произошла ошибка при запуске. Попробуйте еще раз.")

@bot.message_handler(commands=['help'])
def help_command(message):
    """Обработчик команды /help"""
    help_text = """
🆘 Помощь по использованию бота

📝 Добавление тренировки:
• Формат: "Название упражнения подходы повторения [вес]"
• Примеры:
  - "Жим лежа 3 10 80" (с весом)
  - "Отжимания 3 15" (без веса)
  - "Приседания 4 12 60"

📊 Просмотр тренировок:
• Нажми "📊 Мои тренировки" для просмотра последних записей

📈 Статистика:
• Нажми "📈 Статистика" для просмотра прогресса

❌ Отмена действия:
• Используй кнопку "❌ Отмена" или команду /cancel

🔄 Начать заново:
• Используй команду /start
"""
    bot.send_message(message.chat.id, help_text, reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "📝 Добавить тренировку")
def add_workout_button(message):
    """Обработчик кнопки добавления тренировки"""
    user_id = message.from_user.id
    user_states[user_id] = UserState.WAITING_EXERCISE
    
    cancel_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    cancel_keyboard.add(types.KeyboardButton("❌ Отмена"))
    
    instruction_text = """
📝 Добавление тренировки

Введи данные в формате:
"Название упражнения подходы повторения [вес]"

Примеры:
• "Жим лежа 3 10 80"
• "Отжимания 3 15"
• "Приседания 4 12 60"

Вес указывается в килограммах (необязательно).
"""
    
    bot.send_message(message.chat.id, instruction_text, reply_markup=cancel_keyboard)

@bot.message_handler(func=lambda message: message.text == "📊 Мои тренировки")
def show_workouts_button(message):
    """Обработчик кнопки просмотра тренировок"""
    try:
        user_id = message.from_user.id
        workouts = db.get_user_workouts(user_id, limit=10)
        
        if not workouts:
            bot.send_message(message.chat.id, "У тебя пока нет записанных тренировок. Добавь первую! 💪", 
                           reply_markup=create_main_keyboard())
            return
        
        response = "📊 Твои последние тренировки:\n\n"
        
        for i, workout in enumerate(workouts, 1):
            # Используем workout_date или created_at для даты
            if workout.get('workout_date'):
                date_str = workout['workout_date'].strftime("%d.%m.%Y %H:%M")
            elif workout.get('created_at'):
                date_str = workout['created_at'].strftime("%d.%m.%Y %H:%M")
            else:
                date_str = "Дата неизвестна"
            
            # Формируем полное описание тренировки
            response += f"🏋️‍♂️ {i}. {workout['exercise_name']}\n"
            response += f"📅 {date_str}\n"
            
            # Показываем все подходы
            sets = workout.get('sets', [])
            if sets:
                response += "💪 Подходы:\n"
                total_reps = 0
                total_volume = 0
                
                for j, set_data in enumerate(sets, 1):
                    reps = set_data.get('reps', 0)
                    weight = set_data.get('weight')
                    total_reps += reps
                    
                    if weight:
                        response += f"   {j}. {reps} повторений × {weight} кг\n"
                        total_volume += reps * weight
                    else:
                        response += f"   {j}. {reps} повторений\n"
                
                # Добавляем итоговую информацию
                response += f"📊 Итого: {len(sets)} подходов, {total_reps} повторений"
                if total_volume > 0:
                    response += f", {total_volume} кг общий объем"
                response += "\n"
            else:
                response += "💪 Данные о подходах отсутствуют\n"
            
            response += "\n" + "─" * 30 + "\n\n"
        
        # Разбиваем длинное сообщение на части если нужно
        if len(response) > 4000:
            # Отправляем по частям
            parts = response.split("─" * 30)
            current_part = "📊 Твои последние тренировки:\n\n"
            
            for part in parts:
                if part.strip():
                    if len(current_part + part) > 4000:
                        bot.send_message(message.chat.id, current_part)
                        current_part = part + "\n" + "─" * 30 + "\n\n"
                    else:
                        current_part += part + "\n" + "─" * 30 + "\n\n"
            
            if current_part.strip():
                bot.send_message(message.chat.id, current_part, reply_markup=create_main_keyboard())
        else:
            bot.send_message(message.chat.id, response, reply_markup=create_main_keyboard())
        
    except Exception as e:
        logger.error(f"Ошибка при получении тренировок: {e}")
        bot.send_message(message.chat.id, "Ошибка при загрузке тренировок.", reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "📈 Статистика")
def show_stats_button(message):
    """Обработчик кнопки статистики"""
    try:
        user_id = message.from_user.id
        stats = db.get_workout_stats(user_id)
        workouts = db.get_user_workouts(user_id)
        
        if not workouts:
            bot.send_message(message.chat.id, "Статистика пока недоступна. Добавь несколько тренировок! 📊", 
                           reply_markup=create_main_keyboard())
            return
        
        # Общая статистика
        response = "📈 Твоя статистика:\n\n"
        
        if stats:
            response += f"🏋️‍♂️ Всего тренировок: {stats.get('total_workouts', 0)}\n"
            response += f"💪 Уникальных упражнений: {stats.get('unique_exercises', 0)}\n"
            response += f"📅 Дней тренировок: {stats.get('training_days', 0)}\n\n"
        
        # Детальная статистика по упражнениям
        exercise_stats = {}
        total_sets = 0
        total_reps = 0
        total_volume = 0
        
        for workout in workouts:
            exercise_name = workout['exercise_name']
            sets = workout.get('sets', [])
            
            if exercise_name not in exercise_stats:
                exercise_stats[exercise_name] = {
                    'workouts': 0,
                    'total_sets': 0,
                    'total_reps': 0,
                    'total_volume': 0,
                    'max_weight': 0,
                    'max_reps': 0
                }
            
            exercise_stats[exercise_name]['workouts'] += 1
            exercise_stats[exercise_name]['total_sets'] += len(sets)
            total_sets += len(sets)
            
            for set_data in sets:
                reps = set_data.get('reps', 0)
                weight = set_data.get('weight', 0)
                
                exercise_stats[exercise_name]['total_reps'] += reps
                total_reps += reps
                
                if weight:
                    volume = reps * weight
                    exercise_stats[exercise_name]['total_volume'] += volume
                    total_volume += volume
                    
                    if weight > exercise_stats[exercise_name]['max_weight']:
                        exercise_stats[exercise_name]['max_weight'] = weight
                
                if reps > exercise_stats[exercise_name]['max_reps']:
                    exercise_stats[exercise_name]['max_reps'] = reps
        
        # Общие итоги
        response += f"📊 ОБЩИЕ ИТОГИ:\n"
        response += f"🔄 Всего подходов: {total_sets}\n"
        response += f"🔢 Всего повторений: {total_reps}\n"
        if total_volume > 0:
            response += f"⚖️ Общий объем: {total_volume:.1f} кг\n"
        
        response += f"\n📋 СТАТИСТИКА ПО УПРАЖНЕНИЯМ:\n\n"
        
        # Сортируем упражнения по количеству тренировок
        sorted_exercises = sorted(exercise_stats.items(), 
                                key=lambda x: x[1]['workouts'], reverse=True)
        
        for exercise_name, stats_data in sorted_exercises:
            response += f"🏋️‍♂️ {exercise_name}:\n"
            response += f"   📅 Тренировок: {stats_data['workouts']}\n"
            response += f"   💪 Подходов: {stats_data['total_sets']}\n"
            response += f"   🔄 Повторений: {stats_data['total_reps']}\n"
            
            if stats_data['max_weight'] > 0:
                response += f"   ⚖️ Макс. вес: {stats_data['max_weight']} кг\n"
                response += f"   📦 Объем: {stats_data['total_volume']:.1f} кг\n"
            
            response += f"   🎯 Макс. повторений: {stats_data['max_reps']}\n\n"
        
        # Разбиваем длинное сообщение на части если нужно
        if len(response) > 4000:
            # Отправляем общую статистику
            general_stats = response.split("📋 СТАТИСТИКА ПО УПРАЖНЕНИЯМ:")[0]
            bot.send_message(message.chat.id, general_stats)
            
            # Отправляем статистику по упражнениям частями
            exercise_part = "📋 СТАТИСТИКА ПО УПРАЖНЕНИЯМ:\n\n"
            exercises_text = response.split("📋 СТАТИСТИКА ПО УПРАЖНЕНИЯМ:\n\n")[1]
            
            current_part = exercise_part
            for line in exercises_text.split('\n'):
                if len(current_part + line + '\n') > 4000:
                    bot.send_message(message.chat.id, current_part)
                    current_part = line + '\n'
                else:
                    current_part += line + '\n'
            
            if current_part.strip():
                bot.send_message(message.chat.id, current_part, reply_markup=create_main_keyboard())
        else:
            bot.send_message(message.chat.id, response, reply_markup=create_main_keyboard())
        
    except Exception as e:
        logger.error(f"Ошибка при получении статистики: {e}")
        bot.send_message(message.chat.id, "Ошибка при загрузке статистики.", reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "ℹ️ Помощь")
def help_button(message):
    """Обработчик кнопки помощи"""
    help_command(message)

@bot.message_handler(func=lambda message: message.text == "❌ Отмена")
def cancel_button(message):
    """Обработчик кнопки отмены"""
    user_id = message.from_user.id
    if user_id in user_states:
        del user_states[user_id]
    
    bot.send_message(message.chat.id, "Действие отменено.", reply_markup=create_main_keyboard())

@bot.message_handler(commands=['cancel'])
def cancel_command(message):
    """Обработчик команды /cancel"""
    cancel_button(message)

@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    """Обработка данных из Telegram WebApp (Mini App)"""
    try:
        data_str = getattr(message, 'web_app_data', None) and message.web_app_data.data or '{}'
        payload = json.loads(data_str)
        action = payload.get('action')

        if action == 'add_workout':
            exercise = payload.get('exercise')
            sets = payload.get('sets')
            reps = payload.get('reps')
            weight = payload.get('weight')
            sets_data = payload.get('sets_data')

            if not exercise or (not sets_data and (sets is None or reps is None)):
                bot.send_message(message.chat.id, '❌ Неполные данные. Укажи упражнение и подходы/повторения.', reply_markup=create_main_keyboard())
                return

            ok = db.add_workout(
                telegram_id=message.from_user.id,
                exercise_name=exercise,
                sets=sets,
                reps=reps,
                weight=weight,
                sets_data=sets_data
            )

            if ok:
                bot.send_message(message.chat.id, '✅ Тренировка добавлена через WebApp!', reply_markup=create_main_keyboard())
            else:
                bot.send_message(message.chat.id, '❌ Ошибка добавления тренировки.', reply_markup=create_main_keyboard())

        elif action == 'get_workouts':
            workouts = db.get_user_workouts(message.from_user.id, limit=10)
            if not workouts:
                bot.send_message(message.chat.id, 'Пока нет записей.', reply_markup=create_main_keyboard())
                return
            text = '📊 Последние тренировки (WebApp):\n\n'
            for i, w in enumerate(workouts, 1):
                if w.get('workout_date'):
                    date_str = w['workout_date'].strftime('%d.%m.%Y %H:%M')
                elif w.get('created_at'):
                    date_str = w['created_at'].strftime('%d.%m.%Y %H:%M')
                else:
                    date_str = 'Дата неизвестна'
                text += f"{i}. {w['exercise_name']} — {date_str}\n"
            bot.send_message(message.chat.id, text, reply_markup=create_main_keyboard())

        elif action == 'get_stats':
            stats = db.get_workout_stats(message.from_user.id)
            if stats:
                bot.send_message(message.chat.id, f"📈 Статистика: тренировки={stats.get('total_workouts',0)}, дни={stats.get('training_days',0)}, упражнения={stats.get('unique_exercises',0)}", reply_markup=create_main_keyboard())
            else:
                bot.send_message(message.chat.id, 'Статистика не найдена.', reply_markup=create_main_keyboard())

        else:
            bot.send_message(message.chat.id, 'Команда WebApp не распознана.', reply_markup=create_main_keyboard())

    except Exception as e:
        logger.error(f"web_app_data error: {e}")
        bot.send_message(message.chat.id, '❌ Ошибка обработки данных WebApp', reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: True)
def handle_text_messages(message):
    """Обработчик всех текстовых сообщений"""
    try:
        user_id = message.from_user.id
        text = message.text.strip()
        
        # Проверяем состояние пользователя
        if user_id in user_states and user_states[user_id] == UserState.WAITING_EXERCISE:
            # Пользователь вводит данные тренировки
            parsed = parse_workout_input(text)
            
            if parsed:
                exercise, sets, reps, weight = parsed
                
                # Сохраняем тренировку в базу данных
                success = db.add_workout(user_id, exercise, sets, reps, weight)
                
                if success:
                    weight_str = f" с весом {weight} кг" if weight else ""
                    response = f"✅ Тренировка записана!\n\n"
                    response += f"🏋️‍♂️ {exercise}\n"
                    response += f"💪 {sets} подходов × {reps} повторений{weight_str}"
                    
                    bot.send_message(message.chat.id, response, reply_markup=create_main_keyboard())
                    logger.info(f"Пользователь {user_id} добавил тренировку: {exercise}")
                else:
                    bot.send_message(message.chat.id, "Ошибка при сохранении тренировки. Попробуй еще раз.", 
                                   reply_markup=create_main_keyboard())
                
                # Убираем состояние ожидания
                del user_states[user_id]
            else:
                # Неправильный формат
                error_text = """
❌ Неправильный формат!

Используй формат:
"Название упражнения подходы повторения [вес]"

Примеры:
• "Жим лежа 3 10 80"
• "Отжимания 3 15"

Попробуй еще раз или нажми "❌ Отмена"
"""
                bot.send_message(message.chat.id, error_text)
        else:
            # Обычное сообщение - пытаемся распарсить как тренировку
            parsed = parse_workout_input(text)
            
            if parsed:
                exercise, sets, reps, weight = parsed
                
                # Сохраняем тренировку в базу данных
                success = db.add_workout(user_id, exercise, sets, reps, weight)
                
                if success:
                    weight_str = f" с весом {weight} кг" if weight else ""
                    response = f"✅ Тренировка записана!\n\n"
                    response += f"🏋️‍♂️ {exercise}\n"
                    response += f"💪 {sets} подходов × {reps} повторений{weight_str}"
                    
                    bot.send_message(message.chat.id, response, reply_markup=create_main_keyboard())
                    logger.info(f"Пользователь {user_id} добавил тренировку: {exercise}")
                else:
                    bot.send_message(message.chat.id, "Ошибка при сохранении тренировки.", 
                                   reply_markup=create_main_keyboard())
            else:
                # Неизвестная команда
                help_text = """
🤔 Не понимаю эту команду.

Используй кнопки меню или введи тренировку в формате:
"Название упражнения подходы повторения [вес]"

Например: "Жим лежа 3 10 80"

Для помощи нажми "ℹ️ Помощь"
"""
                bot.send_message(message.chat.id, help_text, reply_markup=create_main_keyboard())
                
    except Exception as e:
        logger.error(f"Ошибка в handle_text_messages: {e}")
        bot.send_message(message.chat.id, "Произошла ошибка. Попробуйте еще раз.", 
                        reply_markup=create_main_keyboard())

def handle_webhook():
    """Обработка webhook запроса"""
    try:
        # Получаем данные из POST запроса
        content_length = int(os.environ.get('CONTENT_LENGTH', 0))
        if content_length > 0:
            post_data = sys.stdin.buffer.read(content_length)
            json_data = json.loads(post_data.decode('utf-8'))
            
            # Обрабатываем обновление
            update = telebot.types.Update.de_json(json_data)
            bot.process_new_updates([update])
            
            # Возвращаем успешный ответ
            print("Content-Type: application/json")
            print()
            print('{"status": "ok"}')
            
        else:
            # GET запрос - возвращаем статус
            print("Content-Type: application/json")
            print()
            print('{"status": "webhook_active", "bot": "gym_diary"}')
            
    except Exception as e:
        logger.error(f"Ошибка в webhook: {e}")
        print("Content-Type: application/json")
        print("Status: 500 Internal Server Error")
        print()
        print(f'{{"error": "{str(e)}"}}')

def main():
    """Главная функция CGI скрипта"""
    try:
        # Определяем тип запроса
        request_method = os.environ.get('REQUEST_METHOD', 'GET')
        request_uri = os.environ.get('REQUEST_URI', '/')
        
        # Проверяем, является ли это webhook запросом
        if WEBHOOK_PATH in request_uri or request_uri.endswith('/webhook'):
            handle_webhook()
        else:
            # Обычный GET запрос - показываем статус
            print("Content-Type: text/html; charset=utf-8")
            print()
            print("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Gym Diary Bot</title>
</head>
<body>
    <h1>🏋️‍♂️ Gym Diary Bot</h1>
    <p>Бот работает и готов к приему сообщений!</p>
    <p>Найдите бота в Telegram и отправьте /start</p>
</body>
</html>
""")
            
    except Exception as e:
        logger.error(f"Ошибка в main: {e}")
        print("Content-Type: text/plain")
        print("Status: 500 Internal Server Error")
        print()
        print(f"Error: {str(e)}")

@bot.callback_query_handler(func=lambda call: call.data.startswith('workout_details_'))
def handle_workout_details(call):
    """Обработчик callback для показа деталей тренировки"""
    try:
        user_id = call.from_user.id
        
        # Извлекаем индекс тренировки из callback_data
        workout_index = int(call.data.split('_')[-1])
        
        # Получаем сохраненные данные тренировок
        if hasattr(bot, 'user_workouts_cache') and user_id in bot.user_workouts_cache:
            workouts = bot.user_workouts_cache[user_id]
            
            if workout_index < len(workouts):
                workout = workouts[workout_index]
                
                # Формируем детальную информацию о тренировке
                if workout.get('workout_date'):
                    date_str = workout['workout_date'].strftime("%d.%m.%Y %H:%M")
                elif workout.get('created_at'):
                    date_str = workout['created_at'].strftime("%d.%m.%Y %H:%M")
                else:
                    date_str = "Дата неизвестна"
                
                response = f"📋 Детали тренировки\n\n"
                response += f"🏋️‍♂️ Упражнение: {workout['exercise_name']}\n"
                response += f"📅 Дата: {date_str}\n\n"
                
                # Показываем все подходы
                sets = workout.get('sets', [])
                if sets:
                    response += "💪 Подходы:\n"
                    for i, set_data in enumerate(sets, 1):
                        reps = set_data.get('reps', 0)
                        weight = set_data.get('weight')
                        
                        if weight:
                            response += f"   {i}. {reps} повторений × {weight} кг\n"
                        else:
                            response += f"   {i}. {reps} повторений\n"
                    
                    # Добавляем общую статистику
                    total_reps = sum(s.get('reps', 0) for s in sets)
                    total_sets = len(sets)
                    response += f"\n📊 Итого: {total_sets} подходов, {total_reps} повторений"
                    
                    # Если есть вес, показываем общий объем
                    if any(s.get('weight') for s in sets):
                        total_volume = sum(s.get('reps', 0) * (s.get('weight', 0) or 0) for s in sets)
                        if total_volume > 0:
                            response += f"\n⚖️ Общий объем: {total_volume} кг"
                else:
                    response += "Данные о подходах отсутствуют"
                
                # Отправляем ответ
                bot.edit_message_text(
                    text=response,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=None
                )
                
                # Отвечаем на callback
                bot.answer_callback_query(call.id, "Детали загружены!")
                
            else:
                bot.answer_callback_query(call.id, "Тренировка не найдена", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "Данные тренировок не найдены", show_alert=True)
            
    except Exception as e:
        logger.error(f"Ошибка в handle_workout_details: {e}")
        bot.answer_callback_query(call.id, "Ошибка при загрузке деталей", show_alert=True)

if __name__ == '__main__':
    main()