# FishNet — bootstrap

Учебный проект: распознавание рыболовной активности по траекториям судов. Оригинальные ноутбуки в `notebooks/` исторические и не самодостаточны.

## Окружение

Установите [uv](https://docs.astral.sh/uv/getting-started/installation/), затем из корня:

```bash
uv lock
uv sync --locked
uv run python --version
```

Lock-файл генерируется при первом доступе к PyPI, после чего его надо закоммитить. Данные и `.venv/` остаются локальными. Схема данных: [data/README.md](data/README.md).

## Baseline (новый учебный код)

```bash
uv run python -m fishnet.train
uv run python -m fishnet.predict
```

Требуется локальный `data/sample.csv`. Код не повторяет исходную модель: обучение в старых ноутбуках отсутствует.

## Проверки

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```
