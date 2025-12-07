````markdown
# ML model service

Сервис для обучения простых моделей ML (Machine Learning, машинное обучение) на датасете Iris.

Основной сценарий работы такой:  
через REST API (Representational State Transfer, архитектурный стиль прикладного интерфейса) или дашборд Streamlit отправляется запрос на обучение, сервис обучает модель, сохраняет ее локально и в хранилище S3 (Simple Storage Service, объектное файловое хранилище), логирует эксперимент в MLflow (Machine Learning Flow, система трекинга экспериментов), а затем позволяет получать предсказания и управлять моделями.

## Реализовано

1. REST API на FastAPI (FastAPI это фреймворк для создания веб интерфейсов на Python).
2. Обучение моделей логистической регрессии и случайного леса на датасете Iris.
3. Хранение нескольких обученных моделей и предсказания по ним.
4. Переобучение и удаление обученных моделей.
5. Эндпоинт `/health` для проверки статуса сервиса.
6. Интерактивный дашборд на Streamlit (Streamlit это фреймворк для быстрой разработки веб интерфейсов к Python кодам).
7. Простая аутентификация по API key (Application Programming Interface key, ключ для прикладного интерфейса).
8. Версионирование обучающего датасета через DVC (Data Version Control, система версионирования данных).
9. Хранение датасета и артефактов моделей в Minio S3 (Minio это самодостаточное объектное хранилище с интерфейсом S3).
10. Логирование экспериментов обучения и переобучения в MLflow.
11. Сборка сервиса в Docker образ (Docker это контейнеризационная платформа).
12. Запуск Minio, MLflow и сервиса через docker compose (Docker Compose это утилита для оркестрации нескольких контейнеров).
13. Опционально: манифесты для запуска в Kubernetes (Kubernetes это система оркестрации контейнеров).

---

## Требования

### Для локального запуска без контейнеров

- Python версии не ниже 3.10
- Установленный `pip`
- Установленный `dvc` (Data Version Control)
- Запущенный Minio (можно в Docker) для хранения данных DVC и моделей
- Установленные `git` и `curl` для удобства

### Для запуска через Docker и Docker Compose

- Docker
- Docker Compose

### Для запуска в Kubernetes (опционально)

- Minikube (Minikube это локальный кластер Kubernetes)
- kubectl (kubectl это консольная утилита для работы с Kubernetes)

---

## Установка и запуск без Docker

### 1. Клонирование репозитория

```bash
git clone <url_репозитория> ml_hw_service
cd ml_hw_service
````

### 2. Создание и активация виртуального окружения

Создание виртуального окружения:

```bash
python -m venv .venv
```

Активация в Linux и macOS:

```bash
source .venv/bin/activate
```

Активация в Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Установка зависимостей

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Подготовка и версионирование датасета через DVC и Minio

Датасет Iris хранится в файле `data/iris.csv` и версионируется через DVC. Фактические данные лежат в бакете Minio, а в Git хранится только метаданные DVC.

### 3.1. Первый раз, для разработчика

Этот блок нужен только тому, кто изначально подготавливал репозиторий. Проверяющему достаточно блока 3.2.

1. Сгенерировать датасет:

```bash
python scripts/prepare_data.py
```

В результате появится `data/iris.csv` с колонками признаков и колонкой `target`.

2. Инициализировать DVC:

```bash
dvc init
```

3. Добавить датасет под управление DVC:

```bash
dvc add data/iris.csv
```

4. Запустить Minio с интерфейсом S3. Пример через Docker:

```bash
docker run --name minio \
  -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"
```

Панель Minio будет доступна по адресу:

```text
http://localhost:9001
```

В ней нужно создать бакет, например `dvc-datasets`.

5. Настроить DVC remote для Minio S3:

```bash
dvc remote add -d minio s3://dvc-datasets/iris
dvc remote modify minio endpointurl http://localhost:9000
```

6. Экспортировать ключи доступа для DVC:

```bash
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
```

7. Отправить данные в Minio:

```bash
dvc push
```

8. Закоммитить изменения:

```bash
git add data/iris.csv.dvc .dvc .gitignore scripts/prepare_data.py
git commit -m "Add Iris dataset under DVC with Minio S3 remote"
```

### 3.2. Воспроизведение датасета на новой машине

Для проверяющего или нового окружения.

1. Убедиться, что Minio запущен и в нем есть бакет с данными (см. шаги выше).

2. Установить переменные окружения с ключами доступа:

```bash
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
```

3. В корне репозитория выполнить:

```bash
dvc pull
```

После этого локальный файл `data/iris.csv` будет восстановлен из Minio через DVC.

---

## Запуск API сервиса локально

### 4.1. Запуск FastAPI приложения

```bash
uvicorn app.main:app --reload
```

Или с явным указанием интерпретатора Python:

```bash
python -m uvicorn app.main:app --reload
```

Сервис по умолчанию доступен по адресу:

```text
http://localhost:8000
```

### 4.2. Документация Swagger

Swagger UI (графический интерфейс документации REST API) доступен по адресу:

```text
http://localhost:8000/docs
```

---

## Запуск дашборда Streamlit

В отдельном терминале, тоже с активированным виртуальным окружением:

```bash
streamlit run dashboard/app.py
```

Streamlit либо автоматически откроет страницу дашборда в браузере, либо выведет адрес в консоль.

---

## Аутентификация

Для включения проверки API key перед запуском сервиса нужно установить переменную окружения `API_KEY`.

Пример для Linux и macOS:

```bash
export API_KEY=secret123
python -m uvicorn app.main:app --reload
```

Пример для Windows PowerShell:

```powershell
$env:API_KEY="secret123"
python -m uvicorn app.main:app --reload
```

После этого для всех защищенных эндпоинтов нужно передавать заголовок:

```text
X-API-Key: secret123
```

Эндпоинт `/health` доступен без аутентификации.

---

## Стек и архитектура

* FastAPI: веб фреймворк для REST API.
* Pydantic: валидация входных и выходных схем данных.
* scikit-learn: обучение логистической регрессии и случайного леса.
* DVC: версионирование датасета `data/iris.csv` и хранение в Minio.
* Minio: S3 объектное хранилище для датасетов и файлов моделей.
* MLflow: трекинг экспериментов обучения и переобучения.
* Streamlit: веб дашборд для удобного взаимодействия с API.
* Docker и Docker Compose: упаковка и запуск всех сервисов.
* Опционально Kubernetes и Minikube: демонстрация деплоя в кластер.

---

## Структура проекта

Краткая структура директорий:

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
├── data
│   ├── iris.csv         (файл данных, восстанавливается через DVC)
│   └── iris.csv.dvc     (описание датасета для DVC)
├── scripts
│   └── prepare_data.py
├── models_storage       (локальное хранилище обученных моделей)
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml       (конфигурация ruff и других инструментов)
├── requirements.txt
├── .dvc
├── .gitignore
├── k8s                  (опционально, манифесты для Kubernetes)
│   ├── minio.yaml
│   ├── mlflow.yaml
│   ├── app-deployment.yaml
│   └── minikube_start.sh
└── README.md
```

### Основные компоненты

* `app/main.py`
  Точка входа FastAPI приложения.

* `app/core`
  Настройки сервиса, конфигурация логирования, реализация простой аутентификации по API key.

* `app/ml`
  Описание доступных классов моделей и фабрика для создания моделей scikit-learn.

* `app/services/dataset.py`
  Загрузка обучающих данных из файла `data/iris.csv`, который управляется DVC и хранится в Minio.

* `app/services/model_service.py`
  Логика обучения, переобучения, предсказаний и удаления моделей, а также интеграция с MLflow и S3 хранилищем.

* `app/services/s3_storage.py`
  Вспомогательные функции для загрузки и удаления файлов моделей в Minio S3 через библиотеку boto3.

* `app/schemas`
  Pydantic схемы запросов и ответов REST API.

* `dashboard/app.py`
  Streamlit дашборд для интерактивной работы с сервисом.

* `scripts/prepare_data.py`
  Скрипт, который вытаскивает Iris из scikit-learn и сохраняет в CSV, используемый дальше DVC.

---

## Основные REST эндпоинты

Все пути указаны относительно `http://localhost:8000`.

### GET `/health`

Проверка статуса сервиса.

Ответ содержит статус, текущее время и количество моделей в памяти.

### GET `/model_classes`

Список доступных классов моделей и их гиперпараметров.
Не требует аутентификации.

### GET `/models`

Список обученных моделей.
Требует заголовок `X-API-Key`, если аутентификация включена.

### POST `/models/train`

Обучение новой модели.
Требует заголовок `X-API-Key`, если аутентификация включена.

Тело запроса:

```json
{
  "model_class": "logreg",
  "hyperparams": {
    "C": 0.5,
    "max_iter": 200
  }
}
```

### POST `/models/{model_id}/retrain`

Переобучение существующей модели.
Требует заголовок `X-API-Key`, если аутентификация включена.

Тело запроса может содержать новые гиперпараметры или быть пустым.

### DELETE `/models/{model_id}`

Удаление обученной модели локально и из Minio.
Требует заголовок `X-API-Key`, если аутентификация включена.

### POST `/models/{model_id}/predict`

Получение предсказаний от обученной модели.
Требует заголовок `X-API-Key`, если аутентификация включена.

Тело запроса:

```json
{
  "data": [
    [5.1, 3.5, 1.4, 0.2]
  ]
}
```

---

## Примеры запросов через curl

Все примеры предполагают, что сервис запущен командой:

```bash
python -m uvicorn app.main:app --reload
```

и доступен по адресу `http://localhost:8000`.

Если аутентификация включена, добавьте заголовок

```text
-H "X-API-Key: secret123"
```

ко всем запросам, кроме `/health`.

### 1. Проверка статуса сервиса

```bash
curl http://localhost:8000/health
```

### 2. Список классов моделей

```bash
curl http://localhost:8000/model_classes
```

### 3. Обучение модели логистической регрессии

```bash
curl -X POST http://localhost:8000/models/train \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret123" \
  -d '{"model_class": "logreg", "hyperparams": {"C": 0.5, "max_iter": 200}}'
```

При отключенной аутентификации заголовок `X-API-Key` можно опустить.

### 4. Список обученных моделей

```bash
curl http://localhost:8000/models \
  -H "X-API-Key: secret123"
```

### 5. Предсказание по конкретной модели

Подставьте идентификатор модели вместо `<MODEL_ID>`:

```bash
curl -X POST http://localhost:8000/models/<MODEL_ID>/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret123" \
  -d '{"data": [[5.1, 3.5, 1.4, 0.2]]}'
```

### 6. Удаление обученной модели

```bash
curl -X DELETE http://localhost:8000/models/<MODEL_ID> \
  -H "X-API-Key: secret123"
```

---

## Запуск через Docker и Docker Compose

Проект содержит `Dockerfile` для сборки образа сервиса и файл `docker-compose.yml` для одновременного запуска Minio, MLflow и API.

### 1. Предварительная подготовка данных

На хосте (не в контейнере) выполнить:

```bash
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
dvc pull
```

Это восстановит `data/iris.csv`, который будет примонтирован в контейнер сервиса.

### 2. Сборка и запуск через docker compose

```bash
docker compose build
docker compose up
```

Будут подняты сервисы:

* `minio`
  Minio S3 хранилище с веб консолью на `http://localhost:9001`.

* `mlflow`
  MLflow сервер с веб интерфейсом на `http://localhost:5000`.
  Артефакты моделей хранятся в бакете `mlflow` в Minio.

* `api`
  FastAPI сервис на `http://localhost:8000`.

Перед первым запуском в Minio через веб консоль нужно создать два бакета:

* `models` для файлов моделей
* `mlflow` для артефактов MLflow

После обучения моделей runs будут видны в MLflow UI на `http://localhost:5000`.

---

## Интеграция с MLflow

При каждом обучении или переобучении:

* логируются гиперпараметры модели;
* логируется метрика `accuracy` на обучающем наборе;
* логируется сама модель как артефакт.

Адрес MLflow сервера задается переменной окружения:

```text
MLFLOW_TRACKING_URI=http://mlflow:5000
```

В docker compose эта переменная уже подставляется для сервиса `api`.

---

## Kubernetes (опционально)

В директории `k8s` находятся:

* `minio.yaml`
  Deployment и Service для Minio.

* `mlflow.yaml`
  Deployment и Service для MLflow, использующий тот же образ, что и API.

* `app-deployment.yaml`
  Deployment и Service для FastAPI сервиса.

* `minikube_start.sh`
  Скрипт, который:

  1. запускает Minikube;
  2. настраивает Docker окружение на использование встроенного реестра Minikube;
  3. собирает Docker образ `ml-hw-service:latest`;
  4. применяет Kubernetes манифесты через `kubectl apply`.

Пример использования:

```bash
cd k8s
chmod +x minikube_start.sh
./minikube_start.sh
```

После этого можно посмотреть созданные поды:

```bash
kubectl get pods
```

И получить URL сервиса через Minikube:

```bash
minikube service ml-hw-service
minikube service mlflow
minikube service minio
```

---

## Стиль кода и линтер ruff

Для проверки стиля используется `ruff` (ruff это статический анализатор и линтер для Python).

Конфигурация хранится в `pyproject.toml`. Проверка:

```bash
ruff app
```

Часть замечаний может быть оставлена по договоренности в рамках задания.
