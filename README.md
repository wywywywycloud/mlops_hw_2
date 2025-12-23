````markdown
# ML model service (Iris)

Сервис для обучения простых ML-моделей на датасете Iris с REST API (FastAPI) и дашбордом (Streamlit).

Основной сценарий:
1) через REST API / Streamlit отправляем запрос на обучение,
2) сервис обучает модель на `data/iris.csv`,
3) сохраняет модель локально (в `MODELS_DIR`),
4) **опционально** грузит файл модели в S3-совместимое хранилище (Minio),
5) **опционально** логирует эксперимент в MLflow,
6) затем позволяет делать предсказания, переобучать и удалять модели.

---

## Реализовано

- REST API на FastAPI
- Обучение моделей (пример: логистическая регрессия, случайный лес) на Iris
- Реестр обученных моделей в памяти + хранение файлов моделей на диске
- Предсказания `/models/{model_id}/predict`
- Переобучение `/models/{model_id}/retrain`
- Удаление `/models/{model_id}`
- Healthcheck `/health`
- Дашборд Streamlit для интерактивной работы
- Простая аутентификация по `X-API-Key`
- DVC для версии датасета `data/iris.csv` (хранение в S3/Minio)
- Minio S3 для артефактов моделей (опционально)
- MLflow для трекинга экспериментов (опционально)
- Dockerfile + docker compose для запуска всего стека
- Unit-тесты (pytest), включая мок S3 через фикстуру
- Makefile: сборка+пуш, тесты, линтеры

---

## Требования

### Локальный запуск (без Docker)
- Python 3.10+ (рекомендуется 3.11)
- `pip`
- (если нужен датасет через DVC) `dvc[s3]`
- (опционально) запущенный Minio для DVC remote и/или моделей

### Запуск через Docker
- Docker Desktop / Docker Engine
- Docker Compose (обычно встроен в Docker Desktop)

> Важно для Windows: проект использует Linux-контейнеры. В Docker Desktop должен быть включен режим Linux containers (желательно WSL2 engine).

---

## Структура проекта

```text
.
├── app
│   ├── core
│   │   ├── config.py
│   │   ├── logging_config.py
│   │   └── security.py
│   ├── ml
│   │   └── registry.py
│   ├── schemas
│   │   └── models.py
│   ├── services
│   │   ├── dataset.py
│   │   ├── model_service.py
│   │   └── s3_storage.py
│   └── main.py
├── dashboard
│   └── app.py
├── scripts
│   └── prepare_data.py
├── data
│   ├── iris.csv         (восстанавливается через DVC)
│   └── iris.csv.dvc
├── tests
│   ├── conftest.py
│   ├── test_dataset.py
│   └── test_s3_storage.py
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pytest.ini
├── pyproject.toml
└── requirements.txt

---

## Быстрый старт через Docker Compose

### 1) Подготовить данные через DVC (на хосте)

Если `data/iris.csv` не лежит локально, восстанови его:

Linux/macOS:

```bash
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
dvc pull
```

Windows PowerShell:

```powershell
$env:AWS_ACCESS_KEY_ID="minioadmin"
$env:AWS_SECRET_ACCESS_KEY="minioadmin"
dvc pull
```

> `dvc pull` требует, чтобы DVC remote был уже настроен в репозитории и Minio был доступен (либо ты используешь тот же remote, что и автор проекта).

### 2) Запуск стека

```bash
docker compose up --build
```

Поднимутся сервисы:

* **minio**: `http://localhost:9001` (консоль), S3 endpoint `http://localhost:9000`
* **mlflow**: `http://localhost:5000`
* **api**: `http://localhost:8000`

### 3) Первый запуск: создать бакеты в Minio

Зайди в `http://localhost:9001`, логин/пароль по умолчанию из compose:

* user: `minioadmin`
* password: `minioadmin`

Создай бакеты:

* `models` — для файлов моделей API
* `mlflow` — для артефактов MLflow

---

## Локальный запуск без Docker

### 1) Виртуальное окружение

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2) Установка зависимостей

```bash
pip install -r requirements.txt
```

Если dev-зависимости не включены в `requirements.txt`, поставь дополнительно:

```bash
pip install pytest ruff mypy
```

### 3) Подготовить данные

Если `data/iris.csv` отсутствует, есть два пути:

**A. Восстановить через DVC**

```bash
dvc pull
```

**B. Сгенерировать локально (без DVC)**

```bash
python scripts/prepare_data.py
```

### 4) Запустить API

Linux/macOS:

```bash
export API_KEY=secret123
export MODELS_DIR=./models_storage
uvicorn app.main:app --reload
```

Windows PowerShell:

```powershell
$env:API_KEY="secret123"
$env:MODELS_DIR=".\models_storage"
python -m uvicorn app.main:app --reload
```

Swagger UI:

* `http://localhost:8000/docs`

---

## Дашборд Streamlit

```bash
streamlit run dashboard/app.py
```

В сайдбаре:

* API base URL: `http://localhost:8000`
* API key: если включён `API_KEY`, укажи тот же ключ (например `secret123`)

---

## Аутентификация

Если задана переменная окружения `API_KEY`, то защищённые эндпоинты требуют заголовок:

```text
X-API-Key: secret123
```

`/health` доступен без ключа.

---

## Основные эндпоинты

* `GET /health` — статус сервиса
* `GET /model_classes` — доступные модели и гиперпараметры
* `GET /models` — список обученных моделей (нужен API key)
* `POST /models/train` — обучение новой модели (нужен API key)
* `POST /models/{model_id}/retrain` — переобучение (нужен API key)
* `DELETE /models/{model_id}` — удаление модели (нужен API key)
* `POST /models/{model_id}/predict` — предсказание (нужен API key)

---

## Примеры curl

Health:

```bash
curl http://localhost:8000/health
```

Обучение:

```bash
curl -X POST http://localhost:8000/models/train \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret123" \
  -d '{"model_class": "logreg", "hyperparams": {"C": 0.5, "max_iter": 200}}'
```

Предсказание:

```bash
curl -X POST http://localhost:8000/models/<MODEL_ID>/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret123" \
  -d '{"data": [[5.1, 3.5, 1.4, 0.2]]}'
```

---

## Unit-тесты (pytest) и мок S3

Тесты лежат в `tests/`.

* `tests/conftest.py` содержит фикстуру **мока S3**: патчится `app.services.s3_storage._get_client()` и возвращается `MagicMock` вместо реального boto3-клиента.
* `tests/test_s3_storage.py` проверяет, что при `upload_model()` вызывается `client.upload_file(...)`.
* `tests/test_dataset.py` — обычный unit-тест на `load_training_data()` с временным CSV.

Запуск тестов:

```bash
pytest -q
```

---

## Линтеры

В проекте используется:

* `ruff` (линт + формат)
* `mypy` (type checking)

Запуск:

```bash
ruff check .
ruff format --check .
mypy .
```

---

## Makefile

В корне проекта есть `Makefile` с 3 целями:

1. **Сборка образа и пуш в DockerHub**

```bash
make docker-push DOCKERHUB_USER=your_login TAG=v0.1.0
```

2. **Запуск тестов**

```bash
make test
```

3. **Запуск линтеров**

```bash
make lint
```

### Windows: если `make` не установлен

Можно:

* запускать `make` из Git Bash / WSL,
* или выполнить команды напрямую:

**build + push**

```powershell
docker build -t your_login/ml-hw-api:v0.1.0 .
docker push your_login/ml-hw-api:v0.1.0
```

**tests**

```powershell
$env:PYTHONPATH="."
pytest -q
```

**lint**

```powershell
ruff check .
ruff format --check .
mypy .
```

---

## Переменные окружения

* `API_KEY` — ключ для доступа к защищённым эндпоинтам
* `MODELS_DIR` — директория для локального хранения joblib-файлов моделей
* `MINIO_ENDPOINT` — например `http://minio:9000` (в compose)
* `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`
* `MINIO_BUCKET` — бакет для моделей (например `models`)
* `MLFLOW_TRACKING_URI` — например `http://mlflow:5000` (в compose)

Если Minio-настройки не заданы/неполные, функции `upload_model/delete_model` просто ничего не делают (S3 становится опциональным).

---

## Типичные проблемы

### Docker на Windows: ошибка `dockerDesktopLinuxEngine ... pipe ... not found`

Обычно означает, что Docker Desktop не запущен или не поднят Linux engine.
Проверить:

```powershell
docker version
docker info
```

В Docker Desktop включить Linux containers и (желательно) WSL2 engine.

````