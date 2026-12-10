# Рецензия AI-пайплайна

Материал взят из репозитория и приложен к Product PR для проверки общего критерия по четырём ролям.

Дата независимой проверки: 01.12.2026.
Проект: https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb.
Тег `final-lab7-20261201-r2`, коммит `2240d94d14f9c2091c7adea5f93aa0417f9582ab`. Источник клонирован отдельно, тег сверён с HEAD.
Предмет рецензии — приложение и реализация LAB01–06. Их LAB07-рецензия
нашего проекта здесь не оценивается. Новых вызовов Gemini и Telegram нет.

## Что устроено удачно

В новом [bot/model.py](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/bot/model.py) есть асинхронные вызовы, ограничение конкуренции,
общий deadline, различение ответов провайдера, fallback и cooldown при 429.
Входной PDF/ответ студента явно объявлены недоверенными данными в systemInstruction.
JSON проверяется перед сохранением, цитата сверяется с конкретной страницей.
Исторические отказы и неудачные результаты не удалены ради успешной сводки.

## Ablation, который повторили

На 42 review cases текущий deterministic full_semantic_rules дал 1,0000.
Без phrase aliases — 0,9524; без stemming — 0,9524; без source precision —
0,9762; без contradiction guard — 0,9524; raw lexical overlap — 0,6905.
Это разбор локального алгоритма, не влияние prompt на Gemini.
Другой algorithm A/B по 40 случаям: lexical 0,90, normalized rules 1,00,
разница +10 п.п. Эти 40 нельзя смешивать с 42 из полного ablation.
Prompt-contract прошёл на 91 случае и прямо сообщает provider_called=false,
quality_measured=false. Встроенное prompt_provider_evidence прочитано из старого
файла; оно не является новым вызовом в нашем ablation.

## Замечания по значимости

| ID / значимость | Место / пример | Предложение |
|---|---|---|
| AI7-01, существенное | [bot/model.py](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/bot/model.py), Model.generate: valid quote + ответ «cache is made of cheese» принят mocked probe | Отдельная проверка смысловой опоры или ручная валидация спорных карточек; новый human-labelled golden на действующем adapter |
| AI7-02, существенное | [docs/ai-pipeline.md](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/docs/ai-pipeline.md) описывает прежние модели, 20 МБ, отсутствие OCR и один fallback; текущие Model.candidates/extract_pdf отличаются | Актуальная схема active Telegram pipeline + явно архивная схема legacy, модели/лимиты из конфигурации |
| AI7-03, существенное | Исторические Web/API метрики не запускают новый Model.generate/Model.review через живой Gemini | Выполнить текущий adapter на фиксированном полном наборе, сохранить входы, ответы, версии, usage и ошибки квоты |
| AI7-04, мелочь | Top-3 lookup даёт хорошие 10/10, но probe теряет 2/5 релевантных страниц | Для старого baseline измерять document coverage отдельно; при расширении — chunking/coverage-aware selection |

Блокирующие проблемы доступа к Web API вынесены в redteam-report; не называем
их уязвимостью aiogram Telegram identity без отдельного доказательства.

## ADR и цена альтернатив

[docs/adr/ADR-003-synchronous-mvp-pipeline.md](https://github.com/vstu-sii/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/blob/2240d94d14f9c2091c7adea5f93aa0417f9582ab/docs/adr/ADR-003-synchronous-mvp-pipeline.md) объясняет отказ от брокера.
Bounded async processing в bot не означает появления очереди задач — само по себе
это не нарушение ADR. Но новая ответственность bot/storage и пути Telegram
должны быть видны в актуальной архитектуре, а не только в коде.

Сначала адаптер полного eval вместо смены модели: ориентировочно 1–2 рабочих
дня на adapter/provenance, плюс согласованный бюджет и человеческая разметка.
Альтернатива — сразу добавить LLM-judge: дополнительные задержка/цена и риск
согласованной ошибки двух моделей; его verdict всё равно нужно калибровать людьми.
Для полноты PDF coverage-aware selection потребует дополнительных тестов и
контекста/токенов, поэтому добавлять его стоит по измеренным потерям.

В следующий проект забрали бы bounded model calls и сохранение первоначальных
отказов вместе с итоговой сводкой. Улучшение измеряем на том же наборе,
разделяя deterministic и live результаты.

## Блокирующее

Риск приватности Web API отнесён к контуру Quality. Для AI-пайплайна в этой рецензии блокирующих замечаний не выделено. [Отчёт Quality](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/blob/5249b1742c7c91e279aa92e2c2c0ee6672de470e/reviews/kartochki-dlya-povtoreniya-iz-konspekta-4rnb/redteam-report.md).
