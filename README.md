# Разбор обращений в поддержку, LAB04 Delivery

## LAB07 Delivery

Рецензия проекта «Карточки для повторения из конспекта».

- [Протокол запуска](reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/deploy-check.md)
- [Рецензия инфраструктуры](reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/infra-review.md)
- [PR с правками README](reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/readme-pr.md)
- [Финальный тег и восстановление архива](docs/final-release.md)

Прототип автоматически разбирает создание обращения и новое сообщение клиента.
Оператор видит очередь и готовую карточку, проверяет источники и отдельно сохраняет
решение. Отправка сообщений и изменение внешнего helpdesk не реализованы.

## Запуск

Из корня этой папки: `docker compose up -d --build --wait`.
Для повторного запуска достаточно `docker compose up -d`.
Создавать `.env` не требуется: PostgreSQL-пароль и три отдельных кода доступа
генерируются локально и сохраняются. Открыть http://127.0.0.1:8000/.
Код оператора получить локально командой:

```sh
docker compose exec -T app python -c "from backend.bootstrap import configure_database,operator_token; configure_database(); print(operator_token('/data'))"
```

Код вводится только в поле интерфейса. Не отправлять его в публичные PR/скриншоты.
Сервисы: `app`, `worker`, `ai`, `ingress`, `db`; `credentials` завершается успешно
после создания пароля. `docker compose ps` показывает состояние сервисов.
База и модельные сервисы не публикуют порты наружу. Ingress: localhost:8001/events.

В учебном источнике создать обращение, затем сохранить новое сообщение под тем же
номером. Оба действия создают события. Отдельной кнопки запуска AI нет.
«Показать сохранённые» выводит актуальные состояния, историю карточек и трассы.
Устаревшую карточку можно прочитать, но решение по ней блокируется с HTTP 409.
Если автоматический разбор не удался, виден статус ручной проверки.

## Архитектура и данные

[Реализация архитектуры LAB02](docs/architecture/lab03-runtime.md),
[миграции](migrations/003_event_queue.sql), [инструкция размещения](docs/deploy.md),
[отчёт разработки](docs/agent-workflow.md).
PostgreSQL содержит события, снимки, задания, попытки, карточки, review и трассы.
Повторная доставка не расходует новую попытку. Есть одна активная и одна ожидающая
версия тикета. Более новая ожидающая версия заменяет предыдущую.

Учебные настройки: MAX_RUNNING=2, MAX_PENDING=100, MODEL_REQUESTS_PER_MINUTE=20,
TOKEN_BUDGET=1000000. Это конечные ограничения, не измеренная пропускная способность.
Deadline 55 секунд от постановки, максимум два вызова суммарно на задачу, lease
30 секунд, один вызов не дольше 25 секунд. Неизвестный расход остаётся зарезервирован.
Бюджет не сбрасывается после рестарта и автоматически не пополняется.

## Проверки

`python -m pip install -r requirements.txt`

`python -m unittest discover -s tests -p "test_*.py" -v`

`npm ci && npm run test:ui` запускает браузерные проверки при заданных AUDIT_URL
и DEMO_OPERATOR_TOKEN для синтетической локальной среды. Для Linux установить
браузер Playwright и задать PLAYWRIGHT_CHANNEL=chromium.
SQLite используется изолированными тестами и как опциональный локальный режим.
Общий Compose и публичный Render используют PostgreSQL.

## Публичный адрес и границы готовности

https://siiski-volchkova-shared-repository-ic7x.onrender.com/

Health: https://siiski-volchkova-shared-repository-ic7x.onrender.com/health

Проверено 26.10.2026: UI и /health отвечают 200, health содержит status=ok,
architecture=event-queue-v1, baseline_mode=extractive. Новый событийный UI загружается.
Без Bearer /api/tickets и /api/proposals возвращают ожидаемый 401.
27.10.2026 GitHub CI автоматически выпустил LAB04 на Render из main,
revision=600c194a2abacfec44cc0fc2ed65967973a21c5e. Авторизованный синтетический
прогон создания карточки и решения прошёл. Откат на совместимую 5a20500 и
возврат сохранили ту же карточку, решение и доступ. Подтверждение:
[deployment-lab04.json](docs/deployment-lab04.json).

Мониторинг оставлен в локальном Docker по выбору участника: запуск
`docker compose -p lab04-staging -f compose.yml -f compose.staging.yml up -d --build --wait`.
Grafana: http://127.0.0.1:18301/d/lab04-triage, вход admin с паролем из volume.
Порядок получения пароля, метрики/логи/трассы/alert и отличия от Render:
[environments.md](docs/environments.md). При выключенном компьютере/контейнерах
локальный дашборд не работает. Постоянный внешний Grafana-сервис не создавался.

Режим по умолчанию extractive не является LLM. Качество ответов ограничено:
оператор обязан проверять применимость. LLM и Langfuse настраиваются существующими
переменными, ключи не входят в исходники; живые вызовы в этой работе не выполнялись.
Исторические evals других ролей не объявляются оценкой нового событийного runtime.

## Материалы из main

### Разбор обращений в поддержку, LAB03 Delivery

Прототип автоматически разбирает создание обращения и новое сообщение клиента.
Оператор видит очередь и готовую карточку, проверяет источники и отдельно сохраняет
решение. Отправка сообщений и изменение внешнего helpdesk не реализованы.

## Запуск

Из корня этой папки: `docker compose up -d --build --wait`.
Для повторного запуска достаточно `docker compose up -d`.
Создавать `.env` не требуется: PostgreSQL-пароль и три отдельных кода доступа
генерируются локально и сохраняются. Открыть http://127.0.0.1:8000/.
Код оператора получить локально командой:

```sh
docker compose exec -T app python -c "from backend.bootstrap import configure_database,operator_token; configure_database(); print(operator_token('/data'))"
```

Код вводится только в поле интерфейса. Не отправлять его в публичные PR/скриншоты.
Сервисы: `app`, `worker`, `ai`, `ingress`, `db`; `credentials` завершается успешно
после создания пароля. `docker compose ps` показывает состояние сервисов.
База и модельные сервисы не публикуют порты наружу. Ingress: localhost:8001/events.

В учебном источнике создать обращение, затем сохранить новое сообщение под тем же
номером. Оба действия создают события. Отдельной кнопки запуска AI нет.
«Показать сохранённые» выводит актуальные состояния, историю карточек и трассы.
Устаревшую карточку можно прочитать, но решение по ней блокируется с HTTP 409.
Если автоматический разбор не удался, виден статус ручной проверки.

## Архитектура и данные

[Реализация архитектуры LAB02](docs/architecture/lab03-runtime.md),
[миграции](migrations/003_event_queue.sql), [инструкция размещения](docs/deploy.md),
[отчёт разработки](docs/agent-workflow.md).
PostgreSQL содержит события, снимки, задания, попытки, карточки, review и трассы.
Повторная доставка не расходует новую попытку. Есть одна активная и одна ожидающая
версия тикета. Более новая ожидающая версия заменяет предыдущую.

Учебные настройки: MAX_RUNNING=2, MAX_PENDING=100, MODEL_REQUESTS_PER_MINUTE=20,
TOKEN_BUDGET=1000000. Это конечные ограничения, не измеренная пропускная способность.
Deadline 55 секунд от постановки, максимум два вызова суммарно на задачу, lease
30 секунд, один вызов не дольше 25 секунд. Неизвестный расход остаётся зарезервирован.
Бюджет не сбрасывается после рестарта и автоматически не пополняется.

## Проверки

`python -m pip install -r requirements.txt`

`python -m unittest discover -s tests -p "test_*.py" -v`

`npm ci && npm run test:ui` запускает браузерные проверки при заданных AUDIT_URL
и DEMO_OPERATOR_TOKEN для синтетической локальной среды. Для Linux установить
браузер Playwright и задать PLAYWRIGHT_CHANNEL=chromium.
SQLite используется изолированными тестами и как опциональный локальный режим.
Общий Compose и публичный Render используют PostgreSQL.

## Публичный адрес и границы готовности

https://siiski-volchkova-shared-repository-ic7x.onrender.com/

Health: https://siiski-volchkova-shared-repository-ic7x.onrender.com/health

Проверено 26.10.2026: UI и /health отвечают 200, health содержит status=ok,
architecture=event-queue-v1, baseline_mode=extractive. Новый событийный UI загружается.
Без Bearer /api/tickets и /api/proposals возвращают ожидаемый 401.
Авторизованный публичный прогон создания/сохранения review и проверка после
рестарта ещё не выполнены. Фактический commit из панели Render не прочитан.
Результат проверки: docs/deployment-check.json. Старый адрес без -ic7x относится
к прежнему сервису и не используется как доказательство новой версии.

Режим по умолчанию extractive не является LLM. Качество ответов ограничено:
оператор обязан проверять применимость. LLM и Langfuse настраиваются существующими
переменными, ключи не входят в исходники; живые вызовы в этой работе не выполнялись.
Исторические evals других ролей не объявляются оценкой нового событийного runtime.

## Материалы предыдущих лабораторных

### LAB02 / Delivery — событийная архитектура

Обновлено 25.10.2026 под Product: создание обращения и новое сообщение клиента
автоматически ставят разбор в очередь; оператор просматривает и подтверждает.

- [C4, ERD и инструкция](docs/architecture/README.md)
- [ADR очереди](docs/adr/ADR-003-event-analysis.md)
- [UI: исходник](frontend/prototype/index.html), [актуальный скриншот](frontend/prototype/screen-events.png)
- [Базовая SQL-схема](database/schema.sql), [очередь и версии](database/002_event_queue.sql)
- [Compose](compose.dev.yml), [параметры](.env.example), [aact](aact.config.ts)

## Запуск

```sh
docker compose -f compose.dev.yml up --build -d --wait
```

UI http://localhost:18086, backend health http://localhost:18085/health.
Это десять health-заглушек LAB02, не runtime LAB03. Начальные SQL выполняются
на пустом volume. Старые volumes автоматически не обновляются; не удаляйте
данные, для обновления нужна отдельная проверенная миграция.

В UI кнопки событий моделируют внешний источник. «Открыть карточку» не запускает
AI. Первая кнопка завершения переводит queued→running, вторая running→ready.
Новое сообщение делает старую карточку устаревшей. Повтор доставки и заметка
не создают разбор. Подтверждение устаревшей версии блокируется.
Симуляция в памяти страницы; реальные webhook, worker и квоты не реализованы.

## Проверки

```sh
npm ci --ignore-scripts
npm run architecture:check
```

Установленный Edge используется для `npm run ui:test` при работающем Compose.
SQL regression:

```powershell
Get-Content tests/database.sql -Raw | docker compose -f compose.dev.yml exec -T db psql -U triage -d triage -v ON_ERROR_STOP=1
```

Проверены aact (четыре правила, 0 нарушений), рендер четырёх диаграмм,
10 healthy сервисов, SQL и browser-симуляция событий. Это не доказательство
реальной доставки/квот/lease или готовой модели. AI-контракт и Quality coverage
остаются зависимостями командного review. Физическое разделение Knowledge DB
ещё требует миграции; пока базовая knowledge_article находится в Triage DB.

Старые скриншоты screen*.png, кроме screen-events.png, относятся к предыдущему
ручному прототипу. Актуальная демонстрация — screen-events.png. Старый lab2 docker/
сохранён как история, запускать следует корневой compose.dev.yml.
LAB03-ветка не менялась. PR и merge при этом обновлении не создаются.

## Материалы LAB01

Помощник оператору первой линии русскоязычного B2B SaaS. В этой версии работает
каркас FastAPI с безопасной заглушкой: модель и поиск по БЗ не подключены,
ответ клиенту автоматически не отправляется. Заглушка возвращает
`status=not_analyzed`, `mode=escalate`, `urgency=unassessed`,
`needs_human_review=true`, пустые источники и `draft_reply=null`.

## Запуск из корня репозитория

Требуется Docker Compose. Создание `.env` необязательно: в Compose есть
безопасные значения по умолчанию.

```powershell
docker compose -f compose.lab01.yml up --build
```

После запуска ожидаются `GET http://localhost:8000/`,
`GET http://localhost:8000/health` и `POST http://localhost:8000/triage`.

```powershell
Invoke-RestMethod -Method Post -Uri 'http://localhost:8000/triage' -ContentType 'application/json' -Body '{"message":"Не могу войти"}'
```

## Реализация — Delivery

- `app/main.py` — HTTP API и явная передача обращения оператору.
- `tests/test_api.py` — проверки hello-world, health и безопасного ответа заглушки.
- `Dockerfile`, `requirements.txt`, `compose.lab01.yml`, `.env.example` — сборка и окружение.
- `.github/workflows/ci.yml` — lint, формат, pytest, проверка зависимостей и Docker build на PR; результат CI нужно смотреть на текущем коммите.
- [docs/deploy.md](docs/deploy.md) — условия проверки публичной версии.
- [data/sample/golden.jsonl](data/sample/golden.jsonl) — 10 синтетических черновиков Quality & Safety. Это примеры формата, а не утверждённый набор для измерения качества.

## Публичный адрес и ограничения

Исторический адрес: https://lab1-sii-zxc.masikpupuna.chatgpt.site.
Его доступность и соответствие текущему коду не подтверждены.
Публичный deploy и полный запуск Compose должны быть проверены отдельно.
Каркас не определяет категорию, не оценивает срочность, не создаёт ответ
по БЗ и не выполняет действий в аккаунте клиента.

## Качество и безопасность — Quality & Safety

- [Критерии успеха](docs/quality/success-criteria.md): метрики, предложенные пороги и правила измерения.
- [План golden dataset](docs/quality/golden-dataset-plan.md): источники, покрытие, независимая разметка и разделение набора.
- [Черновик DoD](docs/quality/dod-draft.md): условия готовности артефактов команды.
- [Первые 10 примеров](data/sample/golden.jsonl): существующий файл с синтетическими черновиками; набором владеет Quality & Safety.

Примеры ожидают независимой проверки; качество модели на них не измерялось.
Условия DoD и пороги остаются предложениями до review команды.

## Материалы LAB02 AI Engineer

- [Кандидаты моделей и решение](docs/model-candidates.md)
- [Эксперимент LAB02](docs/experiments/lab2.md)
- [Контракт AI-API](api/openapi.yaml)
