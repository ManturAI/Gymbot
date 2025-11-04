#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовый скрипт для проверки функциональности добавления тренировок
"""

import sys
import os
from dotenv import load_dotenv
from database import DatabaseManager
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Тест подключения к базе данных"""
    print("🔌 Тестирование подключения к базе данных...")
    
    try:
        load_dotenv()
        db = DatabaseManager()
        db.connect()
        print("✅ Подключение к базе данных успешно")
        
        # Создаем таблицы
        db.create_tables()
        print("✅ Таблицы созданы/проверены")
        
        return db
    except Exception as e:
        print(f"❌ Ошибка подключения к базе данных: {e}")
        return None

def test_user_operations(db):
    """Тест операций с пользователями"""
    print("\n👤 Тестирование операций с пользователями...")
    
    test_user_id = 123456789
    
    try:
        # Добавляем тестового пользователя
        success = db.add_user(test_user_id, "TestUser", "Test")
        if success:
            print("✅ Пользователь добавлен успешно")
        else:
            print("ℹ️ Пользователь уже существует")
        
        # Получаем ID пользователя
        user_id = db.get_user_id(test_user_id)
        if user_id:
            print(f"✅ ID пользователя получен: {user_id}")
            return test_user_id
        else:
            print("❌ Не удалось получить ID пользователя")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка операций с пользователем: {e}")
        return None

def test_workout_addition(db, telegram_user_id):
    """Тест добавления тренировок"""
    print("\n🏋️‍♂️ Тестирование добавления тренировок...")
    
    # Тестовые данные тренировок
    test_workouts = [
        {
            'exercise': 'Жим лежа',
            'sets': [
                {'reps': 15, 'weight': 60.0},
                {'reps': 12, 'weight': 80.0},
                {'reps': 10, 'weight': 100.0}
            ]
        },
        {
            'exercise': 'Приседания',
            'sets': [
                {'reps': 20, 'weight': 50.0},
                {'reps': 15, 'weight': 70.0},
                {'reps': 12, 'weight': 90.0}
            ]
        },
        {
            'exercise': 'Отжимания',
            'sets': [
                {'reps': 25, 'weight': None},
                {'reps': 20, 'weight': None},
                {'reps': 15, 'weight': None}
            ]
        }
    ]
    
    for i, workout in enumerate(test_workouts, 1):
        try:
            print(f"\n📝 Добавление тренировки {i}: {workout['exercise']}")
            success = db.add_workout(telegram_user_id, workout['exercise'], workout['sets'])
            
            if success:
                print(f"✅ Тренировка '{workout['exercise']}' добавлена успешно")
                for j, set_data in enumerate(workout['sets'], 1):
                    if set_data['weight']:
                        print(f"   Подход {j}: {set_data['weight']} кг × {set_data['reps']} раз")
                    else:
                        print(f"   Подход {j}: {set_data['reps']} раз")
            else:
                print(f"❌ Не удалось добавить тренировку '{workout['exercise']}'")
                
        except Exception as e:
            print(f"❌ Ошибка при добавлении тренировки '{workout['exercise']}': {e}")

def test_workout_retrieval(db, telegram_user_id):
    """Тест получения тренировок"""
    print("\n📊 Тестирование получения тренировок...")
    
    try:
        workouts = db.get_user_workouts(telegram_user_id)
        
        if workouts:
            print(f"✅ Найдено {len(workouts)} тренировок")
            
            for i, workout in enumerate(workouts, 1):
                print(f"\n🏋️‍♂️ Тренировка {i}:")
                print(f"   Дата: {workout['workout_date']}")
                print(f"   Упражнение: {workout['exercise_name']}")
                
                if 'sets' in workout and workout['sets']:
                    print(f"   Подходы ({len(workout['sets'])}):")
                    for j, set_data in enumerate(workout['sets'], 1):
                        if set_data.get('weight') and set_data['weight'] > 0:
                            print(f"      {j}. {set_data['weight']} кг × {set_data['reps']} раз")
                        else:
                            print(f"      {j}. {set_data['reps']} раз")
                else:
                    print("   Подходы не найдены")
        else:
            print("❌ Тренировки не найдены")
            
    except Exception as e:
        print(f"❌ Ошибка при получении тренировок: {e}")

def test_statistics(db, telegram_user_id):
    """Тест получения статистики"""
    print("\n📈 Тестирование статистики...")
    
    try:
        # Общая статистика
        stats = db.get_workout_stats(telegram_user_id)
        if stats:
            print("✅ Общая статистика:")
            print(f"   Всего тренировок: {stats.get('total_workouts', 0)}")
            print(f"   Уникальных упражнений: {stats.get('unique_exercises', 0)}")
            print(f"   Дней тренировок: {stats.get('training_days', 0)}")
            if stats.get('total_volume'):
                print(f"   Общий объем: {stats['total_volume']:.1f} кг")
        
        # Статистика по упражнениям
        exercise_stats = db.get_exercise_stats(telegram_user_id)
        if exercise_stats:
            print("\n✅ Статистика по упражнениям:")
            for exercise in exercise_stats:
                print(f"   🏋️‍♂️ {exercise['exercise_name']}:")
                print(f"      Тренировок: {exercise['workouts']}")
                if exercise.get('max_weight'):
                    print(f"      Макс. вес: {exercise['max_weight']} кг")
                if exercise.get('total_volume'):
                    print(f"      Общий объем: {exercise['total_volume']:.1f} кг")
        
        # Прогресс весов
        weight_progression = db.get_weight_progression(telegram_user_id)
        if weight_progression:
            print("\n✅ Прогресс весов:")
            for exercise in weight_progression:
                if exercise.get('max_weight_session') and exercise['max_weight_session'] > 0:
                    print(f"   🏋️‍♂️ {exercise['exercise_name']}:")
                    print(f"      Макс. вес за сессию: {exercise['max_weight_session']} кг")
                    if exercise.get('avg_weight_session'):
                        print(f"      Средний вес: {exercise['avg_weight_session']:.1f} кг")
                    if exercise.get('session_volume'):
                        print(f"      Объем за сессию: {exercise['session_volume']:.1f} кг")
        
    except Exception as e:
        print(f"❌ Ошибка при получении статистики: {e}")

def main():
    """Основная функция тестирования"""
    print("🧪 ТЕСТИРОВАНИЕ ФУНКЦИОНАЛЬНОСТИ ТРЕНИРОВОК")
    print("=" * 50)
    
    # Тест подключения к БД
    db = test_database_connection()
    if not db:
        print("❌ Тестирование прервано из-за ошибки подключения к БД")
        return
    
    # Тест операций с пользователями
    telegram_user_id = test_user_operations(db)
    if not telegram_user_id:
        print("❌ Тестирование прервано из-за ошибки с пользователем")
        return
    
    # Тест добавления тренировок
    test_workout_addition(db, telegram_user_id)
    
    # Тест получения тренировок
    test_workout_retrieval(db, telegram_user_id)
    
    # Тест статистики
    test_statistics(db, telegram_user_id)
    
    print("\n" + "=" * 50)
    print("🎉 Тестирование завершено!")
    
    # Закрываем соединение
    try:
        db.disconnect()
        print("✅ Соединение с БД закрыто")
    except:
        pass

if __name__ == "__main__":
    main()