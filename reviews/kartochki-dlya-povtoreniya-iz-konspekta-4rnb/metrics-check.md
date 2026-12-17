# Воспроизведение AI-метрик проекта «Карточки для повторения из конспекта»

Проверен тег [final-lab7-20261201-r2](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/tree/2240d94d14f9c2091c7adea5f93aa0417f9582ab), SHA 2240d94d14f9c2091c7adea5f93aa0417f9582ab. Все пять проверок выполнены из чистой копии в новом окружении Python 3.11.1 на Windows. Для выбранных команд достаточно стандартной библиотеки. Режим deterministic, внешних вызовов модели 0. Время запуска записано в каждом JSON.

| Проверка | Результат | Что посчитано |
|---|---:|---|
| Формат результатов | 95/95 | 53 генерации и 42 оценки ответа с корректными полями |
| Привязка цитаты к источнику | 53/53 | Для генераций цитата проходит проверку страницы |
| Согласие оценки с эталоном | 42/42 | Локальные правила проверки ответа студента |
| Поиск ожидаемой страницы | 10/10 | Страница на первом месте с готовым запросом и с запросом приложения |
| A/B алгоритма | 36/40 → 40/40 | Лексическое сравнение и полные правила на одном наборе |
| Удаление отдельных правил | 42/42 → 40/42 | При отключении словарных замен. Простое пересечение слов даёт 29/42 |
| Построение промптов | 91/91 | Варианты промптов собираются на входных данных |

Модельный скрипт обработал 107 из 132 входов каталога. Это 53 генерации, 42 оценки и 12 проверок входа. У оставшихся 25 записей в отчёте указана причина пропуска. [Модельные результаты](evidence/ai/model.json) · [A/B](evidence/ai/algorithm.json) · [Отключение правил](evidence/ai/ablation.json) · [Промпты](evidence/ai/contract.json).

В [отчёте авторов](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/docs/quality/final-quality-report.md) сохранено 92,86% для более ранней локальной проверки и 36/42 для живой Gemini после повторов. В нашем запуске правил релизного тега получено 42/42. Какую часть разницы дали изменения правил или разметки, этот опыт не определяет. Текущий результат совпал с предыдущей независимой проверкой команды на том же теге.

## Поиск и ответ

В десяти поисковых запросах размечено по одной ожидаемой странице. В дополнительном примере с пятью релевантными страницами поиск вернул 1, 2 и 3. Поэтому 10/10 описывает попадание в ожидаемую страницу, а 3/5 показывает покрытие многостраничного примера. На этапе генерации отдельно проверяются поля карточки и наличие цитаты. Пример принятого ответа, смысл которого расходится с цитатой, разобран в [AI-рецензии](ai-review.md). [Постраничный результат поиска](evidence/ai/retrieval.json).

## Повторение в PowerShell

В чистой копии указанного тега из корня проекта выполнить команды в окружении Python 3.11. При повторении создаётся каталог review-output. Результаты можно сверить по ID примеров, включая варианты verdict у REV-001.

```powershell
$env:MODEL_PROVIDER = 'deterministic'
$env:GEMINI_API_KEY = ''
$env:TRACE_FILE = 'review-output/traces.jsonl'
python tests/evals/run_evals.py --min-schema 1 --min-grounding 1 --min-review 0.85 --output review-output/model.json
python -m ml.experiments.run_retrieval_eval --min-hit-at-1 1 --min-recall-at-3 1 --output review-output/retrieval.json
python -m ml.experiments.run_ab --mode algorithm --dataset docs/quality/golden-dataset/dataset.jsonl --output review-output/algorithm.json
python -m ml.experiments.run_ab --mode contract --dataset docs/quality/golden-dataset/dataset.jsonl --output review-output/contract.json
python -m ml.experiments.run_ablation --output review-output/ablation.json
```
