#!/usr/bin/env python3
# -*- coding: utf-8 -*-

try:
    print("Импортируем модули...")
    from database import DatabaseManager
    print("✅ DatabaseManager импортирован")
    
    print("Создаем экземпляр DatabaseManager...")
    db = DatabaseManager()
    print("✅ DatabaseManager создан")
    
    print("Пытаемся подключиться к БД...")
    if db.connect():
        print("✅ Подключение к БД успешно")
        
        print("Проверяем метод add_workout...")
        # Тест с минимальными параметрами
        result = db.add_workout(
            user_id=123456789,
            exercise_name="Тест",
            sets=1,
            reps=10,
            weight=50.0
        )
        print(f"Результат add_workout: {result}")
        
        db.disconnect()
    else:
        print("❌ Ошибка подключения к БД")
        
except Exception as e:
    print(f"❌ Ошибка: {e}")
    import traceback
    traceback.print_exc()