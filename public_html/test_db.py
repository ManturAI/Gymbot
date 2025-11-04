#!/usr/bin/env python3
"""
Тест подключения к базе данных и основных операций
"""

import sys
import logging
from database import DatabaseManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_database():
    """Тестирование основных операций с базой данных"""
    
    print("🔧 Тестирование подключения к базе данных...")
    
    try:
        # Создаем экземпляр менеджера базы данных
        db = DatabaseManager()
        
        # Тестируем подключение
        print("1. Подключение к базе данных...")
        if not db.connect():
            print("❌ Ошибка подключения к базе данных")
            return False
        print("✅ Подключение успешно")
        
        # Тестируем создание таблиц
        print("2. Создание таблиц...")
        if not db.create_tables():
            print("❌ Ошибка создания таблиц")
            return False
        print("✅ Таблицы созданы успешно")
        
        # Тестируем добавление пользователя
        print("3. Добавление тестового пользователя...")
        test_telegram_id = 123456789
        if not db.add_user(test_telegram_id, "test_user", "Test"):
            print("❌ Ошибка добавления пользователя")
            return False
        print("✅ Пользователь добавлен успешно")
        
        # Тестируем получение ID пользователя
        print("4. Получение ID пользователя...")
        user_id = db.get_user_id(test_telegram_id)
        if not user_id:
            print("❌ Ошибка получения ID пользователя")
            return False
        print(f"✅ ID пользователя получен: {user_id}")
        
        # Тестируем добавление тренировки
        print("5. Добавление тестовой тренировки...")
        test_sets = [
            {'reps': 10, 'weight': 50.0},
            {'reps': 8, 'weight': 55.0},
            {'reps': 6, 'weight': 60.0}
        ]
        
        if not db.add_workout(test_telegram_id, "Жим лежа", test_sets, "Тестовая тренировка"):
            print("❌ Ошибка добавления тренировки")
            return False
        print("✅ Тренировка добавлена успешно")
        
        # Тестируем получение тренировок
        print("6. Получение тренировок пользователя...")
        workouts = db.get_user_workouts(test_telegram_id)
        if not workouts:
            print("❌ Ошибка получения тренировок")
            return False
        print(f"✅ Получено тренировок: {len(workouts)}")
        
        # Тестируем получение статистики
        print("7. Получение статистики...")
        stats = db.get_workout_stats(test_telegram_id)
        if not stats:
            print("❌ Ошибка получения статистики")
            return False
        print(f"✅ Статистика получена: {stats}")
        
        # Тестируем получение статистики по упражнениям
        print("8. Получение статистики по упражнениям...")
        exercise_stats = db.get_exercise_stats(test_telegram_id)
        if not exercise_stats:
            print("❌ Ошибка получения статистики по упражнениям")
            return False
        print(f"✅ Статистика по упражнениям получена: {len(exercise_stats)} упражнений")
        
        # Закрываем соединение
        db.disconnect()
        print("✅ Соединение закрыто")
        
        print("\n🎉 Все тесты прошли успешно!")
        return True
        
    except Exception as e:
        logger.error(f"Ошибка во время тестирования: {e}")
        print(f"❌ Критическая ошибка: {e}")
        return False

if __name__ == "__main__":
    success = test_database()
    sys.exit(0 if success else 1)