<?php
/**
 * Веб-интерфейс для миграции базы данных
 * Откройте этот файл в браузере для выполнения миграции
 */

// Загружаем переменные окружения
if (file_exists('.env')) {
    $lines = file('.env', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
    foreach ($lines as $line) {
        if (strpos($line, '=') !== false && strpos($line, '#') !== 0) {
            list($key, $value) = explode('=', $line, 2);
            $_ENV[trim($key)] = trim($value);
        }
    }
}

// Параметры подключения к БД
$host = $_ENV['DB_HOST'] ?? 'localhost';
$port = $_ENV['DB_PORT'] ?? 3306;
$username = $_ENV['DB_USER'] ?? '';
$password = $_ENV['DB_PASSWORD'] ?? '';
$database = $_ENV['DB_NAME'] ?? '';

?>
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Миграция базы данных</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .success { color: green; }
        .error { color: red; }
        .info { color: blue; }
        .log { background: #f5f5f5; padding: 10px; border-radius: 5px; margin: 10px 0; }
        button { background: #007cba; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #005a87; }
    </style>
</head>
<body>
    <h1>🚀 Миграция базы данных GYM DIARY</h1>
    
    <?php if (isset($_POST['migrate'])): ?>
        <div class="log">
            <?php
            echo "<p class='info'>🔄 Начинаем миграцию...</p>";
            
            try {
                // Подключение к базе данных
                $dsn = "mysql:host=$host;port=$port;dbname=$database;charset=utf8mb4";
                $pdo = new PDO($dsn, $username, $password, [
                    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                ]);
                
                echo "<p class='success'>✅ Подключение к базе данных установлено</p>";
                
                // Проверяем текущую структуру
                echo "<p class='info'>📋 Проверка текущей структуры таблицы workouts:</p>";
                $stmt = $pdo->query("DESCRIBE workouts");
                $columns = $stmt->fetchAll();
                foreach ($columns as $column) {
                    echo "<p>&nbsp;&nbsp;- {$column['Field']}: {$column['Type']}</p>";
                }
                
                // Создаем таблицу workout_sets
                echo "<p class='info'>🔧 Создание таблицы workout_sets...</p>";
                $createSetsTable = "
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
                )";
                
                $pdo->exec($createSetsTable);
                echo "<p class='success'>✅ Таблица workout_sets создана!</p>";
                
                // Проверяем и удаляем старые колонки
                echo "<p class='info'>🔍 Проверка и удаление старых колонок...</p>";
                
                $oldColumns = ['sets_count', 'reps_count', 'weight'];
                foreach ($oldColumns as $column) {
                    try {
                        $stmt = $pdo->query("SHOW COLUMNS FROM workouts LIKE '$column'");
                        if ($stmt->rowCount() > 0) {
                            $pdo->exec("ALTER TABLE workouts DROP COLUMN $column");
                            echo "<p class='success'>&nbsp;&nbsp;✅ Колонка $column удалена</p>";
                        } else {
                            echo "<p class='info'>&nbsp;&nbsp;ℹ️ Колонка $column уже отсутствует</p>";
                        }
                    } catch (Exception $e) {
                        echo "<p class='info'>&nbsp;&nbsp;ℹ️ Колонка $column уже отсутствует</p>";
                    }
                }
                
                // Проверяем финальную структуру
                echo "<p class='info'>📋 Финальная структура таблицы workouts:</p>";
                $stmt = $pdo->query("DESCRIBE workouts");
                $columns = $stmt->fetchAll();
                foreach ($columns as $column) {
                    echo "<p>&nbsp;&nbsp;- {$column['Field']}: {$column['Type']}</p>";
                }
                
                echo "<p class='info'>📋 Структура таблицы workout_sets:</p>";
                $stmt = $pdo->query("DESCRIBE workout_sets");
                $columns = $stmt->fetchAll();
                foreach ($columns as $column) {
                    echo "<p>&nbsp;&nbsp;- {$column['Field']}: {$column['Type']}</p>";
                }
                
                // Статистика
                echo "<p class='info'>📊 Статистика:</p>";
                $stmt = $pdo->query("SELECT COUNT(*) as count FROM workouts");
                $workoutsCount = $stmt->fetch()['count'];
                echo "<p>&nbsp;&nbsp;- Всего тренировок: $workoutsCount</p>";
                
                $stmt = $pdo->query("SELECT COUNT(*) as count FROM workout_sets");
                $setsCount = $stmt->fetch()['count'];
                echo "<p>&nbsp;&nbsp;- Всего подходов: $setsCount</p>";
                
                echo "<p class='success'>🎉 Миграция базы данных завершена успешно!</p>";
                echo "<p class='info'>🔄 Теперь можно перезапустить бота для применения изменений</p>";
                
            } catch (Exception $e) {
                echo "<p class='error'>❌ Ошибка: " . htmlspecialchars($e->getMessage()) . "</p>";
            }
            ?>
        </div>
    <?php else: ?>
        <p>Этот скрипт обновит структуру базы данных для поддержки индивидуальных подходов.</p>
        <p><strong>Что будет сделано:</strong></p>
        <ul>
            <li>Создана таблица <code>workout_sets</code> для хранения индивидуальных подходов</li>
            <li>Удалены старые колонки <code>sets_count</code>, <code>reps_count</code>, <code>weight</code> из таблицы <code>workouts</code></li>
            <li>Проверена целостность структуры базы данных</li>
        </ul>
        
        <form method="post">
            <button type="submit" name="migrate">🚀 Выполнить миграцию</button>
        </form>
    <?php endif; ?>
    
    <hr>
    <p><small>Параметры подключения: <?= htmlspecialchars($host) ?>:<?= $port ?> / <?= htmlspecialchars($database) ?></small></p>
</body>
</html>