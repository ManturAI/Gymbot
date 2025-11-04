#!/usr/bin/env python3
import os
import sys
import json
import cgitb
import hmac
import hashlib
from urllib.parse import parse_qs

cgitb.enable()

try:
    from database import DatabaseManager
    from config import BOT_TOKEN
except Exception as e:
    print("Content-Type: application/json\n")
    print(json.dumps({"ok": False, "error": f"Import error: {str(e)}"}))
    sys.exit(0)


def verify_init_data(init_data: str, bot_token: str) -> bool:
    try:
        params = dict(parse_qs(init_data))
        flat_params = {k: (v[0] if isinstance(v, list) and v else v) for k, v in params.items()}
        hash_value = flat_params.pop('hash', None)
        data_check_string = '\n'.join(f"{k}={v}" for k, v in sorted(flat_params.items()))
        secret_key = hmac.new(b'WebAppData', bot_token.encode(), hashlib.sha256).digest()
        computed = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(computed, hash_value or '')
    except Exception:
        return False


def get_telegram_id_from_init(init_data: str) -> int:
    try:
        params = dict(parse_qs(init_data))
        user_json = params.get('user', [None])[0]
        if user_json:
            user_obj = json.loads(user_json)
            return int(user_obj.get('id'))
    except Exception:
        pass
    return 0


def main():
    method = os.environ.get('REQUEST_METHOD', 'GET').upper()
    query = os.environ.get('QUERY_STRING', '')
    params = dict(parse_qs(query))

    telegram_id = None
    init_data = None

    # Извлекаем параметры
    if 'telegram_id' in params:
        try:
            telegram_id = int(params['telegram_id'][0])
        except Exception:
            telegram_id = None
    if 'initData' in params:
        init_data = params['initData'][0]

    # Если POST с JSON
    if method == 'POST':
        try:
            length = int(os.environ.get('CONTENT_LENGTH', '0'))
            body = sys.stdin.read(length) if length > 0 else ''
            if body:
                data = json.loads(body)
                telegram_id = data.get('telegram_id') or telegram_id
                init_data = data.get('initData') or init_data
        except Exception:
            pass

    # При наличии initData можно получить telegram_id безопасно
    if init_data and verify_init_data(init_data, BOT_TOKEN):
        telegram_id = telegram_id or get_telegram_id_from_init(init_data)

    db = DatabaseManager()
    if not db.connect():
        print("Content-Type: application/json\n")
        print(json.dumps({"ok": False, "error": "DB connection failed"}))
        return
    try:
        db.create_tables()
    except Exception:
        pass

    if not telegram_id:
        print("Content-Type: application/json\n")
        print(json.dumps({"ok": False, "error": "telegram_id is required"}))
        return

    try:
        stats = db.get_workout_stats(telegram_id)
        exercise_stats = db.get_exercise_stats(telegram_id)
        print("Content-Type: application/json\n")
        print(json.dumps({
            "ok": True,
            "stats": stats,
            "exercise_stats": exercise_stats
        }, default=str))
    except Exception as e:
        print("Content-Type: application/json\n")
        print(json.dumps({"ok": False, "error": str(e)}))


if __name__ == '__main__':
    main()