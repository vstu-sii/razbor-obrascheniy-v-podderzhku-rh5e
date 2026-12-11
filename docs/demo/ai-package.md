# AI Engineer: пакет Demo Day

Основные файлы по требованиям СИИ: [AI-блок](ai-block.md), [кейсы](ai-cases.md),
[AI-план Б](plan-b.md), [протокол](../demo-run.md) и [исполненный ноутбук](demo-run.ipynb).

Для пересчёта сохранённых измерений из корня репозитория:

```powershell
python -m pip install -r requirements.txt -r ml/experiments/lab6/requirements-notebook.txt
python tests/evals/lab6_ai.py
```

Ноутбук и скрипт работают без ключей и сетевых вызовов. Они проверяют хеши
артефактов и воспроизводят цифры, не запускают новые модели и не подменяют
исторический API/queue replay новым результатом. Другие ветки и теги для этого
пересчёта не нужны. JSON Schema приложена как неизменяемый снимок контракта.

[Свежие живые результаты](../experiments/lab6-live.md): 15 входов, 12 Mistral
и 8 Sol HTTP-вызовов; категория15/15, режим13/15, расходы2,100489 ₽.
Четыре основных кейса стабильны3/3; E42 вынесен как отдельное ограничение.
Переноса runtime, изменений деплоя и повторных платных вызовов в этом PR нет.

Предыдущие метрики и промпты представлены в
[AI-пакете LAB05, PR20](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/pull/20).
Прод-окружение и фриз согласуются по
[Delivery PR22](https://github.com/vstu-sii/razbor-obrascheniy-v-podderzhku-rh5e/pull/22).
Командные выступления и видео не присваиваются AI-прогону.
