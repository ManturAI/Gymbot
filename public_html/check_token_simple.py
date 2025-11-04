#!/usr/bin/env python3
"""
Простая проверка токена бота без внешних зависимостей
"""

import urllib.request
import json
import ssl

def check_bot_token(token):
    """Проверка токена бота"""
    url = f"https://api.telegram.org/bot{token}/getMe"
    
    try:
        # Создаем SSL контекст для HTTPS запросов
        context = ssl.create_default_context()
        
        # Выполняем запрос
        with urllib.request.urlopen(url, context=context, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if data.get('ok'):
                bot_info = data['result']
                print("✅ Токен действителен!")
                print(f"   Имя бота: {bot_info.get('first_name', 'Неизвестно')}")
                print(f"   Username: @{bot_info.get('username', 'неизвестно')}")
                print(f"   ID: {bot_info.get('id', 'неизвестно')}")
                print(f"   Может присоединяться к группам: {bot_info.get('can_join_groups', False)}")
                print(f"   Может читать все сообщения: {bot_info.get('can_read_all_group_messages', False)}")
                return True
            else:
                print(f"❌ Ошибка: {data.get('description', 'Неизвестная ошибка')}")
                return False
                
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP ошибка: {e.code} - {e.reason}")
        if e.code == 401:
            print("   Токен недействителен или отозван")
        elif e.code == 403:
            print("   Доступ запрещен")
        return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def get_bot_updates(token):
    """Получение последних обновлений"""
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    
    try:
        context = ssl.create_default_context()
        
        with urllib.request.urlopen(url, context=context, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if data.get('ok'):
                updates = data['result']
                print(f"\n📨 Последние обновления: {len(updates)} шт.")
                
                if updates:
                    print("   Последние сообщения:")
                    for update in updates[-3:]:  # Показываем последние 3
                        if 'message' in update:
                            msg = update['message']
                            user = msg.get('from', {})
                            text = msg.get('text', 'Нет текста')
                            date = msg.get('date', 0)
                            print(f"   - От: {user.get('first_name', 'Неизвестно')} (ID: {user.get('id')})")
                            print(f"     Текст: {text[:50]}{'...' if len(text) > 50 else ''}")
                else:
                    print("   Нет новых сообщений")
                return True
            else:
                print(f"❌ Ошибка получения обновлений: {data.get('description')}")
                return False
                
    except Exception as e:
        print(f"❌ Ошибка при получении обновлений: {e}")
        return False

if __name__ == "__main__":
    # Токен из переменной
    BOT_TOKEN = "8433588497:AAFuMf18xS76V4pup9XnbwZ8L0ewYVH4KP0"
    
    print("🤖 Проверка токена Telegram бота")
    print("=" * 40)
    
    if check_bot_token(BOT_TOKEN):
        get_bot_updates(BOT_TOKEN)
    
    print("\n📋 Рекомендации:")
    print("1. Если токен действителен, проблема может быть в заблокированных пользователях")
    print("2. Проверьте логи бота на предмет попыток отправки сообщений заблокированным пользователям")
    print("3. Добавьте обработку ошибки 403 в код бота")