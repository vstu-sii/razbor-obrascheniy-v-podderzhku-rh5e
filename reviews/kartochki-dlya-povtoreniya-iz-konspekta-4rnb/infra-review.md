# Инфраструктурная рецензия

Материал взят из репозитория и приложен к Product PR для проверки общего критерия по четырём ролям.

Проверенный проект «Карточки для повторения из конспекта», тег `final-lab7-20261201-r2`, SHA `2240d94d14f9c2091c7adea5f93aa0417f9582ab`.

| Область | Что устроено удачно | Что улучшить |
|---|---|---|
| Compose и БД | Backend, AI, UI и PostgreSQL разделены. База хранится в отдельном томе. У основных сервисов есть healthchecks и зависимости по готовности. | После `up --wait` отдельно проверять сервисы без healthcheck. В протоколе от 1 декабря Loki перезапускался при рабочем UI. |
| CI/CD | Независимые проверки Web API и Telegram-адаптера отделены от проверок воспроизводимости архива. | Передавать точный SHA сборки в health. Сейчас при локальном запуске виден `commit_sha=unknown`. Детерминированные проверки CI дают локальную регрессию. Привязка обязательных статусов к правилам слияния не проверялась. |
| Мониторинг | Есть Prometheus, Grafana, Loki, Promtail и отдельный сервис трассировки. | Для Promtail и autoheal уменьшить доступ к Docker API. Bind mount с меткой `ro` ограничивает файловые операции, а доступные операции API зависят от самого Docker API. |
| Лимиты и деградация | У Telegram-адаптера есть тайм-аут, пауза перед повторными вызовами и резервные модели. При отказе пользователю показывается сообщение об ошибке. Режим `deterministic` позволяет поднять Web API без ключей. | Режим `deterministic` подтверждён локально. Фактическая квота Gemini, отказ живого провайдера и доставка напоминаний после сна бесплатного Render в этой проверке Delivery не измерялись. |
| Архив | Есть тег, Compose, lockfiles и инструкция запуска. | Зафиксировать digest базовых образов и сохранить образ для восстановления, если Docker Registry станет недоступен. |

Приоритеты для команды: диагностика запуска в README, точный SHA в health и сокращение прав сервисов мониторинга. README-правка отправлена отдельным [PR №29](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/pull/29).

[Compose](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/compose.yml) · [CI качества](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/.github/workflows/quality-gates.yml) · [Протокол запуска](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/da80ffb6db05360276b24defc5038090924662c8/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/deploy-check.md).

## Повторная проверка лимитов и деградации 8 декабря

На точном теге прошли четыре теста Telegram-адаптера с имитацией провайдера и локальной SQLite. При зависании отрабатывает общий дедлайн и освобождается слот. После HTTP 503 проверяются две разные модели. При HTTP 429 с Retry-After запрос переходит к резервной модели, а основная пропускается до окончания паузы. У локальной квоты первые две операции разрешены, третья отклонена. Живых запросов к Gemini и Telegram не было.

[Тесты поведения провайдера](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/tests/aiogram/test_responsiveness.py) · [Тесты квоты](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/tests/aiogram/test_storage.py).

## Замечания по значимости

- **Блокирующее для полного запуска на проверенном окружении.** В попытке от 1 декабря Loki перезапускался, хотя UI работал. Применить настройки из протокола запуска и отдельно проверить состояние Loki. [Протокол запуска](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/da80ffb6db05360276b24defc5038090924662c8/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/deploy-check.md).
- **Существенное.** Доступ сервисов мониторинга к Docker API и отсутствие проверки отказа живого провайдера ограничивают выводы о надёжности. Сократить права и отдельно проверить отказ по согласованному сценарию.
- **Мелочи.** Локальный health показывает `commit_sha=unknown`. Передавать SHA сборки, чтобы проще сверять версию.
