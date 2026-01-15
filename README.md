# MLOps Inference Service: Drift Detection & Automated Retraining

Цей проєкт представляє собою завершений цикл розгортання та моніторингу моделі машинного навчання в Kubernetes за принципами GitOps.

## Опис інфраструктури

Проєкт побудований на базі мікросервісної архітектури в кластері Kubernetes (Minikube):

* **Inference Service**: FastAPI додаток, що виконує передбачення.
* **Orchestration**: ArgoCD для автоматичного розгортання та синхронізації (GitOps).
* **Monitoring**: Prometheus для збору метрик та Grafana для візуалізації.
* **Logging**: Loki та Promtail для збору та аналізу логів.
* **CI/CD**: GitLab CI для перенавчання моделі та збірки Docker-образів.

---

## Як запустити проєкт

1. **Підготовка середовища**:
Переконайтеся, що Minikube запущений:
```bash
minikube start

```


2. **Розгортання ArgoCD**:
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

```


3. **Запуск автоматизації**:
Застосуйте маніфест додатка, щоб ArgoCD почав відстежувати репозиторій:
```bash
kubectl apply -f argocd/application.yaml

```



---

## Тестування та перевірка

### Як протестувати запит

Сервіс очікує дані у форматі JSON. Використовуйте `curl` для перевірки:

```bash
curl -X POST "http://localhost:8080/predict" \
     -H "Content-Type: application/json" \
     -d '{"data": [15.0]}'

```

*Примітка: Перед цим виконайте `kubectl port-forward svc/aiops-release-helm 8080:80`.*

### Як перевірити спрацювання детектора

Логіка детектора базується на середньому значенні вхідних даних:



Якщо ви відправите значення `15.0`, у відповіді JSON ви побачите `"drift": true`.

### Як перевірити логування

Перевірте логи поду, щоб побачити фіксацію вхідних даних та алерти:

```bash
kubectl logs -l app.kubernetes.io/instance=aiops-release

```

Ви маєте побачити рядок: `🚨 ALERT: Drift detected!`.

---

## Retrain-пайплайн та оновлення моделі

### Як працює Retrain-пайплайн

1. Коли `drift_detector` фіксує аномалію, додаток ініціює виклик **GitLab CI pipeline** через API/Webhook.
2. Пайплайн `retrain-model` у GitLab:
* Завантажує нові дані.
* Перенавчає модель та створює новий артефакт `model.pkl`.
* Збирає новий Docker-образ та пушить його в реєстр.



### Як оновити модель

Завдяки ArgoCD, оновлення відбувається автоматично:

1. Після завершення пайплайну GitLab оновлює тег образу в `helm/values.yaml`.
2. **ArgoCD** помічає зміни в Git-репозиторії.
3. Виконується **Auto-sync**, і кластер оновлює под на нову версію без простою сервісу.

---

## Моніторинг у Grafana

Відкрийте Grafana (`localhost:3001`), щоб побачити:

* **Latency**: Час відповіді моделі на запити.
* **Throughput**: Кількість оброблених передбачень (метрика `http_requests_total`).
* **Drift Count**: Кількість зафіксованих випадків дрейфу даних.