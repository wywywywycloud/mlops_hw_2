#!/usr/bin/env bash
set -e

minikube start

eval "$(minikube docker-env)"

docker build -t ml-hw-service:latest .

kubectl apply -f k8s/minio.yaml
kubectl apply -f k8s/mlflow.yaml
kubectl apply -f k8s/app-deployment.yaml

kubectl get pods
