#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

def fix_send_messages(file_path):
    """Заменяет все вызовы bot.send_message на safe_send_message"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Заменяем bot.send_message на safe_send_message
    # Учитываем различные варианты форматирования
    pattern = r'bot\.send_message\('
    replacement = 'safe_send_message('
    
    new_content = re.sub(pattern, replacement, content)
    
    # Записываем обратно в файл
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"Файл {file_path} обновлен")

if __name__ == '__main__':
    fix_send_messages('bot_polling.py')
    print("Замена завершена!")