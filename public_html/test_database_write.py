#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тест записи данных в базу данных
"""

import logging
from database import DatabaseManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('test_database.log', encoding='utf-8')
    ]
)

def test_database_operations():
    """Тестирование операций с базой данных"""
    print("=== Тест записи данных в базу данных ===")
    
    # Создаем экземпляр менеджера БД
    db = DatabaseManager()
    
    try:
        # Подключаемся к БД
        print("1. Подключение к базе данных...")
        if not db.connect():
            print("❌ Ошибка подключения к БД")
            return False
        print("✅ Подключение успешно")
        
        # Создаем таблицы
        print("2. Создание таблиц...")
        if not db.create_tables():
            print("❌ Ошибка создания таблиц")
            return False
        print("✅ Таблицы созданы")
        
        # Тестовый telegram_id
        test_telegram_id = 123456789
        
        # Добавляем пользователя
        print("3. Добавление пользователя...")
        if db.add_user(test_telegram_id, "test_user", "Test User"):
            print("✅ Пользователь добавлен")
        else:
            print("⚠️ Пользователь уже существует или ошибка добавления")
        
        # Проверяем получение ID пользователя
        print("4. Получение ID пользователя...")
        user_id = db.get_user_id(test_telegram_id)
        if user_id:
            print(f"✅ ID пользователя: {user_id}")
        else:
            print("❌ Не удалось получить ID пользователя")
            return False
        
        # Тест 1: Добавление тренировки с новым форматом (sets_data)
        print("5. Тест добавления тренировки (новый формат)...")
        sets_data = [
            {'reps': 10, 'weight': 50.0},
            {'reps': 8, 'weight': 55.0},
            {'reps': 6, 'weight': 60.0}
        ]
        
        result1 = db.add_workout(
            telegram_id=test_telegram_id,
            exercise_name="Жим лежа",
            sets_data=sets_data,
            notes="Тестовая тренировка"
        )
        
        if result1:
            print("✅ Тренировка добавлена (новый формат)")
        else:
            print("❌ Ошибка добавления тренировки (новый формат)")
        
        # Тест 2: Добавление тренировки со старым форматом (sets, reps, weight)
        print("6. Тест добавления тренировки (старый формат)...")
        result2 = db.add_workout(
            user_id=test_telegram_id,  # Передаем как user_id
            exercise_name="Приседания",
            sets=3,
            reps=12,
            weight=80.0,
            notes="Тренировка ног"
        )
        
        if result2:
            print("✅ Тренировка добавлена (старый формат)")
        else:
            print("❌ Ошибка добавления тренировки (старый формат)")
        
        # Получаем тренировки пользователя
        print("7. Получение тренировок пользователя...")
        workouts = db.get_user_workouts(test_telegram_id)
        if workouts:
            print(f"✅ Найдено тренировок: {len(workouts)}")
            for workout in workouts:
                print(f"   - {workout['exercise_name']}: {len(workout['sets'])} подходов")
        else:
            print("❌ Тренировки не найдены")
        
        print("\n=== Результат тестирования ===")
        if result1 and result2:
            print("✅ Все тесты прошли успешно! База данных работает корректно.")
            return True
        else:
            print("❌ Некоторые тесты не прошли.")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка во время тестирования: {e}")
        logging.error(f"Ошибка тестирования: {e}")
        return False
    finally:
        db.disconnect()

if __name__ == "__main__":
    test_database_operations()