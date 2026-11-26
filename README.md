# SciAudit — проверка научных утверждений

В проекте сравниваются однопроходная LLM и агент с поиском BM25 и отдельной перепроверкой. В корпусе две статьи, 12 утверждений и 16 вариантов. Отчёт находится в reports/report.md, описание вклада — в reports/contributions.md.

## Запуск

Выполните из корня проекта с Python 3.10+.

```bash
python -m pip install -r requirements.txt
python run.py --method baseline --input data/submission/inputs.jsonl --output outputs/llm_raw.jsonl
python run.py --method agent --input data/submission/inputs.jsonl --output outputs/agent_raw.jsonl
python run.py --method agent --input data/robustness/inputs.jsonl --output outputs/robustness.jsonl
python scripts/check_submission.py --data-dir data/submission --model-only
python scripts/score.py --gold data/submission/final_annotations.jsonl --pred outputs/agent_raw.jsonl
python scripts/experiment_summary.py
```

CLI заново вычисляет поиск, сверяет SHA-256 запроса с сохранённым ответом субагента и проверяет схему и ссылки на блоки. Для нового прогона задайте отдельный каталог через `--logs`. При отсутствии ответа CLI сохраняет все ожидающие запросы и возвращает код 2. Передайте каждый запрос из `requests/<stage>/` субагенту Codex. Сохраните его ответ в `responses/<stage>/<instance_id>.json` в объекте с полями `request_sha256` и `prediction` и повторите команду. Для агента этот цикл выполняется сначала на стадии verify, затем на check. Старый ответ на изменённый запрос вызывает ошибку. Новые вызовы субагентов запускаются из сессии Codex, сохранённые результаты воспроизводятся автономно.

## Файлы

- data/papers — полные тексты с номерами страниц и стабильными ID блоков. Версии, ссылки и контрольные суммы хранятся в data/submission/paper_sources.jsonl.
- data/submission — утверждения, опорная разметка и исходные ответы. data/robustness — варианты и их связь с исходными случаями.
- logs/requests, logs/responses и logs/traces — запросы, ответы и промежуточные решения.
- Проверка check_submission.py без флага --model-only требует независимую человеческую рецензию. Эталон этого эксперимента имеет статус draft.

Корпус и варианты форматирования можно пересоздать из приложенных PDF.

```bash
python scripts/prepare_papers.py --tk "2610.10495v1 (1).pdf" --zc "2610.42040v1.pdf"
```

Проверка воспроизводимости выполняется командой `python -m unittest discover -s tests -v`. Временный каталог сначала содержит только сохранённые ответы субагентов. Тест заново получает все запросы, прогнозы и трассы и сравнивает их с переданными результатами.

Индивидуальная работа Codex с разбором шести собственных решений, технического компонента, слепой модельной рецензии и письменной защиты находится в reports/individual.md. Файл reports/model_reviews.jsonl содержит модельные решения второго чтения для всех 12 утверждений.
