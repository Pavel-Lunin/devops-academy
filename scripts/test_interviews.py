"""Синтетические проверки карточек и очереди по учебным событиям."""
import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import interview as app


HEADER = '| ID | Трек | Урок-источник | Навык / пробел | Причина | Целевое событие | Формат | Критерий успешного закрепления | Статус | Фактический результат | Мин |'
DIVIDER = '|---|---|---|---|---|---|---|---|---|---|---:|'


class InterviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'interviews/questions/demo').mkdir(parents=True)
        (self.root / 'interviews/answer-keys/demo').mkdir(parents=True)
        self.qid = 'Q-A-M02-S03-01'
        self.question(self.qid)
        self.schedule([])

    def question(self, qid, level='J0', minutes=3):
        path = self.root / f'interviews/questions/demo/{qid}.md'
        path.write_text(f'''# Синтетический вопрос

- ID: {qid}
- Статус: проверено
- Назначение: пример
- Модуль: {qid[2:7]}
- Раздел: {qid[2:11]}
- Уроки: {qid[2:11]}-L01
- Уровень: {level}
- Тип: mechanism
- Проверяет: Синтетический навык
- Лаборатория: нет
- Минуты: {minutes}
- Происхождение: синтетическая fixture
- Источник: синтетическая fixture

## Вопрос

Какое безопасное наблюдение выберешь?

## Условия

Ничего не выполнять.
''', encoding='utf-8')
        (self.root / f'interviews/answer-keys/demo/{qid}.md').write_text(
            'SECRET_KEY_MARKER: не читать до ответа', encoding='utf-8')
        return path

    def row(self, task_id='NET13-01', event='NET-13', status='Ожидает',
            result='—', minutes=3, skill='Синтетический навык'):
        return f'| {task_id} | NET | NET-10 | {skill} | синтетическая причина | {event} | новая задача | объяснить механизм и выбрать проверку | {status} | {result} | {minutes} |'

    def schedule(self, rows):
        path = self.root / 'interviews/review-schedule.md'
        path.write_text('# Синтетическая fixture\n\n' + HEADER + '\n' + DIVIDER + '\n' + '\n'.join(rows) + '\n', encoding='utf-8')

    def test_empty_event_has_no_tasks(self):
        self.assertEqual(app.review(self.root, 'NET-13'), ([], 0, 0))

    def test_exact_event_and_pending_status(self):
        self.schedule([
            self.row('NET13-01', 'NET-13', minutes=4),
            self.row('NET17-01', 'NET-17', minutes=5),
            self.row('NET13-02', 'NET-13', status='Завершено', result='5/5, 2026-12-21'),
        ])
        chosen, used, deferred = app.review(self.root, 'NET-13')
        self.assertEqual([task.task_id for task in chosen], ['NET13-01'])
        self.assertEqual((used, deferred), (4, 0))

    def test_budget_is_bounded_and_later_tasks_can_fit(self):
        self.schedule([
            self.row('NET13-01', minutes=12),
            self.row('NET13-02', minutes=4),
            self.row('NET13-03', minutes=3),
        ])
        chosen, used, deferred = app.review(self.root, 'NET-13', minutes=7)
        self.assertEqual([task.task_id for task in chosen], ['NET13-02', 'NET13-03'])
        self.assertEqual((used, deferred), (7, 1))

    def test_invalid_event_and_budget_rejected(self):
        for event in ['net-13', 'NET 13', '../NET-13', 'today']:
            with self.assertRaises(app.InvalidData):
                app.review(self.root, event)
        for minutes in [0, 61]:
            with self.assertRaises(app.InvalidData):
                app.review(self.root, 'NET-13', minutes)

    def test_malformed_row_rejected(self):
        path = self.root / 'interviews/review-schedule.md'
        path.write_text('# fixture\n\n' + HEADER + '\n| NET13-01 | too few |\n', encoding='utf-8')
        with self.assertRaises(app.InvalidData):
            app.review_register(self.root)

    def test_duplicate_task_id_rejected(self):
        self.schedule([self.row(), self.row()])
        with self.assertRaises(app.InvalidData):
            app.review_register(self.root)

    def test_result_must_match_status(self):
        self.schedule([self.row(status='Завершено')])
        with self.assertRaises(app.InvalidData):
            app.review_register(self.root)
        self.schedule([self.row(result='5/5, 2026-12-21')])
        with self.assertRaises(app.InvalidData):
            app.review_register(self.root)

    def test_show_rejects_middle_without_opt_in(self):
        qid = 'Q-B-M01-S01-01'
        self.question(qid, level='M')
        with self.assertRaises(app.InvalidData):
            app.show(self.root, qid)
        self.assertIn(qid, app.show(self.root, qid, include_m=True))

    def test_show_one_question_reads_no_keys_and_writes_nothing(self):
        other = 'Q-A-M02-S03-02'
        self.question(other)
        before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in self.root.rglob('*') if p.is_file()}
        original = Path.read_text

        def guarded(path, *args, **kwargs):
            if 'answer-keys' in path.parts or path.name == other + '.md':
                raise AssertionError('show прочитал лишний вопрос или ключ')
            return original(path, *args, **kwargs)

        with patch.object(Path, 'read_text', guarded):
            output = app.show(self.root, self.qid)
            app.review(self.root, 'NET-13')
        self.assertNotIn('SECRET_KEY_MARKER', output)
        self.assertNotIn(other, output)
        after = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_cli_event_queue_does_not_create_dates_or_results(self):
        self.schedule([self.row()])
        before = (self.root / 'interviews/review-schedule.md').read_bytes()
        with patch.object(app, 'ROOT', self.root), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(app.main(['review', '--event', 'NET-13']), 0)
        self.assertIn('NET13-01', out.getvalue())
        self.assertIn('Изменений и дат нет', out.getvalue())
        self.assertEqual(before, (self.root / 'interviews/review-schedule.md').read_bytes())
        with patch.object(app, 'ROOT', self.root), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(app.main(['show', '../../answer-keys']), 2)


class RepositoryCardsTests(unittest.TestCase):
    def test_complete_examples_and_separate_keys(self):
        questions = app.load_questions(app.ROOT)
        examples = {qid: question for qid, question in questions.items()
                    if qid.startswith('Q-A-M02-S03-')}
        self.assertEqual(len(examples), 8)
        self.assertEqual(sum(question.minutes for question in examples.values()), 35)
        bank = (app.ROOT / 'interviews/questions/INT-A-M02-S03.md').read_text(encoding='utf-8')
        for qid, question in examples.items():
            self.assertIn(qid, bank)
            key = app.ROOT / f'interviews/answer-keys/networking/{qid}.md'
            content = key.read_text(encoding='utf-8')
            self.assertEqual(app.fields(content)['ID'], qid)
            for heading in ['## Тезисы хорошего ответа', '## Распространённые ошибки', '## Необязательное уточнение', '## Оценка 0–3']:
                self.assertIn(heading, content)
            self.assertGreaterEqual(question.minutes, 1)

    def test_current_event_register_is_well_formed(self):
        tasks = app.review_register(app.ROOT)
        self.assertGreaterEqual(len(tasks), 1)
        self.assertTrue(all(task.status == 'Ожидает' for task in tasks))
        self.assertEqual(len({task.task_id for task in tasks}), len(tasks))


if __name__ == '__main__':
    unittest.main()
