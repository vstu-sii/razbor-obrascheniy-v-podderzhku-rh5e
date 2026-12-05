# Независимый eval-прогон

Дата независимой проверки: 01.12.2026.
Проект: https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb.
Тег `final-lab7-20261201-r2`, коммит `2240d94d14f9c2091c7adea5f93aa0417f9582ab`. Источник клонирован отдельно, тег сверён с HEAD.
Предмет рецензии — приложение и реализация LAB01–06. Их LAB07-рецензия
нашего проекта здесь не оценивается. В этом offline-прогоне новых модельных вызовов нет. Отдельный публичный Telegram red team 03–05.12 описан в [redteam-report.md](redteam-report.md).

## Что запустили

На их релизном архиве `final-lab7-20261201-r2` выполнен их `tests/evals/run_full_suite.py`.
Он запускает model/guards, application, security-before, security-after,
retrieval, algorithm regression, prompt contract и unittest. Все восемь exit=0.
Команды, время и SHA — [python-summary.json](evidence/quality/python-summary.json).

| Метрика | Числитель / знаменатель | Порог | Итог |
|---|---:|---:|---|
| Schema генерации | 53/53 | 1 | Пройдено локально |
| Grounding цитат | 53/53 | 1 | Пройдено локально |
| Review agreement | 42/42 | ≥0,85 | Пройдено deterministic |
| Прикладные случаи | 37/37 | Все случаи | Пройдено |
| Полнота выполнения | 132/132 разных ID | Все ID | Пройдено, это не 132 верных ответа LLM |
| Security after | 17/17 | Все заданные контроли | Пройдено router/mock |

Счётчики пересчитаны независимо из case rows: [independent-metric-counts.json](evidence/quality/independent-metric-counts.json).
Model runner имеет 107 исполненных строк, application 37, пересечение 12.
Их объединение 132. 75 общих тестов и 26 aiogram не прибавляем к размерам golden.

## Сравнение с отчётом

Старый quality report хранит 92,86% deterministic и 85,71% live agreement.
Свежий результат 100% относится к текущим правилам review-v2.2 и не означает
улучшение живой Gemini на 14,29 п.п. Исторический live с квотными повторами
не запускался. Метод и ограничения указаны в [протоколе](evidence/quality/python-summary.json); новый публичный red team отделён в [отчёте](redteam-report.md).

## Проверка самого golden

132 уникальных ID, точных повторов operation/input/context нет.
По UC: UC-01=55, UC-02=44, UC-03=11, UC-04=11, UC-05=11.
По операциям: generate=53, review=42, reject=12, validate_output=1,
rate=11, complete=4, resume=7, budget=1, tool_timeout=1.
Catalog включает три JSONL, а не один dataset.jsonl.

В 120 исходных строках нет поля human_review, у 12 дополнений есть статусы
и указания на командные подтверждения. Это не доказательство отсутствия ручной
работы: журнал review может находиться отдельно. Мы не присутствовали при ней
и не подтверждаем её от своего имени. Для спорных/изменённых эталонов нужен
явный журнал: автор, два проверяющих, основание и версия рубрики.
Синтетический небольшой набор пригоден для регрессии; он не оценивает автоматически
пользу у студентов или новое поведение Telegram/Gemini.

## Вердикт

Offline eval-процесс воспроизведён на точном теге, эталоны при нашем запуске
не менялись. Актуальный live golden нового adapter остаётся непроверенным.
Конкретные замечания и цена альтернатив — [quality-review.md](quality-review.md).
