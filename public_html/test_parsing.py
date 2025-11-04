#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Простой тест парсинга тренировок без подключения к базе данных
"""

import re

def parse_workout_text(text, workout_type="strength"):
    """
    Парсинг текста тренировки
    """
    text_lines = text.strip().split('\n')
    
    if len(text_lines) < 2:
        raise ValueError("Неверный формат! Нужно минимум 2 строки")
    
    # Первая строка - название упражнения
    exercise_name = text_lines[0].strip()
    if not exercise_name:
        raise ValueError("Пустое название упражнения")
    
    # Остальные строки - подходы
    sets_data = []
    
    for line in text_lines[1:]:
        line = line.strip()
        if not line:
            continue
            
        # Парсим строку подхода
        if workout_type == "strength":
            # Для силовых: ищем вес
            patterns = [
                r'(\d+)\s*(?:подход)?\s*(\d+(?:\.\d+)?)\s*(?:кг)?\s*на\s*(\d+)',  # "1 подход 60 кг на 15"
                r'(\d+)\s*(?:подход)?\s*(\d+(?:\.\d+)?)\s*на\s*(\d+)',  # "1 подход 60 на 15"
                r'(\d+)\s*[:\-]\s*(\d+(?:\.\d+)?)\s*(?:кг)?\s*[x×]\s*(\d+)',  # "1: 60кг x 15"
                r'(\d+(?:\.\d+)?)\s*(?:кг)?\s*[x×]\s*(\d+)',  # "60кг x 15" (без номера подхода)
            ]
            
            matched = False
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    groups = match.groups()
                    if len(groups) == 3:
                        set_number, weight, reps = groups
                    else:  # len(groups) == 2, формат без номера подхода
                        weight, reps = groups
                    
                    sets_data.append({
                        'reps': int(reps),
                        'weight': float(weight)
                    })
                    matched = True
                    break
            
            if not matched:
                # Попробуем без веса
                match = re.search(r'(\d+)\s*(?:подход)?\s*на\s*(\d+)', line)
                if match:
                    set_number, reps = match.groups()
                    sets_data.append({
                        'reps': int(reps),
                        'weight': 0.0
                    })
                else:
                    # Попробуем просто число повторений
                    match = re.search(r'(\d+)', line)
                    if match:
                        reps = match.group(1)
                        sets_data.append({
                            'reps': int(reps),
                            'weight': 0.0
                        })
        else:
            # Для кардио и растяжки: без веса
            patterns = [
                r'(\d+)\s*(?:подход)?\s*на\s*(\d+)',  # "1 подход на 15"
                r'(\d+)\s*[:\-]\s*(\d+)',  # "1: 15"
                r'(\d+)',  # просто число
            ]
            
            matched = False
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    groups = match.groups()
                    if len(groups) == 2:
                        set_number, reps = groups
                    else:  # len(groups) == 1
                        reps = groups[0]
                    
                    sets_data.append({
                        'reps': int(reps),
                        'weight': None
                    })
                    matched = True
                    break
    
    if not sets_data:
        raise ValueError("Не найдено ни одного подхода")
    
    return exercise_name, sets_data

def test_parsing():
    """Тестирование парсинга различных форматов"""
    
    test_cases = [
        {
            'name': 'Силовая тренировка - стандартный формат',
            'text': '''Жим лежа
1 подход 60 на 15
2 подход 80 на 12
3 подход 100 на 10''',
            'workout_type': 'strength',
            'expected_sets': 3
        },
        {
            'name': 'Силовая тренировка - формат с "кг"',
            'text': '''Приседания
1 подход 50 кг на 20
2 подход 70 кг на 15
3 подход 90 кг на 12''',
            'workout_type': 'strength',
            'expected_sets': 3
        },
        {
            'name': 'Силовая тренировка - формат "x"',
            'text': '''Становая тяга
60 x 15
80 x 12
100 x 10''',
            'workout_type': 'strength',
            'expected_sets': 3
        },
        {
            'name': 'Силовая тренировка - формат ":"',
            'text': '''Жим стоя
1: 40 кг x 15
2: 50 кг x 12
3: 60 кг x 10''',
            'workout_type': 'strength',
            'expected_sets': 3
        },
        {
            'name': 'Кардио тренировка',
            'text': '''Отжимания
1 подход на 25
2 подход на 20
3 подход на 15''',
            'workout_type': 'cardio',
            'expected_sets': 3
        },
        {
            'name': 'Простые числа',
            'text': '''Планка
60
45
30''',
            'workout_type': 'cardio',
            'expected_sets': 3
        }
    ]
    
    print("🧪 ТЕСТИРОВАНИЕ ПАРСИНГА ТРЕНИРОВОК")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Тест {i}: {test_case['name']}")
        print(f"Входной текст:")
        for line in test_case['text'].split('\n'):
            print(f"  {line}")
        
        try:
            exercise_name, sets_data = parse_workout_text(test_case['text'], test_case['workout_type'])
            
            print(f"✅ Парсинг успешен:")
            print(f"   Упражнение: {exercise_name}")
            print(f"   Подходов найдено: {len(sets_data)}")
            
            for j, set_data in enumerate(sets_data, 1):
                if set_data.get('weight') is not None and set_data['weight'] > 0:
                    print(f"   Подход {j}: {set_data['weight']} кг × {set_data['reps']} раз")
                else:
                    print(f"   Подход {j}: {set_data['reps']} раз")
            
            if len(sets_data) == test_case['expected_sets']:
                print("✅ Количество подходов соответствует ожидаемому")
                passed += 1
            else:
                print(f"❌ Ожидалось {test_case['expected_sets']} подходов, получено {len(sets_data)}")
                failed += 1
                
        except Exception as e:
            print(f"❌ Ошибка парсинга: {e}")
            failed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"✅ Пройдено: {passed}")
    print(f"❌ Провалено: {failed}")
    print(f"📈 Успешность: {passed/(passed+failed)*100:.1f}%")
    
    if failed == 0:
        print("🎉 Все тесты пройдены успешно!")
    else:
        print("⚠️ Некоторые тесты провалены. Требуется доработка.")

if __name__ == "__main__":
    test_parsing()