# DisasterClassifier - Database Architecture & Schema

## Entity Relationship Diagram (Mermaid)

```mermaid
erDiagram
    SUBMISSIONS ||--o{ IMAGES : contains
    SUBMISSIONS ||--o{ INFERENCES : contains
    IMAGES ||--o{ INFERENCES : generates
    INFERENCES ||--o{ MODEL_PREDICTIONS : contains
    INFERENCES ||--o{ ALERTS : triggers
    
    MODEL_PREDICTIONS ||--o{ MODEL_METADATA : references
    ENSEMBLE_WEIGHTS ||--o{ MODEL_METADATA : references
    
    SUBMISSIONS ||--o{ ACTIVITY_LOGS : logs
    
    SUBMISSIONS {
        uuid submission_id PK
        string user_id
        timestamp submitted_at
        enum source_type
        string region
        jsonb metadata
        enum status
    }
    
    IMAGES {
        uuid image_id PK
        uuid submission_id FK
        string filename
        bigint file_size
        int height
        int width
        string format
        string hash UK
        timestamp uploaded_at
        decimal quality_score
    }
    
    INFERENCES {
        uuid inference_id PK
        uuid image_id FK
        uuid submission_id FK
        enum predicted_class
        decimal confidence_score
        decimal uncertainty_score
        int processing_time_ms
        string ensemble_version
        timestamp inference_timestamp
    }
    
    MODEL_PREDICTIONS {
        uuid prediction_id PK
        uuid inference_id FK
        enum model_name
        jsonb raw_output
        jsonb confidence_scores
        int processing_time_ms
        string model_version
    }
    
    ALERTS {
        uuid alert_id PK
        uuid inference_id FK
        enum risk_level
        string alert_type
        timestamp triggered_at
        boolean notification_sent
        jsonb recipients
    }
    
    MODEL_METADATA {
        int model_id PK
        enum model_name
        string version UK
        text architecture
        decimal accuracy
        decimal precision
        decimal recall
        decimal f1_score
        boolean is_active
    }
    
    ENSEMBLE_WEIGHTS {
        int weight_set_id PK
        string version_id UK
        decimal cnn_weight
        decimal quantum_weight
        decimal svm_weight
        decimal convex_quantum_weight
        boolean is_active
    }
    
    ACTIVITY_LOGS {
        bigserial log_id PK
        string user_id
        string action
        varchar resource_type
        varchar resource_id
        timestamp timestamp
    }
```

## Detailed Schema Documentation

### 1. SUBMISSIONS Table

**Purpose**: Track all image submission requests and their processing status

```sql
CREATE TABLE submissions (
    submission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_type source_type NOT NULL DEFAULT 'API_UPLOAD',
    region VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    status processing_status DEFAULT 'PENDING',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_status CHECK (status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'CANCELLED')),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_submitted_at (submitted_at DESC)
);
```

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| submission_id | UUID | PK, auto-gen | Unique request identifier |
| user_id | VARCHAR(255) | NOT NULL | User who submitted the image |
| submitted_at | TIMESTAMP TZ | DEFAULT NOW | When image was submitted |
| source_type | ENUM | NOT NULL | Origin: API, IoT, Satellite, Manual |
| region | VARCHAR(100) | Nullable | Geographic region (for geo-tagging) |
| metadata | JSONB | {} default | Flexible metadata storage (sensor info, coords) |
| status | ENUM | NOT NULL | Current state in processing pipeline |
| created_at | TIMESTAMP TZ | DEFAULT NOW | Row creation time |
| updated_at | TIMESTAMP TZ | DEFAULT NOW | Last update time |

**Indexes:**
- `idx_user_id`: Query submissions by user
- `idx_status`: Find pending/failed submissions
- `idx_submitted_at`: Time-based queries, pagination

**Typical Queries:**
```sql
-- Get recent submissions for user
SELECT * FROM submissions 
WHERE user_id = $1 
ORDER BY submitted_at DESC 
LIMIT 50;

-- Monitor pending items
SELECT COUNT(*) FROM submissions WHERE status = 'PENDING';

-- Clean up old processing
DELETE FROM submissions WHERE status = 'COMPLETED' 
     AND submitted_at < NOW() - INTERVAL '90 days';
```

---

### 2. IMAGES Table

**Purpose**: Store image metadata and file references

```sql
CREATE TABLE images (
    image_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES submissions(submission_id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    original_path VARCHAR(512),
    file_size BIGINT NOT NULL,
    height INTEGER NOT NULL CHECK (height > 0),
    width INTEGER NOT NULL CHECK (width > 0),
    format VARCHAR(10) NOT NULL CHECK (format IN ('JPG', 'PNG', 'TIFF', 'WEBP')),
    hash VARCHAR(64) UNIQUE NOT NULL,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_type source_type NOT NULL,
    quality_score DECIMAL(3,2) CHECK (quality_score BETWEEN 0 AND 1),
    storage_path VARCHAR(512),
    
    INDEX idx_submission_id (submission_id),
    INDEX idx_hash (hash),
    INDEX idx_uploaded_at (uploaded_at DESC)
);
```

**Columns:**
| Column | Type | Purpose |
|--------|------|---------|
| image_id | UUID | Unique image identifier |
| submission_id | UUID FK | Reference to submission request |
| filename | VARCHAR(255) | Original filename |
| original_path | VARCHAR(512) | Full original path (for audit) |
| file_size | BIGINT | Size in bytes |
| height, width | INTEGER | Image dimensions |
| format | VARCHAR(10) | File format (JPG/PNG/TIFF/WEBP) |
| hash | VARCHAR(64) | SHA256 hash (deduplication) |
| uploaded_at | TIMESTAMP TZ | Upload timestamp |
| source_type | ENUM | Same as submission source |
| quality_score | DECIMAL(3,2) | Image quality assessment (0-1) |
| storage_path | VARCHAR(512) | S3/MinIO object key |

**Deduplication Strategy:**
```sql
-- Check if image already exists
SELECT image_id FROM images WHERE hash = $image_hash;

-- If exists, reuse inference results from existing image
SELECT * FROM inferences WHERE image_id = $existing_image_id;
```

---

### 3. INFERENCES Table

**Purpose**: Store final inference results (main results table)

```sql
CREATE TABLE inferences (
    inference_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    image_id UUID NOT NULL REFERENCES images(image_id) ON DELETE CASCADE,
    submission_id UUID NOT NULL REFERENCES submissions(submission_id) ON DELETE CASCADE,
    predicted_class disaster_class NOT NULL,
    confidence_score DECIMAL(5,4) NOT NULL CHECK (confidence_score BETWEEN 0 AND 1),
    uncertainty_score DECIMAL(5,4) CHECK (uncertainty_score BETWEEN 0 AND 1),
    processing_time_ms INTEGER CHECK (processing_time_ms > 0),
    ensemble_version VARCHAR(50),
    inference_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status processing_status DEFAULT 'COMPLETED',
    error_message TEXT,
    
    INDEX idx_image_id (image_id),
    INDEX idx_submission_id (submission_id),
    INDEX idx_predicted_class (predicted_class),
    INDEX idx_inference_timestamp (inference_timestamp DESC),
    INDEX idx_confidence_score (confidence_score DESC)
);
```

**Columns:**
| Column | Type | Purpose | Sample Values |
|--------|------|---------|---------------|
| inference_id | UUID | Result identifier | f47ac10b-58cc-4372-a567-0e02b2c3d479 |
| image_id | UUID FK | Related image | ... |
| submission_id | UUID FK | Related submission | ... |
| predicted_class | ENUM | Classification result | FLOOD, FIRE, EARTHQUAKE, ... |
| confidence_score | DECIMAL(5,4) | Ensemble confidence (0-1) | 0.9087 |
| uncertainty_score | DECIMAL(5,4) | Bayesian uncertainty | 0.0523 |
| processing_time_ms | INTEGER | Total end-to-end time | 625 |
| ensemble_version | VARCHAR(50) | Model version used | 2.0.1 |
| inference_timestamp | TIMESTAMP TZ | When inference ran | 2026-03-26 14:35:22Z |
| status | ENUM | Processing status | COMPLETED, FAILED |
| error_message | TEXT | Error details (if failed) | "Quantum service timeout" |

**Analytics Queries:**
```sql
-- Daily accuracy by disaster type
SELECT 
    DATE(inference_timestamp) as date,
    predicted_class,
    COUNT(*) as count,
    AVG(confidence_score) as avg_confidence
FROM inferences
WHERE inference_timestamp > NOW() - INTERVAL '7 days'
GROUP BY date, predicted_class
ORDER BY date DESC;

-- High-confidence predictions (for alert triggering)
SELECT * FROM inferences 
WHERE confidence_score > 0.95 
  AND predicted_class IN ('FLOOD', 'EARTHQUAKE', 'CYCLONE')
ORDER BY inference_timestamp DESC
LIMIT 100;
```

---

### 4. MODEL_PREDICTIONS Table

**Purpose**: Store individual model outputs for ensemble composition

```sql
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
```

**raw_output JSONB Structure:**
```json
{
    "logits": [0.1, 2.3, -0.5, 1.8, 0.2, -1.1],
    "class_id": 0,
    "class_name": "FLOOD",
    "uncertainty": 0.052,
    "quantum_info": {
        "circuit_depth": 35,
        "num_qubits": 6,
        "measurement_basis": "computational"
    }
}
```

**confidence_scores JSONB Structure:**
```json
{
    "FLOOD": 0.68,
    "FIRE": 0.12,
    "EARTHQUAKE": 0.08,
    "CYCLONE": 0.07,
    "LANDSLIDE": 0.03,
    "NORMAL": 0.02
}
```

---

### 5. ALERTS Table

**Purpose**: Store risk alerts triggered by predictions

```sql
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
```

**recipients JSONB Structure:**
```json
{
    "email": [
        "emergency@region.gov",
        "disaster-mgmt@state.gov"
    ],
    "sms": ["+1234567890", "+0987654321"],
    "webhook": [
        "https://external-system.example.com/alert",
        "https://slack.com/webhooks/..."
    ],
    "push_notifications": ["user_123", "user_456"]
}
```

**Risk Level Thresholds:**
```
CRITICAL: Confidence > 95% + High-damage class (Earthquake/Cyclone)
HIGH:     Confidence > 85% + Medium-damage class (Flood/Fire)
MEDIUM:   Confidence > 70% + Lower-damage class (Landslide)
LOW:      Confidence < 70% or Normal classification
```

---

### 6. MODEL_METADATA Table

**Purpose**: Track model versions and performance metrics

```sql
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
    is_active BOOLEAN DEFAULT FALSE,
    deployment_status processing_status,
    performance_metrics JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_version (version),
    INDEX idx_is_active (is_active),
    INDEX idx_model_name (model_name)
);
```

**Example Rows:**
```sql
INSERT INTO model_metadata VALUES (
    DEFAULT,
    'CNN'::model_type,
    'cnn-resnet50-v1.0.0',
    'ResNet50 + Classification head',
    0.6800,
    0.6850,
    0.6800,
    0.6825,
    '2026-01-15 10:00:00Z',
    'disaster_images_2025_v1',
    '{"learning_rate": 3e-4, "batch_size": 64, "epochs": 120}',
    'abc123...def789',
    TRUE,
    'ACTIVE'::processing_status,
    '{"training_time_hours": 24, "best_epoch": 87, "convergence": true}',
    DEFAULT
);

INSERT INTO model_metadata VALUES (
    DEFAULT,
    'CONVEX_QUANTUM'::model_type,
    'convex-quantum-v2.0.1',
    'CNN extractor + Quantum layer + SVM head',
    0.8812,
    0.8820,
    0.8812,
    0.8816,
    '2026-02-20 14:30:00Z',
    'disaster_images_2025_v1',
    '{"quantum_layers": 3, "svm_type": "RBF", "reg_strength": 0.01}',
    'def456...abc012',
    TRUE,
    'ACTIVE'::processing_status,
    '{"training_time_hours": 48, "best_epoch": 95}',
    DEFAULT
);
```

---

### 7. ENSEMBLE_WEIGHTS Table

**Purpose**: Store ensemble fusion weights (meta-learner parameters)

```sql
CREATE TABLE ensemble_weights (
    weight_set_id SERIAL PRIMARY KEY,
    version_id VARCHAR(50) NOT NULL UNIQUE,
    cnn_weight DECIMAL(5,4) NOT NULL,
    quantum_weight DECIMAL(5,4) NOT NULL,
    svm_weight DECIMAL(5,4) NOT NULL,
    convex_quantum_weight DECIMAL(5,4) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    performance_score DECIMAL(5,4),
    is_active BOOLEAN DEFAULT FALSE,
    validation_metrics JSONB,
    
    CONSTRAINT weight_sum_equals_one CHECK (
        ROUND(cnn_weight + quantum_weight + svm_weight + convex_quantum_weight, 5) = 1.0
    ),
    INDEX idx_version_id (version_id),
    INDEX idx_is_active (is_active)
);
```

**Example Rows:**
```sql
-- Best performing weights (currently in production)
INSERT INTO ensemble_weights VALUES (
    DEFAULT,
    'ensemble-v2.0.1',
    0.15,  -- CNN: 15%
    0.20,  -- Quantum: 20%
    0.25,  -- SVM: 25%
    0.40,  -- Convex-Quantum: 40% (best individual model)
    DEFAULT,
    0.9087,
    TRUE,
    '{"f1_score": 0.9066, "macro_precision": 0.9045, "macro_recall": 0.9087}'
);

-- Previous version (for rollback)
INSERT INTO ensemble_weights VALUES (
    DEFAULT,
    'ensemble-v1.0.0',
    0.25,
    0.25,
    0.25,
    0.25,  -- Equal weights
    '2025-12-01 09:00:00Z',
    0.8745,
    FALSE,
    '{"f1_score": 0.8736, "macro_precision": 0.8751}'
);
```

**Ensemble Prediction Calculation:**
```python
def ensemble_predict(predictions: dict, weights: dict) -> tuple:
    """
    predictions: {
        'CNN': {'probs': [p1,...,p7], 'confidence': 0.68},
        'QUANTUM': {...},
        'SVM': {...},
        'CONVEX_QUANTUM': {...}
    }
    weights: {
        'CNN': 0.15,
        'QUANTUM': 0.20,
        'SVM': 0.25,
        'CONVEX_QUANTUM': 0.40
    }
    Returns: (predicted_class, confidence, uncertainty)
    """
    weighted_probs = np.zeros(7)  # 7 disaster classes
    
    for model_name, weight in weights.items():
        model_probs = predictions[model_name]['probs']
        weighted_probs += weight * np.array(model_probs)
    
    predicted_class = np.argmax(weighted_probs)
    confidence = weighted_probs[predicted_class]
    
    # Bayesian uncertainty as entropy
    uncertainty = -np.sum(weighted_probs * np.log(weighted_probs + 1e-10))
    
    return predicted_class, confidence, uncertainty
```

---

### 8. ACTIVITY_LOGS Table

**Purpose**: Audit trail for compliance and security

```sql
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
    INDEX idx_resource_id (resource_id),
    INDEX idx_action (action)
);
```

**Example Entries:**
```sql
INSERT INTO activity_logs VALUES (
    DEFAULT,
    'analyst_123',
    'SUBMIT_IMAGE',
    'submission',
    'f47ac10b-58cc-4372-a567-0e02b2c3d479',
    DEFAULT,
    'COMPLETED'::processing_status,
    '{"source": "API_UPLOAD", "image_size_mb": 2.1}',
    '192.168.1.100'::inet,
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
);

INSERT INTO activity_logs VALUES (
    DEFAULT,
    'admin_001',
    'UPDATE_MODEL_WEIGHTS',
    'ensemble_weights',
    'ensemble-v2.0.1',
    DEFAULT,
    'COMPLETED'::processing_status,
    '{"previous": "ensemble-v1.0.0", "new": "ensemble-v2.0.1", "reason": "performance_improvement"}',
    '10.0.0.50'::inet,
    'curl/7.68.0'
);
```

---

## Performance Optimization

### 1. Indexing Strategy

```sql
-- Multiple column indexes for common queries
CREATE INDEX idx_inference_search 
ON inferences(predicted_class, confidence_score DESC, inference_timestamp DESC);

CREATE INDEX idx_submission_status_time 
ON submissions(status, submitted_at DESC);

-- Partial indexes for common filters
CREATE INDEX idx_active_alerts 
ON alerts(triggered_at DESC) 
WHERE notification_sent = FALSE;

CREATE INDEX idx_high_confidence 
ON inferences(inference_timestamp DESC) 
WHERE confidence_score > 0.90;
```

### 2. Materialized Views for Analytics

```sql
CREATE MATERIALIZED VIEW daily_stats AS
SELECT 
    DATE(inference_timestamp) as date,
    predicted_class,
    COUNT(*) as total_predictions,
    AVG(confidence_score) as avg_confidence,
    MAX(confidence_score) as max_confidence,
    MIN(confidence_score) as min_confidence,
    STDDEV(confidence_score) as stddev_confidence,
    SUM(CASE WHEN confidence_score > 0.95 THEN 1 ELSE 0 END) as high_confidence_count
FROM inferences
WHERE inference_timestamp > NOW() - INTERVAL '1 year'
GROUP BY date, predicted_class;

CREATE INDEX idx_daily_stats_date ON daily_stats(date DESC);

-- Refresh every 1 hour
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_stats;
```

### 3. Partitioning Strategy

```sql
-- Partition inferences by month for better query performance
CREATE TABLE inferences_2026_03 PARTITION OF inferences
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');

CREATE TABLE inferences_2026_04 PARTITION OF inferences
    FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');

-- Automatic archive of old data
CREATE TABLE inferences_archive PARTITION OF inferences
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
```

---

## Data Retention & Archival

```sql
-- Cold storage archival job (runs daily at 2 AM)
CREATE PROCEDURE archive_old_inferences()
LANGUAGE plpgsql
AS $$
BEGIN
  -- Move old completed inferences to archive
  INSERT INTO inferences_archive
  SELECT * FROM inferences
  WHERE inference_timestamp < NOW() - INTERVAL '30 days'
    AND status = 'COMPLETED';
  
  -- Clean up display
  DELETE FROM inferences
  WHERE inference_timestamp < NOW() - INTERVAL '30 days'
    AND status = 'COMPLETED';
    
  DELETE FROM images
  WHERE uploaded_at < NOW() - INTERVAL '30 days'
    AND (SELECT COUNT(*) FROM inferences WHERE image_id = images.image_id) = 0;
END;
$$;

-- Schedule archival
SELECT cron.schedule('archive-old-data', '0 2 * * *', 'CALL archive_old_inferences()');
```

---

## Redis Cache Schema

```
Key Naming Convention: namespace:entity:id:property

Hot Cache (1 hour TTL):
  inference:{id} → JSON inference object
  submission:{id} → JSON submission state
  session:{session_id} → User session data

Warm Cache (1 day TTL):
  model:metrics:{name}:{version} → JSON metrics
  ensemble:weights:{version} → JSON weights config
  features:image:{id} → 2048-D feature vector (float32 compressed)

Leaderboard (updated hourly):
  stats:predictions:today → HASH {disaster_type: count}
  stats:confidence:today → ZSET {confidence_score: inference_id}

Rate Limiting:
  rate_limit:{user_id}:{endpoint} → Counter with TTL

Session Management:
  session:{uuid} → {user_info, permissions, last_active}
  sessions:user:{user_id} → SET {session_id1, session_id2}
```
