# 🧩 Интеграция Gym Diary в Telegram WebApp

Этот документ — полное руководство по интеграции функционала «Дневник тренировок» в Telegram WebApp (Mini App) поверх текущего бэкенда бота (Python + MySQL) на хостинге Beget.

Включает требования, пошаговую настройку, примеры кода, тестирование, деплой и обновление.

— Основной репозиторий (бэкенд): Python `pyTelegramBotAPI`, MySQL, CGI webhook (`public_html/bot.py`).
— WebApp (фронтенд): статическое SPA на Vite + React, взаимодействие с ботом через Telegram WebApp API и/или REST.

## 1) Требования к окружению

- Node.js: `^18.18.0` (LTS) или `20.x`
- npm: `^9.8.0` (или `10.x` с Node 20)
- Telegram API:
  - Активный бот с токеном от `@BotFather` (переменная `BOT_TOKEN` уже используется в `config.py`).
  - Настроенный HTTPS-домен для WebApp (обязателен валидный SSL; на Beget это предоставляется).
  - Подключение WebApp через `InlineKeyboardButton.web_app` и/или меню `@BotFather` (`/setmenu`).
- Зависимости фронтенда (точные версии):
  - `vite@5.0.8`
  - `react@18.2.0`
  - `react-dom@18.2.0`
  - `axios@1.6.7` — работа с HTTP API
  - `zod@3.22.4` — валидация данных (опционально)
  - `typescript@5.3.3` — если нужен TS (опционально)

Примечание: в самом WebApp используется официальный скрипт Telegram: `https://telegram.org/js/telegram-web-app.js` (подключается через `<script>`).

## 2) Пошаговый процесс настройки

### 2.1 Инициализация проекта WebApp

Выполните на локальной машине (macOS):

```
npm create vite@latest gym-webapp -- --template react
cd gym-webapp
```

При необходимости TypeScript:

```
npm create vite@latest gym-webapp -- --template react-ts
cd gym-webapp
```

### 2.2 Установка зависимостей

```
npm i axios@1.6.7 zod@3.22.4
```

Если используете TypeScript:

```
npm i -D typescript@5.3.3
```

### 2.3 Конфигурация WebApp

Добавьте Telegram WebApp SDK в `index.html`:

```html
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Gym Diary WebApp</title>
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
  </html>
```

Инициализация клиента Telegram WebApp в `src/main.tsx` (React-пример):

```tsx
import React from 'react'
import { createRoot } from 'react-dom/client'

declare global {
  interface Window { Telegram: any }
}

const App: React.FC = () => {
  const tg = window.Telegram?.WebApp

  React.useEffect(() => {
    tg?.ready()
    tg?.expand()
    tg?.MainButton.setText('Сохранить тренировку')
  }, [])

  const sendWorkout = () => {
    const payload = {
      action: 'add_workout',
      exercise: 'Жим лежа',
      sets: 3,
      reps: 10,
      weight: 80,
    }
    tg?.sendData(JSON.stringify(payload))
  }

  return (
    <div>
      <h1>Gym Diary WebApp</h1>
      <button onClick={sendWorkout}>Отправить тренировку</button>
    </div>
  )
}

createRoot(document.getElementById('root')!).render(<App />)
```

### 2.4 Настройка окружения (переменные)

Создайте `.env` (для Vite — `.env` в корне webapp):

```
VITE_API_BASE_URL=https://<ваш-домен>/api
VITE_WEBAPP_VERSION=1.0.0
VITE_BOT_USERNAME=@your_bot
```

— В текущем бэкенде `.env` уже используется для `BOT_TOKEN` (см. `public_html/.env`). Для верификации `initData` можно использовать токен бота на сервере.

## 3) Интеграция функционала

### 3.1 Модули фронтенда

- Добавление тренировок: форма c полями `exercise`, `sets`, `reps`, `weight` и отправка через `Telegram.WebApp.sendData()`.
- Просмотр тренировок: лист последних записей; получение либо через REST, либо через `sendData`/команду к боту.
- Статистика: сводные показатели по упражнениям; получение через REST или команду к боту.
- Навигация и UI: главная, история, статистика; обработка `themeChanged` и `MainButton`.

Структура (пример):

```
src/
  components/
    AddWorkoutForm.tsx
    WorkoutsList.tsx
    StatsView.tsx
  lib/
    telegram.ts  # работа с WebApp API
    api.ts       # axios-клиент (если используете REST)
```

### 3.2 Взаимодействие с Telegram (sendData)

На стороне WebApp высылайте данные:

```ts
window.Telegram.WebApp.sendData(JSON.stringify({
  action: 'add_workout',
  exercise: 'Приседания',
  sets: 4,
  reps: 12,
  weight: 60
}))
```

На стороне бота добавьте обработчик `web_app_data` в `public_html/bot.py`:

```python
@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    try:
        data_str = message.web_app_data.data
        payload = json.loads(data_str)
        action = payload.get('action')

        if action == 'add_workout':
            exercise = payload.get('exercise')
            sets = int(payload.get('sets', 0))
            reps = int(payload.get('reps', 0))
            weight = payload.get('weight')
            user_id = message.from_user.id
            ok = db.add_workout(user_id, exercise_name=exercise, sets=sets, reps=reps, weight=weight)
            if ok:
                bot.send_message(message.chat.id, '✅ Тренировка добавлена через WebApp!', reply_markup=create_main_keyboard())
            else:
                bot.send_message(message.chat.id, '❌ Ошибка добавления тренировки.', reply_markup=create_main_keyboard())
        elif action == 'get_workouts':
            workouts = db.get_user_workouts(message.from_user.id, limit=10)
            bot.send_message(message.chat.id, f"📊 Найдено тренировок: {len(workouts)}")
        elif action == 'get_stats':
            stats = db.get_workout_stats(message.from_user.id)
            bot.send_message(message.chat.id, f"📈 Статистика: {stats}")
        else:
            bot.send_message(message.chat.id, 'Команда WebApp не распознана')
    except Exception as e:
        logger.error(f"web_app_data error: {e}")
        bot.send_message(message.chat.id, '❌ Ошибка обработки данных WebApp')
```

Важно: этот обработчик не ломает текущий функционал — он дополняет его.

### 3.3 Взаимодействие через REST (альтернатива)

Если хотите получать данные без `sendData`, можно добавить простые HTTP-эндпойнты (на Python/Flask или PHP на Beget). Пример на Flask (минимально):

```python
from flask import Flask, request, jsonify
app = Flask(__name__)

@app.get('/api/workouts')
def api_get_workouts():
    user_id = request.args.get('user_id', type=int)
    return jsonify(db.get_user_workouts(user_id, limit=10))

@app.post('/api/workouts')
def api_add_workout():
    data = request.json
    ok = db.add_workout(
        user_id=data['user_id'],
        exercise_name=data['exercise'],
        sets=data['sets'], reps=data['reps'], weight=data.get('weight')
    )
    return jsonify({'ok': ok})
```

В `src/lib/api.ts`:

```ts
import axios from 'axios'

export const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL })

export const getWorkouts = (user_id: number) => api.get('/workouts', { params: { user_id } })
export const addWorkout = (payload: { user_id: number; exercise: string; sets: number; reps: number; weight?: number }) => api.post('/workouts', payload)
```

### 3.4 Верификация initData (безопасность)

Telegram WebApp предоставляет `initData` для идентификации пользователя. Рекомендуется проверять его на сервере (HMAC-SHA256 с токеном бота).

Пример на Node.js:

```ts
import crypto from 'crypto'

export function verifyInitData(initData: string, botToken: string) {
  const urlParams = new URLSearchParams(initData)
  const entries = [...urlParams.entries()]
  const hash = urlParams.get('hash')!
  const dataCheckString = entries
    .filter(([key]) => key !== 'hash')
    .map(([key, value]) => `${key}=${value}`)
    .sort()
    .join('\n')
  const secretKey = crypto.createHmac('sha256', 'WebAppData').update(botToken).digest()
  const computedHash = crypto.createHmac('sha256', secretKey).update(dataCheckString).digest('hex')
  return computedHash === hash
}
```

Пример на Python:

```python
import hmac, hashlib

def verify_init_data(init_data: str, bot_token: str) -> bool:
    from urllib.parse import parse_qsl
    params = dict(parse_qsl(init_data))
    hash_value = params.pop('hash', None)
    data_check_string = '\n'.join(f"{k}={v}" for k, v in sorted(params.items()))
    secret_key = hmac.new(b'WebAppData', bot_token.encode(), hashlib.sha256).digest()
    computed = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, hash_value or '')
```

## 4) Тестирование

- Проверка WebApp в Telegram:
  - Добавьте инлайн-кнопку «Открыть WebApp» и откройте её в чате с ботом.
  - Проверьте отправку `sendData` и обработку `web_app_data`.
  - Убедитесь, что добавляются тренировки и отображаются «📊 Мои тренировки» и «📈 Статистика».

- Проверка функций бэкенда:
  - `python3 test_bot_token.py` — токен бота валиден.
  - `python3 test_workout_functionality.py` — базовые сценарии добавления/чтения тренировок.
  - `python3 test_database_write.py` и `python3 test_db.py` — запись/чтение БД.

- Тестирование в разных окружениях:
  - Локально (через `npm run dev`) в браузере, затем внутри Telegram (требуется HTTPS-URL, можно временно использовать ngrok).
  - В проде на Beget — через реальный домен.

- Проверка обработки ошибок:
  - Неверный формат ввода — бот должен возвращать подсказку.
  - Ошибки БД — логируются в `bot.log`, корректно сообщаются пользователю.
  - Ошибки сети в WebApp — показывайте понятные сообщения и ретраи.

## 5) Развертывание

### 5.1 Сборка WebApp

```
npm run build
```

Содержимое `dist/` загрузите на сервер Beget в `public_html/` (заменив/добавив `index.html` и ассеты). В этом репозитории уже есть `public_html/index.html` — можно использовать его как точку входа для WebApp.

### 5.2 Подключение WebApp к боту

- Через `@BotFather`:
  - `/setdomain` — если требуется (для webhooks/inline mode).
  - `/setmenu` — добавить пункт меню с WebApp URL.
  - Либо присылать пользователю инлайн-кнопку с `web_app` из обработчиков бота:

```python
from telebot import types

WEBAPP_URL = 'https://<ваш-домен>/index.html'

@bot.message_handler(commands=['start'])
def start_command(message):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton('🧩 Открыть WebApp', web_app=types.WebAppInfo(url=WEBAPP_URL)))
    bot.send_message(message.chat.id, 'Добро пожаловать!', reply_markup=kb)
```

### 5.3 Настройка webhook и запуск бота

- Убедитесь, что `.env` в `public_html/` содержит `BOT_TOKEN` и настройки БД.
- Установите webhook:

```
python3 setup_webhook.py
```

- Проверка статуса webhook:

```
python3 -c "
import requests, os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('BOT_TOKEN')
print(requests.get(f'https://api.telegram.org/bot{token}/getWebhookInfo').json())
"
```

- Логи:

```
tail -f bot.log
```

### 5.4 Рекомендации по мониторингу

- Логирование включено (см. `bot.log`, `bot_polling.log`).
- Настройте алерты по падениям процесса/ошибкам БД.
- Включите дополнительное логирование обработки `web_app_data`.

### 5.5 Процедура обновления

1. Снять бэкап `public_html/` и БД.
2. Залить новый билд `dist/` в `public_html/`.
3. Обновить `.env` при необходимости.
4. Перезапустить бота (при использовании polling-скриптов) или подтвердить активность webhook.
5. Проверить `@BotFather` меню/кнопки на актуальность URL.

## Примечания по текущему функционалу бота

В `public_html/bot.py` уже реализованы:

- `/start`, `/help`, кнопки меню: `📝 Добавить тренировку`, `📊 Мои тренировки`, `📈 Статистика`, `ℹ️ Помощь`, `❌ Отмена`.
- Добавление тренировок: формат `Название подходы повторения [вес]`.
- Просмотр тренировок: последние 10, дата, подходы, общий объём.
- Статистика: общий объём, количество, макс. вес и повторения по упражнениям.
- Webhook CGI-обработка с HTML-статусом.

Для WebApp добавьте обработчик `web_app_data` (см. выше) и инлайн-кнопку открытия WebApp. Это даст полноценный Mini App поверх существующего бэкенда без ломки логики.

— Конец документа —