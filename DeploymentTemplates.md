# 🚀 Детальное Проектирование: Deployment Templates (Docker + Kubernetes + CI/CD)

Deployment Templates — это **система развёртывания** фреймворка. Обеспечивает готовую инфраструктуру для запуска приложения в development, staging и production окружениях.

---

## 1. 📐 Архитектура Deployment System

```
┌─────────────────────────────────────────────────────────────────────────┐
│                   DEPLOYMENT SYSTEM ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Deployment Targets                                                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │
│  │  Local      │ │  Docker     │ │  Kubernetes │ │  Cloud      │       │
│  │  (dev)      │ │  Compose    │ │  Cluster    │ │  (AWS/GCP)  │       │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Deployment Templates                                                   │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Docker Templates                                                 │  │
│  │  • Dockerfile (multi-stage)                                       │  │
│  │  • docker-compose.yml (dev/test/prod)                             │  │
│  │  • .dockerignore                                                  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Kubernetes Templates                                             │  │
│  │  • Deployment                                                     │  │
│  │  • Service                                                        │  │
│  │  • ConfigMap                                                      │  │
│  │  • Secret                                                         │  │
│  │  • Ingress                                                        │  │
│  │  • HPA (Auto-scaling)                                             │  │
│  │  • PodDisruptionBudget                                            │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  CI/CD Pipelines                                                  │  │
│  │  • GitHub Actions                                                 │  │
│  │  • GitLab CI                                                      │  │
│  │  • Jenkins                                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Deployment Utilities                                                   │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Helm Charts                                                      │  │
│  │  • Chart.yaml                                                     │  │
│  │  • values.yaml (dev/staging/prod)                                 │  │
│  │  • templates/                                                     │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Monitoring Setup                                                 │  │
│  │  • Prometheus config                                              │  │
│  │  • Grafana dashboards                                             │  │
│  │  • AlertManager rules                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Logging Setup                                                    │  │
│  │  • ELK Stack config                                               │  │
│  │  • Loki config                                                    │  │
│  │  • Fluentd config                                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🐳 Docker Templates

### 2.1. Multi-Stage Dockerfile

```dockerfile
# ============================================
# Dockerfile (Multi-Stage Build)
# ============================================

# ─────────────────────────────────────────────────────────────────────────
# Stage 1: Builder
# ─────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY pyproject.toml poetry.lock* ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir poetry && \
    poetry config virtualenvs.create false && \
    poetry install --no-dev --no-interaction --no-ansi

# ─────────────────────────────────────────────────────────────────────────
# Stage 2: Production
# ─────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim as production

# Create non-root user for security
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

# Copy dependencies from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=appuser:appgroup . .

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PATH="/app/.venv/bin:$PATH"

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Expose port
EXPOSE 8000

# Entry point
ENTRYPOINT ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# ─────────────────────────────────────────────────────────────────────────
# Stage 3: Development
# ─────────────────────────────────────────────────────────────────────────
FROM production as development

# Install dev dependencies
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
RUN pip install --no-cache-dir pytest pytest-asyncipytest-cov ruff mypy

# Switch back to root for development
USER root

# Override entry point for development
ENTRYPOINT ["pyapifw", "dev", "run", "--reload"]
```

### 2.2. Docker Compose (Development)

```yaml
# ============================================
# docker-compose.yml (Development)
# ============================================

version: '3.8'

services:
  # ──────────────────────────────────────────────────────────────────────
  # API Service
  # ──────────────────────────────────────────────────────────────────────
  api:
    build:
      context: .
      dockerfile: Dockerfile
      target: development
    ports:
      - "8000:8000"
    volumes:
      - .:/app
      - /app/__pycache__
    environment:
      - ENVIRONMENT=development
      - DEBUG=true
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/app_dev
      - REDIS_URL=redis://redis:6379/0
      - JWT_SECRET=dev-secret-key-min-32-characters-long
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: pyapifw dev run --reload --host 0.0.0.0 --port 8000

  # ──────────────────────────────────────────────────────────────────────
  # Worker Service
  # ──────────────────────────────────────────────────────────────────────
  worker:
    build:
      context: .
      dockerfile: Dockerfile
      target: development
    volumes:
      - .:/app
    environment:
      - ENVIRONMENT=development
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/app_dev
      - REDIS_URL=redis://redis:6379/1
    depends_on:
      - db
      - redis
    command: pyapifw worker start --queues default,critical --workers 2

  # ──────────────────────────────────────────────────────────────────────
  # PostgreSQL Database
  # ──────────────────────────────────────────────────────────────────────
  db:
    image: postgres:15-alpine
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=app_dev
    volumes:
      - postgres_data_dev:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

  # ──────────────────────────────────────────────────────────────────────
  # Redis Cache
  # ──────────────────────────────────────────────────────────────────────
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data_dev:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  # ──────────────────────────────────────────────────────────────────────
  # pgAdmin (Database UI)
  # ──────────────────────────────────────────────────────────────────────
  pgadmin:
    image: dpage/pgadmin4:latest
    ports:
      - "8080:80"
    environment:
      - PGADMIN_DEFAULT_EMAIL=admin@example.com
      - PGADMIN_DEFAULT_PASSWORD=admin
    depends_on:
      - db

  # ──────────────────────────────────────────────────────────────────────
  # Prometheus (Metrics)
  # ──────────────────────────────────────────────────────────────────────
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'

  # ──────────────────────────────────────────────────────────────────────
  # Grafana (Dashboards)
  # ──────────────────────────────────────────────────────────────────────
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources
    depends_on:
      - prometheus

volumes:
  postgres_data_dev:
  redis_data_dev:
  prometheus_data:
  grafana_data:

networks:
  default:
    name: pyapifw_dev
```

### 2.3. Docker Compose (Production)

```yaml
# ============================================
# docker-compose.prod.yml
# ============================================

version: '3.8'

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - JWT_SECRET=${JWT_SECRET}
    depends_on:
      - db
      - redis
    restart: unless-stopped
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1.0'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  worker:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
    depends_on:
      - db
      - redis
    restart: unless-stopped
    deploy:
      replicas: 2
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=${DB_NAME}
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data_prod:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - api
    restart: unless-stopped

volumes:
  postgres_data_prod:
  redis_data_prod:

networks:
  default:
    name: pyapifw_prod
    driver: bridge
```

### 2.4. .dockerignore

```
# ============================================
# .dockerignore
# ============================================

# Git
.git
.gitignore
.gitattributes

# Python
__pycache__
*.py[cod]
*$py.class
*.so
.Python
*.egg
*.egg-info
.eggs
.pytest_cache
.coverage
htmlcov
.tox
.nox
.mypy_cache

# IDE
.idea
.vscode
*.swp
*.swo
*~

# Environment
.env
.env.*
!.env.example
.venv
venv
ENV

# Documentation
docs/
*.md
!README.md
mkdocs.yml

# Tests
tests/
test_*.py
*_test.py

# Docker
Dockerfile*
docker-compose*.yml
.dockerignore

# Kubernetes
k8s/
helm/
*.yaml
!config.yaml

# CI/CD
.github/
.gitlab-ci.yml
Jenkinsfile

# Misc
*.log
*.tmp
.DS_Store
Thumbs.db
```

---

## 3. ☸️ Kubernetes Templates

### 3.1. Deployment Manifest

```yaml
# ============================================
# k8s/deployment.yaml
# ============================================

apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Values.app.name }}
  namespace: {{ .Release.Namespace }}
  labels:
    app: {{ .Values.app.name }}
    version: {{ .Values.app.version }}
    environment: {{ .Values.environment }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Values.app.name }}
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: {{ .Values.app.name }}
        version: {{ .Values.app.version }}
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8000"
        prometheus.io/path: "/metrics"
    spec:
      serviceAccountName: {{ .Values.app.name }}
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
      containers:
        - name: api
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - name: http
              containerPort: 8000
              protocol: TCP
          env:
            - name: ENVIRONMENT
              value: {{ .Values.environment }}
            - name: DEBUG
              value: "false"
          envFrom:
            - configMapRef:
                name: {{ .Values.app.name }}-config
            - secretRef:
                name: {{ .Values.app.name }}-secrets
          resources:
            requests:
              cpu: {{ .Values.resources.requests.cpu }}
              memory: {{ .Values.resources.requests.memory }}
            limits:
              cpu: {{ .Values.resources.limits.cpu }}
              memory: {{ .Values.resources.limits.memory }}
          livenessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 30
            periodSeconds: 30
            timeoutSeconds: 10
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /ready
              port: http
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 3
          volumeMounts:
            - name: tmp
              mountPath: /tmp
            - name: config
              mountPath: /app/config
              readOnly: true
        - name: worker
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          command: ["pyapifw", "worker", "start"]
          envFrom:
            - configMapRef:
                name: {{ .Values.app.name }}-config
            - secretRef:
                name: {{ .Values.app.name }}-secrets
          resources:
            requests:
              cpu: {{ .Values.worker.resources.requests.cpu }}
              memory: {{ .Values.worker.resources.requests.memory }}
            limits:
              cpu: {{ .Values.worker.resources.limits.cpu }}
              memory: {{ .Values.worker.resources.limits.memory }}
      volumes:
        - name: tmp
          emptyDir: {}
        - name: config
          configMap:
            name: {{ .Values.app.name }}-config
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
            - weight: 100
              podAffinityTerm:
                labelSelector:
                  matchLabels:
                    app: {{ .Values.app.name }}
                topologyKey: kubernetes.io/hostname
      tolerations:
        - key: "dedicated"
          operator: "Equal"
          value: "app"
          effect: "NoSchedule"
```

### 3.2. Service Manifest

```yaml
# ============================================
# k8s/service.yaml
# ============================================

apiVersion: v1
kind: Service
metadata:
  name: {{ .Values.app.name }}
  namespace: {{ .Release.Namespace }}
  labels:
    app: {{ .Values.app.name }}
  annotations:
    prometheus.io/scrape: "true"
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: http
      protocol: TCP
      name: http
  selector:
    app: {{ .Values.app.name }}
---
apiVersion: v1
kind: Service
metadata:
  name: {{ .Values.app.name }}-internal
  namespace: {{ .Release.Namespace }}
  labels:
    app: {{ .Values.app.name }}
spec:
  type: ClusterIP
  ports:
    - port: 8000
      targetPort: http
      protocol: TCP
      name: http
  selector:
    app: {{ .Values.app.name }}
```

### 3.3. ConfigMap & Secrets

```yaml
# ============================================
# k8s/configmap.yaml
# ============================================

apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Values.app.name }}-config
  namespace: {{ .Release.Namespace }}
data:
  ENVIRONMENT: {{ .Values.environment | quote }}
  DEBUG: "false"
  LOG_LEVEL: {{ .Values.logging.level | quote }}
  LOG_FORMAT: "json"
  SERVER_HOST: "0.0.0.0"
  SERVER_PORT: "8000"
  DATABASE_ECHO: "false"
  DATABASE_POOL_SIZE: "10"
  REDIS_DB: "0"
  TASKS_ENABLED: "true"
  METRICS_ENABLED: "true"
  TRACING_ENABLED: {{ .Values.tracing.enabled | quote }}
---
# ============================================
# k8s/secrets.yaml (Template - use external secrets manager in prod)
# ============================================

apiVersion: v1
kind: Secret
metadata:
  name: {{ .Values.app.name }}-secrets
  namespace: {{ .Release.Namespace }}
type: Opaque
stringData:
  DATABASE_URL: {{ .Values.secrets.databaseUrl | quote }}
  REDIS_PASSWORD: {{ .Values.secrets.redisPassword | quote }}
  JWT_SECRET: {{ .Values.secrets.jwtSecret | quote }}
  API_KEY: {{ .Values.secrets.apiKey | quote }}
```

### 3.4. Ingress Manifest

```yaml
# ============================================
# k8s/ingress.yaml
# ============================================

apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: {{ .Values.app.name }}
  namespace: {{ .Release.Namespace }}
  labels:
    app: {{ .Values.app.name }}
  annotations:
    kubernetes.io/ingress.class: nginx
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/proxy-body-size: "50m"
    nginx.ingress.kubernetes.io/proxy-connect-timeout: "30"
    nginx.ingress.kubernetes.io/proxy-read-timeout: "30"
    nginx.ingress.kubernetes.io/rate-limit: "100"
    nginx.ingress.kubernetes.io/rate-limit-window: "1m"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
    - hosts:
        - {{ .Values.ingress.host }}
      secretName: {{ .Values.app.name }}-tls
  rules:
    - host: {{ .Values.ingress.host }}
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: {{ .Values.app.name }}
                port:
                  number: 8000
```

### 3.5. Horizontal Pod Autoscaler

```yaml
# ============================================
# k8s/hpa.yaml
# ============================================

apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {{ .Values.app.name }}-hpa
  namespace: {{ .Release.Namespace }}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {{ .Values.app.name }}
  minReplicas: {{ .Values.autoscaling.minReplicas }}
  maxReplicas: {{ .Values.autoscaling.maxReplicas }}
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Percent
          value: 10
          periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
        - type: Percent
          value: 100
          periodSeconds: 15
        - type: Pods
          value: 4
          periodSeconds: 15
      selectPolicy: Max
```

### 3.6. Pod Disruption Budget

```yaml
# ============================================
# k8s/pdb.yaml
# ============================================

apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: {{ .Values.app.name }}-pdb
  namespace: {{ .Release.Namespace }}
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: {{ .Values.app.name }}
```

### 3.7. Network Policy

```yaml
# ============================================
# k8s/networkpolicy.yaml
# ============================================

apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: {{ .Values.app.name }}-network-policy
  namespace: {{ .Release.Namespace }}
spec:
  podSelector:
    matchLabels:
      app: {{ .Values.app.name }}
  policyTypes:
    - Ingress
    - Egress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              name: ingress-nginx
      ports:
        - protocol: TCP
          port: 8000
    - from:
        - podSelector:
            matchLabels:
              app: {{ .Values.app.name }}
      ports:
        - protocol: TCP
          port: 8000
  egress:
    - to:
        - namespaceSelector: {}
      ports:
        - protocol: TCP
          port: 5432
        - protocol: TCP
          port: 6379
        - protocol: TCP
          port: 443
        - protocol: TCP
          port: 80
```

---

## 4. 📊 Helm Chart

### 4.1. Chart Structure

```
helm/
└── pyapifw/
    ├── Chart.yaml
    ├── values.yaml
    ├── values-dev.yaml
    ├── values-staging.yaml
    ├── values-prod.yaml
    └── templates/
        ├── _helpers.tpl
        ├── deployment.yaml
        ├── service.yaml
        ├── configmap.yaml
        ├── secrets.yaml
        ├── ingress.yaml
        ├── hpa.yaml
        ├── pdb.yaml
        ├── networkpolicy.yaml
        ├── serviceaccount.yaml
        └── tests/
            └── test-connection.yaml
```

### 4.2. Chart.yaml

```yaml
# ============================================
# helm/pyapifw/Chart.yaml
# ============================================

apiVersion: v2
name: pyapifw
description: A Helm chart for PyApiFw applications
type: application
version: 1.0.0
appVersion: "1.0.0"
keywords:
  - python
  - api
  - framework
  - fastapi
  - async
home: https://github.com/pyapifw/pyapifw
sources:
  - https://github.com/pyapifw/pyapifw
maintainers:
  - name: PyApiFw Team
    email: team@pyapifw.com
dependencies:
  - name: postgresql
    version: "12.0.0"
    repository: "https://charts.bitnami.com/bitnami"
    condition: postgresql.enabled
  - name: redis
    version: "17.0.0"
    repository: "https://charts.bitnami.com/bitnami"
    condition: redis.enabled
  - name: prometheus
    version: "25.0.0"
    repository: "https://prometheus-community.github.io/helm-charts"
    condition: prometheus.enabled
```

### 4.3. values-prod.yaml

```yaml
# ============================================
# helm/pyapifw/values-prod.yaml
# ============================================

environment: production

replicaCount: 3

image:
  repository: myregistry/pyapifw-app
  tag: latest
  pullPolicy: Always

service:
  type: ClusterIP
  port: 8000

ingress:
  enabled: true
  host: api.example.com
  tls: true
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"

resources:
  requests:
    cpu: "500m"
    memory: "256Mi"
  limits:
    cpu: "1000m"
    memory: "512Mi"

worker:
  replicaCount: 2
  resources:
    requests:
      cpu: "250m"
      memory: "128Mi"
    limits:
      cpu: "500m"
      memory: "256Mi"

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
  targetMemoryUtilizationPercentage: 80

postgresql:
  enabled: false  # Use external DB in production
  externalUrl: "postgresql://user:pass@db.example.com:5432/app"

redis:
  enabled: false  # Use external Redis in production
  externalUrl: "redis://:password@redis.example.com:6379/0"

prometheus:
  enabled: true
  serviceMonitor:
    enabled: true
    interval: 30s

grafana:
  enabled: true
  adminPassword: "change-me"

logging:
  level: INFO
  format: json

tracing:
  enabled: true
  endpoint: "http://jaeger:14268/api/traces"
  sampleRate: 0.1

secrets:
  create: false  # Use external secrets manager
  secretName: "pyapifw-secrets"
```

---

## 5. 🔧 CI/CD Pipelines

### 5.1. GitHub Actions

```yaml
# ============================================
# .github/workflows/ci.yml
# ============================================

name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]
  release:
    types: [published]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  # ──────────────────────────────────────────────────────────────────────
  # Lint & Format
  # ──────────────────────────────────────────────────────────────────────
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install ruff mypy
      
      - name: Run linter
        run: ruff check .
      
      - name: Run type checker
        run: mypy .

  # ──────────────────────────────────────────────────────────────────────
  # Test
  # ──────────────────────────────────────────────────────────────────────
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15-alpine
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install poetry
          poetry install --with dev
      
      - name: Run tests
        run: |
          poetry run pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml

  # ──────────────────────────────────────────────────────────────────────
  # Build & Push Docker Image
  # ──────────────────────────────────────────────────────────────────────
  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    if: github.event_name == 'release' || github.ref == 'refs/heads/main'
    permissions:
      contents: read
      packages: write
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3
      
      - name: Login to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=ref,event=branch
            type=ref,event=pr
            type=semver,pattern={{version}}
            type=semver,pattern={{major}}.{{minor}}
            type=sha
      
      - name: Build and push
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # ──────────────────────────────────────────────────────────────────────
  # Deploy to Staging
  # ──────────────────────────────────────────────────────────────────────
  deploy-staging:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/develop'
    environment: staging
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Helm
        uses: azure/setup-helm@v3
        with:
          version: v3.12.0
      
      - name: Configure kubectl
        uses: azure/k8s-set-context@v3
        with:
          kubeconfig: ${{ secrets.KUBE_CONFIG_STAGING }}
      
      - name: Deploy to staging
        run: |
          helm upgrade --install pyapifw ./helm/pyapifw \
            --namespace staging \
            --create-namespace \
            --values helm/pyapifw/values-staging.yaml \
            --set image.tag=${{ github.sha }} \
            --wait --timeout 5m

  # ──────────────────────────────────────────────────────────────────────
  # Deploy to Production
  # ──────────────────────────────────────────────────────────────────────
  deploy-prod:
    needs: build
    runs-on: ubuntu-latest
    if: github.event_name == 'release'
    environment: production
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Helm
        uses: azure/setup-helm@v3
        with:
          version: v3.12.0
      
      - name: Configure kubectl
        uses: azure/k8s-set-context@v3
        with:
          kubeconfig: ${{ secrets.KUBE_CONFIG_PROD }}
      
      - name: Deploy to production
        run: |
          helm upgrade --install pyapifw ./helm/pyapifw \
            --namespace production \
            --create-namespace \
            --values helm/pyapifw/values-prod.yaml \
            --set image.tag=${{ github.event.release.tag_name }} \
            --wait --timeout 10m
      
      - name: Run smoke tests
        run: |
          python tests/smoke/test_production.py
```

### 5.2. GitLab CI

```yaml
# ============================================
# .gitlab-ci.yml
# ============================================

stages:
  - lint
  - test
  - build
  - deploy-staging
  - deploy-prod

variables:
  PYTHON_VERSION: "3.11"
  DOCKER_REGISTRY: registry.gitlab.com
  IMAGE_NAME: $CI_PROJECT_PATH

# ──────────────────────────────────────────────────────────────────────
# Lint
# ──────────────────────────────────────────────────────────────────────
lint:
  stage: lint
  image: python:${PYTHON_VERSION}-slim
  script:
    - pip install ruff mypy
    - ruff check .
    - mypy .
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == "main"

# ──────────────────────────────────────────────────────────────────────
# Test
# ──────────────────────────────────────────────────────────────────────
test:
  stage: test
  image: python:${PYTHON_VERSION}-slim
  services:
    - postgres:15-alpine
    - redis:7-alpine
  variables:
    POSTGRES_DB: test_db
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: postgres
    DATABASE_URL: postgresql://postgres:postgres@postgres:5432/test_db
    REDIS_URL: redis://redis:6379/0
  before_script:
    - pip install poetry
    - poetry install --with dev
  script:
    - poetry run pytest --cov=app --cov-report=xml
  coverage: '/TOTAL.*\s+(\d+%)/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: coverage.xml
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == "main"

# ──────────────────────────────────────────────────────────────────────
# Build
# ──────────────────────────────────────────────────────────────────────
build:
  stage: build
  image: docker:24
  services:
    - docker:24-dind
  before_script:
    - docker login -u $CI_REGISTRY_USER -p $CI_REGISTRY_PASSWORD $CI_REGISTRY
  script:
    - docker build -t $DOCKER_REGISTRY/$IMAGE_NAME:$CI_COMMIT_SHA .
    - docker push $DOCKER_REGISTRY/$IMAGE_NAME:$CI_COMMIT_SHA
    - docker tag $DOCKER_REGISTRY/$IMAGE_NAME:$CI_COMMIT_SHA $DOCKER_REGISTRY/$IMAGE_NAME:latest
    - docker push $DOCKER_REGISTRY/$IMAGE_NAME:latest
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
    - if: $CI_COMMIT_TAG

# ──────────────────────────────────────────────────────────────────────
# Deploy Staging
# ──────────────────────────────────────────────────────────────────────
deploy-staging:
  stage: deploy-staging
  image: alpine/helm:3.12.0
  script:
    - helm upgrade --install pyapifw ./helm/pyapifw
        --namespace staging
        --create-namespace
        --values helm/pyapifw/values-staging.yaml
        --set image.tag=$CI_COMMIT_SHA
  environment:
    name: staging
    url: https://staging.example.com
  rules:
    - if: $CI_COMMIT_BRANCH == "develop"

# ──────────────────────────────────────────────────────────────────────
# Deploy Production
# ──────────────────────────────────────────────────────────────────────
deploy-prod:
  stage: deploy-prod
  image: alpine/helm:3.12.0
  script:
    - helm upgrade --install pyapifw ./helm/pyapifw
        --namespace production
        --create-namespace
        --values helm/pyapifw/values-prod.yaml
        --set image.tag=$CI_COMMIT_TAG
  environment:
    name: production
    url: https://api.example.com
  rules:
    - if: $CI_COMMIT_TAG
  when: manual
```

---

## 6. 📊 Monitoring & Observability

### 6.1. Prometheus Configuration

```yaml
# ============================================
# monitoring/prometheus.yml
# ============================================

global:
  scrape_interval: 15s
  evaluation_interval: 15s

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

rule_files:
  - "alerts.yml"

scrape_configs:
  - job_name: 'pyapifw'
    static_configs:
      - targets: ['api:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']

  - job_name: 'redis'
    static_configs:
      - targets: ['redis-exporter:9121']

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres-exporter:9187']
```

### 6.2. Grafana Dashboard (JSON Template)

```json
{
  "dashboard": {
    "title": "PyApiFw Application Dashboard",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{path}}"
          }
        ]
      },
      {
        "title": "Request Latency (p95)",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "p95"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])",
            "legendFormat": "5xx errors"
          }
        ]
      },
      {
        "title": "Active Connections",
        "type": "gauge",
        "targets": [
          {
            "expr": "http_requests_in_progress",
            "legendFormat": "In Progress"
          }
        ]
      },
      {
        "title": "Task Queue Size",
        "type": "graph",
        "targets": [
          {
            "expr": "task_queue_size",
            "legendFormat": "{{queue}}"
          }
        ]
      }
    ]
  }
}
```

### 6.3. Alert Rules

```yaml
# ============================================
# monitoring/alerts.yml
# ============================================

groups:
  - name: pyapifw-alerts
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors per second"

      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"
          description: "p95 latency is {{ $value }} seconds"

      - alert: PodCrashLooping
        expr: rate(kube_pod_container_status_restarts_total[15m]) > 0
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Pod is crash looping"
          description: "Pod {{ $labels.pod }} is restarting frequently"

      - alert: HighMemoryUsage
        expr: container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.9
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage"
          description: "Memory usage is above 90%"

      - alert: HighCPUUsage
        expr: rate(container_cpu_usage_seconds_total[5m]) / container_spec_cpu_quota * 100000 > 0.9
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage"
          description: "CPU usage is above 90%"
```

---

## 7. 📁 Структура Модуля Deployment

```
deploy/
├── docker/
│   ├── Dockerfile
│   ├── Dockerfile.dev
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── .dockerignore
├── k8s/
│   ├── base/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── configmap.yaml
│   │   └── secrets.yaml
│   ├── overlays/
│   │   ├── dev/
│   │   ├── staging/
│   │   └── prod/
│   └── kustomization.yaml
├── helm/
│   └── pyapifw/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── values-dev.yaml
│       ├── values-staging.yaml
│       ├── values-prod.yaml
│       └── templates/
├── ci/
│   ├── github-actions/
│   │   ├── ci.yml
│   │   └── cd.yml
│   ├── gitlab-ci.yml
│   └── jenkins/
│       └── Jenkinsfile
├── monitoring/
│   ├── prometheus.yml
│   ├── alerts.yml
│   ├── grafana/
│   │   ├── dashboards/
│   │   └── datasources/
│   └── loki/
│       └── loki-config.yml
├── scripts/
│   ├── deploy.sh
│   ├── rollback.sh
│   ├── health-check.sh
│   └── backup.sh
└── README.md
```

---

## 8. ⚙️ Конфигурация Deployment

```yaml
# config.deploy.yaml
deployment:
  # Docker
  docker:
    registry: ghcr.io
    image_name: pyapifw/app
    build_args:
      - PYTHON_VERSION=3.11
  
  # Kubernetes
  kubernetes:
    namespace: pyapifw
    service_account: pyapifw-sa
    resource_limits:
      cpu: "1000m"
      memory: "512Mi"
    resource_requests:
      cpu: "500m"
      memory: "256Mi"
  
  # Autoscaling
  autoscaling:
    enabled: true
    min_replicas: 2
    max_replicas: 10
    target_cpu: 70
    target_memory: 80
  
  # Health Checks
  health:
    liveness:
      path: /health
      interval: 30s
      timeout: 10s
    readiness:
      path: /ready
      interval: 10s
      timeout: 5s
  
  # Security
  security:
    run_as_non_root: true
    read_only_root_filesystem: true
    allow_privilege_escalation: false
  
  # Logging
  logging:
    driver: json-file
    max_size: 10m
    max_file: 3
  
  # Backup
  backup:
    enabled: true
    schedule: "0 2 * * *"
    retention_days: 30
```

---

## 9. ✅ Чеклист Готовности Deployment Templates

- [ ] Multi-stage Dockerfile
- [ ] Docker Compose (dev/prod)
- [ ] .dockerignore
- [ ] Kubernetes Deployment manifest
- [ ] Kubernetes Service manifest
- [ ] Kubernetes ConfigMap & Secrets
- [ ] Kubernetes Ingress
- [ ] Horizontal Pod Autoscaler
- [ ] Pod Disruption Budget
- [ ] Network Policy
- [ ] Helm Chart (values for dev/staging/prod)
- [ ] GitHub Actions CI/CD
- [ ] GitLab CI pipeline
- [ ] Prometheus configuration
- [ ] Grafana dashboards
- [ ] Alert rules
- [ ] Deployment scripts
- [ ] Documentation

---

## 10. 🎉 Финальное Резюме

**Все компоненты фреймворка спроектированы:**

1. ✅ Core & DI System
2. ✅ Decorator System
3. ✅ Middleware Pipeline
4. ✅ REST Adapter
5. ✅ Validation Layer
6. ✅ Task System
7. ✅ Configuration System
8. ✅ Error Handling System
9. ✅ Testing Framework
10. ✅ CLI Tool
11. ✅ Documentation Generator
12. ✅ Deployment Templates

**Фреймворк готов к реализации!** 🚀

Это полный дизайн современного Python API фреймворка с:
- Минимальным boilerplate кодом
- Мультипротокольной поддержкой (REST/GraphQL/gRPC)
- Встроенной системой задач
- Полной наблюдаемостью
- Готовым CI/CD
- Production-ready деплоем

**Следующий шаг:** Начать реализацию кода по этим спецификациям! 🐍
