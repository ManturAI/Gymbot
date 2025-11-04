-- Исправление структуры базы данных для Telegram бота дневника тренировок
-- Выполните этот скрипт в phpMyAdmin на Beget

-- Удаление неправильной таблицы (если существует)
DROP TABLE IF EXISTS workout_entries;

-- Создание правильной таблицы тренировок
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

-- Проверка, что таблица users существует (если нет - создаем)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(255),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_telegram_id (telegram_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Вставка тестовых данных для проверки
INSERT IGNORE INTO users (telegram_id, username, first_name) VALUES (123456789, 'testuser', 'Test User');

-- Получаем ID тестового пользователя и добавляем тестовую тренировку
SET @test_user_id = (SELECT id FROM users WHERE telegram_id = 123456789 LIMIT 1);
INSERT INTO workouts (user_id, exercise_name, sets_count, reps_count, weight, notes) 
VALUES (@test_user_id, 'Жим лежа', 3, 10, 80.0, 'Тестовая тренировка');

-- Проверка созданных таблиц и данных
SHOW TABLES;
DESCRIBE users;
DESCRIBE workouts;

-- Проверка данных
SELECT 'Пользователи:' as info;
SELECT * FROM users;

SELECT 'Тренировки:' as info;
SELECT w.*, u.username, u.first_name 
FROM workouts w 
JOIN users u ON w.user_id = u.id;