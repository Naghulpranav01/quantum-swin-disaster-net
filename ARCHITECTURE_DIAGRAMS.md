# DisasterClassifier - UML & System Diagrams

## 1. Use Case Diagram

```mermaid
graph TB
    subgraph Emergency["Emergency Operations Center"]
        Analyst["Disaster Analysts"]
        Admin["System Admin"]
        DataSci["Data Scientists"]
    end
    
    subgraph IoT["External Systems"]
        Sensors["IoT Sensors"]
        Satellite["Satellite Systems"]
    end
    
    subgraph System["DisasterClassifier System"]
        Submit["Submit Disaster Image"]
        View["View Real-time Classification"]
        Alert["Receive Risk Alerts"]
        Historical["Access Historical Data"]
        Reports["Download Reports"]
        Config["Manage Configuration"]
        Health["Monitor System Health"]
        Models["Manage Model Versions"]
        Scale["Scale Services"]
        Train["Train Models"]
        UpdateWeights["Update Ensemble Weights"]
        Metrics["View Performance Metrics"]
    end
    
    Analyst -->|submits images| Submit
    Analyst -->|views results| View
    Analyst -->|gets alerted| Alert
    Analyst -->|accesses archive| Historical
    Analyst -->|exports| Reports
    
    Sensors -->|streams data| Submit
    Satellite -->|sends imagery| Submit
    
    Admin -->|configures| Config
    Admin -->|monitors| Health
    Admin -->|manages| Models
    Admin -->|scales services| Scale
    
    DataSci -->|trains| Train
    DataSci -->|optimizes| UpdateWeights
    DataSci -->|analyzes| Metrics
```

## 2. Component Diagram (High-Level Architecture)

```mermaid
graph TB
    subgraph Client["Client Applications"]
        WebUI["Web UI Dashboard"]
        MobileApp["Mobile App"]
        CLI["CLI Tool"]
    end
    
    subgraph Gateway["API Gateway Layer"]
        Gateway["Kong/AWS API Gateway"]
    end
    
    subgraph Orchestration["Service Orchestration"]
        ServiceMesh["Service Mesh (Istio)"]
        LoadBalancer["Load Balancer"]
    end
    
    subgraph MessageQueue["Message Queue Layer"]
        Queue["RabbitMQ/Kafka Cluster"]
    end
    
    subgraph Services["Microservices"]
        ImageIntake["Image Intake Service"]
        Preprocess["Preprocessing Service"]
        Ensemble["Ensemble Service"]
    end
    
    subgraph Models["ML Model Services"]
        CNN["CNN Service"]
        Quantum["Quantum Service"]
        SVM["SVM Service"]
        ConvexQtm["Convex-Quantum Service"]
    end
    
    subgraph Support["Support Services"]
        Alert["Alert Service"]
        Persistence["Persistence Service"]
    end
    
    subgraph Data["Data Layer"]
        PostgreSQL["PostgreSQL"]
        Redis["Redis Cache"]
        S3["S3/MinIO Storage"]
    end
    
    subgraph Monitoring["Observability"]
        Prometheus["Prometheus"]
        Grafana["Grafana"]
        ELK["ELK Stack"]
    end
    
    WebUI --> Gateway
    MobileApp --> Gateway
    CLI --> Gateway
    
    Gateway --> ServiceMesh
    ServiceMesh --> LoadBalancer
    LoadBalancer --> Queue
    
    ImageIntake --> Queue
    Preprocess --> Queue
    Ensemble --> Queue
    
    Queue --> CNN
    Queue --> Quantum
    Queue --> SVM
    Queue --> ConvexQtm
    
    CNN --> Ensemble
    Quantum --> Ensemble
    SVM --> Ensemble
    ConvexQtm --> Ensemble
    
    Ensemble --> Alert
    Ensemble --> Persistence
    
    Persistence --> PostgreSQL
    Persistence --> Redis
    Persistence --> S3
    
    Services -.monitoring.-> Prometheus
    Models -.monitoring.-> Prometheus
    Support -.monitoring.-> Prometheus
    
    Prometheus --> Grafana
    Prometheus --> ELK
```

## 3. Deployment Architecture

```mermaid
graph TB
    subgraph Primary["Primary Region - Multi-AZ Deployment"]
        subgraph K8s["Kubernetes Cluster"]
            subgraph NodeCPU["Node Group A - CPU Optimized"]
                CNN_Pod["CNN Pod x3"]
                SVM_Pod["SVM Pod x2"]
                Intake_Pod["Image Intake x2"]
            end
            
            subgraph NodeGPU["Node Group B - GPU Optimized"]
                Quantum_Pod["Quantum Pod x2 (GPU)"]
                ConvexQtm_Pod["Convex-Qtm Pod x2 (GPU)"]
            end
            
            subgraph NodeGeneral["Node Group C - General Purpose"]
                Ensemble_Pod["Ensemble Pod x3"]
                Preprocess_Pod["Preprocessing Pod x2"]
                Persist_Pod["Persistence Pod x2"]
                Alert_Pod["Alert Service x2"]
            end
            
            subgraph Stateful["Stateful Services"]
                RabbitMQ["RabbitMQ Cluster"]
                Redis["Redis Cluster"]
            end
        end
        
        subgraph Data["Data Tier"]
            PostgreSQL["PostgreSQL
            HA Cluster"]
            S3["MinIO Object Store
            (Replicated)"]
        end
    end
    
    subgraph Standby["Standby Region - Hot Standby"]
        K8s_Standby["Kubernetes Cluster
        (Reduced capacity)"]
        Data_Standby["Replicated DB & Cache"]
    end
    
    subgraph Monitor["Monitoring & Logging"]
        Prometheus["Prometheus"]
        Grafana["Grafana"]
        ELK["ELK Stack"]
    end
    
    Portal["Load Balancer
    (Global DNS)"]
    
    Portal -->|Primary| K8s
    Portal -->|Failover| K8s_Standby
    
    K8s --> Data
    K8s_Standby --> Data_Standby
    
    Data -.replication.-> Data_Standby
    
    K8s -.metrics.-> Prometheus
    K8s_Standby -.metrics.-> Prometheus
    Prometheus --> Grafana
    Prometheus --> ELK
```

## 4. Sequence Diagram - Image Classification Flow

```mermaid
sequenceDiagram
    participant User as User/Sensor
    participant API as API Gateway
    participant Intake as Image Intake
    participant Queue as Message Queue
    participant Preprocess as Preprocessing
    participant CNN as CNN Service
    participant Quantum as Quantum Service
    participant SVM as SVM Service
    participant ConvexQtm as Convex-Quantum
    participant Ensemble as Ensemble Service
    participant DB as Database
    
    User->>API: POST /submit (image + metadata)
    API->>API: Validate, Auth check
    API->>Intake: Forward request
    Intake->>Intake: Store original image
    Intake->>Queue: Emit ImageSubmitted event
    Intake-->>API: Return 202 Accepted + ID
    API-->>User: Tracking ID for polling
    
    par Async Processing
        Queue->>Preprocess: ImageSubmitted event
        Preprocess->>Preprocess: Normalize (224x224)
        Preprocess->>Preprocess: Data augmentation
        Preprocess->>Queue: Emit ImagePreprocessed
        
        Queue->>CNN: InferenceRequested
        Queue->>Quantum: InferenceRequested
        Queue->>SVM: InferenceRequested
        Queue->>ConvexQtm: InferenceRequested
        
        par Parallel Model Inference
            CNN->>CNN: Forward pass (~120ms)
            CNN->>Queue: PredictionReady
            
            Quantum->>Quantum: VQC evaluation (~250ms)
            Quantum->>Queue: PredictionReady
            
            SVM->>SVM: Feature extraction & solver (~45ms)
            SVM->>Queue: PredictionReady
            
            ConvexQtm->>ConvexQtm: Quantum + Convex (~320ms)
            ConvexQtm->>Queue: PredictionReady
        end
        
        Queue->>Ensemble: All 4 PredictionReady events
        Ensemble->>Ensemble: Aggregate predictions
        Ensemble->>Ensemble: Apply meta-learner
        Ensemble->>Ensemble: Calculate confidence
        Ensemble->>Queue: EnsemblePredictionComplete
        Ensemble->>DB: Save results
        DB-->>Ensemble: Confirmation
    end
    
    User->>API: GET /results
    API->>DB: Fetch inference results
    DB-->>API: Results
    API-->>User: 200 OK with predictions & confidence
```

## 5. State Machine Diagram - Request Processing

```mermaid
stateDiagram-v2
    [*] --> Submitted: User/Sensor\nsubmits image
    
    Submitted --> Validating: API Gateway\nvalidates request
    
    Validating --> ValidationFailed: Invalid format\nor missing data
    ValidationFailed --> [*]: Return 400/422
    
    Validating --> Preprocessing: Image accepted\nimageSubmitted event
    
    Preprocessing --> PreprocessingFailed: Quality check\nfailed
    PreprocessingFailed --> [*]: Log error\nreturn 422
    
    Preprocessing --> InferenceScheduled: imagePreprocessed\nevent emitted
    
    InferenceScheduled --> CNNRunning: CNN starts
    InferenceScheduled --> QuantumRunning: Quantum starts
    InferenceScheduled --> SVMRunning: SVM starts
    InferenceScheduled --> ConvexQtmRunning: Convex-Qtm starts
    
    CNNRunning --> PredictionReady_CNN: Completes
    QuantumRunning --> PredictionReady_Quantum: Completes
    SVMRunning --> PredictionReady_SVM: Completes
    ConvexQtmRunning --> PredictionReady_ConvexQtm: Completes
    
    PredictionReady_CNN --> AggregatingPredictions: All 4\nmodels ready
    PredictionReady_Quantum --> AggregatingPredictions
    PredictionReady_SVM --> AggregatingPredictions
    PredictionReady_ConvexQtm --> AggregatingPredictions
    
    AggregatingPredictions --> ApplyingEnsemble: Ensemble\nservice processes
    
    ApplyingEnsemble --> RiskEvaluation: Meta-learner\noutput ready
    
    RiskEvaluation --> Alerting: Risk level\nevaluated
    
    Alerting --> Persisting: Alert sent\n(if triggered)
    
    Persisting --> Completed: Results saved\nto database
    
    Completed --> [*]: Return 200\nwith results
    
    InferenceScheduled --> InferenceFailed: Timeout or\nservice error
    InferenceFailed --> [*]: Return 504\nor 500
```

## 6. Data Flow Diagram - Detailed Model Services

```mermaid
graph LR
    Input["Preprocessed Image<br/>224×224×3"]
    
    subgraph CNN["CNN Service"]
        CNNExtract["Feature Extraction<br/>(ResNet-50)"]
        CNNClassify["Classification Head<br/>6 logits"]
        CNNSoftmax["Softmax"]
        Input --> CNNExtract
        CNNExtract --> CNNClassify
        CNNClassify --> CNNSoftmax
    end
    
    subgraph Quantum["Quantum Service"]
        QuantumEncode["Feature Encoding<br/>(angle embedding)"]
        QuantumCircuit["VQC<br/>(parameterized gates)"]
        QuantumMeas["Measurement<br/>(Z,ZZ bases)"]
        QuantumSoftmax["Softmax"]
        Input --> QuantumEncode
        QuantumEncode --> QuantumCircuit
        QuantumCircuit --> QuantumMeas
        QuantumMeas --> QuantumSoftmax
    end
    
    subgraph SVM["SVM Service"]
        SVMExtract["CNN Feature Extractor<br/>(same as CNN)"]
        SVMKernel["Kernel Mapping<br/>(RBF/Polynomial)"]
        SVMDecision["SVM Decision<br/>(CVXPY optimized)"]
        SVMNorm["Probability Calibration"]
        Input --> SVMExtract
        SVMExtract --> SVMKernel
        SVMKernel --> SVMDecision
        SVMDecision --> SVMNorm
    end
    
    subgraph ConvexQtm["Convex-Quantum Service"]
        CQExtract["CNN Feature Extractor"]
        CQQuantum["Quantum Feature Map<br/>(PQC)"]
        CQConvex["Convex Classifier<br/>(SVM head)"]
        CQNorm["Probability Calibration"]
        Input --> CQExtract
        CQExtract --> CQQuantum
        CQQuantum --> CQConvex
        CQConvex --> CQNorm
    end
    
    CNNSoftmax --> Ensemble["Ensemble Service<br/>(Meta-learner)"]
    QuantumSoftmax --> Ensemble
    SVMNorm --> Ensemble
    CQNorm --> Ensemble
    
    Ensemble --> FinalClass["Predicted Class"]
    Ensemble --> FinalConf["Confidence Score"]
    Ensemble --> Uncertainty["Uncertainty Est."]
```

## 7. User Activity & Authentication Flow

```mermaid
graph TD
    User["User/System"]
    
    User -->|Request| ReqAuth{"Has Token?"}
    
    ReqAuth -->|No| OAuth["OAuth2/OIDC<br/>Login Service"]
    OAuth -->|Login| Provider["Identity Provider<br/>(Google/Azure AD)"]
    Provider -->|Verify| Token["Issue JWT Token<br/>(30 min lifetime)"]
    Token -->|Return| Cache1["Cache in Redis"]
    
    ReqAuth -->|Yes| Cache2{"Token in<br/>Redis Cache?"}
    Cache2 -->|Yes| Validate1{"Valid &<br/>Not Expired?"}
    Cache2 -->|No| Validate2["Validate against<br/>Auth Service"]
    Validate2 -->|Valid| Cache3["Add to Cache"]
    Cache3 -->|Continue| GW
    
    Validate1 -->|Valid| GW["API Gateway"]
    Validate1 -->|Expired| Refresh["Request new token<br/>(Using refresh token)"]
    Refresh --> Token
    
    GW -->|Authenticated| RateLim["Rate Limiter<br/>(token-based quota)"]
    RateLim -->|Allowed| Route["Route to Service"]
    RateLim -->|Denied| RateErr["Return 429<br/>Too Many Requests"]
    
    Route -->|Request| Service["Microservice"]
    Service -->|Response| Log["Log Activity<br/>(user_id, action, timestamp)"]
    Log -->|Audit Trail| AuditDB["Activity Log DB"]
```

## 8. Monitoring & Observability Stack

```mermaid
graph TB
    subgraph Services["Microservices"]
        S1["Service 1"]
        S2["Service 2"]
        S3["Service 3"]
    end
    
    subgraph Collection["Metrics Collection"]
        Prometheus["Prometheus<br/>(Time-series DB)"]
        Node["Node Exporter<br/>(Host metrics)"]
        Jaeger["Jaeger<br/>(Distributed Tracing)"]
    end
    
    subgraph Logging["Log Aggregation"]
        Filebeat["Filebeat<br/>(Log shipper)"]
        Logstash["Logstash<br/>(Log processing)"]
        ES["Elasticsearch<br/>(Search & index)"]
    end
    
    subgraph Visualization["Visualization & Alerting"]
        Grafana["Grafana Dashboards"]
        AlertMgr["Alert Manager"]
        Kibana["Kibana<br/>(Log visualization)"]
    end
    
    subgraph Alerting["Alert Channels"]
        Email["Email"]
        Slack["Slack"]
        PagerDuty["PagerDuty"]
        SMS["SMS"]
    end
    
    S1 -->|Expose metrics| Prometheus
    S2 -->|Expose metrics| Prometheus
    S3 -->|Expose metrics| Prometheus
    Node -->|Host metrics| Prometheus
    
    S1 -->|Send traces| Jaeger
    S2 -->|Send traces| Jaeger
    S3 -->|Send traces| Jaeger
    
    S1 -->|Stream logs| Filebeat
    S2 -->|Stream logs| Filebeat
    S3 -->|Stream logs| Filebeat
    
    Filebeat --> Logstash
    Logstash -->|Parse & enrich| ES
    
    Prometheus -->|Query| Grafana
    Jaeger -->|Traces| Grafana
    ES -->|Logs| Kibana
    
    Prometheus -->|Alert rules| AlertMgr
    AlertMgr -->|Send alerts| Email
    AlertMgr -->|Send alerts| Slack
    AlertMgr -->|Send alerts| PagerDuty
    AlertMgr -->|Send alerts| SMS
    
    Grafana -->|View dashboards| Admin["SRE/DevOps Team"]
    Kibana -->|Analyze logs| Admin
    Jaeger -->|Trace requests| Admin
```
