# Исправление ошибки 'NoneType' object is not subscriptable в database.py

## Проблема
Ошибка возникает в методе `create_tables` в файле `database.py` из-за:
1. Вызовов `fetchall()` после `CREATE TABLE` запросов (которые не возвращают результатов)
2. Отсутствия проверки на `None` для `cursor`

## Исправления в database.py

### 1. Удалены ненужные вызовы fetchall()
**Было:**
```python
self.cursor.execute(users_table)
self.cursor.fetchall()  # Очищаем результат

self.cursor.execute(workouts_table)
self.cursor.fetchall()  # Очищаем результат

self.cursor.execute(workout_sets_table)
self.cursor.fetchall()  # Очищаем результат
```

**Стало:**
```python
self.cursor.execute(users_table)

self.cursor.execute(workouts_table)

self.cursor.execute(workout_sets_table)
```

### 2. Добавлена проверка cursor в create_tables
```python
if not self.cursor:
    logging.error("Cursor не инициализирован")
    return False
```

### 3. Добавлена проверка cursor в ensure_connection
```python
# Проверяем cursor
if not self.cursor:
    return self.connect()
```

## Инструкции для сервера

1. **Остановить бота:**
   ```bash
   pkill -f bot_polling.py
   ```

2. **Загрузить исправленный database.py на сервер**

3. **Запустить бота:**
   ```bash
   cd /home/r/raivprsu/raivprsu.beget.tech/public_html/public_html
   nohup python3 bot_polling.py > bot.log 2>&1 &
   ```

4. **Проверить логи:**
   ```bash
   tail -f bot.log
   ```

## Что исправлено
- ✅ Удалены вызовы `fetchall()` после `CREATE TABLE`
- ✅ Добавлена проверка `cursor` на `None`
- ✅ Улучшена обработка ошибок подключения к БД

Теперь бот должен запускаться без ошибки `'NoneType' object is not subscriptable`.