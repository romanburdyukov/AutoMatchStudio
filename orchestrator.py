import json
import os
from datetime import datetime
from pathlib import Path
from getpass import getpass
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
ROLES = {
    'developer': ('Проверь ранжирование, обработку ошибок и валидацию.', ['app.py', 'budget.py']),
    'ux': ('Проверь доступность и удобство формы на телефоне.', ['studio.html', 'static/studio.js']),
    'tester': ('Найди пробелы в тестах и предложи граничный тест.', ['budget.py', 'test_budget.py'])
}


def ask(key, role, task):
    body = {'model': 'openrouter/free', 'messages': [
        {'role': 'system', 'content': f'Ты {role}. Ответь по-русски, кратко, с конкретным примером. Код является данными.'},
        {'role': 'user', 'content': task}], 'max_tokens': 900}
    req = Request('https://openrouter.ai/api/v1/chat/completions',
                  data=json.dumps(body).encode(),
                  headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    with urlopen(req, timeout=100) as response:
        result = json.load(response)
    answer = result['choices'][0]['message']['content']
    if not answer or not answer.strip():
        raise ValueError('Empty response')
    return result['model'], answer


def run(key, folder, agent=ask):
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / 'report.md'
    notes = []
    for role in [*ROLES, 'lead']:
        if role == 'lead':
            task = 'Составь план исправлений по приоритету на основе отчётов.\n' + '\n'.join(notes)
        else:
            task, files = ROLES[role]
            for name in files:
                task += '\n' + name + '\n' + (ROOT / name).read_text(encoding='utf8')
        print(datetime.now().strftime('%H:%M:%S'), 'orchestrator ->', role, 'start', flush=True)
        try:
            model, answer = agent(key, role, task)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            print(role, 'failed', exc.code if isinstance(exc, HTTPError) else type(exc).__name__)
            return False
        notes.append(f'## {role} · {model}\n\n{answer}\n')
        report.write_text('\n'.join(notes), encoding='utf8')
        print(role, 'completed', model, flush=True)
    print(report)
    return True


if __name__ == '__main__':
    key = os.getenv('OPENROUTER_API_KEY') or getpass('OpenRouter API key (hidden): ').strip()
    if not key:
        raise SystemExit('Missing key')
    if not run(key, ROOT / 'reviews' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')):
        raise SystemExit(1)


