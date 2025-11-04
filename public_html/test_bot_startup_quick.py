#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Быстрый тест запуска бота для проверки отсутствия ошибок импорта и инициализации
"""

import sys
import os

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_bot_imports():
    """Тест импорта всех модулей бота"""
    try:
        print("Тестируем импорт config...")
        import config
        print("✓ config импортирован успешно")
        
        print("Тестируем импорт database...")
        from database import DatabaseManager
        print("✓ DatabaseManager импортирован успешно")
        
        print("Тестируем создание экземпляра DatabaseManager...")
        db = DatabaseManager()
        print("✓ DatabaseManager создан успешно")
        
        print("Тестируем наличие метода register_user...")
        if hasattr(db, 'register_user'):
            print("✓ Метод register_user найден")
        else:
            print("✗ Метод register_user НЕ найден!")
            return False
            
        print("Тестируем импорт telebot...")
        import telebot
        print("✓ telebot импортирован успешно")
        
        print("Тестируем импорт bot_polling...")
        # Не импортируем полностью, чтобы не запустить бота
        with open('bot_polling.py', 'r', encoding='utf-8') as f:
            content = f.read()
            if 'register_user' in content:
                print("✓ register_user найден в bot_polling.py")
            else:
                print("✗ register_user НЕ найден в bot_polling.py!")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Ошибка при тестировании: {e}")
        return False

def main():
    print("=== Тест запуска бота ===")
    
    if test_bot_imports():
        print("\n✅ Все тесты пройдены успешно!")
        print("Бот должен запускаться без ошибок импорта.")
        return True
    else:
        print("\n❌ Обнаружены ошибки!")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)