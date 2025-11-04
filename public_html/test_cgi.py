#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cgi
import cgitb
import os
import sys

# Включаем отладку CGI
cgitb.enable()

def main():
    """Простой тест CGI"""
    try:
        print("Content-Type: text/html; charset=utf-8")
        print()
        print("""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>CGI Test</title>
</head>
<body>
    <h1>✅ CGI Test Successful!</h1>
    <p>Python CGI работает корректно на Beget!</p>
    <h2>Информация о сервере:</h2>
    <ul>""")
        
        print(f"<li>Python версия: {sys.version}</li>")
        print(f"<li>REQUEST_METHOD: {os.environ.get('REQUEST_METHOD', 'N/A')}</li>")
        print(f"<li>SERVER_NAME: {os.environ.get('SERVER_NAME', 'N/A')}</li>")
        print(f"<li>REQUEST_URI: {os.environ.get('REQUEST_URI', 'N/A')}</li>")
        
        print("""    </ul>
</body>
</html>""")
        
    except Exception as e:
        print("Content-Type: text/plain")
        print()
        print(f"Error: {str(e)}")

if __name__ == '__main__':
    main()