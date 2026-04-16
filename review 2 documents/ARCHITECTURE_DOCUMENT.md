# DisasterClassifier - Architecture Document

**Project**: Disaster Image Classification System  
**Version**: 2.0 (Microservices + Event-Driven)  
**Date**: March 2026  
**Architecture Pattern**: Microservices with Event-Driven Pipeline  

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Application Architecture](#application-architecture)
4. [Diagrams](#diagrams)
5. [Database Architecture](#database-architecture)
6. [Data Exchange Contracts](#data-exchange-contracts)
7. [Deployment Strategy](#deployment-strategy)
8. [Technology Stack](#technology-stack)

---

## Executive Summary

The Disaster Classifier project implements a **hybrid ensemble learning system** for real-time disaster image classification. The system combines four independent machine learning models (CNN, Quantum, SVM, and Convex-Quantum) into a unified prediction framework.

**Key System Characteristics:**
- **Accuracy**: 90.87% (True Hybrid Ensemble)
- **Classes**: 6 disaster types + 1 normal class (Flood, Fire, Earthquake, Cyclone, Landslide, Normal)
- **Processing**: Real-time image classification with explainability
- **Scalability**: Microservices-based for independent model scaling
- **Resilience**: Event-driven pipeline with async processing

---

## Architecture Overview

### Selected Architecture: **Microservices + Event-Driven**

**Why Microservices?**
- Each ML model (CNN, Quantum, SVM, Convex-Quantum) is independently deployable
- Allows independent scaling based on demand
- Enables easy model updates without system-wide redeployment
- Supports A/B testing of different model versions
- Clear separation of concerns

**Why Event-Driven?**
- Asynchronous processing of disaster detection events
- Decouples image ingestion from model inference
- Enables real-time notifications and alerts
- Supports integration with IoT sensors and monitoring systems
- Scalable message queue architecture

### Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  (Web Dashboard, Mobile App, REST API, WebSocket)           │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│              API Gateway & Load Balancer                     │
│  (Request routing, rate limiting, auth, request validation)  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│          Message Queue (RabbitMQ/Kafka/Redis)               │
│  (Async event bus for decoupled communication)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┬─────────────────┐
        │                             │                 │
┌───────▼────────┐  ┌───────▼────────┐  ┌──────▼──────┐
│ Image Intake   │  │ Preprocessing  │  │ Model       │
│ Microservice   │  │ Microservice   │  │ Coordination│
│                │  │                │  │ Service     │
└────────────────┘  └────────────────┘  └─────────────┘
                           │                       │
        ┌──────────────────┴───────────────────────┘
        │
        ├─────────────┬─────────────┬─────────────┬──────────────┐
        │             │             │             │              │
   ┌────▼───┐  ┌─────▼────┐ ┌──────▼─────┐ ┌──────▼─────┐
   │ CNN    │  │ Quantum  │ │  SVM       │ │ Convex-   │
   │ Service│  │ Service  │ │  Service   │ │ Quantum   │
   │        │  │          │ │            │ │ Service   │
   └────────┘  └──────────┘ └────────────┘ └───────────┘
        │             │             │             │
        └─────────────┼─────────────┼─────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Ensemble Classifier         │
        │ Microservice                │
        │ (Meta-Learner Fusion Head)  │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Risk Assessment &            │
        │ Alert Service               │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Result Persistence Service  │
        │ (Database, Cache, Storage)  │
        └─────────────────────────────┘
```

---

## Application Architecture

### 1. Architecture Pattern Selection: **Microservices + Event-Driven**

#### Rationale:

| Aspect | Microservices + Event-Driven | Alternative Patterns |
|--------|-----|---------------------------|
| **Scalability** | ✅ Each model scales independently | ❌ Monolithic limits per-model scaling |
| **Fault Isolation** | ✅ One model failure ≠ system failure | ❌ One failure can crash entire system |
| **Model Updates** | ✅ Update/test models independently | ❌ Requires full system redeployment |
| **Performance** | ✅ Async processing, no blocking waits | ❌ Synchronous = slower response times |
| **Real-time Processing** | ✅ Event-driven enables fast alerts | ❌ Batch processing only |
| **Infrastructure Complexity** | ⚠️ Requires orchestration (K8s/Docker) | ✅ Simple deployment |

#### Pattern Details:

**Microservices Component:**
- Each ML model = independent microservice
- Each service has its own deployment, configuration, monitoring
- Services communicate via REST/gRPC APIs
- Enables independent scaling and versioning

**Event-Driven Component:**
- Image ingestion triggers events
- Events flow through message queue
- Multiple subscribers can react to same event
- Asynchronous processing improves throughput
- Event sourcing enables audit trail

---

### 2. Core Microservices

#### A. Image Intake Microservice
```
Purpose: Accept disaster images and initiate processing pipeline
Responsibilities:
  - Validate image format and size
  - Store original image
  - Generate unique processing ID
  - Emit ImageSubmitted event
  - Handle multiple image sources (API, file, streaming)

Technologies: Flask/FastAPI, Python Imaging Library
Input: Image file (JPG, PNG, TIFF)
Output: ImageSubmitted event + Tracking ID
```

#### B. Preprocessing Microservice
```
Purpose: Prepare images for model inference
Responsibilities:
  - Normalize image to 224×224 resolution
  - Apply data augmentation (if configured)
  - Generate image embeddings/features
  - Detect image quality issues
  - Cache preprocessed results

Technologies: PyTorch, PIL, OpenCV
Input: ImageSubmitted event
Output: ImagePreprocessed event + Feature vector
```

#### C. Model Microservices (4×)

**CNN Model Service:**
```
Purpose: Classical convolutional neural network inference
Architecture: ResNet/EfficientNet backbone + classification head
Accuracy: 68% (baseline)
Input: Preprocessed image (224×224×3)
Output: Class probabilities, confidence scores
Latency: ~50-100ms per image
```

**Quantum Model Service:**
```
Purpose: Variational quantum circuit inference
Architecture: PennyLane quantum circuits (variational ansatz)
Accuracy: 72%
Input: Feature vector (classical representation)
Output: Class probabilities, quantum state info
Latency: ~200-400ms per image (simulator)
Note: Can be switched to hardware backend for quantum computers
```

**SVM Model Service:**
```
Purpose: Support Vector Machine classifier
Architecture: CVXPY convex optimization head
Accuracy: 76%
Input: CNN features (from feature extractor)
Output: Class probabilities, decision function values
Latency: ~30-50ms per image
Note: Globally optimal decision boundaries
```

**Convex-Quantum Model Service:**
```
Purpose: Hybrid classical-quantum classifier
Architecture: CNN feature extractor + quantum variational circuit + convex head
Accuracy: 88%
Input: Preprocessed image (224×224×3)
Output: Class probabilities, quantum metrics
Latency: ~250-450ms per image
Note: Best single model performance
```

#### D. Ensemble Classifier Microservice
```
Purpose: Combine predictions from all 4 models
Responsibilities:
  - Collect predictions from all model services
  - Apply learned fusion head (meta-learner)
  - Generate confidence scores and uncertainty estimates
  - Perform explainability analysis

Architecture: Learned weighted ensemble
Input: 4 × {probabilities, logits, confidence} from model services
Output: Disaster class, confidence, explanation, timing info
Final Accuracy: 90.87%
Latency: ~500-700ms (total end-to-end)
```

#### E. Risk Assessment & Alert Service
```
Purpose: Evaluate disaster risk and trigger alerts
Responsibilities:
  - Convert predictions to risk levels
  - Define thresholds for different disaster types
  - Generate alerts and notifications
  - Log events for regulatory compliance

Risk Levels:
  - CRITICAL: Confidence > 95% + High-damage class (Earthquake/Cyclone)
  - HIGH: Confidence > 85% + Medium-damage class (Flood/Fire)
  - MEDIUM: Confidence > 70% + Lower-damage class (Landslide)
  - LOW: Confidence < 70% or Normal classification

Output: Alert, Risk level, Recommended actions
```

#### F. Result Persistence Service
```
Purpose: Store and retrieve analysis results
Responsibilities:
  - Save inference results to database
  - Cache frequently accessed queries
  - Archive raw images and preprocessed data
  - Maintain audit trail
  - Enable historical analysis

Storage Strategy:
  - Hot data (recent): PostgreSQL + Redis cache
  - Warm data (1 month): TimescaleDB time-series
  - Cold data (archived): Object storage (S3/MinIO)
```

---

### 3. Communication Patterns

#### Synchronous (REST/gRPC)
- Client → API Gateway (request/response)
- Model services → Database (query results)
- Clients retrieving cached results

#### Asynchronous (Pub/Sub Events)
- Image Intake → Message Queue (ImageSubmitted)
- Queue → Preprocessing Service (process event)
- Queue → Model Services (InferenceRequest)
- Models → Ensemble Service (PredictionReady)
- Ensemble → Alert Service (PredictionComplete)
- Alert Service → Notification systems (AlertTriggered)

#### Event Flow Diagram
```
User Image Submit
      ↓
ImageSubmitted (Event)
      ├→ PreprocessingService (subscribe)
      │     ↓
      │ ImagePreprocessed (Event)
      │     ├→ CNNService
      │     ├→ QuantumService
      │     ├→ SVMService
      │     └→ ConvexQuantumService
      │           ↓ (parallel)
      │     PredictionReady (Events)
      │           ↓
      │     EnsembleService (aggregates all)
      │           ↓
      │     EnsemblePredictionComplete (Event)
      │           ├→ AlertService
      │           ├→ PersistenceService
      │           └→ NotificationService
      └→ ResultsService (immediate storage of request)
```

---

## Diagrams

### 1. Use Case Diagram

```
Disaster Analysts/Emergency Teams
    │
    ├─ Submit Disaster Image
    │
    ├─ View Real-time Classification
    │
    ├─ Receive Risk Alerts
    │
    ├─ Access Historical Data
    │
    ├─ Download Reports
    │
    └─ Manage System Configuration

IoT Sensors / Satellite Systems
    │
    ├─ Stream Image Data
    │
    └─ Receive Automated Alerts

System Administrators
    │
    ├─ Monitor System Health
    │
    ├─ Manage Model Versions
    │
    ├─ Scale Services
    │
    └─ Configure Thresholds

Data Scientists
    │
    ├─ Train Models
    │
    ├─ Update Ensemble Weights
    │
    ├─ View Performance Metrics
    │
    └─ Export Training Data
```

### 2. Component Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                       Frontend Applications                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Web UI       │  │ Mobile App   │  │ CLI Tools    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────┬─────────────────────────────────────────┘
                     │
┌────────────────────▼──────────────────────────────────────────┐
│                 API Gateway (Kong/AWS API GW)                 │
│  ├─ Request routing                                           │
│  ├─ Authentication (JWT/OAuth2)                              │
│  ├─ Rate limiting                                            │
│  ├─ Request validation                                       │
│  └─ Response caching                                         │
└────────────────────┬──────────────────────────────────────────┘
                     │
┌────────────────────▼──────────────────────────────────────────┐
│            Service Mesh (Istio/Linkerd optional)              │
│  ├─ Service discovery                                         │
│  ├─ Load balancing                                           │
│  ├─ Circuit breaking                                         │
│  └─ Distributed tracing                                      │
└────────────────────┬──────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼───────────┐  ┌─────────▼─────────┐
│  Message Queue    │  │  Service Registry │
│ (RabbitMQ/Kafka)  │  │  (Consul/etcd)    │
└───────┬───────────┘  └───────────────────┘
        │
    ┌───┴──────────────────────────────────────┬──────────┐
    │                                          │          │
┌───▼───────────┐   ┌──────────────────┐  ┌───▼──┐  ┌────▼────┐
│ Image Intake  │   │  Preprocessing   │  │Model │  │Ensemble │
│ Microservice  │   │  Microservice    │  │Svc   │  │Service  │
└───────────────┘   └──────────────────┘  └──────┘  └────┬────┘
                                                        │
                    ┌───────────────────────────────────┘
                    │
        ┌───────────┴──────────────┬──────────────┬──────────────┐
        │                          │              │              │
    ┌───▼───────┐  ┌──────▼──────┐ ┌──────▼──┐ ┌──────▼──────┐
    │ CNN Svc   │  │ Quantum Svc │ │ SVM Svc │ │Conv-Qtm Svc │
    └───────────┘  └─────────────┘ └─────────┘ └─────────────┘
                                │
                    ┌───────────┴────────────┐
                    │                        │
            ┌───────▼────────┐     ┌────────▼──────┐
            │ Alert Service  │     │ Persistence   │
            │                │     │ Service       │
            └────────────────┘     └───────────────┘
                    │                      │
        ┌───────────┴──────┐  ┌────────────▼────────┐
        │                  │  │ Database Cluster    │
    ┌───▼────────┐  ┌──────▼──┴┐                  │
    │  Email/SMS │  │PostgreSQL│  ┌──────────┐  │
    │ Alerts     │  │+ Redis   │  │ S3/MinIO │  │
    └────────────┘  └──────────┘  │(Archive) │  │
                                   └──────────┘  │
                                                 │
                                    └────────────┘
```

### 3. Deployment Diagram

```
┌─────────────────────────────────────────────────────────────┐
│              Production Environment (Multi-Region)          │
├─────────────────────────────────────────────────────────────┤
│
│  ┌─────────────────────────────────────────────────────┐
│  │  Region 1: Primary Data Center (AWS/GCP/Azure)     │
│  │                                                     │
│  │  ┌────────────────────────────────────────────┐   │
│  │  │   Kubernetes Cluster (2+ Node Groups)     │   │
│  │  │                                            │   │
│  │  │  ┌────────────────┐  ┌────────────────┐  │   │
│  │  │  │ Ingress/LB     │  │  API Gateway   │  │   │
│  │  │  └────────────────┘  └────────────────┘  │   │
│  │  │         │                    │            │   │
│  │  │  ┌──────▼──────────────────────▼────┐    │   │
│  │  │  │   Microservices Pods (Replicas) │    │   │
│  │  │  │                                  │    │   │
│  │  │  │  Node Group A (CPU-optimized):  │    │   │
│  │  │  │  ├─ CNN Service (3 replicas)    │    │   │
│  │  │  │  ├─ SVM Service (2 replicas)    │    │   │
│  │  │  │  └─ Image Intake (2 replicas)   │    │   │
│  │  │  │                                  │    │   │
│  │  │  │  Node Group B (GPU-optimized):  │    │   │
│  │  │  │  ├─ Quantum Service (2 GPUs)    │    │   │
│  │  │  │  └─ Conv-Quantum Service (2 GPU)│    │   │
│  │  │  │                                  │    │   │
│  │  │  │  Node Group C (General purpose):│    │   │
│  │  │  │  ├─ Ensemble Service (3 rep.)  │    │   │
│  │  │  │  ├─ Preprocessing (2 rep.)     │    │   │
│  │  │  │  ├─ Persistence Service (2)    │    │   │
│  │  │  │  └─ Alert Service (2 rep.)     │    │   │
│  │  │  │                                  │    │   │
│  │  │  └──────────────────────────────────┘    │   │
│  │  │         │                                 │   │
│  │  │  ┌──────▼──────────────────────────┐    │   │
│  │  │  │  Stateful Services              │    │   │
│  │  │  │  ├─ RabbitMQ Cluster            │    │   │
│  │  │  │  ├─ Redis Cache                 │    │   │
│  │  │  │  └─ Monitoring Stack (Prom)     │    │   │
│  │  │  └──────────────────────────────────┘    │   │
│  │  │         │                                 │   │
│  │  │  ┌──────▼──────────────────────────┐    │   │
│  │  │  │   Persistent Volumes             │    │   │
│  │  │  │   └─ Config/Secrets (etcd)       │    │   │
│  │  │  └──────────────────────────────────┘    │   │
│  │  └────────────────────────────────────────────┘   │
│  │         │                   │                     │
│  │  ┌──────▼──────┐  ┌────────▼─────────┐           │
│  │  │  PostgreSQL  │  │   Object Storage  │           │
│  │  │  Cluster     │  │   (S3/MinIO)      │           │
│  │  │  (RTO: 5min) │  │   (Replicated)    │           │
│  │  └──────────────┘  └───────────────────┘           │
│  │                                                     │
│  └─────────────────────────────────────────────────────┘
│         │                                    │
│         └────────────────────┬───────────────┘
│                              │
│  ┌──────────────────────────▼────────────────────┐   │
│  │  Region 2: Standby (Hot-Standby)             │   │
│  │  ├─ Kubernetes Cluster (Reduced capacity)   │   │
│  │  ├─ Replicated Database & Cache             │   │
│  │  └─ Geo-replicated Object Storage           │   │
│  └───────────────────────────────────────────────┘   │
│
└─────────────────────────────────────────────────────────────┘
```

### 4. Sequence Diagram: Image Classification Flow

```
User/Sensor   API Gateway    Image Intake    Preprocess    Models    Ensemble    Database
   │              │               │              │           │          │           │
   ├─POST /image─→│               │              │           │          │           │
   │              ├─validate auth─┤              │           │          │           │
   │              ├─validate img──┤              │           │          │           │
   │              │               │              │           │          │           │
   │              ├─ImageSubmitted event────────→│           │          │           │
   │              │               │              │ (emit)    │          │           │
   │              │               │              │           │          │           │
   │              │               │◄─────────acknowledge────│           │          │
   │              │               │              │           │          │           │
   │              │◄─────ID+Status─┤              │           │          │           │
   │◄─202 Accepted┤               │              │           │          │           │
   │              │               │              │           │          │           │
   │              │               │              │ (async processing in background)
   │              │               │              │           │          │           │
   │              │               │─Preprocess─→│           │          │           │
   │              │               │              │           │          │           │
   │              │               │              ├─normalize─┤          │           │
   │              │               │              ├─augment───┤          │           │
   │              │               │              │           │          │           │
   │              │               │              ├─request inference──→│           │
   │              │               │              │           │          │           │
   │              │               │              │           ├─CNN────→│           │
   │              │               │              │           │ (async) │           │
   │              │               │              │           ├─QCNN──→ │           │
   │              │               │              │           │ (async) │           │
   │              │               │              │           ├─SVM───→ │           │
   │              │               │              │           │ (async) │           │
   │              │               │              │           ├─ConvQtm→│           │
   │              │               │              │           │ (async) │           │
   │              │               │              │           ◄─Score1──│           │
   │              │               │              │           ◄─Score2──│           │
   │              │               │              │           ◄─Score3──│           │
   │              │               │              │           ◄─Score4──│           │
   │              │               │              │           │          ├─Aggregate│
   │              │               │              │           │          ├─MetaLearn│
   │              │               │              │           │          ├─Confide──│
   │              │               │              │           │          │          │
   │              │               │              │           │          ├─Save────→│
   │              │               │              │           │          │          │
   │              │               │              │           │          ◄─confirm──│
   │              │               │              │           │          │          │
   │  (poll GET)  │               │              │           │          │          │
   ├─GET /result ─┤               │              │           │          │          │
   │              ├─auth, validate ┤             │           │          │          │
   │              ├─────────fetch──────────────────────────────────────────────────→│
   │              │               │              │           │          │          │
   │              │               │              │           │          │          ◄─result
   │              │◄─prediction───┤              │           │          │          │
   │◄─200 OK data─┤               │              │           │          │          │
   │              │               │              │           │          │          │
```

### 5. Class Diagram (Key Components)

```
┌──────────────────────────────────────┐
│     DisasterClassifier (Main)        │
├──────────────────────────────────────┤
│ - config: Config                     │
│ - logger: Logger                     │
└──────────────┬───────────────────────┘
               │
         ┌─────┴─────┬─────────┬──────────┐
         │           │         │          │
    ┌────▼──────┐ ┌──▼──────┐ ┌┴────────┐ ┌──────────┐
    │  Dataset  │ │ Models  │ │ Trainer │ │Evaluator │
    ├───────────┤ ├─────────┤ ├─────────┤ ├──────────┤
    │ - images[]│ │ - CNN   │ │- loss()│ │- metrics()
    │ - labels[]│ │ - Quantum
    │- augment()│ │ - SVM   │ │-train()│ │- plot()  │
    │- getitem()│ │ - Hybrid│ │- save() │ │- export()│
    └───────────┘ └─────────┘ └─────────┘ └──────────┘
         │           │           │           │
         │      ┌────┴─ ─────┬───┘           │
         │      │            │               │
    ┌────▼──────▼─────┐  ┌───▼───────────┐  │
    │  Model Abstract │  │ Ensemble Met  │  │
    │  Base Class     │  │ aLearner      │  │
    ├─────────────────┤  ├───────────────┤  │
    │ - backbone      │  │ - weights[]   │  │
    │ - forward()     │  │ - fuse()      │  │
    │ - train_mode()  │  │ - optimize()  │  │
    │ - eval_mode()   │  └───────────────┘  │
    └─────────────────┘                     │
            │                                │
            └────────────┬────────────────┬──┘
                         │                │
                    ┌────▼────────┐  ┌────▼────────┐
                    │ Metrics     │  │ Config      │
                    ├─────────────┤  ├─────────────┤
                    │ - accuracy  │  │ - seed      │
                    │ - precision │  │ - devices[] │
                    │ - recall    │  │ - paths{}   │
                    │ - f1_score  │  │ - hyperpar.{}
                    └─────────────┘  └─────────────┘
```

### 6. Data Flow Diagram (DFD) - Level 0 (Context)

```
                        ┌──────────────┐
                        │ Emergency    │
                        │ Operations   │
                        │ Center       │
                        └──────┬───────┘
                               │
                    ┌──────────┴──────────┐
                    │                    │
              Image/Data           Alerts/Status
                    │                    │
                    ▼                    ▼
        ┌───────────────────────────────┐
        │                               │
        │   DisasterClassifier          │
        │   System                      │
        │                               │
        └───────────────────────────────┘
                    │
         ┌──────────┼──────────┐
         │          │          │
       Data      Historical  Logs
      Storage     Database
         │          │          │
         ▼          ▼          ▼
    S3/MinIO  PostgreSQL  ELK Stack
```

### 7. Data Flow Diagram (DFD) - Level 1

```
External Data Sources
    │
    ├─ IoT Sensors
    ├─ Satellite Imagery
    ├─ User Upload API
    └─ Streaming Sources
         │
         ▼
    ┌────────────────┐
    │ Image Intake   │───────→ Validation Rules
    │ Microservice   │         (Image format, size)
    └────────────────┘
         │
         ▼
    Message Queue (Raw Images)
         │
         ▼
    ┌────────────────────┐
    │ Preprocessing      │───────→ Image Specs DB
    │ Microservice       │         (224×224, RGB)
    └────────────────────┘
         │
         ▼
    Message Queue (Preprocessed Data)
         │
         ├──────────────────────┬──────────────┐
         │                      │              │
         ▼                      ▼              ▼
    CNN Service    Quantum Service    SVM Service
         │                      │              │
         └──────────┬───────────┴──────────────┘
                    │
         ┌──────────▼──────────┐
         │ Ensemble Service    │───┬─→ Model Weights DB
         │ (Fusion Head)       │   │   (Meta-learner params)
         └─────┬────────────────┘   │
               │                    │
               ▼                    │
         Message Queue              │
         (Predictions)              │
               │                    │
         ┌─────┴─────────────────────┘
         │
         ├─────────────────┬──────────┐
         │                 │          │
         ▼                 ▼          ▼
    Alert         Persistence    Notification
    Service       Service        Service
         │         (Database)        │
         │             │             │
         └─────┬──────┬┴─────────┬────┘
               │      │         │
               ▼      ▼         ▼
          PostgreSQL Redis   Email/SMS/
          Results    Cache    WebSocket
```

### 8. Data Flow Diagram (DFD) - Level 2 (Model Services Detail)

```
Preprocessed Image
    │
    └──────────────┬──────────────┬──────────────┬─────────────────┐
                   │              │              │                 │
                   ▼              ▼              ▼                 ▼
         ┌──────────────┐ ┌──────────┐ ┌──────────────────┐ ┌──────────┐
         │  CNN Service │ │ Quantum  │ │ SVM Service      │ │ Convex-  │
         │              │ │ Service  │ │                  │ │ Quantum  │
         │ ┌────────┐   │ │ ┌──────┐ │ │ ┌─────────────┐  │ │ Service  │
         │ │ Feature│   │ │ │ Param│ │ │ │ SVM Solver  │  │ │ ┌─────┐  │
         │ │Extract │   │ │ │Shift │ │ │ │ (CVXPY)     │  │ │ │ CNN │  │
         │ │        │   │ │ │      │ │ │ │             │  │ │ │ +    │  │
         │ │(2048-d)│   │ │ │(params) │ │ │ ┌─────────┐ │  │ │ │ Qtm │  │
         │ └────────┘   │ │ └──────┘ │ │ │ │ Features│ │  │ │ │ Head │  │
         │       │      │ │    │     │ │ │ │ (CNN)   │ │  │ │ └─────┘  │
         │       ▼      │ │    ▼     │ │ │ │         │ │  │ │    │      │
         │  ┌────────┐  │ │ ┌──────┐ │ │ │ │ W*x + b │ │  │ │    ▼      │
         │  │ResNet- │  │ │ │Circuit │ │ │ │ = score │ │  │ │ ┌─────┐  │
         │  │ 50     │  │ │ ├──────┤ │ │ └─────────┘ │  │ │ │ QCC  │  │
         │  │        │  │ │ │Meas. │ │ │      │      │  │ │ │ Layer│  │
         │  │(trained)  │ │ │(Z,ZZ)│ │ │      ▼      │  │ │ └─────┘  │
         │  │        │  │ │ └──────┘ │ │   Softmax  │  │ │    │      │
         │  │        │  │ │    │     │ │      │      │  │ │    ▼      │
         │  └────────┘  │ │    ▼     │ │      ▼      │  │ │ Softmax  │
         │       │      │ │ Softmax  │ │   Probs    │  │ │    │      │
         │       ▼      │ └──────────┘ │             │  │ │    ▼      │
         │    Softmax   │      │       └─────────────┘  │ │  Probs   │
         │       │      │      ▼                         │ │          │
         └───────┼──────┘   Probs                       └─┘          │
                 │          + QInfo                         │         │
                 │                                          │         │
                 └──────────────┬──────────────────────────┬─────────┘
                                │
                                ▼
                 Predictions → Message Queue
```

---

## Database Architecture

### 1. ER Diagram

```
┌─────────────────────────────────┐
│       Images                    │
├─────────────────────────────────┤
│ PK: image_id                    │
│ - filename                      │
│ - original_path                 │
│ - file_size                     │
│ - dimensions (H×W)              │
│ - format (JPG/PNG)              │
│ - hash (SHA256)                 │
│ - uploaded_at                   │
│ - source (@Enum)                │
│ - quality_score                 │
│ - FK: submission_id             │
└────────┬────────────────────────┘
         │
         │1:N
         │
┌────────▼────────────────────────┐
│   Submissions                   │
├─────────────────────────────────┤
│ PK: submission_id               │
│ - user_id                       │
│ - submitted_at                  │
│ - source_type (@Enum)           │
│ - region                        │
│ - metadata (JSON)               │
│ - status (@Enum)                │
└────────┬────────────────────────┘
         │
         │1:N
         │
┌────────▼────────────────────────────┐
│   Inferences                        │
├─────────────────────────────────────┤
│ PK: inference_id                    │
│ - FK: image_id                      │
│ - submission_id                     │
│ - predicted_class (@Enum)           │
│ - confidence_score (0-1)            │
│ - uncertainty_score                 │
│ - processing_time_ms                │
│ - model_version                     │
│ - inference_timestamp               │
│ - status (@Enum)                    │
└────────┬─────────────────────────┬──┘
         │                         │
         │1:N                      │1:N
         │                         │
    ┌────▼──────────────────┐ ┌────▼─────────────────────┐
    │  Model_Predictions    │ │ Alerts                   │
    ├──────────────────────┤ ├──────────────────────────┤
    │ PK: prediction_id    │ │ PK: alert_id             │
    │ FK: inference_id     │ │ FK: inference_id         │
    │ - model_name (@Enum) │ │ - risk_level (@Enum)     │
    │ - raw_output (JSON)  │ │ - alert_type (@Enum)     │
    │ - logits[]           │ │ - triggered_at           │
    │ - confidence_by_cls[]│ │ - notification_sent      │
    │ - processing_time_ms │ │ - recipients (JSON Array)│
    │ - model_version      │ │ - acknowledged_at        │
    │ - hardware (GPU/CPU) │ │ - action_taken           │
    └──────────────────────┘ └──────────────────────────┘

┌─────────────────────────────────┐
│   Model_Metadata                │
├─────────────────────────────────┤
│ PK: model_version               │
│ - model_name (@Enum)            │
│ - architecture                  │
│ - accuracy                      │
│ - precision                     │
│ - recall                        │
│ - f1_score                      │
│ - trained_at                    │
│ - training_dataset              │
│ - hyperparameters (JSON)        │
│ - weights_hash                  │
│ - is_active                     │
│ - deployment_status             │
│ - performance_metrics (JSON)    │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│   Ensemble_Weights              │
├─────────────────────────────────┤
│ PK: weight_set_id               │
│ - version_id                    │
│ - cnn_weight                    │
│ - quantum_weight                │
│ - svm_weight                    │
│ - convex_quantum_weight         │
│ - created_at                    │
│ - performance_score             │
│ - is_active                     │
│ - validation_metrics (JSON)     │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│   User_Activity_Log             │
├─────────────────────────────────┤
│ PK: log_id                      │
│ - user_id                       │
│ - action (@Enum)                │
│ - resource_id                   │
│ - timestamp                     │
│ - status (@Enum)                │
│ - details (JSON)                │
│ - ip_address                    │
│ - user_agent                    │
└─────────────────────────────────┘

Relationships:
- Submissions 1:N Images
- Submissions 1:N Inferences
- Images 1:N Inferences
- Inferences 1:N Model_Predictions
- Inferences 1:N Alerts
- Model_Metadata referenced by Model_Predictions
- Ensemble_Weights M:M Model_Metadata (version history)
```

### 2. Database Schema Design

#### PostgreSQL Schema (Primary Database)

```sql
-- =====================================================
-- ENUMS
-- =====================================================
CREATE TYPE disaster_class AS ENUM (
    'FLOOD', 'FIRE', 'EARTHQUAKE', 'CYCLONE', 
    'LANDSLIDE', 'NORMAL', 'UNKNOWN'
);

CREATE TYPE source_type AS ENUM (
    'API_UPLOAD', 'IOT_SENSOR', 'SATELLITE', 
    'MANUAL_SUBMISSION', 'BATCH_PROCESS'
);

CREATE TYPE risk_level AS ENUM (
    'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'
);

CREATE TYPE model_type AS ENUM (
    'CNN', 'QUANTUM', 'SVM', 
    'CONVEX_QUANTUM', 'ENSEMBLE'
);

CREATE TYPE processing_status AS ENUM (
    'PENDING', 'PROCESSING', 'COMPLETED', 
    'FAILED', 'CANCELLED'
);

-- =====================================================
-- MAIN TABLES
-- =====================================================

-- Submissions: Entry point for image processing requests
CREATE TABLE submissions (
    submission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_type source_type NOT NULL,
    region VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    status processing_status DEFAULT 'PENDING',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_submitted_at (submitted_at DESC)
);

-- Images: Stores image metadata and references
CREATE TABLE images (
    image_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES submissions(submission_id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    original_path VARCHAR(512),
    file_size BIGINT NOT NULL,
    height INTEGER NOT NULL,
    width INTEGER NOT NULL,
    format VARCHAR(10) NOT NULL,
    hash VARCHAR(64) UNIQUE NOT NULL,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_type source_type NOT NULL,
    quality_score DECIMAL(3,2) CHECK (quality_score BETWEEN 0 AND 1),
    storage_path VARCHAR(512),
    
    INDEX idx_submission_id (submission_id),
    INDEX idx_hash (hash),
    INDEX idx_uploaded_at (uploaded_at DESC)
);

-- Inferences: Main inference results
CREATE TABLE inferences (
    inference_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    image_id UUID NOT NULL REFERENCES images(image_id) ON DELETE CASCADE,
    submission_id UUID NOT NULL REFERENCES submissions(submission_id) ON DELETE CASCADE,
    predicted_class disaster_class NOT NULL,
    confidence_score DECIMAL(5,4) CHECK (confidence_score BETWEEN 0 AND 1),
    uncertainty_score DECIMAL(5,4),
    processing_time_ms INTEGER,
    ensemble_version VARCHAR(50),
    inference_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status processing_status DEFAULT 'COMPLETED',
    error_message TEXT,
    
    INDEX idx_image_id (image_id),
    INDEX idx_submission_id (submission_id),
    INDEX idx_predicted_class (predicted_class),
    INDEX idx_inference_timestamp (inference_timestamp DESC)
);

-- Model_Predictions: Individual model outputs
CREATE TABLE model_predictions (
    prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    inference_id UUID NOT NULL REFERENCES inferences(inference_id) ON DELETE CASCADE,
    model_name model_type NOT NULL,
    raw_output JSONB NOT NULL,
    confidence_scores JSONB NOT NULL,
    processing_time_ms INTEGER,
    model_version VARCHAR(50),
    hardware_type VARCHAR(50),
    
    INDEX idx_inference_id (inference_id),
    INDEX idx_model_name (model_name)
);

-- Alerts: Risk alerts and notifications
CREATE TABLE alerts (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    inference_id UUID NOT NULL REFERENCES inferences(inference_id) ON DELETE CASCADE,
    risk_level risk_level NOT NULL,
    alert_type VARCHAR(100),
    triggered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    notification_sent BOOLEAN DEFAULT FALSE,
    recipients JSONB,
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    action_taken VARCHAR(255),
    
    INDEX idx_inference_id (inference_id),
    INDEX idx_risk_level (risk_level),
    INDEX idx_triggered_at (triggered_at DESC)
);

-- Model_Metadata: Model version and performance info
CREATE TABLE model_metadata (
    model_id SERIAL PRIMARY KEY,
    model_name model_type NOT NULL,
    version VARCHAR(50) NOT NULL UNIQUE,
    architecture TEXT,
    accuracy DECIMAL(5,4),
    precision DECIMAL(5,4),
    recall DECIMAL(5,4),
    f1_score DECIMAL(5,4),
    trained_at TIMESTAMP WITH TIME ZONE,
    training_dataset VARCHAR(255),
    hyperparameters JSONB,
    weights_hash VARCHAR(64),
    is_active BOOLEAN DEFAULT TRUE,
    deployment_status processing_status,
    performance_metrics JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_version (version),
    INDEX idx_is_active (is_active)
);

-- Ensemble_Weights: Ensemble fusion parameters
CREATE TABLE ensemble_weights (
    weight_set_id SERIAL PRIMARY KEY,
    version_id VARCHAR(50) NOT NULL UNIQUE,
    cnn_weight DECIMAL(5,4) NOT NULL,
    quantum_weight DECIMAL(5,4) NOT NULL,
    svm_weight DECIMAL(5,4) NOT NULL,
    convex_quantum_weight DECIMAL(5,4) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    performance_score DECIMAL(5,4),
    is_active BOOLEAN DEFAULT TRUE,
    validation_metrics JSONB,
    
    CONSTRAINT weight_sum CHECK (
        cnn_weight + quantum_weight + svm_weight + convex_quantum_weight = 1.0
    ),
    INDEX idx_version_id (version_id),
    INDEX idx_is_active (is_active)
);

-- Activity_Logs: User and system activity audit trail
CREATE TABLE activity_logs (
    log_id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id VARCHAR(255),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status processing_status,
    details JSONB,
    ip_address INET,
    user_agent TEXT,
    
    INDEX idx_user_id (user_id),
    INDEX idx_timestamp (timestamp DESC),
    INDEX idx_resource_id (resource_id)
);

-- =====================================================
-- MATERIALIZED VIEWS FOR ANALYTICS
-- =====================================================

-- Daily disaster statistics
CREATE MATERIALIZED VIEW daily_disaster_stats AS
SELECT 
    DATE(inference_timestamp) as date,
    predicted_class,
    COUNT(*) as count,
    AVG(confidence_score) as avg_confidence,
    MAX(confidence_score) as max_confidence,
    MIN(confidence_score) as min_confidence
FROM inferences
GROUP BY DATE(inference_timestamp), predicted_class;

-- Model performance comparison
CREATE MATERIALIZED VIEW model_performance_summary AS
SELECT 
    model_name,
    version,
    accuracy,
    precision,
    recall,
    f1_score,
    is_active,
    created_at
FROM model_metadata
ORDER BY created_at DESC;
```

#### Redis Cache Schema (Hot Data)

```
Key Structure: namespace:entity:id

# Recent Inferences (short TTL: 1 hour)
inference:{inference_id} → {JSON inference object}
inferences:recent:user_id → {SET of recent inference IDs}

# Model Metrics (medium TTL: 1 day)
model:metrics:{model_name}:{version} → {JSON metrics}
model:weights:ensemble:{version} → {JSON weights}

# Active Sessions
session:{session_id} → {user_info, permissions}

# Feature Cache (long TTL: 7 days)
features:image:{image_id} → {2048-d vector}

# Rate Limiting
rate_limit:user:{user_id}:{endpoint} → {count}

# Leaderboard/Stats (hourly)
stats:predictions:today → {SORTED SET by confidence}
```

---

## Data Exchange Contracts

### 1. API Data Contracts

#### Endpoint: POST /api/v1/images/submit

**Request Contract:**
```json
{
    "image": "base64_encoded_image_string",
    "format": "JPG|PNG",
    "source": "API_UPLOAD|IOT_SENSOR|SATELLITE",
    "metadata": {
        "region": "string",
        "timestamp": "ISO8601",
        "sensor_id": "string (optional)",
        "coordinates": {
            "latitude": "float",
            "longitude": "float"
        }
    }
}
```

**Response Contract:**
```json
{
    "status": "ACCEPTED",
    "submission_id": "UUID",
    "tracking_url": "/api/v1/submissions/{submission_id}",
    "estimated_processing_time_seconds": 5,
    "message": "Image submitted for processing"
}
```

#### Endpoint: GET /api/v1/submissions/{submission_id}/results

**Response Contract:**
```json
{
    "submission_id": "UUID",
    "status": "COMPLETED|PROCESSING|FAILED",
    "submitted_at": "ISO8601",
    "completed_at": "ISO8601",
    "inference": {
        "inference_id": "UUID",
        "predicted_class": "FLOOD|FIRE|EARTHQUAKE|CYCLONE|LANDSLIDE|NORMAL",
        "confidence_score": 0.9087,
        "uncertainty_score": 0.0523,
        "ensemble_version": "2.0.1",
        "processing_time_ms": 625,
        "individual_predictions": {
            "CNN": {
                "class": "FLOOD",
                "confidence": 0.68,
                "processing_time_ms": 120
            },
            "QUANTUM": {
                "class": "FLOOD",
                "confidence": 0.72,
                "processing_time_ms": 250
            },
            "SVM": {
                "class": "FLOOD",
                "confidence": 0.76,
                "processing_time_ms": 45
            },
            "CONVEX_QUANTUM": {
                "class": "FLOOD",
                "confidence": 0.88,
                "processing_time_ms": 320
            }
        }
    },
    "alert": {
        "alert_id": "UUID",
        "risk_level": "HIGH|MEDIUM|LOW|CRITICAL",
        "message": "High confidence flood detected",
        "recommended_actions": ["string"]
    }
}
```

### 2. Event Message Contracts (Message Queue)

#### Event: ImageSubmitted

**Topic**: `disaster.images.submitted`  
**Frequency**: Real-time (as images arrive)

```json
{
    "event_id": "UUID",
    "event_type": "ImageSubmitted",
    "timestamp": "ISO8601",
    "submission_id": "UUID",
    "image_metadata": {
        "image_id": "UUID",
        "filename": "string",
        "file_size": 2097152,
        "dimensions": {"height": 224, "width": 224},
        "format": "JPG|PNG",
        "source": "API_UPLOAD|IOT_SENSOR",
        "hash": "SHA256_hash"
    },
    "correlation_id": "UUID"
}
```

#### Event: ImagePreprocessed

**Topic**: `disaster.images.preprocessed`  
**Frequency**: ~5-10 per second (follows ImageSubmitted)

```json
{
    "event_id": "UUID",
    "event_type": "ImagePreprocessed",
    "timestamp": "ISO8601",
    "submission_id": "UUID",
    "image_id": "UUID",
    "preprocessing_details": {
        "normalized_size": [224, 224],
        "preprocessing_time_ms": 85,
        "quality_check": {
            "is_valid": true,
            "quality_score": 0.95,
            "issues": []
        },
        "augmentation_applied": "NONE|RANDOM_CROP|ROTATION"
    },
    "correlation_id": "UUID"
}
```

#### Event: InferenceRequested

**Topic**: `disaster.inference.requested`  
**Frequency**: ~5-10 per second (follows ImagePreprocessed)

```json
{
    "event_id": "UUID",
    "event_type": "InferenceRequested",
    "timestamp": "ISO8601",
    "submission_id": "UUID",
    "image_id": "UUID",
    "models_to_run": ["CNN", "QUANTUM", "SVM", "CONVEX_QUANTUM"],
    "ensemble_config": {
        "version": "2.0.1",
        "weights": {
            "CNN": 0.15,
            "QUANTUM": 0.20,
            "SVM": 0.25,
            "CONVEX_QUANTUM": 0.40
        }
    },
    "hardware_preference": "CPU|GPU|AUTO",
    "correlation_id": "UUID",
    "priority": "NORMAL|HIGH|CRITICAL"
}
```

#### Event: PredictionReady

**Topic**: `disaster.prediction.ready`  
**Frequency**: ~2-5 per second (1 per completed model inference)

```json
{
    "event_id": "UUID",
    "event_type": "PredictionReady",
    "timestamp": "ISO8601",
    "inference_id": "UUID",
    "image_id": "UUID",
    "submission_id": "UUID",
    "model_name": "CNN|QUANTUM|SVM|CONVEX_QUANTUM",
    "model_version": "1.0.0",
    "prediction": {
        "class": "FLOOD|FIRE|EARTHQUAKE|CYCLONE|LANDSLIDE|NORMAL|UNKNOWN",
        "class_probabilities": {
            "FLOOD": 0.68,
            "FIRE": 0.12,
            "EARTHQUAKE": 0.08,
            "CYCLONE": 0.07,
            "LANDSLIDE": 0.03,
            "NORMAL": 0.02
        },
        "confidence_score": 0.68,
        "raw_output_hash": "SHA256_hash",
        "processing_time_ms": 125
    },
    "correlation_id": "UUID"
}
```

#### Event: EnsemblePredictionComplete

**Topic**: `disaster.ensemble.complete`  
**Frequency**: ~2-5 per second (aggregates 4 predictions)

```json
{
    "event_id": "UUID",
    "event_type": "EnsemblePredictionComplete",
    "timestamp": "ISO8601",
    "inference_id": "UUID",
    "image_id": "UUID",
    "submission_id": "UUID",
    "ensemble_prediction": {
        "final_class": "FLOOD",
        "final_confidence": 0.9087,
        "uncertainty_score": 0.0523,
        "prediction_rationale": {
            "individual_predictions": [
                {
                    "model": "CNN",
                    "prediction": "FLOOD",
                    "confidence": 0.68,
                    "weight": 0.15
                },
                {
                    "model": "QUANTUM",
                    "prediction": "FLOOD",
                    "confidence": 0.72,
                    "weight": 0.20
                },
                {
                    "model": "SVM",
                    "prediction": "FLOOD",
                    "confidence": 0.76,
                    "weight": 0.25
                },
                {
                    "model": "CONVEX_QUANTUM",
                    "prediction": "FLOOD",
                    "confidence": 0.88,
                    "weight": 0.40
                }
            ],
            "fusion_method": "weighted_average",
            "meta_learner_output": 0.9087
        },
        "total_processing_time_ms": 625
    },
    "ensemble_version": "2.0.1",
    "correlation_id": "UUID"
}
```

#### Event: AlertTriggered

**Topic**: `disaster.alert.triggered`  
**Frequency**: ~0.5-2 per second (depends on confidence threshold)

```json
{
    "event_id": "UUID",
    "event_type": "AlertTriggered",
    "timestamp": "ISO8601",
    "alert_id": "UUID",
    "inference_id": "UUID",
    "disaster_type": "FLOOD|FIRE|EARTHQUAKE|CYCLONE|LANDSLIDE",
    "risk_level": "CRITICAL|HIGH|MEDIUM|LOW",
    "risk_score": 0.9087,
    "alert_details": {
        "predicted_class": "FLOOD",
        "confidence": 0.9087,
        "affected_region": "string",
        "estimated_impact": {
            "severity": "HIGH",
            "affected_area_km2": 500,
            "population_at_risk": 50000
        }
    },
    "recommended_actions": [
        "Evacuate low-lying areas",
        "Issue disaster warning",
        "Activate emergency response"
    ],
    "recipients": {
        "email": ["emergency@region.gov"],
        "sms": ["+1234567890"],
        "webhook": ["https://alert-receiver.example.com/webhook"]
    },
    "correlation_id": "UUID"
}
```

#### Event: ResultsPersisted

**Topic**: `disaster.results.persisted`  
**Frequency**: ~2-5 per second (after database save)

```json
{
    "event_id": "UUID",
    "event_type": "ResultsPersisted",
    "timestamp": "ISO8601",
    "inference_id": "UUID",
    "submission_id": "UUID",
    "storage_status": {
        "database_saved": true,
        "cache_updated": true,
        "archive_queued": true
    },
    "correlation_id": "UUID"
}
```

### 3. Data Exchange Frequencies

| Data Stream | Frequency | Volume | Format | Transport |
|------------|-----------|--------|--------|-----------|
| **Image Submissions** | 10-100/sec | 2-5 MB/image | Binary (JPG/PNG) | REST API, gRPC |
| **Image Events** | Same as submissions | JSON metadata | JSON | RabbitMQ/Kafka |
| **Inference Events** | 4× per submission | ~2 KB per event | JSON | RabbitMQ/Kafka |
| **Model Predictions** | 4×inference freq (40-400/sec) | ~5 KB per prediction | JSON | RabbitMQ/Kafka |
| **Ensemble Results** | 10-100/sec | ~8 KB per result | JSON | RabbitMQ/Kafka |
| **Alerts** | 5-50/sec | ~3 KB per alert | JSON | RabbitMQ/Kafka |
| **Database Writes** | 20-150/sec | ~10 KB per transaction | SQL | Direct JDBC |
| **Cache Updates** | 30-200/sec | ~5 KB per update | Binary | Redis protocol |
| **Metrics/Telemetry** | 100-1000/sec | ~500 B per metric | JSON | Prometheus |

### 4. Data Sets

#### Core Data Sets

| Dataset | Type | Size | Updates | Retention |
|---------|------|------|---------|-----------|
| **Raw Images** | Binary (JPG/PNG) | 500 GB+ | Real-time | 90 days |
| **Image Metadata** | JSON (PostgreSQL) | 10 GB | Real-time | Permanent |
| **Inference Results** | JSON (PostgreSQL) | 50 GB | Real-time | Permanent |
| **Model Weights** | Binary (PyTorch) | 200 MB × 4 models | Weekly | Latest 5 versions |
| **Ensemble Weights** | JSON (PostgreSQL) | ~1 MB | Weekly | Latest 10 sets |
| **Feature Cache** | Binary vectors | 50 GB | Daily | 7 days |
| **Audit Logs** | JSON (PostgreSQL) | 100 GB+ | Real-time | 1 year |
| **Performance Metrics** | Time-series (InfluxDB) | 10 GB | Continuous | 90 days |

### 5. Exchange Modes

#### Mode 1: REST API (Synchronous)
- **Use Case**: Interactive queries, result retrieval, configuration
- **Protocol**: HTTPS/HTTP2
- **Latency**: 100-500 ms
- **Reliability**: At least once (with retries)
- **Examples**: 
  - `POST /api/v1/images/submit`
  - `GET /api/v1/submissions/{id}/results`

#### Mode 2: gRPC (Synchronous)
- **Use Case**: Internal service-to-service communication, high-throughput
- **Protocol**: HTTP/2 + Protocol Buffers
- **Latency**: 10-50 ms
- **Reliability**: At least once
- **Examples**:
  - Model services → Ensemble service
  - Database queries

#### Mode 3: Message Queue - RabbitMQ/Kafka (Asynchronous)
- **Use Case**: Event propagation, decoupling services
- **Protocol**: AMQP / Kafka protocol
- **Latency**: 100-500 ms
- **Reliability**: At least once (with acknowledgments)
- **Examples**:
  - Image ingestion pipeline
  - Model inference pipeline
  - Alert distribution

#### Mode 4: WebSocket (Bidirectional Streaming)
- **Use Case**: Real-time alerts, live dashboards
- **Protocol**: WebSocket (ws/wss)
- **Latency**: 50-200 ms
- **Reliability**: Connection-based
- **Examples**:
  - Alert notifications
  - Live monitoring dashboards

#### Mode 5: File Exchange (Batch)
- **Use Case**: Batch processing, daily reports, data export
- **Protocol**: S3/MinIO API, SCP
- **Latency**: Varies (minutes to hours)
- **Reliability**: Checksums, retry logic
- **Examples**:
  - End-of-day reports
  - Model checkpoint backups
  - Data exports for analytics

---

## Deployment Strategy

### 1. Deployment Environment

**Production Infrastructure:**
- **Kubernetes Cluster**: 2+ availability zones, auto-scaling
- **Nodes**: Mixed (CPU-optimized, GPU-optimized, general-purpose)
- **Container Registry**: Private ECR/GCR/ACR
- **Service Mesh**: Istio (optional, for advanced traffic management)
- **Observability**: Prometheus, Grafana, ELK Stack

### 2. CI/CD Pipeline

```
Git Commit
    │
    ├─→ Code Build (Unit tests)
    │
    ├─→ Code Quality (SonarQube)
    │
    ├─→ Build Docker Images
    │
    ├─→ Push to Registry
    │
    ├─→ Deploy to Staging
    │
    ├─→ Integration Tests
    │
    ├─→ Performance Tests
    │
    └─→ Deploy to Production (Blue-Green)
```

### 3. Scaling Strategy

```
Auto-Scaling Rules:

CNN Service:
  - CPU > 70% : Scale up
  - Scale: +2 replicas (max: 10)
  - Cool down: 5 minutes

Quantum Service (GPU):
  - GPU Memory > 85% : Scale up
  - Scale: +1 replica (max: 4)
  - Cost-sensitive due to GPU

SVM Service:
  - CPU > 60% : Scale up
  - Scale: +3 replicas (max: 15)
  - Lightweight, fast to scale

Message Queue:
  - Queue length > 1000 : Scale consumers
  - Auto-scale model services based on queue depth
```

---

## Technology Stack

| Layer | Components | Technologies |
|-------|----------|-----------|
| **Frontend** | Web UI, Mobile App, CLI | React/Vue.js, React-Native, Python Click |
| **API Gateway** | Request routing, Auth, Rate limit | Kong, AWS API Gateway, nginx |
| **Service Mesh** | Traffic management, Service discovery | Istio, Linkerd |
| **Microservices** | Python, Fast API, Flask, Docker | FastAPI, Flask, Gunicorn |
| **ML Models** | PyTorch, PennyLane, CVXPY | PyTorch, PennyLane, CVXPY |
| **Message Queue** | Event bus, Async processing | RabbitMQ, Kafka, Redis |
| **Caching** | Hot data, Session store | Redis, Memcached |
| **Primary Database** | Relational for structured data | PostgreSQL 13+ |
| **Time-Series DB** | Metrics, Telemetry | InfluxDB, TimescaleDB |
| **Search** | Log, event search | Elasticsearch |
| **Object Storage** | Images, models, archives | S3, MinIO, GCS |
| **Container Orchestration** | Service deployment, scaling | Kubernetes, Docker |
| **Monitoring** | Metrics, Logs, Traces | Prometheus, Grafana, Jaeger |
| **Logging** | Centralized logging | ELK Stack (Elasticsearch, Logstash, Kibana) |

---

## Conclusion

The **Microservices + Event-Driven Architecture** provides:

✅ **Scalability**: Independent scaling of each model service  
✅ **Reliability**: Fault isolation and graceful degradation  
✅ **Maintainability**: Clear separation of concerns  
✅ **Real-time Processing**: Event-driven pipeline for instant alerts  
✅ **Extensibility**: Easy to add new models or services  
✅ **Observability**: Distributed tracing and comprehensive monitoring  

This architecture is production-ready and suitable for enterprise-scale disaster classification and early warning systems.

---

**Document Version**: 2.0  
**Last Updated**: March 2026  
**Architecture Review**: Quarterly
