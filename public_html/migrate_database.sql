-- Миграция базы данных для поддержки индивидуальных подходов
-- Выполнить этот скрипт для обновления структуры БД

-- 1. Создаем новую таблицу для индивидуальных подходов
CREATE TABLE IF NOT EXISTS workout_sets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    workout_id INT NOT NULL,
    set_number INT NOT NULL,
    reps_count INT NOT NULL,
    weight DECIMAL(5,2) NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE,
    INDEX idx_workout_id (workout_id),
    INDEX idx_set_number (set_number)
);

-- 2. Удаляем старые колонки из таблицы workouts (если они существуют)
-- Сначала проверим, какие колонки есть
-- ALTER TABLE workouts DROP COLUMN IF EXISTS sets_count;
-- ALTER TABLE workouts DROP COLUMN IF EXISTS reps_count;
-- ALTER TABLE workouts DROP COLUMN IF EXISTS weight;

-- 3. Проверяем структуру таблиц
DESCRIBE workouts;
DESCRIBE workout_sets;

-- 4. Показываем количество записей
SELECT COUNT(*) as total_workouts FROM workouts;
SELECT COUNT(*) as total_sets FROM workout_sets;