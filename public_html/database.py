import mysql.connector
from mysql.connector import Error
import logging
import os
import sqlite3
from config import DB_CONFIG, DB_TYPE, SQLITE_PATH

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.db_type = (DB_TYPE or 'mysql').lower()
        self.sqlite_path = SQLITE_PATH
        
    def connect(self):
        """Подключение к базе данных (MySQL или SQLite)"""
        try:
            if self.db_type == 'sqlite':
                if self.connection:
                    return True
                db_dir = os.path.dirname(self.sqlite_path)
                if db_dir and not os.path.exists(db_dir):
                    os.makedirs(db_dir, exist_ok=True)
                self.connection = sqlite3.connect(self.sqlite_path)
                self.connection.row_factory = sqlite3.Row
                self.cursor = self.connection.cursor()
                logging.info(f"Успешное подключение к локальной базе данных SQLite: {self.sqlite_path}")
                return True

            # MySQL
            if self.connection and self.connection.is_connected():
                return True
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                # Используем buffered cursor для избежания "Unread result found"
                self.cursor = self.connection.cursor(dictionary=True, buffered=True)
                logging.info("Успешное подключение к базе данных MySQL")
                return True
        except Error as e:
            logging.error(f"Ошибка подключения к базе данных: {e}")
            return False
        except Exception as e:
            logging.error(f"Ошибка подключения к базе данных ({self.db_type}): {e}")
            return False
        return False
    
    def ensure_connection(self):
        """Проверка и восстановление соединения с базой данных"""
        try:
            if self.db_type == 'sqlite':
                if not self.connection:
                    return self.connect()
                if not self.cursor:
                    self.cursor = self.connection.cursor()
                try:
                    self.cursor.execute("SELECT 1")
                    _ = self.cursor.fetchall()
                except sqlite3.Error:
                    return self.connect()
                return True

            # MySQL
            if not self.connection or not self.connection.is_connected():
                return self.connect()
            
            # Проверяем cursor
            if not self.cursor:
                return self.connect()
            
            # Проверяем соединение простым запросом
            self.cursor.execute("SELECT 1")
            result = self.cursor.fetchall()  # Полностью читаем результат
            return True
        except Error as e:
            logging.warning(f"Соединение потеряно, переподключаемся: {e}")
            return self.connect()
        except Exception as e:
            logging.warning(f"Ошибка проверки соединения ({self.db_type}): {e}")
            return self.connect()
    
    def disconnect(self):
        """Закрытие соединения с базой данных"""
        try:
            if self.cursor:
                try:
                    self.cursor.close()
                except Exception:
                    pass
            if self.connection:
                if self.db_type == 'mysql' and hasattr(self.connection, 'is_connected'):
                    if self.connection.is_connected():
                        self.connection.close()
                        logging.info("Соединение с базой данных закрыто")
                else:
                    self.connection.close()
                    logging.info("Соединение с базой данных закрыто")
        except Error as e:
            logging.error(f"Ошибка при закрытии соединения: {e}")
        except Exception as e:
            logging.error(f"Ошибка при закрытии соединения ({self.db_type}): {e}")
    
    def create_tables(self):
        """Создание необходимых таблиц"""
        try:
            if not self.ensure_connection():
                return False
            
            if not self.cursor:
                logging.error("Cursor не инициализирован")
                return False
            
            if self.db_type == 'sqlite':
                users_table = """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                )
                """
                workouts_table = """
                CREATE TABLE IF NOT EXISTS workouts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    exercise_name TEXT NOT NULL,
                    notes TEXT,
                    workout_date TEXT DEFAULT (date('now')),
                    created_at TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
                """
                workout_sets_table = """
                CREATE TABLE IF NOT EXISTS workout_sets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    workout_id INTEGER NOT NULL,
                    set_number INTEGER NOT NULL,
                    reps_count INTEGER NOT NULL,
                    weight REAL,
                    created_at TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
                )
                """
                self.cursor.execute(users_table)
                self.cursor.execute(workouts_table)
                self.cursor.execute(workout_sets_table)
                self.connection.commit()
                logging.info("Таблицы успешно созданы (SQLite)")
                return True

            # Таблицы для MySQL
            users_table = """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                username VARCHAR(255),
                first_name VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            workouts_table = """
            CREATE TABLE IF NOT EXISTS workouts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                exercise_name VARCHAR(255) NOT NULL,
                notes TEXT,
                workout_date DATE DEFAULT (CURDATE()),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
            workout_sets_table = """
            CREATE TABLE IF NOT EXISTS workout_sets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                workout_id INT NOT NULL,
                set_number INT NOT NULL,
                reps_count INT NOT NULL,
                weight DECIMAL(5,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
            )
            """
            self.cursor.execute(users_table)
            self.cursor.execute(workouts_table)
            self.cursor.execute(workout_sets_table)
            self.connection.commit()
            logging.info("Таблицы успешно созданы")
            return True
        except Error as e:
            logging.error(f"Ошибка создания таблиц: {e}")
            return False
        except Exception as e:
            logging.error(f"Ошибка создания таблиц ({self.db_type}): {e}")
            return False
    
    def add_user(self, telegram_id, username=None, first_name=None):
        """Добавление нового пользователя"""
        try:
            if not self.ensure_connection():
                return False
            
            # Проверяем, существует ли пользователь
            check_query = "SELECT id FROM users WHERE telegram_id = %s" if self.db_type == 'mysql' else "SELECT id FROM users WHERE telegram_id = ?"
            self.cursor.execute(check_query, (telegram_id,))
            existing_user = self.cursor.fetchall()
            
            if existing_user:
                logging.info(f"Пользователь {telegram_id} уже существует")
                return True
            
            # Добавляем нового пользователя
            if self.db_type == 'mysql':
                insert_query = """
                INSERT INTO users (telegram_id, username, first_name) 
                VALUES (%s, %s, %s)
                """
                self.cursor.execute(insert_query, (telegram_id, username, first_name))
            else:
                insert_query = """
                INSERT OR IGNORE INTO users (telegram_id, username, first_name) 
                VALUES (?, ?, ?)
                """
                self.cursor.execute(insert_query, (telegram_id, username, first_name))
            self.connection.commit()
            
            logging.info(f"Пользователь {telegram_id} успешно добавлен")
            return True
        except Error as e:
            logging.error(f"Ошибка добавления пользователя: {e}")
            return False
        except Exception as e:
            logging.error(f"Ошибка добавления пользователя ({self.db_type}): {e}")
            return False
    
    def register_user(self, telegram_id, username=None):
        """Регистрация пользователя (алиас для add_user с совместимостью)"""
        try:
            # Используем существующий метод add_user
            return self.add_user(telegram_id, username, username)
        except Exception as e:
            logging.error(f"Ошибка регистрации пользователя: {e}")
            return False
    
    def get_user_id(self, telegram_id):
        """Получение ID пользователя по telegram_id"""
        try:
            if not self.ensure_connection():
                return None
            
            query = "SELECT id FROM users WHERE telegram_id = %s" if self.db_type == 'mysql' else "SELECT id FROM users WHERE telegram_id = ?"
            self.cursor.execute(query, (telegram_id,))
            result = self.cursor.fetchall()
            
            if result:
                return result[0]['id']
            return None
        except Error as e:
            logging.error(f"Ошибка получения ID пользователя: {e}")
            return None
        except Exception as e:
            logging.error(f"Ошибка получения ID пользователя ({self.db_type}): {e}")
            return None

    def add_workout(self, user_id=None, telegram_id=None, exercise_name=None, sets_data=None, sets=None, reps=None, weight=None, duration=None, notes=None):
        """Добавление новой тренировки с подходами (универсальный метод)"""
        try:
            if not self.ensure_connection():
                logging.error("Не удалось подключиться к базе данных")
                return False
            
            # Совместимость со старым порядком позиционных аргументов
            # Старый вызов: add_workout(telegram_id, exercise_name, sets_data, notes)
            if isinstance(telegram_id, str) and isinstance(exercise_name, list):
                # Переназначаем в правильные параметры
                notes = sets_data if isinstance(sets_data, str) else notes
                sets_data = exercise_name
                exercise_name = telegram_id
                if user_id is not None:
                    try:
                        telegram_id = int(user_id)
                    except Exception:
                        telegram_id = user_id
            elif isinstance(telegram_id, str) and exercise_name is None and isinstance(user_id, (int, float)):
                # Случай: add_workout(telegram_id как строка упражнения) и user_id - telegram_id
                exercise_name = telegram_id
                telegram_id = int(user_id)
            # Если заметки переданы как 4-й аргумент и попали в переменную 'sets'
            if isinstance(sets, str) and notes is None:
                notes = sets
                sets = None

            # Определяем telegram_id (может быть передан как user_id или telegram_id)
            if telegram_id is None and user_id is not None:
                telegram_id = user_id
            
            if telegram_id is None:
                logging.error("Не указан telegram_id или user_id")
                return False
                
            # Сначала убедимся, что пользователь существует
            db_user_id = self.get_user_id(telegram_id)
            if not db_user_id:
                logging.info(f"Пользователь с telegram_id {telegram_id} не найден, создаем нового")
                # Попробуем добавить пользователя
                if self.add_user(telegram_id):
                    db_user_id = self.get_user_id(telegram_id)
                    if not db_user_id:
                        logging.error(f"Не удалось создать пользователя {telegram_id}")
                        return False
                else:
                    logging.error(f"Ошибка при создании пользователя {telegram_id}")
                    return False
                
            logging.info(f"Добавляем тренировку для пользователя ID: {db_user_id} (telegram_id: {telegram_id})")
            
            # Добавляем основную запись тренировки
            if self.db_type == 'mysql':
                workout_query = """
                INSERT INTO workouts (user_id, exercise_name, notes)
                VALUES (%s, %s, %s)
                """
                workout_values = (db_user_id, exercise_name, notes)
            else:
                workout_query = """
                INSERT INTO workouts (user_id, exercise_name, notes)
                VALUES (?, ?, ?)
                """
                workout_values = (db_user_id, exercise_name, notes)
            
            logging.info(f"Выполняем запрос тренировки: {workout_query} с параметрами: {workout_values}")
            self.cursor.execute(workout_query, workout_values)
            
            # Получаем ID созданной тренировки
            workout_id = self.cursor.lastrowid
            logging.info(f"Создана тренировка с ID: {workout_id}")
            
            # Обрабатываем подходы
            if sets_data:
                # Новый формат: список подходов
                if self.db_type == 'mysql':
                    sets_query = """
                    INSERT INTO workout_sets (workout_id, set_number, reps_count, weight)
                    VALUES (%s, %s, %s, %s)
                    """
                else:
                    sets_query = """
                    INSERT INTO workout_sets (workout_id, set_number, reps_count, weight)
                    VALUES (?, ?, ?, ?)
                    """
                
                for set_number, set_data in enumerate(sets_data, 1):
                    set_values = (workout_id, set_number, set_data['reps'], set_data.get('weight'))
                    logging.info(f"Добавляем подход {set_number}: {set_values}")
                    self.cursor.execute(sets_query, set_values)
            elif sets and reps:
                # Старый формат: отдельные параметры
                if self.db_type == 'mysql':
                    sets_query = """
                    INSERT INTO workout_sets (workout_id, set_number, reps_count, weight)
                    VALUES (%s, %s, %s, %s)
                    """
                else:
                    sets_query = """
                    INSERT INTO workout_sets (workout_id, set_number, reps_count, weight)
                    VALUES (?, ?, ?, ?)
                    """
                
                for set_number in range(1, int(sets) + 1):
                    set_values = (workout_id, set_number, int(reps), float(weight) if weight else None)
                    logging.info(f"Добавляем подход {set_number}: {set_values}")
                    self.cursor.execute(sets_query, set_values)
            else:
                logging.warning("Не указаны данные о подходах")
                
            self.connection.commit()
            logging.info(f"Тренировка успешно добавлена: пользователь {telegram_id}, упражнение '{exercise_name}'")
            return True
        except Error as e:
            logging.error(f"Ошибка добавления тренировки: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def get_user_workouts(self, telegram_id, limit=10):
        """Получение последних тренировок пользователя с подходами"""
        try:
            if not self.ensure_connection():
                logging.error("Не удалось подключиться к базе данных")
                return []
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                logging.warning(f"Пользователь с telegram_id {telegram_id} не найден")
                return []
                
            # Получаем основные тренировки
            if self.db_type == 'mysql':
                workouts_query = """
                SELECT id, exercise_name, notes, workout_date, created_at
                FROM workouts 
                WHERE user_id = %s 
                ORDER BY created_at DESC 
                LIMIT %s
                """
            else:
                workouts_query = """
                SELECT id, exercise_name, notes, workout_date, created_at
                FROM workouts 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
                """
            logging.info(f"Получаем тренировки для пользователя {telegram_id} (user_id: {user_id})")
            self.cursor.execute(workouts_query, (user_id, limit))
            workouts = self.cursor.fetchall()
            
            if not workouts:
                logging.info(f"Тренировки для пользователя {telegram_id} не найдены")
                return []
            
            # Для каждой тренировки получаем подходы
            result = []
            for workout in workouts:
                workout_id = workout['id']
                
                if self.db_type == 'mysql':
                    sets_query = """
                    SELECT set_number, reps_count as reps, weight
                    FROM workout_sets 
                    WHERE workout_id = %s 
                    ORDER BY set_number
                    """
                    self.cursor.execute(sets_query, (workout_id,))
                else:
                    sets_query = """
                    SELECT set_number, reps_count as reps, weight
                    FROM workout_sets 
                    WHERE workout_id = ? 
                    ORDER BY set_number
                    """
                    self.cursor.execute(sets_query, (workout_id,))
                sets = self.cursor.fetchall()
                
                # Формируем результат
                workout_data = {
                    'exercise_name': workout['exercise_name'],
                    'notes': workout['notes'],
                    'workout_date': workout['workout_date'],
                    'created_at': workout['created_at'],
                    'sets': sets
                }
                result.append(workout_data)
                
            logging.info(f"Получено {len(result)} тренировок для пользователя {telegram_id}")
            return result
        except Error as e:
            logging.error(f"Ошибка получения тренировок: {e}")
            return []

    def get_user_workouts_with_sets(self, telegram_id, limit=50):
        """Получение тренировок пользователя с детальной информацией о подходах"""
        try:
            if not self.ensure_connection():
                logging.error("Не удалось подключиться к базе данных")
                return []
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                logging.warning(f"Пользователь с telegram_id {telegram_id} не найден")
                return []
                
            # Получаем тренировки с подходами одним запросом
            if self.db_type == 'mysql':
                query = """
                SELECT 
                    w.exercise_name,
                    w.notes,
                    w.workout_date,
                    w.created_at,
                    ws.set_number,
                    ws.reps_count as reps,
                    ws.weight
                FROM workouts w
                LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = %s 
                ORDER BY w.created_at DESC, ws.set_number ASC
                LIMIT %s
                """
            else:
                query = """
                SELECT 
                    w.exercise_name,
                    w.notes,
                    w.workout_date,
                    w.created_at,
                    ws.set_number,
                    ws.reps_count as reps,
                    ws.weight
                FROM workouts w
                LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = ? 
                ORDER BY w.created_at DESC, ws.set_number ASC
                LIMIT ?
                """
            
            logging.info(f"Получаем детальные тренировки для пользователя {telegram_id} (user_id: {user_id})")
            self.cursor.execute(query, (user_id, limit * 10))  # Увеличиваем лимит для подходов
            results = self.cursor.fetchall()
            
            if not results:
                logging.info(f"Тренировки для пользователя {telegram_id} не найдены")
                return []
            
            logging.info(f"Найдено {len(results)} записей тренировок с подходами")
            return results
            
        except Error as e:
            logging.error(f"Ошибка получения детальных тренировок: {e}")
            return []
    
    def get_workout_stats(self, telegram_id):
        """Получение статистики тренировок пользователя"""
        try:
            if not self.ensure_connection():
                return None
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return None
                
            # Общая статистика
            if self.db_type == 'mysql':
                stats_query = """
                SELECT 
                    COUNT(*) as total_workouts,
                    COUNT(DISTINCT exercise_name) as unique_exercises,
                    COUNT(DISTINCT workout_date) as training_days
                FROM workouts 
                WHERE user_id = %s
                """
            else:
                stats_query = """
                SELECT 
                    COUNT(*) as total_workouts,
                    COUNT(DISTINCT exercise_name) as unique_exercises,
                    COUNT(DISTINCT workout_date) as training_days
                FROM workouts 
                WHERE user_id = ?
                """
            self.cursor.execute(stats_query, (user_id,))
            stats = self.cursor.fetchall()
            
            if not stats:
                return None
                
            # Статистика по подходам
            if self.db_type == 'mysql':
                sets_query = """
                SELECT 
                    COUNT(*) as total_sets,
                    SUM(reps_count) as total_reps,
                    SUM(reps_count * COALESCE(weight, 0)) as total_volume
                FROM workout_sets ws
                JOIN workouts w ON ws.workout_id = w.id
                WHERE w.user_id = %s
                """
            else:
                sets_query = """
                SELECT 
                    COUNT(*) as total_sets,
                    SUM(reps_count) as total_reps,
                    SUM(reps_count * COALESCE(weight, 0)) as total_volume
                FROM workout_sets ws
                JOIN workouts w ON ws.workout_id = w.id
                WHERE w.user_id = ?
                """
            self.cursor.execute(sets_query, (user_id,))
            sets_stats = self.cursor.fetchall()
            
            # Объединяем статистику
            base = stats[0]
            result = dict(base)
            if sets_stats and sets_stats[0]:
                result.update(dict(sets_stats[0]))
            
            return result
        except Error as e:
            logging.error(f"Ошибка получения статистики: {e}")
            return None

    def get_exercise_stats(self, telegram_id):
        """Получение детальной статистики по упражнениям"""
        try:
            if not self.ensure_connection():
                return []
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return []
                
            if self.db_type == 'mysql':
                query = """
                SELECT 
                    w.exercise_name,
                    COUNT(DISTINCT w.id) as workouts,
                    COUNT(ws.id) as total_sets,
                    SUM(ws.reps_count) as total_reps,
                    MAX(ws.weight) as max_weight,
                    MAX(ws.reps_count) as max_reps,
                    SUM(ws.reps_count * COALESCE(ws.weight, 0)) as total_volume
                FROM workouts w
                LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = %s
                GROUP BY w.exercise_name
                ORDER BY workouts DESC, total_sets DESC
                """
            else:
                query = """
                SELECT 
                    w.exercise_name,
                    COUNT(DISTINCT w.id) as workouts,
                    COUNT(ws.id) as total_sets,
                    SUM(ws.reps_count) as total_reps,
                    MAX(ws.weight) as max_weight,
                    MAX(ws.reps_count) as max_reps,
                    SUM(ws.reps_count * COALESCE(ws.weight, 0)) as total_volume
                FROM workouts w
                LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = ?
                GROUP BY w.exercise_name
                ORDER BY workouts DESC, total_sets DESC
                """
            self.cursor.execute(query, (user_id,))
            return self.cursor.fetchall()
        except Error as e:
            logging.error(f"Ошибка получения статистики по упражнениям: {e}")
            return []

    def get_weight_progression(self, telegram_id, exercise_name=None):
        """Получение прогресса по весам для упражнений"""
        try:
            if not self.ensure_connection():
                return []
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return []
                
            if exercise_name:
                # Прогресс для конкретного упражнения
                if self.db_type == 'mysql':
                    query = """
                    SELECT 
                        w.exercise_name,
                        w.workout_date,
                        w.created_at,
                        MAX(ws.weight) as max_weight_session,
                        AVG(ws.weight) as avg_weight_session,
                        SUM(ws.reps_count * COALESCE(ws.weight, 0)) as session_volume
                    FROM workouts w
                    LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                    WHERE w.user_id = %s AND w.exercise_name = %s AND ws.weight IS NOT NULL
                    GROUP BY w.id, w.exercise_name, w.workout_date, w.created_at
                    ORDER BY w.created_at ASC
                    """
                else:
                    query = """
                    SELECT 
                        w.exercise_name,
                        w.workout_date,
                        w.created_at,
                        MAX(ws.weight) as max_weight_session,
                        AVG(ws.weight) as avg_weight_session,
                        SUM(ws.reps_count * COALESCE(ws.weight, 0)) as session_volume
                    FROM workouts w
                    LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                    WHERE w.user_id = ? AND w.exercise_name = ? AND ws.weight IS NOT NULL
                    GROUP BY w.id, w.exercise_name, w.workout_date, w.created_at
                    ORDER BY w.created_at ASC
                    """
                self.cursor.execute(query, (user_id, exercise_name))
            else:
                # Прогресс для всех упражнений
                if self.db_type == 'mysql':
                    query = """
                    SELECT 
                        w.exercise_name,
                        w.workout_date,
                        w.created_at,
                        MAX(ws.weight) as max_weight_session,
                        AVG(ws.weight) as avg_weight_session,
                        SUM(ws.reps_count * COALESCE(ws.weight, 0)) as session_volume
                    FROM workouts w
                    LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                    WHERE w.user_id = %s AND ws.weight IS NOT NULL
                    GROUP BY w.id, w.exercise_name, w.workout_date, w.created_at
                    ORDER BY w.exercise_name, w.created_at ASC
                    """
                else:
                    query = """
                    SELECT 
                        w.exercise_name,
                        w.workout_date,
                        w.created_at,
                        MAX(ws.weight) as max_weight_session,
                        AVG(ws.weight) as avg_weight_session,
                        SUM(ws.reps_count * COALESCE(ws.weight, 0)) as session_volume
                    FROM workouts w
                    LEFT JOIN workout_sets ws ON w.id = ws.workout_id
                    WHERE w.user_id = ? AND ws.weight IS NOT NULL
                    GROUP BY w.id, w.exercise_name, w.workout_date, w.created_at
                    ORDER BY w.exercise_name, w.created_at ASC
                    """
                self.cursor.execute(query, (user_id,))
                
            return self.cursor.fetchall()
        except Error as e:
            logging.error(f"Ошибка получения прогресса по весам: {e}")
            return []

    def get_best_exercise_result(self, telegram_id, exercise_name):
        """Получение лучшего результата по упражнению (максимальный вес)"""
        try:
            if not self.ensure_connection():
                return None
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return None
                
            if self.db_type == 'mysql':
                query = """
                SELECT 
                    w.exercise_name,
                    ws.weight as max_weight,
                    ws.reps_count as reps_at_max_weight,
                    w.workout_date,
                    w.created_at
                FROM workouts w
                JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = %s AND w.exercise_name LIKE %s AND ws.weight IS NOT NULL
                ORDER BY ws.weight DESC, ws.reps_count DESC
                LIMIT 1
                """
            else:
                query = """
                SELECT 
                    w.exercise_name,
                    ws.weight as max_weight,
                    ws.reps_count as reps_at_max_weight,
                    w.workout_date,
                    w.created_at
                FROM workouts w
                JOIN workout_sets ws ON w.id = ws.workout_id
                WHERE w.user_id = ? AND w.exercise_name LIKE ? AND ws.weight IS NOT NULL
                ORDER BY ws.weight DESC, ws.reps_count DESC
                LIMIT 1
                """
            self.cursor.execute(query, (user_id, f"%{exercise_name}%"))
            result = self.cursor.fetchone()
            return result
        except Error as e:
            logging.error(f"Ошибка получения лучшего результата по упражнению: {e}")
            return None

    def get_last_exercise_result(self, telegram_id, exercise_name):
        """Получение последнего результата по упражнению"""
        try:
            if not self.ensure_connection():
                return None
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return None
                
            # Сначала находим последнюю тренировку с этим упражнением
            if self.db_type == 'mysql':
                last_workout_query = """
                SELECT 
                    w.id,
                    w.exercise_name,
                    w.workout_date,
                    w.created_at
                FROM workouts w
                WHERE w.user_id = %s AND w.exercise_name LIKE %s
                ORDER BY w.created_at DESC
                LIMIT 1
                """
            else:
                last_workout_query = """
                SELECT 
                    w.id,
                    w.exercise_name,
                    w.workout_date,
                    w.created_at
                FROM workouts w
                WHERE w.user_id = ? AND w.exercise_name LIKE ?
                ORDER BY w.created_at DESC
                LIMIT 1
                """
            self.cursor.execute(last_workout_query, (user_id, f"%{exercise_name}%"))
            last_workout = self.cursor.fetchone()
            
            if not last_workout:
                return None
                
            # Теперь получаем все подходы из этой тренировки
            if self.db_type == 'mysql':
                sets_query = """
                SELECT 
                    ws.set_number,
                    ws.weight,
                    ws.reps_count
                FROM workout_sets ws
                WHERE ws.workout_id = %s
                ORDER BY ws.set_number
                """
            else:
                sets_query = """
                SELECT 
                    ws.set_number,
                    ws.weight,
                    ws.reps_count
                FROM workout_sets ws
                WHERE ws.workout_id = ?
                ORDER BY ws.set_number
                """
            self.cursor.execute(sets_query, (last_workout['id'],))
            sets_data = self.cursor.fetchall()
            
            return {
                'exercise_name': last_workout['exercise_name'],
                'workout_date': last_workout['workout_date'],
                'created_at': last_workout['created_at'],
                'sets': sets_data
            }
        except Error as e:
            logging.error(f"Ошибка получения последнего результата по упражнению: {e}")
            return None

    def search_exercises(self, telegram_id, search_term):
        """Поиск упражнений пользователя по названию"""
        try:
            if not self.ensure_connection():
                return []
                
            user_id = self.get_user_id(telegram_id)
            if not user_id:
                return []
                
            if self.db_type == 'mysql':
                query = """
                SELECT DISTINCT w.exercise_name
                FROM workouts w
                WHERE w.user_id = %s AND w.exercise_name LIKE %s
                ORDER BY w.exercise_name
                LIMIT 10
                """
            else:
                query = """
                SELECT DISTINCT w.exercise_name
                FROM workouts w
                WHERE w.user_id = ? AND w.exercise_name LIKE ?
                ORDER BY w.exercise_name
                LIMIT 10
                """
            self.cursor.execute(query, (user_id, f"%{search_term}%"))
            return [row['exercise_name'] for row in self.cursor.fetchall()]
        except Error as e:
            logging.error(f"Ошибка поиска упражнений: {e}")
            return []

def get_db_connection():
    """Простая функция для тестирования подключения к базе данных"""
    try:
        db_type = (DB_TYPE or 'mysql').lower()
        if db_type == 'sqlite':
            # Убедимся, что директория существует
            db_path = SQLITE_PATH
            db_dir = os.path.dirname(db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            conn = sqlite3.connect(db_path)
            conn.close()
            return True
        else:
            connection = mysql.connector.connect(**DB_CONFIG)
            if connection.is_connected():
                connection.close()
                return True
    except Error as e:
        print(f"Ошибка подключения к базе данных: {e}")
        return False
    except Exception as e:
        print(f"Ошибка подключения к базе данных ({db_type}): {e}")
        return False
    return False