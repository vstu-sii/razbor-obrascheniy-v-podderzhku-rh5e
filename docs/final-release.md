# LAB07. Восстановление финального архива

- Тег учебного архива: `final`.
- Исходный финальный коммит DEVELOPMENT: `9876263492d8324dc6fa2cff558628f2159641a5`.
- Ревизия приложения на Render, проверенная 8 декабря: `709d4361e391e7c0653b2e6d1e560357b2a30880`. Главная страница и health ответили HTTP 200.
- [Хэши входов сборки](../lab07-delivery/source-inputs.json) фиксируют файлы учебного архива. Эти файлы совпадают с версиями из исходного выпуска, из архива оставлены исходники и конфигурация, необходимые для запуска.
- [Проверка исходного архива](../reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/evidence/development-archive-smoke.json) относится к полному ZIP команды. Проверка учебного архива выполняется отдельно в CI из каталога `lab07-delivery`.

## Запуск из чистой копии

Нужны Git, Python 3 и Docker с Compose. Команды для PowerShell:

```powershell
git clone --branch final https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e.git support-triage
Set-Location support-triage/lab07-delivery
python verify-inputs.py
$env:APP_REVISION='709d4361e391e7c0653b2e6d1e560357b2a30880'
$env:TRIAGE_IMAGE='support-triage:lab7-final'
$env:PORT='18845'
$env:INGRESS_PORT='18846'
$env:CASCADE_LIVE_ENABLED='false'
$env:SOL_LIVE_ENABLED='false'
docker compose -p support-triage-final -f compose.yml -f compose.cascade.yml up -d --build --wait
docker compose -p support-triage-final -f compose.yml -f compose.cascade.yml ps
Invoke-RestMethod http://127.0.0.1:18845/health
```

Главная страница открывается на `http://127.0.0.1:18845/`. Новый том PostgreSQL
создаётся автоматически. Health должен вернуть `status=ok`,
`baseline_mode=cascade` и SHA runtime, указанный выше. Каскад работает с
отключёнными внешними провайдерами. Для остановки с сохранением тома выполните
`docker compose -p support-triage-final -f compose.yml -f compose.cascade.yml down`.

Python base закреплён по digest, зависимости перечислены в `requirements.lock`.
PostgreSQL загружается по тегу `16-alpine`. Для восстановления требуется доступ
к реестрам образов. Доступность до конца семестра можно подтвердить по факту.

[Публичный сайт](https://siiski-volchkova-shared-repository-ic7x.onrender.com/) · [Health](https://siiski-volchkova-shared-repository-ic7x.onrender.com/health).
