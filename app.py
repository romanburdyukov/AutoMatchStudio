import os
from getpass import getpass
import sys
import json
from flask import Flask, request, send_from_directory
from orchestrator import ask
from budget import plan

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8192
# Демонстрационные данные. Цены в рублях, расход в литрах на 100 км.
rows = [
    ('Honda Fit GR', 2022, 1450000, 98, 'Передний', 4.9, 'Хэтчбек'),
    ('BMW 320i', 2020, 3150000, 184, 'Задний', 6.7, 'Седан'),
    ('Toyota Camry', 2021, 2680000, 200, 'Передний', 8.3, 'Седан'),
    ('Mazda CX-5', 2021, 2890000, 194, 'Полный', 7.4, 'Кроссовер'),
    ('Toyota Prius', 2019, 1790000, 122, 'Передний', 3.8, 'Лифтбек'),
    ('Suzuki Jimny', 2020, 2250000, 102, 'Полный', 7.5, 'Внедорожник'),
    ('Subaru Forester', 2020, 2550000, 150, 'Полный', 7.2, 'Кроссовер'),
    ('Kia Rio', 2021, 1280000, 123, 'Передний', 6.6, 'Седан'),
    ('Skoda Octavia', 2021, 2050000, 150, 'Передний', 5.8, 'Лифтбек')
]
cars = [dict(id=i, **dict(zip('name year price hp drive fuel body'.split(), row)))
        for i, row in enumerate(rows)]


@app.get('/')
def home():
    return send_from_directory(app.root_path, 'studio.html')


@app.get('/catalog')
def browse():
    return send_from_directory(app.root_path, 'index.html')


@app.get('/cars')
def catalog():
    return dict(cars=cars, online=bool(os.getenv('OPENROUTER_API_KEY')))


def rank(c, query):
    score = 0
    if 'город' in query or 'компакт' in query:
        score += 12 * (c['body'] == 'Хэтчбек')
    if 'сем' in query or 'багаж' in query:
        score += 9 * (c['body'] in ['Кроссовер', 'Лифтбек'])
    if any(w in query for w in ['полны', '4х4', 'снег', 'грунт', 'бездорож']):
        score += 15 * (c['drive'] == 'Полный')
    if 'динами' in query or 'мощ' in query:
        score += c['hp'] / 10
    if 'эконом' in query or 'расход' in query:
        score -= c['fuel'] * 2
    if c['body'].lower() in query or c['name'].lower().split()[0] in query:
        score += 20
    return score - c['price'] / 1000000


@app.post('/recommend')
def recommend():
    data = request.get_json()
    if not isinstance(data, dict) or not isinstance(data.get('ids'), list):
        return {'error': 'Нужен список моделей'}, 400
    query = data.get('query')
    pool = [c for c in cars if c['id'] in data['ids']]
    if not pool or not isinstance(query, str) or not 1 <= len(query.strip()) <= 350:
        return {'error': 'Проверьте запрос и фильтры'}, 400
    best = sorted(pool, key=lambda c: -rank(c, query.lower()))[:3]
    label = 'Локальный подбор'
    key = os.getenv('OPENROUTER_API_KEY')
    if key:
        try:
            model, raw = ask(key, 'автоэксперт',
                'Выбери до трёх авто по запросу. Верни только JSON массив их целых id, '
                'лучший первым. Данные: ' + json.dumps(pool, ensure_ascii=False) +
                ' Запрос: ' + query)
            ids = json.loads(raw.strip().removeprefix('```json').strip('`').strip())
            if not isinstance(ids, list) or not all(type(i) is int for i in ids):
                raise ValueError()
            selected = [c for i in dict.fromkeys(ids) for c in pool if c['id'] == i]
            if not selected:
                raise ValueError()
            best, label = selected[:3], 'OpenRouter · ' + model
        except (ValueError, KeyError, TypeError, IndexError, OSError):
            label += ' · ИИ не ответил корректно'
    return dict(ids=[c['id'] for c in best], mode=label)


@app.post('/plan')
def budget():
    try:
        return plan(request.get_json(), cars)
    except ValueError:
        return {'error': 'Invalid parameters'}, 400


if __name__ == '__main__':
    if '--ai' in sys.argv:
        os.environ['OPENROUTER_API_KEY'] = getpass('OpenRouter key: ').strip()
    if '--browser' in sys.argv:
        import webbrowser
        from threading import Timer
        Timer(1, webbrowser.open, args=['http://127.0.0.1:5052/']).start()
    app.run(port=5052)

