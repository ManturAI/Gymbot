#!/usr/bin/env python3
"""
Скрипт для тестирования исправлений базы данных
"""

import os
import sys
from dotenv import load_dotenv
from database import DatabaseManager
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_database_operations():
    """Тестирование основных операций с базой данных"""
    
    print("🔄 Тестирование исправлений базы данных...")
    
    # Загружаем переменные окружения
    load_dotenv()
    
    # Создаем менеджер базы данных
    db = DatabaseManager()
    
    try:
        # 1. Тестируем подключение
        print("\n1️⃣ Тестирование подключения...")
        if not db.connect():
            print("❌ Ошибка подключения к базе данных")
            return False
        print("✅ Подключение успешно")
        
        # 2. Тестируем создание таблиц
        print("\n2️⃣ Тестирование создания таблиц...")
        if not db.create_tables():
            print("❌ Ошибка создания таблиц")
            return False
        print("✅ Таблицы созданы успешно")
        
        # 3. Тестируем добавление пользователя
        print("\n3️⃣ Тестирование добавления пользователя...")
        test_telegram_id = 5132622370  # ID из логов ошибки
        if not db.add_user(test_telegram_id, "testuser", "Test", "User"):
            print("❌ Ошибка добавления пользователя")
            return False
        print("✅ Пользователь добавлен успешно")
        
        # 4. Тестируем получение ID пользователя
        print("\n4️⃣ Тестирование получения ID пользователя...")
        user_id = db.get_user_id(test_telegram_id)
        if not user_id:
            print("❌ Ошибка получения ID пользователя")
            return False
        print(f"✅ ID пользователя получен: {user_id}")
        
        # 5. Тестируем добавление тренировки
        print("\n5️⃣ Тестирование добавления тренировки...")
        sets_data = [
            {'reps': 10, 'weight': 80.0},
            {'reps': 8, 'weight': 85.0},
            {'reps': 6, 'weight': 90.0}
        ]
        if not db.add_workout(test_telegram_id, "Жим лежа", sets_data, "Тестовая тренировка"):
            print("❌ Ошибка добавления тренировки")
            return False
        print("✅ Тренировка добавлена успешно")
        
        # 6. Тестируем получение тренировок
        print("\n6️⃣ Тестирование получения тренировок...")
        workouts = db.get_user_workouts(test_telegram_id)
        if not workouts:
            print("❌ Ошибка получения тренировок")
            return False
        print(f"✅ Получено тренировок: {len(workouts)}")
        
        # 7. Показываем детали тренировки
        print("\n📋 Детали последней тренировки:")
        if workouts:
            workout = workouts[0]
            print(f"  - Упражнение: {workout['exercise_name']}")
            print(f"  - Заметки: {workout['notes']}")
            print(f"  - Дата: {workout['workout_date']}")
            print(f"  - Подходов: {len(workout['sets'])}")
            for i, set_data in enumerate(workout['sets'], 1):
                print(f"    Подход {i}: {set_data['reps_count']} повторений, {set_data['weight']} кг")
        
        print("\n🎉 Все тесты прошли успешно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка во время тестирования: {e}")
        return False
    finally:
        db.disconnect()

if __name__ == "__main__":
    success = test_database_operations()
    sys.exit(0 if success else 1)