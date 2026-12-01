# Навигация по опубликованным версиям

Корневой compose.dev.yml ниже относится к LAB02 и запускает заглушки.
Для независимой проверки последнего опубликованного Quality-среза выберите тег
`lab6-quality-demo-2026-11-26-r1` (SHA `c0d8e441bffdfc184f162d0fce6cb1ae0a3fe72e`).
Это пакет проверок с отдельно закреплённой тестовой зависимостью LAB05.

## Полный Delivery runtime

Для полного приложения опубликован отдельный пакет
`lab5-delivery-submission-2026-11-30-r2` (SHA `87129a05077a14f66f802a329eee4cfd7d060056`).
Это другая версия, чем Quality replay ниже. В новом checkout:

```powershell
git checkout --detach lab5-delivery-submission-2026-11-30-r2
docker compose up --build -d --wait
```

Нужен Docker Compose 2.20+ с поддержкой include. UI: http://localhost:8000/,
health: http://localhost:8000/health. Подробная инструкция и закреплённые входы —
[Delivery release](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/lab5-delivery-submission-2026-11-30-r2/docs/lab05-delivery-release.md).
Без провайдерских ключей этот запуск использует extractive baseline;
для проверки живых моделей нужны секреты из инструкции команды.
Удаление тестовых данных: `docker compose down -v` только в созданном для проверки проекте.

## Воспроизведение LAB06 на Windows

Требуются Git и Python 3.13, как в quality-lab6.yml. Команды из корня checkout.

```powershell
git checkout --detach lab6-quality-demo-2026-11-26-r1
python -m venv .venv
.\.venv\Scripts\python -m pip install -r tests/evals/requirements.lock
git clone --no-checkout https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e.git .lab6-runtime
git -C .lab6-runtime checkout --detach 8f6d9bc0b9ec13ddf6ce6f147ab177258564a51c
.\.venv\Scripts\python tests/evals/lab6.py --require-tag lab6-quality-demo-2026-11-26-r1 --output ..\lab6-technical
.\.venv\Scripts\python tests/evals/lab6.py --require-tag lab6-quality-demo-2026-11-26-r1 --require-targets --output ..\lab6-targets
```

Используйте новые папки результатов при повторном запуске. Technical replay
проверяет сохранённые ответы и защиту приложения, внешних модельных вызовов нет.
На 29.11.2026 строгий запуск завершается с кодом 1 из-за mode accuracy 32/38
при пороге 90%. Это ожидаемое отражение недостигнутого порога.
См. docs/demo/redteam-check.md и .github/workflows/quality-lab6.yml.

Тестовый snapshot не содержит frontend/index.html для самостоятельного полного UI.
Для его запуска как обычного веб-приложения нужен отдельный актуальный runtime bundle.
Публичный стенд указан в tests/evals/lab6.py/public_read_only. Код оператора
нужно получить у команды вне публичного README. Ключи провайдеров для replay не нужны.

Ниже сохранены инструкции соответствующих исторических версий.

---

# LAB02 / Delivery — событийная архитектура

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
