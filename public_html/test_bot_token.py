#!/usr/bin/env python3
"""
Тест для проверки корректности токена бота
"""

import requests
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')

def test_bot_token():
    """Проверка токена бота через Telegram API"""
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN не найден в .env файле")
        return False
    
    print(f"🔍 Проверяем токен: {BOT_TOKEN[:10]}...")
    
    # Проверяем токен через getMe API
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getMe"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200 and data.get('ok'):
            bot_info = data['result']
            print("✅ Токен действителен!")
            print(f"   Имя бота: {bot_info.get('first_name')}")
            print(f"   Username: @{bot_info.get('username')}")
            print(f"   ID: {bot_info.get('id')}")
            return True
        else:
            print(f"❌ Ошибка токена: {data.get('description', 'Неизвестная ошибка')}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка сети: {e}")
        return False

def get_bot_updates():
    """Получение последних обновлений бота"""
    if not BOT_TOKEN:
        return
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200 and data.get('ok'):
            updates = data['result']
            print(f"\n📨 Последние обновления ({len(updates)} шт.):")
            
            for update in updates[-5:]:  # Показываем последние 5
                if 'message' in update:
                    msg = update['message']
                    user = msg.get('from', {})
                    text = msg.get('text', 'Нет текста')
                    print(f"   От: {user.get('first_name')} (@{user.get('username')})")
                    print(f"   Текст: {text[:50]}...")
                    print()
        else:
            print(f"❌ Ошибка получения обновлений: {data.get('description')}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка сети при получении обновлений: {e}")

if __name__ == "__main__":
    print("🤖 Тестирование токена Telegram бота\n")
    
    if test_bot_token():
        get_bot_updates()
    
    print("\n📋 Рекомендации:")
    print("1. Если токен недействителен - создайте нового бота через @BotFather")
    print("2. Если есть заблокированные пользователи - они не смогут получать сообщения")
    print("3. Проверьте, что бот не пытается отправлять сообщения заблокированным пользователям")