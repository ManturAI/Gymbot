-- Скрипт инициализации базы данных для Telegram бота дневника тренировок
-- Выполните этот скрипт в phpMyAdmin на Beget

-- Создание таблицы пользователей
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(255),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_telegram_id (telegram_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Создание таблицы тренировок
CREATE TABLE IF NOT EXISTS workouts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    exercise_name VARCHAR(255) NOT NULL,
    sets_count INT NOT NULL,
    reps_count INT NOT NULL,
    weight DECIMAL(5,2) NULL,
    notes TEXT NULL,
    workout_date DATE DEFAULT (CURRENT_DATE),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_workout_date (workout_date),
    INDEX idx_exercise_name (exercise_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Вставка тестовых данных (опционально)
-- INSERT INTO users (telegram_id, username, first_name) VALUES (123456789, 'testuser', 'Test User');
-- INSERT INTO workouts (user_id, exercise_name, sets_count, reps_count, weight) VALUES (1, 'Жим лежа', 3, 10, 80.0);

-- Проверка созданных таблиц
SHOW TABLES;
DESCRIBE users;
DESCRIBE workouts;