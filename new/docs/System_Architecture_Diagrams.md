# System Architecture Diagrams

## 1. High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Application] --> B[Mobile App]
        B --> C[API Clients]
    end
    
    subgraph "API Gateway Layer"
        D[Load Balancer<br/>NGINX/Traefik]
        E[FastAPI Gateway<br/>:3000]
        F[Authentication Service]
        G[Rate Limiting Service]
        H[Request Router]
    end
    
    subgraph "Model Hosting Layer"
        I[Ollama Service<br/>:8007]
        J[llama.cpp Service<br/>:8155]
        K[Model Registry]
        L[Model Cache]
    end
    
    subgraph "Reliability Layer"
        M[Redis Cache<br/>:6379]
        N[PostgreSQL DB<br/>:5432]
        O[Prometheus<br/>:9090]
        P[Grafana Dashboard<br/>:3001]
    end
    
    subgraph "External Services"
        Q[Trusted APIs]
        R[Knowledge Bases]
        S[Monitoring Services]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    H --> I
    H --> J
    I --> K
    J --> K
    K --> L
    E --> M
    E --> N
    E --> O
    O --> P
    H --> Q
    H --> R
    E --> S
```

## 2. Data Flow Architecture

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API Gateway
    participant A as Auth Service
    participant R as Request Router
    participant O as Ollama
    participant L as llama.cpp
    participant V as Validation Layer
    participant D as Database
    participant M as Monitoring
    
    C->>G: HTTP Request
    G->>A: Authenticate Token
    A-->>G: Token Valid
    G->>R: Route Request
    R->>R: Select Model
    R->>O: Forward Request
    O-->>R: Model Response
    R->>V: Validate Response
    V-->>R: Validation OK
    R->>D: Log Interaction
    R->>M: Send Metrics
    R-->>G: Processed Response
    G-->>C: HTTP Response
```

## 3. Security Architecture

```mermaid
graph TB
    subgraph "Security Layers"
        A[Network Security<br/>TLS 1.3]
        B[Authentication<br/>JWT + API Keys]
        C[Authorization<br/>RBAC]
        D[Input Validation<br/>Pydantic Schemas]
        E[Output Sanitization<br/>Content Filters]
        F[Audit Logging<br/>Structured Logs]
    end
    
    subgraph "Threat Protection"
        G[Rate Limiting<br/>Redis-based]
        H[DDoS Protection<br/>Circuit Breakers]
        I[Input Sanitization<br/>XSS Prevention]
        J[Prompt Injection<br/>Detection]
        K[Hallucination<br/>Detection]
    end
    
    subgraph "Compliance"
        L[GDPR Compliance]
        M[Data Encryption<br/>At Rest & In Transit]
        N[Access Controls<br/>Least Privilege]
        O[Regular Audits<br/>Security Scans]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    G --> H
    H --> I
    I --> J
    J --> K
    
    L --> M
    M --> N
    N --> O
```

## 4. Deployment Architecture

```mermaid
graph TB
    subgraph "Production Environment"
        subgraph "Web Servers"
            A[NGINX Load Balancer]
            B[FastAPI Instance 1]
            C[FastAPI Instance 2]
            D[FastAPI Instance 3]
        end
        
        subgraph "Model Servers"
            E[Ollama Server 1]
            F[Ollama Server 2]
            G[llama.cpp Server 1]
            H[llama.cpp Server 2]
        end
        
        subgraph "Data Layer"
            I[PostgreSQL Primary]
            J[PostgreSQL Replica]
            K[Redis Cluster]
            L[File Storage]
        end
        
        subgraph "Monitoring"
            M[Prometheus]
            N[Grafana]
            O[AlertManager]
            P[Log Aggregation]
        end
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    B --> F
    C --> G
    C --> H
    D --> E
    D --> F
    
    B --> I
    C --> I
    D --> I
    I --> J
    
    B --> K
    C --> K
    D --> K
    
    E --> L
    F --> L
    G --> L
    H --> L
    
    B --> M
    C --> M
    D --> M
    M --> N
    M --> O
    M --> P
```

## 5. Microservices Communication

```mermaid
graph TB
    subgraph "API Gateway Services"
        A[Request Handler]
        B[Authentication Service]
        C[Rate Limiting Service]
        D[Model Router Service]
        E[Validation Service]
        F[Logging Service]
    end
    
    subgraph "Model Services"
        G[Ollama Service]
        H[llama.cpp Service]
        I[Model Registry Service]
        J[Model Cache Service]
    end
    
    subgraph "Data Services"
        K[User Service]
        L[Session Service]
        M[Analytics Service]
        N[Configuration Service]
    end
    
    subgraph "External Services"
        O[Monitoring Service]
        P[Alert Service]
        Q[Backup Service]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    D --> G
    D --> H
    G --> I
    H --> I
    I --> J
    
    A --> K
    A --> L
    A --> M
    A --> N
    
    A --> O
    O --> P
    N --> Q
    
    A --> F
    F --> M
```

## 6. Error Handling and Recovery

```mermaid
stateDiagram-v2
    [*] --> Healthy
    Healthy --> ModelUnavailable: Model Down
    Healthy --> RateLimited: Too Many Requests
    Healthy --> ValidationError: Invalid Input
    Healthy --> AuthError: Authentication Failed
    
    ModelUnavailable --> FallbackMode: Try Alternative
    RateLimited --> QueueRequest: Wait Period
    ValidationError --> ReturnError: Client Fix
    AuthError --> ReturnError: Re-authenticate
    
    FallbackMode --> Healthy: Model Restored
    QueueRequest --> Healthy: Rate Limit Reset
    ReturnError --> Healthy: Issue Resolved
    
    ModelUnavailable --> CircuitOpen: Repeated Failures
    CircuitOpen --> HalfOpen: Timeout Period
    HalfOpen --> Healthy: Success Test
    HalfOpen --> CircuitOpen: Failure Test
```

## 7. Monitoring and Observability

```mermaid
graph TB
    subgraph "Metrics Collection"
        A[Application Metrics]
        B[System Metrics]
        C[Model Performance]
        D[User Behavior]
    end
    
    subgraph "Monitoring Stack"
        E[Prometheus]
        F[Grafana]
        G[AlertManager]
        H[Custom Dashboards]
    end
    
    subgraph "Logging Stack"
        I[Structured Logs]
        J[Log Aggregation]
        K[Log Analysis]
        L[Alert Rules]
    end
    
    subgraph "Tracing Stack"
        M[Request Tracing]
        N[Performance Tracing]
        O[Error Tracing]
        P[Distributed Tracing]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    F --> H
    
    I --> J
    J --> K
    K --> L
    
    M --> N
    N --> O
    O --> P
```

## 8. Scaling Architecture

```mermaid
graph TB
    subgraph "Horizontal Scaling"
        A[Load Balancer]
        B[API Gateway 1]
        C[API Gateway 2]
        D[API Gateway N]
    end
    
    subgraph "Model Scaling"
        E[Model Router]
        F[Ollama Instance 1]
        G[Ollama Instance 2]
        H[llama.cpp Instance 1]
        I[llama.cpp Instance 2]
    end
    
    subgraph "Data Scaling"
        J[Database Cluster]
        K[Redis Cluster]
        L[Cache Layer]
        M[Session Store]
    end
    
    subgraph "Auto Scaling"
        N[CPU/Memory Monitoring]
        O[Request Rate Monitoring]
        P[Auto Scaling Rules]
        Q[Container Orchestration]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    B --> J
    C --> J
    D --> J
    
    B --> K
    C --> K
    D --> K
    
    N --> O
    O --> P
    P --> Q
    Q --> A
    Q --> E
```

## 9. Development Workflow

```mermaid
graph LR
    A[Developer] --> B[Git Push]
    B --> C[CI/CD Pipeline]
    C --> D[Build & Test]
    D --> E[Security Scan]
    E --> F[Deploy to Staging]
    F --> G[Integration Tests]
    G --> H[Performance Tests]
    H --> I[Manual Review]
    I --> J[Deploy to Production]
    J --> K[Health Checks]
    K --> L[Monitoring]
    L --> M[Rollback if Needed]
    
    M --> N[Success]
    M --> O[Failure Analysis]
    O --> P[Hotfix]
    P --> B
```

## 10. Technology Stack Integration

```mermaid
graph TB
    subgraph "Frontend Technologies"
        A[React/Next.js]
        B[TypeScript]
        C[Tailwind CSS]
        D[WebSocket Client]
    end
    
    subgraph "Backend Technologies"
        E[FastAPI]
        F[Python 3.11+]
        G[Uvicorn]
        H[Pydantic]
    end
    
    subgraph "Model Technologies"
        I[Ollama]
        J[llama.cpp]
        K[Transformers]
        L[LangChain]
    end
    
    subgraph "Data Technologies"
        M[PostgreSQL]
        N[Redis]
        O[Prisma ORM]
        P[SQLAlchemy]
    end
    
    subgraph "DevOps Technologies"
        Q[Docker]
        R[Docker Compose]
        S[Prometheus]
        T[Grafana]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> I
    E --> J
    F --> K
    F --> L
    
    E --> M
    E --> N
    E --> O
    E --> P
    
    E --> Q
    Q --> R
    E --> S
    S --> T
```