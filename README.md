# Лабораторная работа №9 — Kubernetes Basics

**Студент:** Нечаева Полина  
**Группа:** ИТ-3,4

## Цель работы

Развернуть приложение Flask + Redis из предыдущей лабораторной в Kubernetes с помощью Minikube. Проверить работу нескольких реплик Flask, выполнить обновление приложения и настроить доступ через Ingress.

## Структура проекта

- `flask_redis/` — исходный код Flask, зависимости Python и Dockerfile.
- `flask_redis_k8s/flask.yml` — Deployment с пятью репликами Flask.
- `flask_redis_k8s/flask-service.yml` — сервис типа `LoadBalancer` на порту `8000`.
- `flask_redis_k8s/redis.yml` — Deployment с одним экземпляром Redis.
- `flask_redis_k8s/redis-service.yml` — внутренний сервис Redis типа `ClusterIP`.
- `flask_redis_k8s/ingress.yml` — правило доступа к Flask по имени `devops-flask-app.com`.

## Развёртывание

### Запуск Minikube

```bash
minikube start --driver=docker --cpus=2 --memory=3072
minikube status
minikube kubectl -- get nodes
```

### Сборка образов и запуск версии v1

```bash
docker build --build-arg APP_VERSION=v1 -t flask:v1 ./flask_redis
docker pull redis:alpine
minikube image load flask:v1
minikube image load redis:alpine

minikube kubectl -- apply -f flask_redis_k8s/redis.yml \
  -f flask_redis_k8s/redis-service.yml \
  -f flask_redis_k8s/flask-service.yml
sed 's/image: flask:v2/image: flask:v1/' flask_redis_k8s/flask.yml |
  minikube kubectl -- apply -f -
minikube kubectl -- rollout status deployment/flask-app
minikube kubectl -- get deployments,pods,services
```

Для доступа к сервису `LoadBalancer` в отдельном терминале запускается `minikube tunnel`. Адрес сервиса можно посмотреть командой `minikube kubectl -- get svc service-devops`. Flask показывает версию приложения, счётчик запросов из Redis и имя пода, который ответил.

### Обновление до версии v2

```bash
docker build --build-arg APP_VERSION=v2 -t flask:v2 ./flask_redis
minikube image load flask:v2
minikube kubectl -- apply -f flask_redis_k8s/flask.yml
minikube kubectl -- rollout status deployment/flask-app
minikube kubectl -- get replicasets
```

### Настройка Ingress

```bash
minikube addons enable ingress
minikube kubectl -- rollout status deployment/ingress-nginx-controller -n ingress-nginx
minikube kubectl -- apply -f flask_redis_k8s/ingress.yml
minikube kubectl -- get ingress
curl -fsS --resolve "devops-flask-app.com:80:$(minikube ip)" http://devops-flask-app.com/
```

## Демонстрация результатов

### 1. Запуск Minikube

Узел `minikube` находится в состоянии `Ready`.

![Состояние кластера Minikube](1_minikube_cluster.png)

### 2. Подготовка образов Flask и Redis

В списке образов Minikube видны `flask:v1` и `redis:alpine`.

![Образы Flask и Redis в Minikube](2_kubernetes_images.png)

### 3. Развёртывание приложения

Запущены пять подов Flask и один под Redis. Flask доступен через `LoadBalancer`, а Redis — через внутренний сервис `ClusterIP`.

![Поды и сервисы Kubernetes](3_kubernetes_pods_services.png)

### 4. Проверка Flask через LoadBalancer

Сервис получил внешний адрес. Запросы к Flask возвращают версию `v1`, значение счётчика и имя пода.

![Ответы Flask через LoadBalancer](4_flask_loadbalancer.png)

### 5. Проверка в браузере

В браузере открывается страница Flask со счётчиком запросов.

![Страница Flask в браузере](5_flask_browser.png)

### 6. Обновление приложения через Rolling Update

Kubernetes заменил старые реплики Flask новыми. После обновления приложение возвращает `Version: v2`.

![Проверка обновления Flask до v2](6_flask_rolling_update.png)

### 7. Проверка доступа через Ingress

Запрос с именем `devops-flask-app.com` направляется в сервис Flask и возвращает ответ приложения.

![Проверка правила Ingress](7_flask_ingress.png)
