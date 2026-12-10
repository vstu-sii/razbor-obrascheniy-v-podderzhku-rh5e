# Рецензия практик качества

Материал взят из репозитория и приложен к Product PR для проверки общего критерия по четырём ролям.

Дата независимой проверки: 01.12.2026.
Проект: https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb.
Тег `final-lab7-20261201-r2`, коммит `2240d94d14f9c2091c7adea5f93aa0417f9582ab`. Источник клонирован отдельно, тег сверён с HEAD.
Предмет рецензии — приложение и реализация LAB01–06. Их LAB07-рецензия
нашего проекта здесь не оценивается. В этом offline-прогоне новых модельных вызовов нет. Отдельный публичный Telegram red team 03–05.12 описан в [redteam-report.md](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/5249b1742c7c91e279aa92e2c2c0ee6672de470e/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/redteam-report.md).

## Что переняли бы

Единый [tests/evals/dataset_catalog.py](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/tests/evals/dataset_catalog.py) с запретом дубликатов/неизвестных
операций, отдельные model и application runners, проверка покрытия по множеству
ID, удаление старого отчёта перед suite, exit !=0 при недостигнутом пороге.
В [tests/evals/run_release_evals.py](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/tests/evals/run_release_evals.py) тег проверяется на существование,
совпадение с HEAD и чистоту дерева. До/после security — один набор и отдельные
свидетельства. В CI artifacts выгружаются даже при ошибке: это полезно для аудита.

## Блокирующее

Ограничение приватности Web API, указанное в итогах рецензии, блокирует работу с личными материалами в этом контуре. До подтверждения исправления использовать в нём только учебные данные. [Отчёт Quality](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/5249b1742c7c91e279aa92e2c2c0ee6672de470e/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/redteam-report.md).

## Существенные замечания

| ID | Место / пример | Предложение |
|---|---|---|
| Q7-QA-01 | quality-gates.yml запускает deterministic Web suite, aiogram-integration.yml — mocked adapter tests; live Gemini нового adapter не покрыт | Отдельный live golden с явными версиями и ручной рубрикой; не выдавать зелёный offline за качество текущей модели |
| Q7-QA-02 | Известный X-User-ID риск и latest/resume не входят в зелёные 17/17 | Новые HTTP ownership cases A/B/anonymous на все ресурсные endpoints |
| Q7-QA-03 | Архивный final-quality-report содержит несколько исторических итогов рядом; новый review на текущем теге даёт другое значение | В начале отчёта текущие версия/метод/числитель, историю вынести явно, неизмеренное оставить отдельно |
| Q7-QA-04 | Большинство исходных строк без human_review поля; подтверждения дополнений/спорных labels распределены по журналам | Один индекс provenance/review-log без переписывания эталонов под прогноз |

## Мелочи

README/DoD и старые UC не всегда отличают OCR и актуальные ограничения bot.
В glossary/документации полезно различать grounded quote, semantic correctness,
student usefulness и difficulty: у них разные знаменатели и способы проверки.

## DoD и CI

[docs/quality/dod.md](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/docs/quality/dod.md) задаёт критерии артефактов всех ролей.
Заданные числовые пороги найдены и реально выполнены локально. Числа состояния
required checks и branch protection не выведены из зелёного workflow: настройки
GitHub read-only, их обязательность для merge в этой проверке не подтверждена.
Контейнерный up может завершиться до проявления проблемы сервиса без healthcheck:
на нашей Windows глубокий bind привёл к Loki restarting при up=0. Отдельная
проверка ps/logs обнаружила это; короткий checkout устранил проблему окружения.

## Практика на следующий проект и цена

Забрали бы fail-closed dataset catalog и coverage по ID. Добавили бы матрицу
«контур × provider × версия × метрика», чтобы старые отчёты не переносились
на новый adapter. Оценка: 0,5–1 день на структуру и проверку provenance, затем
время на новые HTTP security cases. Live evaluation потребует отдельно
согласованных запросов и людей; независимые метрики нельзя заменить обещанием.

## Итог

Воспроизводимость offline проверок хорошая. Граница между schema/quote и
истинностью ответа требует усиления; приватность legacy Web API блокирует
использование этого контура с личными материалами. Чужие данные и production
не запрашивали. Публичные синтетические Telegram-сценарии выполнены отдельно; [результаты и ограничения](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/5249b1742c7c91e279aa92e2c2c0ee6672de470e/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/redteam-report.md). Полный live golden не заменяется тремя red team сценариями.
