#!/usr/bin/env python3
"""
Простой скрипт миграции для обновления схемы базы данных
"""

import os
import sys

# Добавляем текущую директорию в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from database import Database
    print("✅ Модуль database импортирован успешно")
except ImportError as e:
    print(f"❌ Ошибка импорта database: {e}")
    sys.exit(1)

def main():
    print("🚀 Начинаем миграцию базы данных...")
    
    try:
        # Создаем экземпляр базы данных
        db = Database()
        print("✅ Подключение к базе данных установлено")
        
        # Выполняем миграцию
        print("🔄 Выполняем миграцию...")
        
        # Создаем таблицу workout_sets
        create_sets_sql = """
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
        
        db.cursor.execute(create_sets_sql)
        print("✅ Таблица workout_sets создана")
        
        # Проверяем и удаляем старые колонки
        try:
            db.cursor.execute("ALTER TABLE workouts DROP COLUMN sets_count")
            print("✅ Колонка sets_count удалена")
        except:
            print("ℹ️ Колонка sets_count уже отсутствует")
        
        try:
            db.cursor.execute("ALTER TABLE workouts DROP COLUMN reps_count")
            print("✅ Колонка reps_count удалена")
        except:
            print("ℹ️ Колонка reps_count уже отсутствует")
        
        try:
            db.cursor.execute("ALTER TABLE workouts DROP COLUMN weight")
            print("✅ Колонка weight удалена")
        except:
            print("ℹ️ Колонка weight уже отсутствует")
        
        # Проверяем результат
        db.cursor.execute("SHOW TABLES")
        tables = [table[0] for table in db.cursor.fetchall()]
        print(f"📋 Таблицы в базе: {', '.join(tables)}")
        
        if 'workout_sets' in tables:
            db.cursor.execute("SELECT COUNT(*) FROM workout_sets")
            sets_count = db.cursor.fetchone()[0]
            print(f"📊 Подходов в базе: {sets_count}")
        
        db.cursor.execute("SELECT COUNT(*) FROM workouts")
        workouts_count = db.cursor.fetchone()[0]
        print(f"📊 Тренировок в базе: {workouts_count}")
        
        print("🎉 Миграция завершена успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка миграции: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Миграция выполнена успешно!")
        print("🔄 Теперь можно перезапустить бота")
    else:
        print("\n❌ Миграция не удалась!")