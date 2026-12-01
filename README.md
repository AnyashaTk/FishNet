# FishNet 🐟

**От исторических ноутбуков до воспроизводимого учебного проекта.** Определяем признаки рыболовной активности по полным траекториям судов. Это демонстрация инженерных практик, а не доказательство незаконной ловли.

## Быстрый старт

Требуется Python 3.12 (uv может установить его автоматически), [uv](https://docs.astral.sh/uv/getting-started/installation/) и локальная копия `data/sample.csv` из комплекта. Из корня репозитория:

```bash
uv lock                       # один раз, если uv.lock ещё не создан
uv sync --locked
uv run python -m fishnet.train
uv run streamlit run app/streamlit_app.py
```

Откройте http://localhost:8501. Выберите траекторию и меняйте порог. Не загружайте чужие joblib-файлы.

**Перед первым push:** `uv.lock` надо создать при доступе к PyPI и закоммитить; в поставке он не сгенерирован из-за сетевого ограничения. Выполните `uv run ruff check --fix .`, `uv run ruff format .`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`. Просмотрите `git diff`, добавьте lock и изменения форматирования отдельным коммитом. Инструкции по публикации — в комплекте мастер-класса.

## Другие способы запуска

```bash
uv run python -m fishnet.predict --output predictions.csv
uv run uvicorn fishnet.api:app --host 127.0.0.1 --port 8000
```

API-документация: http://127.0.0.1:8000/docs. Пример запроса в `examples/request.json` (условные точки, не данные для оценки качества). Учебный API принимает до 10 000 точек в одном запросе. Streamlit для длинных траекторий прореживает только график, не вход модели.

Docker (после `uv lock`, `uv sync`, `uv run python -m fishnet.train`):

```bash
docker compose up --build
# открыть http://localhost:8501
# остановить: docker compose down
```

Образ не включает CSV и модель; Compose монтирует локальные каталоги read-only. Для воспроизводимости обучайте модель теми же версиями Python и зависимостей, что в образе. Для обучения в точно такой же контейнерной среде есть отдельный сервис: `docker compose run --rm --build train` (он записывает артефакты в локальный `artifacts/`), затем `docker compose up --build fishnet`. Не перезаписывайте модель во время работающего приложения.

## Структура

```text
src/fishnet/       # подготовка, признаки, обучение, предсказание, API
app/               # Streamlit, вызывает общую логику
configs/           # параметры baseline
notebooks/         # неизменённый исторический код
scripts/           # подготовка выборки
tests/             # синтетические тестовые примеры
data/              # локальные данные (не в Git)
artifacts/         # локальные веса, метрики (не в Git)
docs/              # ограничения, история и документация
.github/workflows/ # CI
```

## Проверки

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## Данные и модель

- [Формат и происхождение данных](data/README.md)
- [Model card](docs/model.md)
- [История учебных этапов](docs/stages.md)
- Результат обучения: `artifacts/metrics.json`; файл предсказаний: `predictions.csv`.
- Это новая учебная реализация. Исторический RF и его метрики недоступны; не сравнивайте с ними результаты.
- Данные, веса, ноутбуки и презентацию публиковать только после проверки прав и конфиденциальности. Для исходных ноутбуков такое разрешение необходимо проверить **до** отправки полной Git-истории.

## Полезные ссылки

[uv](https://docs.astral.sh/uv/) · [Ruff](https://docs.astral.sh/ruff/) · [pytest](https://docs.pytest.org/) · [Streamlit](https://docs.streamlit.io/) · [FastAPI](https://fastapi.tiangolo.com/) · [Docker + uv](https://docs.astral.sh/uv/guides/integration/docker/) · [Global Fishing Watch: паттерны](https://globalfishingwatch.org/data/reading-tracks-on-the-water/) · [FMLDI: Streamlit tutorial](https://github.com/AnyashaTk/FMLDI)
