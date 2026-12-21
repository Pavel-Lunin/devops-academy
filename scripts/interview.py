#!/usr/bin/env python3
"""Показать один вопрос или проверки, привязанные к учебному событию."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
QID = r'Q-[AB]-M\d{2}-S\d{2}-\d{2}'
LEVELS = {'J0', 'J1', 'M'}
EVENT = re.compile(r'[A-Z][A-Z0-9.-]*')
REGISTER_HEADER = [
    'ID', 'Трек', 'Урок-источник', 'Навык / пробел', 'Причина',
    'Целевое событие', 'Формат', 'Критерий успешного закрепления',
    'Статус', 'Фактический результат', 'Мин',
]
STATUSES = {'Ожидает', 'Завершено', 'Перенесено'}


class InvalidData(ValueError):
    pass


def fields(text):
    values = {}
    for key, value in re.findall(r'^- ([^:\n]+): (.+)$', text, re.M):
        if key in values:
            raise InvalidData(f'Поле повторяется: {key}')
        values[key] = value.strip()
    return values


def require(values, names):
    missing = [name for name in names if not values.get(name) or '{{' in values[name]]
    if missing:
        raise InvalidData('Не заполнены поля: ' + ', '.join(missing))


def read_inside(path, directory):
    if path.is_symlink() or not path.resolve().is_relative_to(directory.resolve()):
        raise InvalidData('Файл выходит за разрешённый каталог')
    return path.read_text(encoding='utf-8')


@dataclass(frozen=True)
class Question:
    qid: str
    level: str
    minutes: int
    prompt: str
    metadata: dict


def read_question(path, directory):
    text = read_inside(path, directory)
    meta = fields(text)
    require(meta, ['ID', 'Статус', 'Назначение', 'Модуль', 'Раздел', 'Уроки', 'Уровень', 'Тип', 'Проверяет', 'Лаборатория', 'Минуты', 'Происхождение', 'Источник'])
    qid = meta['ID']
    if not re.fullmatch(QID, qid) or path.stem != qid:
        raise InvalidData('ID вопроса не совпадает с именем файла')
    if meta['Модуль'] != qid[2:7] or meta['Раздел'] != qid[2:11]:
        raise InvalidData('Модуль/раздел не совпадает с Q-ID')
    if meta['Уровень'] not in LEVELS or meta['Тип'] not in {'definition', 'mechanism', 'troubleshooting', 'tradeoff'}:
        raise InvalidData('Неизвестный уровень или тип вопроса')
    if meta['Статус'] not in {'черновик', 'проверено', 'готово'}:
        raise InvalidData('Неизвестный статус карточки')
    if not re.search(re.escape(meta['Раздел']) + r'-L\d{2}', meta['Уроки']):
        raise InvalidData('Не указан конкретный урок раздела')
    try:
        minutes = int(meta['Минуты'])
    except ValueError as exc:
        raise InvalidData('Минуты должны быть целым числом') from exc
    if not 1 <= minutes <= 15:
        raise InvalidData('Карточка должна занимать 1–15 минут')
    match = re.search(r'^## Вопрос\s*\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    prompt = match.group(1).strip() if match else ''
    if not prompt or any(marker in text for marker in ['## Тезисы хорошего ответа', '## Распространённые ошибки', '## Оценка 0–3']):
        raise InvalidData('Нет вопроса либо в карточку попали критерии ответа')
    return Question(qid, meta['Уровень'], minutes, prompt, meta)


def load_questions(root):
    directory = root / 'interviews/questions'
    questions = {}
    for path in sorted(directory.rglob('Q-*.md')):
        question = read_question(path, directory)
        if question.qid in questions:
            raise InvalidData('Дублируется рабочая карточка: ' + question.qid)
        questions[question.qid] = question
    return questions


def show(root, qid, include_m=False):
    if not re.fullmatch(QID, qid):
        raise InvalidData('Некорректный Q-ID')
    directory = root / 'interviews/questions'
    paths = list(directory.rglob(qid + '.md'))
    if len(paths) != 1:
        raise InvalidData('Нужна одна полная карточка; строка планового INT-банка её не заменяет')
    question = read_question(paths[0], directory)
    if question.level == 'M' and not include_m:
        raise InvalidData('M — дополнительное расширение: нужен явный --include-m')
    return f'{question.qid} [{question.level}; {question.metadata["Назначение"]}; {question.metadata["Статус"]}]\n\n{question.prompt}\n\nМентор ждёт фактического ответа; результат и даты не создаются.'


@dataclass(frozen=True)
class ReviewTask:
    task_id: str
    track: str
    source: str
    skill: str
    reason: str
    event: str
    format: str
    criterion: str
    status: str
    result: str
    minutes: int


def review_register(root):
    directory = root / 'interviews'
    path = directory / 'review-schedule.md'
    text = read_inside(path, directory)
    tasks, ids, in_register = [], set(), False
    for line in text.splitlines():
        if not line.startswith('|'):
            if in_register:
                break
            continue
        row = [cell.strip() for cell in line.strip('|').split('|')]
        if row == REGISTER_HEADER:
            if in_register:
                raise InvalidData('Заголовок реестра повторяется')
            in_register = True
            continue
        if not in_register or all(re.fullmatch(r'[:\- ]+', cell) for cell in row):
            continue
        if len(row) != len(REGISTER_HEADER):
            raise InvalidData('Строка реестра должна содержать 11 полей')
        (task_id, track, source, skill, reason, event, task_format,
         criterion, status, result, raw_minutes) = row
        if not re.fullmatch(r'[A-Z][A-Z0-9-]*', task_id) or task_id in ids:
            raise InvalidData('Некорректный или повторяющийся ID закрепления')
        ids.add(task_id)
        if not EVENT.fullmatch(event):
            raise InvalidData('Целевое событие должно быть одним точным идентификатором')
        if status not in STATUSES:
            raise InvalidData('Неизвестный статус закрепления')
        if status == 'Завершено' and result in {'', '—', '-'}:
            raise InvalidData('Для завершённого закрепления нужен фактический результат')
        if status != 'Завершено' and result not in {'', '—', '-'}:
            raise InvalidData('Результат нельзя указывать до выполнения закрепления')
        if any(value in {'', '—', '-'} for value in [track, source, skill, reason, task_format, criterion]):
            raise InvalidData('Не заполнены обязательные поля закрепления')
        try:
            minutes = int(raw_minutes)
        except ValueError as exc:
            raise InvalidData('Бюджет задачи должен быть целым числом минут') from exc
        if not 1 <= minutes <= 15:
            raise InvalidData('Одно закрепление должно укладываться в 1–15 минут')
        tasks.append(ReviewTask(task_id, track, source, skill, reason, event,
                                task_format, criterion, status, result, minutes))
    if not in_register:
        raise InvalidData('Не найден заголовок реестра закрепления')
    return tasks


def review(root, event, minutes=15):
    if not EVENT.fullmatch(event):
        raise InvalidData('Событие должно быть точным идентификатором, например NET-13')
    if not 1 <= minutes <= 60:
        raise InvalidData('Бюджет: 1–60 минут')
    candidates = [task for task in review_register(root)
                  if task.event == event and task.status == 'Ожидает']
    chosen, used = [], 0
    for task in candidates:
        if used + task.minutes <= minutes:
            chosen.append(task)
            used += task.minutes
    return chosen, used, len(candidates) - len(chosen)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    display = sub.add_parser('show', help='показать ровно одну карточку без ключа')
    display.add_argument('qid')
    display.add_argument('--include-m', action='store_true')
    queue = sub.add_parser('review', help='показать ожидающие проверки учебного события; ничего не записывать')
    queue.add_argument('--event', required=True, help='точный ID события, например NET-13')
    queue.add_argument('--minutes', type=int, default=15, help='лимит в текущем блоке; по умолчанию 15 минут')
    args = parser.parse_args(argv)
    try:
        if args.command == 'show':
            print(show(ROOT, args.qid, args.include_m))
        else:
            chosen, used, deferred = review(ROOT, args.event, args.minutes)
            if not chosen:
                print('Для события нет ожидающих задач, помещающихся в заданный бюджет.')
            for item in chosen:
                print(f'{item.task_id} | {item.track} | источник {item.source} | {item.minutes} мин')
                print(f'Навык: {item.skill}\nФормат: {item.format}\nКритерий: {item.criterion}')
            print(f'Время: {used}/{args.minutes} мин. Ожидает вне бюджета: {deferred}. Изменений и дат нет.')
        return 0
    except (InvalidData, OSError, UnicodeError) as exc:
        print(f'Ошибка данных: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
