#!/usr/bin/env python3
"""
Скрипт миграции базы данных для поддержки индивидуальных подходов
"""

import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

def migrate_database():
    """Выполняет миграцию базы данных"""
    
    # Загружаем переменные окружения
    load_dotenv()
    
    # Параметры подключения к БД
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME'),
        'auth_plugin': 'mysql_native_password',
        'autocommit': True,
        'use_unicode': True,
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci',
        'sql_mode': 'TRADITIONAL',
        'connection_timeout': 10
    }
    
    try:
        print("🔄 Подключение к базе данных...")
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        print("✅ Подключение успешно!")
        
        # 1. Проверяем текущую структуру таблицы workouts
        print("\n📋 Проверка текущей структуры таблицы workouts:")
        cursor.execute("DESCRIBE workouts")
        columns = cursor.fetchall()
        for column in columns:
            print(f"  - {column[0]}: {column[1]}")
        
        # 2. Создаем таблицу workout_sets если её нет
        print("\n🔧 Создание таблицы workout_sets...")
        create_sets_table = """
        CREATE TABLE IF NOT EXISTS workout_sets (
            id INT AUTO_INCREMENT PRIMARY KEY,
            workout_id INT NOT NULL,
            set_number INT NOT NULL,
            reps_count INT NOT NULL,
            weight DECIMAL(5,2) NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE,
            INDEX idx_workout_id (workout_id),
            INDEX idx_set_number (set_number)
        )
        """
        cursor.execute(create_sets_table)
        print("✅ Таблица workout_sets создана!")
        
        # 3. Проверяем, есть ли старые колонки в workouts
        print("\n🔍 Проверка старых колонок...")
        cursor.execute("SHOW COLUMNS FROM workouts LIKE 'sets_count'")
        has_sets_count = cursor.fetchone() is not None
        
        cursor.execute("SHOW COLUMNS FROM workouts LIKE 'reps_count'")
        has_reps_count = cursor.fetchone() is not None
        
        cursor.execute("SHOW COLUMNS FROM workouts LIKE 'weight'")
        has_weight = cursor.fetchone() is not None
        
        print(f"  - sets_count: {'найдена' if has_sets_count else 'не найдена'}")
        print(f"  - reps_count: {'найдена' if has_reps_count else 'не найдена'}")
        print(f"  - weight: {'найдена' if has_weight else 'не найдена'}")
        
        # 4. Удаляем старые колонки если они есть
        if has_sets_count or has_reps_count or has_weight:
            print("\n🗑️ Удаление старых колонок...")
            
            if has_sets_count:
                cursor.execute("ALTER TABLE workouts DROP COLUMN sets_count")
                print("  ✅ Колонка sets_count удалена")
                
            if has_reps_count:
                cursor.execute("ALTER TABLE workouts DROP COLUMN reps_count")
                print("  ✅ Колонка reps_count удалена")
                
            if has_weight:
                cursor.execute("ALTER TABLE workouts DROP COLUMN weight")
                print("  ✅ Колонка weight удалена")
        else:
            print("  ℹ️ Старые колонки уже удалены")
        
        # 5. Проверяем финальную структуру
        print("\n📋 Финальная структура таблицы workouts:")
        cursor.execute("DESCRIBE workouts")
        columns = cursor.fetchall()
        for column in columns:
            print(f"  - {column[0]}: {column[1]}")
        
        print("\n📋 Структура таблицы workout_sets:")
        cursor.execute("DESCRIBE workout_sets")
        columns = cursor.fetchall()
        for column in columns:
            print(f"  - {column[0]}: {column[1]}")
        
        # 6. Показываем статистику
        print("\n📊 Статистика:")
        cursor.execute("SELECT COUNT(*) FROM workouts")
        workouts_count = cursor.fetchone()[0]
        print(f"  - Всего тренировок: {workouts_count}")
        
        cursor.execute("SELECT COUNT(*) FROM workout_sets")
        sets_count = cursor.fetchone()[0]
        print(f"  - Всего подходов: {sets_count}")
        
        print("\n🎉 Миграция базы данных завершена успешно!")
        
    except Error as e:
        print(f"❌ Ошибка базы данных: {e}")
        return False
    except Exception as e:
        print(f"❌ Общая ошибка: {e}")
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection.is_connected():
            connection.close()
            print("🔌 Соединение с базой данных закрыто")
    
    return True

if __name__ == "__main__":
    print("🚀 Запуск миграции базы данных...")
    success = migrate_database()
    
    if success:
        print("\n✅ Миграция завершена успешно!")
        print("🔄 Теперь можно перезапустить бота для применения изменений")
        sys.exit(0)
    else:
        print("\n❌ Миграция не удалась!")
        sys.exit(1)