DOCKERHUB_USER ?= your_dockerhub_login
IMAGE_NAME ?= ml-hw-api
TAG ?= latest
IMAGE := $(DOCKERHUB_USER)/$(IMAGE_NAME):$(TAG)

.PHONY: docker-push test lint

docker-push:
	docker build -t $(IMAGE) .
	docker push $(IMAGE)

test:
	PYTHONPATH=. pytest -q

lint:
	ruff check .
	ruff format --check .
	mypy .
