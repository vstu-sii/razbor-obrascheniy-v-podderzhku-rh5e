# LAB05 Delivery. Зафиксированный выпуск

- Тег проверенного выпуска: `lab5-release-delivery-2026-11-20-r3`.
- Коммит выпуска и проверки Render от 24 ноября 2026 года: `5a97903a6edf64ccc1014bd6ad57bc54cef2fb48`.
- Тег пакета в учебном репозитории: `lab5-delivery-submission-2026-11-30-r2`.
- Публичный сайт: https://siiski-volchkova-shared-repository-ic7x.onrender.com/. Адрес используется и для последующих выпусков. Версию можно узнать по полю `revision` в `/health`.
- Модели: `ministral-14b-2512` и `openai/gpt-5.6-sol`. Зависимости и Docker base закреплены. Тестовый Compose использует имитаторы провайдеров.
- [Снимок исходников](../lab05-delivery/source-inputs.json) содержит хэши файлов учебного пакета. [Полный манифест](../lab05-delivery/release/delivery-lab5.json) фиксирует входы исходного выпуска.

## Сборка из корня репозитория

На теге учебного пакета выполните `docker compose build` из корня.
Нужен Docker Compose 2.20.0 или новее. Корневой `compose.yml` подключает
Compose из снимка выпуска и собирает образ с его Dockerfile и `requirements.lock`.

## Повторение на изолированном стенде

Из корня репозитория:

```powershell
cd lab05-delivery
python verify-inputs.py
$env:TRIAGE_IMAGE='support-triage:lab05-teacher'
$env:APP_REVISION='5a97903a6edf64ccc1014bd6ad57bc54cef2fb48'
$env:AUDIT_EXPECTED_REVISION=$env:APP_REVISION
$env:DEMO_OPERATOR_TOKEN='synthetic-delivery-lab5'
$env:PORT='18670'
$env:INGRESS_PORT='18671'
docker compose -p lab5-d023-teacher -f compose.yml -f compose.cascade.yml -f tests/compose.delivery-audit.yml up -d --build --wait
python -m pip install -r requirements.lock
python tests/evals/delivery_lab5.py load --project lab5-d023-teacher --output validation-output/load.json
python tests/evals/delivery_lab5.py failures --project lab5-d023-teacher --output validation-output/failures.json
docker compose -p lab5-d023-teacher -f compose.yml -f compose.cascade.yml -f tests/compose.delivery-audit.yml down -v
```

Последняя команда удаляет тома созданного для этих проверок проекта.
