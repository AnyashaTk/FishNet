# История проекта

Теги — статичные снимки, main — текущая версия. Показать `git log --oneline --graph --all`, `git tag --list`, `git diff v0.1-bootstrap v0.2-structured`, `git switch --detach v0.0-legacy`, `git switch main`.

| Тег | Смысл |
|---|---|
| v0.0-legacy | Исторические ноутбуки, исходное состояние |
| v0.1-bootstrap | README, данные вне Git, uv, версия Python |
| v0.2-structured | Пакет с подготовкой, признаками, train/predict |
| v0.3-quality | Тесты, Ruff, проверки |
| v0.4-reproducible | Параметры, model card, метрики |
| v0.5-demo | Streamlit, FastAPI |
| v0.6-docker | Docker и Compose |
| v1.0 | CI и итоговая документация (до локального создания lock-файла) |

На старых этапах нет полного приложения. Не переименовывайте теги под новые изменения, создавайте новые теги. Для практики создайте ветку `git switch -c demo/readme` от main, измените README, `git add README.md`, `git commit -m "docs: improve quick start"`, затем вернитесь на main и откройте PR. Lock-файл генерируется на компьютере с сетью, его исторические версии здесь не представлены.
