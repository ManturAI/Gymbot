#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Telegram Bot для дневника тренировок - POLLING версия
Эта версия работает без webhook и SSL сертификата
"""

import logging
import os
import sys
from dotenv import load_dotenv
import telebot
from telebot import types
from database import DatabaseManager

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_polling.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Инициализация бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не найден в переменных окружения!")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN)

# Инициализация базы данных
try:
    db = DatabaseManager()
    db.connect()
    db.create_tables()
    logger.info("База данных успешно инициализирована")
except Exception as e:
    logger.error(f"Ошибка инициализации базы данных: {e}")
    sys.exit(1)

# Состояния пользователей
user_states = {}

def create_main_keyboard():
    """Создает основную клавиатуру"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("📝 Добавить тренировку", "📊 Мои тренировки")
    keyboard.row("📈 Статистика", "⚙️ Настройки")
    return keyboard

def create_workout_keyboard():
    """Создает клавиатуру для выбора типа тренировки"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("💪 Силовая", "🏃 Кардио", "🧘 Растяжка")
    keyboard.row("🔙 Назад")
    return keyboard

@bot.message_handler(commands=['start'])
def start_command(message):
    """Обработчик команды /start"""
    if not message.from_user:
        return
        
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or "Пользователь"
    first_name = message.from_user.first_name or "Пользователь"
    
    try:
        # Регистрируем пользователя в базе данных
        db.add_user(user_id, username)
        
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
        
        # Инлайн-кнопка для открытия Telegram WebApp (Mini App)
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
        bot.send_message(
            message.chat.id, 
            "❌ Произошла ошибка. Попробуйте позже."
        )

@bot.message_handler(func=lambda message: message.text and message.text == "📝 Добавить тренировку")
def add_workout_start(message):
    """Начало добавления тренировки"""
    user_states[message.from_user.id] = 'choosing_workout_type'
    
    bot.send_message(
        message.chat.id,
        "💪 Выберите тип тренировки:",
        reply_markup=create_workout_keyboard()
    )

@bot.message_handler(func=lambda message: message.text and message.text in ["💪 Силовая", "🏃 Кардио", "🧘 Растяжка"])
def workout_type_selected(message):
    """Обработка выбора типа тренировки"""
    user_id = message.from_user.id
    
    if user_states.get(user_id) != 'choosing_workout_type':
        return
    
    workout_types = {
        "💪 Силовая": "strength",
        "🏃 Кардио": "cardio", 
        "🧘 Растяжка": "stretching"
    }
    
    workout_type = workout_types[message.text]
    user_states[user_id] = f'adding_workout_{workout_type}'
    
    prompts = {
        "💪 Силовая": "Введите данные о силовой тренировке в формате:\n<упражнение>\n<номер подхода> <вес> на <повторения>\n\nПример:\nЖим лежа\n1 подход 60 на 15\n2 подход 80 на 12\n3 подход 100 на 10",
        "🏃 Кардио": "Введите данные о кардио тренировке в формате:\n<упражнение>\n<номер подхода> на <повторения>\n\nПример:\nБег\n1 подход на 30\n2 подход на 25",
        "🧘 Растяжка": "Введите данные о растяжке в формате:\n<упражнение>\n<номер подхода> на <повторения>\n\nПример:\nРастяжка ног\n1 подход на 15\n2 подход на 20"
    }
    
    bot.send_message(
        message.chat.id,
        prompts[message.text],
        reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add("🔙 Назад")
    )

@bot.message_handler(func=lambda message: message.text and message.text == "📊 Мои тренировки")
def show_workouts(message):
    """Показать тренировки пользователя с полной информацией о подходах"""
    user_id = message.from_user.id
    logger.info(f"Пользователь {user_id} запросил свои тренировки")
    
    try:
        workouts = db.get_user_workouts(user_id, limit=10)
        logger.info(f"Получено тренировок для пользователя {user_id}: {len(workouts) if workouts else 0}")
        
        if not workouts:
            logger.info(f"У пользователя {user_id} нет тренировок")
            bot.send_message(
                message.chat.id,
                "📭 У вас пока нет записанных тренировок.\n\n"
                "Нажмите '📝 Добавить тренировку' чтобы начать!",
                reply_markup=create_main_keyboard()
            )
            return
        
        text = "📊 Ваши последние тренировки:\n\n"
        
        for i, workout in enumerate(workouts):
            try:
                # Используем created_at если workout_date недоступна
                if workout.get('workout_date'):
                    date = workout['workout_date'].strftime('%d.%m.%Y')
                elif workout.get('created_at'):
                    date = workout['created_at'].strftime('%d.%m.%Y')
                else:
                    date = "Дата неизвестна"
                
                text += f"📅 {date}\n"
                text += f"🏋️‍♂️ {workout['exercise_name']}\n"
                
                # Отображаем индивидуальные подходы с полной статистикой
                sets = workout.get('sets', [])
                if sets:
                    text += "💪 Подходы:\n"
                    total_reps = 0
                    total_volume = 0
                    
                    for j, set_data in enumerate(sets, 1):
                        reps = set_data.get('reps', 0)
                        weight = set_data.get('weight', 0)
                        total_reps += reps
                        
                        if weight and weight > 0:
                            volume = reps * weight
                            total_volume += volume
                            text += f"   {j}. {weight} кг × {reps} раз (объем: {volume:.1f} кг)\n"
                        else:
                            text += f"   {j}. {reps} раз\n"
                        
                        if set_data.get('notes') and set_data['notes'].strip():
                            text += f"      📝 {set_data['notes']}\n"
                    
                    # Добавляем итоговую статистику по тренировке
                    text += f"\n📊 Итого по тренировке:\n"
                    text += f"   🔄 Всего подходов: {len(sets)}\n"
                    text += f"   🔢 Всего повторений: {total_reps}\n"
                    if total_volume > 0:
                        text += f"   ⚖️ Общий объем: {total_volume:.1f} кг\n"
                else:
                    text += "💪 Подходы не найдены\n"
                
                if workout.get('notes') and workout['notes'].strip():
                    text += f"📝 Общие заметки: {workout['notes']}\n"
                
                text += "─" * 30 + "\n\n"
                
                logger.info(f"Обработана тренировка {i+1}: {workout['exercise_name']} ({len(sets)} подходов)")
                
            except Exception as e:
                logger.error(f"Ошибка обработки тренировки {i+1}: {e}")
                logger.error(f"Данные тренировки: {workout}")
                continue
        
        # Разбиваем длинные сообщения на части
        if len(text) > 4000:
            # Отправляем по частям
            parts = text.split("─" * 30 + "\n\n")
            current_text = "📊 Ваши последние тренировки:\n\n"
            
            for part in parts:
                if not part.strip():
                    continue
                    
                if len(current_text + part + "─" * 30 + "\n\n") > 4000:
                    bot.send_message(message.chat.id, current_text)
                    current_text = part + "─" * 30 + "\n\n"
                else:
                    current_text += part + "─" * 30 + "\n\n"
            
            if current_text.strip():
                bot.send_message(message.chat.id, current_text, reply_markup=create_main_keyboard())
        else:
            bot.send_message(message.chat.id, text, reply_markup=create_main_keyboard())
        
    except Exception as e:
        logger.error(f"Ошибка в show_workouts: {e}")
        bot.send_message(
            message.chat.id,
            "❌ Ошибка при загрузке тренировок",
            reply_markup=create_main_keyboard()
        )

@bot.message_handler(func=lambda message: message.text and message.text == "🔙 Назад")
def back_to_main(message):
    """Возврат в главное меню"""
    user_id = message.from_user.id
    if user_id in user_states:
        del user_states[user_id]
    
    bot.send_message(
        message.chat.id,
        "🏠 Главное меню:",
        reply_markup=create_main_keyboard()
    )

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    """Обработка текстовых сообщений"""
    # Проверяем, что message.text не None
    if not message.text:
        return
        
    user_id = message.from_user.id
    state = user_states.get(user_id)
    
    if state and state.startswith('adding_workout_'):
        # Парсим данные тренировки в новом формате
        workout_type = state.split('_')[-1]
        text_lines = message.text.strip().split('\n')
        
        if len(text_lines) < 2:
            bot.send_message(
                message.chat.id,
                "❌ Неверный формат! Введите данные в формате:\n<упражнение>\n<номер подхода> [вес] на <повторения>",
                reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add("🔙 Назад")
            )
            return
        
        try:
            # Первая строка - название упражнения
            exercise_name = text_lines[0].strip()
            if not exercise_name:
                raise ValueError("Пустое название упражнения")
            
            # Остальные строки - подходы
            sets_data = []
            
            for line in text_lines[1:]:
                line = line.strip()
                if not line:
                    continue
                    
                # Парсим строку подхода
                # Формат: "1 подход 60 на 15" или "1 подход на 15"
                import re
                
                if workout_type == "strength":
                    # Для силовых: ищем вес
                    # Пробуем разные форматы
                    patterns = [
                        r'(\d+)\s*(?:подход)?\s*(\d+(?:\.\d+)?)\s*(?:кг)?\s*на\s*(\d+)',  # "1 подход 60 кг на 15"
                        r'(\d+)\s*(?:подход)?\s*(\d+(?:\.\d+)?)\s*на\s*(\d+)',  # "1 подход 60 на 15"
                        r'(\d+)\s*[:\-]\s*(\d+(?:\.\d+)?)\s*(?:кг)?\s*[x×]\s*(\d+)',  # "1: 60кг x 15"
                        r'(\d+(?:\.\d+)?)\s*(?:кг)?\s*[x×]\s*(\d+)',  # "60кг x 15" (без номера подхода)
                    ]
                    
                    matched = False
                    for pattern in patterns:
                        match = re.search(pattern, line)
                        if match:
                            groups = match.groups()
                            if len(groups) == 3:
                                set_number, weight, reps = groups
                            else:  # len(groups) == 2, формат без номера подхода
                                weight, reps = groups
                            
                            sets_data.append({
                                'reps': int(reps),
                                'weight': float(weight)
                            })
                            matched = True
                            break
                    
                    if not matched:
                        # Попробуем без веса
                        match = re.search(r'(\d+)\s*(?:подход)?\s*на\s*(\d+)', line)
                        if match:
                            set_number, reps = match.groups()
                            sets_data.append({
                                'reps': int(reps),
                                'weight': 0.0
                            })
                        else:
                            # Попробуем просто число повторений
                            match = re.search(r'(\d+)', line)
                            if match:
                                reps = match.group(1)
                                sets_data.append({
                                    'reps': int(reps),
                                    'weight': 0.0
                                })
                else:
                    # Для кардио и растяжки: без веса
                    patterns = [
                        r'(\d+)\s*(?:подход)?\s*на\s*(\d+)',  # "1 подход на 15"
                        r'(\d+)\s*[:\-]\s*(\d+)',  # "1: 15"
                        r'(\d+)',  # просто число
                    ]
                    
                    matched = False
                    for pattern in patterns:
                        match = re.search(pattern, line)
                        if match:
                            groups = match.groups()
                            if len(groups) == 2:
                                set_number, reps = groups
                            else:  # len(groups) == 1
                                reps = groups[0]
                            
                            sets_data.append({
                                'reps': int(reps),
                                'weight': None
                            })
                            matched = True
                            break
            
            if not sets_data:
                raise ValueError("Не найдено ни одного подхода")
            
            logger.info(f"Парсинг завершен. Упражнение: {exercise_name}, подходов: {len(sets_data)}")
            for i, set_data in enumerate(sets_data):
                logger.info(f"Подход {i+1}: {set_data}")
            
            # Добавляем тренировку в базу данных
            success = db.add_workout(user_id, exercise_name, sets_data)
            
            if success:
                # Формируем сообщение о успешном добавлении
                sets_info = []
                for i, set_data in enumerate(sets_data, 1):
                    if workout_type == "strength" and set_data.get('weight') and set_data['weight'] > 0:
                        sets_info.append(f"{i} подход: {set_data['weight']} кг × {set_data['reps']} раз")
                    else:
                        sets_info.append(f"{i} подход: {set_data['reps']} раз")
                
                bot.send_message(
                    message.chat.id,
                    f"✅ Тренировка успешно добавлена!\n\n"
                    f"🏋️‍♂️ {exercise_name}\n"
                    f"💪 Подходы:\n" + "\n".join(sets_info),
                    reply_markup=create_main_keyboard()
                )
                
                del user_states[user_id]
                logger.info(f"Пользователь {user_id} успешно добавил тренировку: {exercise_name} ({len(sets_data)} подходов)")
            else:
                bot.send_message(
                    message.chat.id,
                    "❌ Ошибка при сохранении тренировки в базу данных. Попробуйте еще раз.",
                    reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add("🔙 Назад")
                )
                logger.error(f"Не удалось сохранить тренировку для пользователя {user_id}")
            
        except ValueError as e:
            logger.error(f"Ошибка парсинга тренировки: {e}")
            bot.send_message(
                message.chat.id,
                f"❌ Ошибка в формате данных! {str(e)}\n\n"
                f"Примеры правильного формата:\n"
                f"• Жим лежа\n"
                f"• 1 подход 60 на 15\n"
                f"• 2 подход 80 на 12\n"
                f"• 3 подход 100 на 10\n\n"
                f"Или:\n"
                f"• Жим лежа\n"
                f"• 60 x 15\n"
                f"• 80 x 12\n"
                f"• 100 x 10",
                reply_markup=types.ReplyKeyboardMarkup(resize_keyboard=True).add("🔙 Назад")
            )
        except Exception as e:
            logger.error(f"Ошибка при добавлении тренировки: {e}")
            bot.send_message(
                message.chat.id,
                "❌ Ошибка при сохранении тренировки. Попробуйте еще раз.",
                reply_markup=create_main_keyboard()
            )
    else:
        # Неизвестная команда
        bot.send_message(
            message.chat.id,
            "🤔 Не понимаю эту команду. Используйте кнопки меню.",
            reply_markup=create_main_keyboard()
        )

@bot.message_handler(func=lambda message: message.text and message.text == "📈 Статистика")
def show_stats(message):
    """Показать статистику тренировок"""
    user_id = message.from_user.id
    
    try:
        # Получаем общую статистику
        stats = db.get_workout_stats(user_id)
        
        if not stats or stats['total_workouts'] == 0:
            bot.send_message(
                message.chat.id,
                "📊 У вас пока нет тренировок для анализа статистики.\n\n"
                "Добавьте несколько тренировок, чтобы увидеть подробную статистику!",
                reply_markup=create_main_keyboard()
            )
            return
        
        # Получаем статистику по упражнениям
        exercise_stats = db.get_exercise_stats(user_id)
        
        # Получаем прогресс весов
        weight_progression = db.get_weight_progression(user_id)
        
        # Формируем сообщение с общей статистикой
        message_text = "📊 **СТАТИСТИКА ТРЕНИРОВОК**\n\n"
        message_text += "📈 **Общая статистика:**\n"
        message_text += f"🏋️‍♂️ Всего тренировок: {stats['total_workouts']}\n"
        message_text += f"💪 Уникальных упражнений: {stats['unique_exercises']}\n"
        message_text += f"📅 Дней тренировок: {stats['training_days']}\n"
        
        if stats.get('total_sets'):
            message_text += f"🔢 Всего подходов: {stats['total_sets']}\n"
        if stats.get('total_reps'):
            message_text += f"🔁 Всего повторений: {stats['total_reps']}\n"
        if stats.get('total_volume') and stats['total_volume'] > 0:
            message_text += f"⚖️ Общий объем: {stats['total_volume']:.1f} кг\n"
        
        # Добавляем прогресс весов
        if weight_progression:
            message_text += "\n📈 **ПРОГРЕСС ВЕСОВ:**\n"
            for exercise in weight_progression:
                if exercise['max_weight_session'] and exercise['max_weight_session'] > 0:
                    message_text += f"\n🏋️‍♂️ **{exercise['exercise_name']}**\n"
                    message_text += f"   • Макс. вес за сессию: {exercise['max_weight_session']} кг\n"
                    if exercise['avg_weight_session'] and exercise['avg_weight_session'] > 0:
                        message_text += f"   • Средний вес за сессию: {exercise['avg_weight_session']:.1f} кг\n"
                    if exercise['session_volume'] and exercise['session_volume'] > 0:
                        message_text += f"   • Объем за сессию: {exercise['session_volume']:.1f} кг\n"
        
        message_text += "\n📋 **Статистика по упражнениям:**\n"
        
        # Добавляем статистику по каждому упражнению
        for exercise in exercise_stats:
            message_text += f"\n🏋️‍♂️ **{exercise['exercise_name']}**\n"
            message_text += f"   • Тренировок: {exercise['workouts']}\n"
            message_text += f"   • Подходов: {exercise['total_sets'] or 0}\n"
            message_text += f"   • Повторений: {exercise['total_reps'] or 0}\n"
            
            if exercise['max_weight'] and exercise['max_weight'] > 0:
                message_text += f"   • Макс. вес: {exercise['max_weight']} кг\n"
            if exercise['max_reps']:
                message_text += f"   • Макс. повторений: {exercise['max_reps']}\n"
            if exercise['total_volume'] and exercise['total_volume'] > 0:
                message_text += f"   • Общий объем: {exercise['total_volume']:.1f} кг\n"
        
        # Разбиваем длинное сообщение на части
        max_length = 4000
        if len(message_text) > max_length:
            parts = []
            current_part = ""
            
            for line in message_text.split('\n'):
                if len(current_part + line + '\n') > max_length:
                    if current_part:
                        parts.append(current_part.strip())
                        current_part = line + '\n'
                    else:
                        parts.append(line)
                else:
                    current_part += line + '\n'
            
            if current_part:
                parts.append(current_part.strip())
            
            # Отправляем части
            for i, part in enumerate(parts):
                if i == len(parts) - 1:  # Последняя часть
                    bot.send_message(message.chat.id, part, reply_markup=create_main_keyboard())
                else:
                    bot.send_message(message.chat.id, part)
        else:
            bot.send_message(message.chat.id, message_text, reply_markup=create_main_keyboard())
            
    except Exception as e:
        logger.error(f"Ошибка при получении статистики для пользователя {user_id}: {e}")
        bot.send_message(
            message.chat.id,
            "❌ Произошла ошибка при получении статистики. Попробуйте позже.",
            reply_markup=create_main_keyboard()
        )

def main():
    """Основная функция запуска бота"""
    logger.info("🚀 Запуск бота в режиме polling...")
    
    try:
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