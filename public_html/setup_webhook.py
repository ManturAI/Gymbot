#!/usr/bin/env python3
"""
Скрипт для настройки webhook Telegram бота
Запустите этот скрипт после загрузки файлов на сервер
"""

import requests
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
WEBHOOK_URL = os.getenv('WEBHOOK_URL')
WEBHOOK_PATH = '/webhook'

def setup_webhook():
    """Настройка webhook для бота"""
    if not BOT_TOKEN:
        print("❌ Ошибка: BOT_TOKEN не найден в .env файле")
        return False
    
    if not WEBHOOK_URL:
        print("❌ Ошибка: WEBHOOK_URL не найден в .env файле")
        return False
    
    # URL для установки webhook
    webhook_url = f"{WEBHOOK_URL}{WEBHOOK_PATH}"
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook"
    
    # Параметры запроса
    params = {
        'url': webhook_url,
        'max_connections': 40,
        'allowed_updates': ['message', 'callback_query']
    }
    
    try:
        print(f"🔄 Устанавливаем webhook: {webhook_url}")
        response = requests.post(api_url, json=params)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('ok'):
                print("✅ Webhook успешно установлен!")
                return True
            else:
                print(f"❌ Ошибка установки webhook: {result.get('description')}")
                return False
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def get_webhook_info():
    """Получение информации о текущем webhook"""
    if not BOT_TOKEN:
        print("❌ Ошибка: BOT_TOKEN не найден")
        return
    
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo"
    
    try:
        response = requests.get(api_url)
        if response.status_code == 200:
            result = response.json()
            if result.get('ok'):
                webhook_info = result.get('result', {})
                print("\n📋 Информация о webhook:")
                print(f"URL: {webhook_info.get('url', 'Не установлен')}")
                print(f"Pending updates: {webhook_info.get('pending_update_count', 0)}")
                print(f"Last error: {webhook_info.get('last_error_message', 'Нет ошибок')}")
                print(f"Max connections: {webhook_info.get('max_connections', 'Не указано')}")
            else:
                print(f"❌ Ошибка получения информации: {result.get('description')}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def delete_webhook():
    """Удаление webhook"""
    if not BOT_TOKEN:
        print("❌ Ошибка: BOT_TOKEN не найден")
        return
    
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteWebhook"
    
    try:
        response = requests.post(api_url)
        if response.status_code == 200:
            result = response.json()
            if result.get('ok'):
                print("✅ Webhook удален!")
            else:
                print(f"❌ Ошибка удаления webhook: {result.get('description')}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🤖 Настройка Telegram бота")
    print("=" * 40)
    
    # Показываем текущую информацию
    get_webhook_info()
    
    # Устанавливаем новый webhook
    if setup_webhook():
        print("\n🎉 Бот готов к работе!")
        print(f"🌐 Webhook URL: {WEBHOOK_URL}{WEBHOOK_PATH}")
        print("\n📝 Следующие шаги:")
        print("1. Убедитесь, что база данных настроена")
        print("2. Проверьте работу бота, отправив /start")
        print("3. Мониторьте логи в файле bot.log")
    else:
        print("\n❌ Не удалось настроить webhook")
        print("Проверьте настройки в .env файле")