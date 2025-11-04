#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
import re
import sys
import json
import telebot
from telebot import types
from database import DatabaseManager
from config import BOT_TOKEN, LOGGING_CONFIG
import logging.config

# Настройка логирования
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Проверяем наличие токена
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не найден в переменных окружения!")
    sys.exit(1)

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

def safe_send_message(chat_id, text, reply_markup=None):
    """Безопасная отправка сообщения с обработкой ошибок"""
    try:
        return bot.send_message(chat_id, text, reply_markup=reply_markup)
    except telebot.apihelper.ApiTelegramException as e:
        if e.error_code == 403:
            logger.warning(f"Пользователь {chat_id} заблокировал бота")
            return None
        else:
            logger.error(f"Ошибка Telegram API при отправке сообщения пользователю {chat_id}: {e}")
            raise e
    except Exception as e:
        logger.error(f"Неожиданная ошибка при отправке сообщения пользователю {chat_id}: {e}")
        raise e

# Инициализация базы данных
db = DatabaseManager()
# Подключаемся к базе данных при запуске
if not db.connect():
    logger.error("Не удалось подключиться к базе данных!")
    sys.exit(1)
else:
    # Создаем таблицы если их нет
    db.create_tables()

# Словарь для хранения состояний пользователей
user_states = {}

class UserState:
    WAITING_EXERCISE = "waiting_exercise"
    WAITING_SETS_REPS = "waiting_sets_reps"
    WAITING_WEIGHT = "waiting_weight"
    SELECTING_STATS_TYPE = "selecting_stats_type"
    WAITING_EXERCISE_NAME_BEST = "waiting_exercise_name_best"
    WAITING_EXERCISE_NAME_LAST = "waiting_exercise_name_last"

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

def create_workout_type_keyboard():
    """Создание клавиатуры для выбора типа тренировки"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        types.KeyboardButton("💪 Силовая"),
        types.KeyboardButton("🏃 Кардио")
    )
    keyboard.add(
        types.KeyboardButton("🧘 Растяжка"),
        types.KeyboardButton("❌ Отмена")
    )
    return keyboard

def create_cancel_keyboard():
    """Создание клавиатуры с кнопкой отмены"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("❌ Отмена"))
    return keyboard

def create_stats_keyboard():
    """Создание клавиатуры для выбора типа статистики"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        types.KeyboardButton("🏆 Лучший результат"),
        types.KeyboardButton("📅 Последний результат")
    )
    keyboard.add(
        types.KeyboardButton("📊 Общая статистика"),
        types.KeyboardButton("🔙 Назад")
    )
    return keyboard

@bot.message_handler(commands=['start'])
def start_command(message):
    """Обработчик команды /start"""
    try:
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        
        # Регистрируем пользователя в базе данных
        if db.register_user(user_id, username):
            logger.info(f"Пользователь {username} (ID: {user_id}) зарегистрирован")
        
        welcome_text = f"""
🏋️‍♂️ Добро пожаловать в Gym Diary Bot, {message.from_user.first_name}!

Этот бот поможет вам вести дневник тренировок.

Доступные функции:
📝 Добавить тренировку - записать новую тренировку
📊 Мои тренировки - посмотреть историю тренировок
📈 Статистика - посмотреть статистику прогресса
ℹ️ Помощь - получить справку

Выберите действие:
"""
        
        safe_send_message(
            message.chat.id,
            welcome_text,
            reply_markup=create_main_keyboard()
        )

        # Инлайн-кнопка для открытия Telegram WebApp (Mini App)
        try:
            webapp_base = os.getenv('WEBAPP_URL') or os.getenv('WEBHOOK_URL')
            webapp_url = (webapp_base.rstrip('/') + '/index.html') if webapp_base else 'https://raivprsu.beget.tech/index.html'
            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton('🧩 Открыть WebApp', web_app=types.WebAppInfo(url=webapp_url)))
            safe_send_message(
                message.chat.id,
                "Открой Mini App для быстрого ввода и статистики:",
                reply_markup=kb
            )
        except Exception as ie:
            logger.error(f"Ошибка добавления кнопки WebApp: {ie}")
        
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при запуске бота.")

@bot.message_handler(commands=['help'])
def help_command(message):
    """Обработчик команды /help"""
    help_text = """
🏋️‍♂️ Справка по Gym Diary Bot

📝 Добавить тренировку:
Для силовых упражнений укажите:
- Название упражнения
- Количество подходов и повторений (например: 3x10)
- Вес (например: 50кг)

Для кардио и растяжки:
- Название упражнения
- Продолжительность (например: 30мин)

📊 Мои тренировки:
Просмотр всех ваших тренировок с возможностью посмотреть детали каждой.

📈 Статистика:
Статистика по упражнениям и прогрессу.

Примеры ввода тренировок:
• Жим лежа 3x8 80кг
• Приседания 4x10 100кг  
• Бег 30мин
• Растяжка 15мин
"""
    
    safe_send_message(message.chat.id, help_text, reply_markup=create_main_keyboard())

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
            user_id = message.from_user.id

            if not exercise or (not sets_data and (sets is None or reps is None)):
                safe_send_message(
                    message.chat.id,
                    '❌ Неполные данные. Укажи упражнение и подходы/повторения.',
                    reply_markup=create_main_keyboard()
                )
                return

            ok = db.add_workout(
                user_id=user_id,
                exercise_name=exercise,
                sets=sets,
                reps=reps,
                weight=weight,
                sets_data=sets_data
            )

            if ok:
                safe_send_message(message.chat.id, '✅ Тренировка добавлена через WebApp!', reply_markup=create_main_keyboard())
            else:
                safe_send_message(message.chat.id, '❌ Ошибка добавления тренировки.', reply_markup=create_main_keyboard())
        elif action == 'get_workouts':
            show_workouts(message)
        elif action == 'get_stats':
            show_stats(message)
        else:
            safe_send_message(message.chat.id, 'Команда WebApp не распознана', reply_markup=create_main_keyboard())
    except Exception as e:
        logger.error(f"Ошибка обработки web_app_data: {e}")
        safe_send_message(message.chat.id, 'Произошла ошибка обработки данных WebApp.', reply_markup=create_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "📝 Добавить тренировку")
def add_workout_start(message):
    """Начало добавления тренировки"""
    try:
        user_states[message.from_user.id] = {
            'state': 'selecting_type',
            'workout_data': {}
        }
        
        safe_send_message(
            message.chat.id,
            "Выберите тип тренировки:",
            reply_markup=create_workout_type_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в add_workout_start: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при начале добавления тренировки.")

@bot.message_handler(func=lambda message: message.text in ["💪 Силовая", "🏃 Кардио", "🧘 Растяжка"])
def workout_type_selected(message):
    """Обработка выбора типа тренировки"""
    try:
        user_id = message.from_user.id
        workout_type = message.text
        
        if user_id not in user_states:
            user_states[user_id] = {'workout_data': {}}
        
        user_states[user_id]['workout_data']['type'] = workout_type
        user_states[user_id]['state'] = UserState.WAITING_EXERCISE
        
        if workout_type == "💪 Силовая":
            instruction = """
Введите данные о силовой тренировке.

Сначала напишите название упражнения, затем каждый подход в формате:
номер_подхода вес повторения

Пример:
Жим лежа
1 110 5
2 115 4
3 120 3

Приседания
1 100 8
2 105 6
3 110 5

После каждого упражнения можно сразу вводить следующее.
"""
        else:
            instruction = """
Введите данные о тренировке.

Формат: Название упражнения продолжительность
Примеры:
• Бег 30мин
• Велосипед 45мин
• Растяжка 15мин

Можно вводить несколько упражнений, каждое с новой строки.
"""
        
        safe_send_message(
            message.chat.id,
            instruction,
            reply_markup=create_cancel_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в workout_type_selected: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при выборе типа тренировки.")

@bot.message_handler(func=lambda message: message.text == "📊 Мои тренировки")
def show_workouts(message):
    """Показать тренировки пользователя"""
    try:
        user_id = message.from_user.id
        workouts = db.get_user_workouts_with_sets(user_id)
        
        if not workouts:
            safe_send_message(
                message.chat.id,
                "У вас пока нет записанных тренировок. Добавьте первую тренировку!",
                reply_markup=create_main_keyboard()
            )
            return
        
        # Группируем тренировки по датам и упражнениям
        workouts_by_date = {}
        for workout in workouts:
            date_str = workout['workout_date'].strftime('%d.%m.%Y') if workout['workout_date'] else 'Без даты'
            if date_str not in workouts_by_date:
                workouts_by_date[date_str] = {}
            
            exercise_name = workout['exercise_name']
            if exercise_name not in workouts_by_date[date_str]:
                workouts_by_date[date_str][exercise_name] = []
            
            # Добавляем данные о подходе
            if workout.get('set_number'):
                workouts_by_date[date_str][exercise_name].append({
                    'set_number': workout['set_number'],
                    'weight': workout.get('weight'),
                    'reps': workout.get('reps'),
                    'duration': workout.get('duration')
                })
            else:
                # Старый формат данных
                workouts_by_date[date_str][exercise_name].append({
                    'sets': workout.get('sets'),
                    'reps': workout.get('reps'),
                    'weight': workout.get('weight'),
                    'duration': workout.get('duration')
                })
        
        response = "📊 Ваши тренировки:\n\n"
        
        for date_str in sorted(workouts_by_date.keys(), reverse=True):
            response += f"📅 {date_str}\n"
            response += "─" * 25 + "\n"
            
            for exercise_name, sets_data in workouts_by_date[date_str].items():
                response += f"💪 {exercise_name}\n"
                
                # Проверяем формат данных
                if sets_data and 'set_number' in sets_data[0]:
                    # Новый формат с детальными подходами
                    total_volume = 0
                    for set_data in sorted(sets_data, key=lambda x: x['set_number']):
                        set_num = set_data['set_number']
                        weight = set_data.get('weight', 0)
                        reps = set_data.get('reps', 0)
                        
                        if weight and reps:
                            response += f"   {set_num}. {weight}кг × {reps} повт.\n"
                            total_volume += weight * reps
                        elif set_data.get('duration'):
                            response += f"   {exercise_name}: {set_data['duration']}мин\n"
                    
                    if total_volume > 0:
                        response += f"   📊 Общий объем: {total_volume}кг\n"
                
                else:
                    # Старый формат
                    for set_data in sets_data:
                        if set_data.get('sets') and set_data.get('reps'):
                            sets_reps = f"{set_data['sets']}×{set_data['reps']}"
                            if set_data.get('weight'):
                                response += f"   {sets_reps}, {set_data['weight']}кг\n"
                                volume = set_data['sets'] * set_data['reps'] * set_data['weight']
                                response += f"   📊 Объем: {volume}кг\n"
                            else:
                                response += f"   {sets_reps}\n"
                        elif set_data.get('duration'):
                            response += f"   {set_data['duration']}мин\n"
                
                response += "\n"
            
            response += "\n"
        
        # Разбиваем длинное сообщение на части
        if len(response) > 4000:
            parts = response.split('\n\n')
            current_message = ""
            
            for part in parts:
                if len(current_message + part) > 4000:
                    safe_send_message(message.chat.id, current_message)
                    current_message = part + "\n\n"
                else:
                    current_message += part + "\n\n"
            
            if current_message:
                safe_send_message(message.chat.id, current_message, reply_markup=create_main_keyboard())
        else:
            safe_send_message(message.chat.id, response, reply_markup=create_main_keyboard())
            
    except Exception as e:
        logger.error(f"Ошибка в show_workouts: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при получении тренировок.")

@bot.message_handler(func=lambda message: message.text == "🔙 Назад")
def back_to_main(message):
    """Возврат в главное меню"""
    try:
        user_id = message.from_user.id
        if user_id in user_states:
            del user_states[user_id]
        
        safe_send_message(
            message.chat.id,
            "Главное меню:",
            reply_markup=create_main_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в back_to_main: {e}")

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    """Обработчик всех текстовых сообщений"""
    try:
        user_id = message.from_user.id
        text = message.text
        
        # Проверяем состояние пользователя
        if user_id in user_states:
            state_info = user_states[user_id]
            current_state = state_info.get('state')
            
            if current_state == UserState.WAITING_EXERCISE:
                # Обрабатываем ввод упражнений
                process_workout_input(message)
                return
            elif current_state == UserState.SELECTING_STATS_TYPE:
                # Обрабатываем выбор типа статистики
                handle_stats_type_selection(message)
                return
            elif current_state == UserState.WAITING_EXERCISE_NAME_BEST:
                # Обрабатываем ввод названия упражнения для лучшего результата
                handle_best_result_search(message)
                return
            elif current_state == UserState.WAITING_EXERCISE_NAME_LAST:
                # Обрабатываем ввод названия упражнения для последнего результата
                handle_last_result_search(message)
                return
        
        # Обработка других команд
        if text == "📈 Статистика":
            show_stats(message)
        elif text == "ℹ️ Помощь":
            help_command(message)
        elif text == "❌ Отмена":
            cancel_operation(message)
        else:
            # Неизвестная команда
            safe_send_message(
                message.chat.id,
                "Не понимаю эту команду. Используйте кнопки меню.",
                reply_markup=create_main_keyboard()
            )
            
    except Exception as e:
        logger.error(f"Ошибка в handle_text: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при обработке сообщения.")

def process_workout_input(message):
    """Обработка ввода данных о тренировке"""
    try:
        user_id = message.from_user.id
        text = message.text
        workout_type = user_states[user_id]['workout_data']['type']
        
        # Парсим введенный текст
        exercises = parse_workout_text(text, workout_type)
        
        if not exercises:
            safe_send_message(
                message.chat.id,
                "Не удалось распознать формат. Попробуйте еще раз или нажмите ❌ Отмена",
                reply_markup=create_cancel_keyboard()
            )
            return
        
        # Сохраняем упражнения в базу данных
        success_count = 0
        for exercise in exercises:
            if 'sets_data' in exercise:
                # Новый формат с детальными данными о подходах
                if db.add_workout(
                    user_id=user_id,
                    exercise_name=exercise['name'],
                    sets_data=exercise['sets_data']
                ):
                    success_count += 1
            else:
                # Старый формат для кардио/растяжки
                if db.add_workout(
                    user_id=user_id,
                    exercise_name=exercise['name'],
                    sets=exercise.get('sets'),
                    reps=exercise.get('reps'),
                    weight=exercise.get('weight'),
                    duration=exercise.get('duration')
                ):
                    success_count += 1
        
        if success_count > 0:
            safe_send_message(
                message.chat.id,
                f"✅ Тренировка записана! Добавлено упражнений: {success_count}",
                reply_markup=create_main_keyboard()
            )
        else:
            safe_send_message(
                message.chat.id,
                "❌ Не удалось сохранить тренировку. Попробуйте еще раз.",
                reply_markup=create_main_keyboard()
            )
        
        # Очищаем состояние пользователя
        if user_id in user_states:
            del user_states[user_id]
            
    except Exception as e:
        logger.error(f"Ошибка в process_workout_input: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при обработке тренировки.")

def parse_workout_text(text, workout_type):
    """Парсинг текста тренировки"""
    exercises = []
    lines = text.strip().split('\n')
    
    if workout_type == "💪 Силовая":
        current_exercise = None
        sets_data = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Проверяем, является ли строка данными о подходе (номер вес повторения)
            set_pattern = r'^(\d+)\s+(\d+(?:\.\d+)?)\s+(\d+)$'
            set_match = re.match(set_pattern, line)
            
            if set_match:
                # Это данные о подходе
                if current_exercise:
                    set_num = int(set_match.group(1))
                    weight = float(set_match.group(2))
                    reps = int(set_match.group(3))
                    sets_data.append({
                        'set_number': set_num,
                        'weight': weight,
                        'reps': reps
                    })
            else:
                # Это название нового упражнения
                # Сохраняем предыдущее упражнение, если есть
                if current_exercise and sets_data:
                    exercises.append({
                        'name': current_exercise,
                        'sets_data': sets_data
                    })
                
                # Начинаем новое упражнение
                current_exercise = line
                sets_data = []
        
        # Сохраняем последнее упражнение
        if current_exercise and sets_data:
            exercises.append({
                'name': current_exercise,
                'sets_data': sets_data
            })
    
    else:
        # Для кардио/растяжки оставляем старый формат
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Паттерн для кардио/растяжки: "Название продолжительность"
            pattern = r'^(.+?)\s+(\d+)(?:мин)?$'
            match = re.match(pattern, line, re.IGNORECASE)
            
            if match:
                exercise = {
                    'name': match.group(1).strip(),
                    'duration': int(match.group(2))
                }
                exercises.append(exercise)
            else:
                # Если не удалось распарсить, добавляем как есть
                exercise = {
                    'name': line
                }
                exercises.append(exercise)
    
    return exercises

def show_stats(message):
    """Показать меню выбора типа статистики"""
    try:
        user_id = message.from_user.id
        
        # Проверяем, есть ли у пользователя тренировки
        workouts = db.get_user_workouts_with_sets(user_id)
        
        if not workouts:
            safe_send_message(
                message.chat.id,
                "📈 У вас пока нет статистики. Добавьте несколько тренировок!",
                reply_markup=create_main_keyboard()
            )
            return
        
        # Устанавливаем состояние пользователя для выбора статистики
        user_states[user_id] = {
            'state': UserState.SELECTING_STATS_TYPE,
            'stats_data': {}
        }
        
        safe_send_message(
            message.chat.id,
            "📈 Выберите тип статистики:\n\n"
            "🏆 Лучший результат - поиск максимального веса по упражнению\n"
            "📅 Последний результат - данные последней тренировки по упражнению\n"
            "📊 Общая статистика - общие показатели тренировок",
            reply_markup=create_stats_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в show_stats: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при получении статистики.")

def handle_stats_type_selection(message):
    """Обработчик выбора типа статистики"""
    try:
        user_id = message.from_user.id
        text = message.text
        
        if text == "🏆 Лучший результат":
            # Переходим к вводу названия упражнения для лучшего результата
            user_states[user_id] = {'state': UserState.WAITING_EXERCISE_NAME_BEST}
            safe_send_message(
                message.chat.id,
                "Введите название упражнения для поиска лучшего результата:",
                reply_markup=create_cancel_keyboard()
            )
        elif text == "📅 Последний результат":
            # Переходим к вводу названия упражнения для последнего результата
            user_states[user_id] = {'state': UserState.WAITING_EXERCISE_NAME_LAST}
            safe_send_message(
                message.chat.id,
                "Введите название упражнения для поиска последнего результата:",
                reply_markup=create_cancel_keyboard()
            )
        elif text == "📊 Общая статистика":
            # Показываем общую статистику
            show_overall_stats(message)
        elif text == "🔙 Назад":
            # Возвращаемся в главное меню
            if user_id in user_states:
                del user_states[user_id]
            safe_send_message(
                message.chat.id,
                "Главное меню:",
                reply_markup=create_main_keyboard()
            )
        else:
            safe_send_message(
                message.chat.id,
                "Пожалуйста, выберите один из предложенных вариантов:",
                reply_markup=create_stats_keyboard()
            )
            
    except Exception as e:
        logger.error(f"Ошибка в handle_stats_type_selection: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при обработке выбора.")

def handle_best_result_search(message):
    """Обработчик поиска лучшего результата по упражнению"""
    try:
        user_id = message.from_user.id
        exercise_name = message.text.strip()
        
        # Ищем лучший результат
        result = db.get_best_exercise_result(user_id, exercise_name)
        
        if result:
            response = f"🏆 Лучший результат для упражнения '{exercise_name}':\n\n"
            response += f"📅 Дата: {result['workout_date']}\n"
            response += f"⚖️ Максимальный вес: {result['max_weight']} кг\n"
            response += f"🔢 Повторений в подходе с максимальным весом: {result['reps_at_max_weight']}\n"
        else:
            # Попробуем найти похожие упражнения
            similar_exercises = db.search_exercises(user_id, exercise_name)
            if similar_exercises:
                response = f"Упражнение '{exercise_name}' не найдено.\n\n"
                response += "Возможно, вы имели в виду:\n"
                for exercise in similar_exercises[:5]:  # Показываем до 5 похожих
                    response += f"• {exercise}\n"
                response += "\nПопробуйте ввести точное название упражнения."
            else:
                response = f"Упражнение '{exercise_name}' не найдено в ваших тренировках."
        
        # Очищаем состояние и возвращаемся к выбору статистики
        user_states[user_id] = {'state': UserState.SELECTING_STATS_TYPE}
        
        safe_send_message(
            message.chat.id,
            response,
            reply_markup=create_stats_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в handle_best_result_search: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при поиске лучшего результата.")

def handle_last_result_search(message):
    """Обработчик поиска последнего результата по упражнению"""
    try:
        user_id = message.from_user.id
        exercise_name = message.text.strip()
        
        # Ищем последний результат
        result = db.get_last_exercise_result(user_id, exercise_name)
        
        if result:
            response = f"📅 Последний результат для упражнения '{exercise_name}':\n\n"
            response += f"📅 Дата тренировки: {result['workout_date']}\n"
            response += f"📊 Подходы:\n"
            
            total_volume = 0
            for i, set_data in enumerate(result['sets'], 1):
                weight = set_data['weight']
                reps = set_data['reps_count']  # Исправлено: используем правильное имя поля
                if weight and reps:
                    volume = weight * reps
                    total_volume += volume
                    response += f"  {i}. {weight} кг × {reps} повт. = {volume} кг\n"
                else:
                    response += f"  {i}. Данные о весе/повторениях отсутствуют\n"
            
            if total_volume > 0:
                response += f"\n💪 Общий объем: {total_volume} кг"
        else:
            # Попробуем найти похожие упражнения
            similar_exercises = db.search_exercises(user_id, exercise_name)
            if similar_exercises:
                response = f"Упражнение '{exercise_name}' не найдено.\n\n"
                response += "Возможно, вы имели в виду:\n"
                for exercise in similar_exercises[:5]:  # Показываем до 5 похожих
                    response += f"• {exercise}\n"
                response += "\nПопробуйте ввести точное название упражнения."
            else:
                response = f"Упражнение '{exercise_name}' не найдено в ваших тренировках."
        
        # Очищаем состояние и возвращаемся к выбору статистики
        user_states[user_id] = {'state': UserState.SELECTING_STATS_TYPE}
        
        safe_send_message(
            message.chat.id,
            response,
            reply_markup=create_stats_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в handle_last_result_search: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при поиске последнего результата.")

def show_overall_stats(message):
    """Показать общую статистику пользователя"""
    try:
        user_id = message.from_user.id
        
        # Получаем общую статистику
        stats = db.get_workout_stats(user_id)
        
        if stats:
            response = "📊 Общая статистика:\n\n"
            response += f"🏋️ Всего тренировок: {stats['total_workouts']}\n"
            response += f"💪 Всего упражнений: {stats['total_exercises']}\n"
            response += f"📅 Первая тренировка: {stats['first_workout_date']}\n"
            response += f"📅 Последняя тренировка: {stats['last_workout_date']}\n"
            
            # Получаем прогресс по весам
            weight_progress = db.get_weight_progression(user_id)
            if weight_progress:
                response += f"\n📈 Прогресс по весам (топ-5):\n"
                for exercise in weight_progress[:5]:
                    response += f"• {exercise['exercise_name']}: {exercise['min_weight']} → {exercise['max_weight']} кг\n"
        else:
            response = "Статистика недоступна."
        
        # Возвращаемся к выбору статистики
        user_states[user_id] = {'state': UserState.SELECTING_STATS_TYPE}
        
        safe_send_message(
            message.chat.id,
            response,
            reply_markup=create_stats_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в show_overall_stats: {e}")
        safe_send_message(message.chat.id, "Произошла ошибка при получении общей статистики.")

@bot.message_handler(func=lambda message: message.text == "ℹ️ Помощь")
def help_button(message):
    """Обработчик кнопки помощи"""
    help_command(message)

@bot.message_handler(func=lambda message: message.text == "❌ Отмена")
def cancel_operation(message):
    """Отмена текущей операции"""
    cancel_command(message)

@bot.message_handler(commands=['cancel'])
def cancel_command(message):
    """Обработчик команды /cancel"""
    try:
        user_id = message.from_user.id
        if user_id in user_states:
            del user_states[user_id]
        
        safe_send_message(
            message.chat.id,
            "Операция отменена.",
            reply_markup=create_main_keyboard()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в cancel_command: {e}")

def main():
    """Главная функция для запуска бота в режиме polling"""
    try:
        logger.info("Запуск бота в режиме polling...")
        
        # Удаляем webhook если он был установлен
        bot.remove_webhook()
        
        # Запускаем бота
        bot.infinity_polling(none_stop=True, interval=0, timeout=20)
        
    except Exception as e:
        logger.error(f"Критическая ошибка в main: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()