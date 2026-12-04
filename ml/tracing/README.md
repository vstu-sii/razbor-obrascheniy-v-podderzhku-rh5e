# Трассировка baseline

SDK: `langfuse==4.0.0`. Каждая внешняя попытка в `Baseline.call_model` обёрнута
в generation observation. Повтор создаёт отдельное наблюдение. Локальный
request ID связывает попытку с карточкой и метриками eval.

`LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` передаются
окружением. Только при `TRACE_SYNTHETIC_CONTENT=true` SDK получает prompt
и ответ; режим предназначен для вымышленных примеров этого задания.
По умолчанию SDK получает лишь request ID и итоговый mode.

Dashboard размещается в доступном команде Langfuse Cloud/self-hosted сервисе.
В Compose не запускается фиктивный dashboard и не записывается выдуманный URL.
После настройки проверить trace каждого вызова, request ID, модель, токены,
latency, отсутствие ключей и правильную политику доступа. Сейчас это не проверено.

Источник API SDK проверен 2026-10-13:
[официальная документация Langfuse](https://langfuse.com/docs/observability/sdk/overview).

## Материалы из main

### Трассировка AI Engineer, LAB03

Каждый новый внешний этап каскада обёрнут Langfuse SDK в `ml/cascade/providers.py`.
Для синтетического стенда TRACE_SYNTHETIC_CONTENT=true записывает промпт и raw
ответ; ключи передаются только локальным env, см. .env.example. Отсутствие ключей
не выдаётся за подтверждённый внешний trace. Ошибки Mistral также видны как ERROR.

В ml/experiments/cascade/evidence/ сохранены реальные GET Observations API v2:
34 generations в четырёх сериях (v2, v3, первый и исправленный 2FA followup).
Ссылки на dashboard находятся в карточках review/. Это не задним числом
реконструированные вызовы. Старый опыт 15.10 отдельно: его 42 попытки не объявлены
записанными в новом Langfuse. Внешняя панель требует доступа к проекту владельца.

Воспроизведение evidence работает без ключей и не делает генераций.
Фактические чеки ApiMira являются источником стоимости; цена каталога Langfuse
не заменяет биллинг посредника. Курс участника 89 ₽/$.

## Проверки Delivery

### Трассировка baseline

SDK: `langfuse==4.0.0`. Каждая внешняя попытка в `Baseline.call_model` обёрнута
в generation observation. Повтор создаёт отдельное наблюдение. Локальный
request ID связывает попытку с карточкой и метриками eval.

`LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` передаются
окружением. Только при `TRACE_SYNTHETIC_CONTENT=true` SDK получает prompt
и ответ; режим предназначен для вымышленных примеров этого задания.
По умолчанию SDK получает лишь request ID и итоговый mode.

Dashboard размещается в доступном команде Langfuse Cloud/self-hosted сервисе.
В Compose не запускается фиктивный dashboard и не записывается выдуманный URL.
После настройки проверить trace каждого вызова, request ID, модель, токены,
latency, отсутствие ключей и правильную политику доступа. Сейчас это не проверено.

Источник API SDK проверен 2026-10-13:
[официальная документация Langfuse](https://langfuse.com/docs/observability/sdk/overview).
