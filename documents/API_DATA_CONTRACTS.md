# DisasterClassifier - Data Exchange & Integration Contracts

## 1. Data Exchange Overview

### Exchange Frequency & Load Profile

```
PEAK HOURS (Disaster High-Risk Periods): 5 AM - 8 PM
        ┌─────────────────────────────────────────┐
        │ Image Throughput                        │
  RPS   │ ╱╲                                      │
        │╱  ╲                                     │
  150   │    ╲                                    │
        │     ╲   ╱╲     ╱╲                     │
  100   │      ╲╱  ╲────╱  ╲                   │
        │               ╲╱╲╱╲                 │
   50   │                     ╲   ╱╲           │
        │                      ╲╱  ╲╱          │
    0   │__________________________           │
        └──────────────────────────────────────┘
        00:00  06:00  12:00  18:00  24:00 (Hours)

PEAK LOAD: 150 requests/second
AVERAGE: 50 requests/second
SUSTAINED: 8-12 hours per day
```

| Time Period | Requests/sec | Data Volume/sec | Queue Depth |
|-------------|-------------|-----------------|------------|
| Peak Hours (5-8 PM) | 100-150 | 250-375 MB | 1000s |
| Normal Hours (8 AM-5 PM) | 50-80 | 125-200 MB | 100-500 |
| Off-Peak (8 PM-5 AM) | 10-20 | 25-50 MB | 10-50 |
| Disaster Alert Period | 200-300 | 500-750 MB | 10000+ |

---

## 2. REST API Data Contracts

### 2.1 Image Submission Endpoint

**Endpoint**: `POST /api/v1/images/submit`

**Rate Limiting**: 1000 requests/minute per user/API key

**Request Headers:**
```
Authorization: Bearer {JWT_TOKEN}
Content-Type: multipart/form-data
X-Request-ID: {UUID}                    # Idempotency key
X-Correlation-ID: {UUID}                # Trace distributed requests
X-Priority: NORMAL|HIGH|CRITICAL        # Processing priority
User-Agent: DisasterMonitor/2.0 (+https://example.com)
```

**Request Body (Multipart):**
```multipart
--boundary
Content-Disposition: form-data; name="file"; filename="disaster_001.jpg"
Content-Type: image/jpeg

[Binary image data]
--boundary
Content-Disposition: form-data; name="metadata"
Content-Type: application/json

{
    "source": "IOT_SENSOR",
    "region": "coastal_region_1",
    "sensor_id": "sensor_4567",
    "coordinates": {
        "latitude": 12.9716,
        "longitude": 77.5946
    },
    "timestamp": "2026-03-26T19:30:45Z",
    "alert_if_confident": true,
    "custom_tags": ["region:south", "source:rtk-gps"]
}
--boundary--
```

**Response (202 Accepted):**
```json
{
    "status": "ACCEPTED",
    "submission_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "tracking_url": "/api/v1/submissions/f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "polling_interval_seconds": 5,
    "estimated_processing_time_seconds": 8,
    "message": "Image submitted for processing. Check status using submission_id.",
    "webhook_configured": true,
    "links": {
        "status": "/api/v1/submissions/f47ac10b-58cc-4372-a567-0e02b2c3d479/status",
        "results": "/api/v1/submissions/f47ac10b-58cc-4372-a567-0e02b2c3d479/results",
        "cancel": "/api/v1/submissions/f47ac10b-58cc-4372-a567-0e02b2c3d479/cancel"
    }
}
```

**Error Responses:**

| Status | Case | Response |
|--------|------|----------|
| **400** | Malformed request, missing metadata | `{"error": "Invalid multipart format", "details": "..."}` |
| **401** | Missing/invalid JWT | `{"error": "Unauthorized", "message": "Invalid or expired token"}` |
| **403** | User doesn't have quota | `{"error": "Forbidden", "message": "API quota exceeded"}` |
| **413** | Image too large (>50 MB) | `{"error": "Payload too large", "max_size_mb": 50}` |
| **415** | Unsupported image format | `{"error": "Unsupported media type", "supported": ["image/jpeg", "image/png"]}` |
| **429** | Rate limited | `{"error": "Too many requests", "retry_after_seconds": 60}` |
| **503** | Service overloaded | `{"error": "Service unavailable", "estimated_recovery_seconds": 180}` |

**Example cURL Request:**
```bash
curl -X POST https://api.disasterclassifier.io/api/v1/images/submit \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -H "X-Request-ID: 550e8400-e29b-41d4-a716-446655440000" \
  -F "file=@disaster_001.jpg" \
  -F 'metadata={
        "source": "IOT_SENSOR",
        "region": "coastal_1",
        "coordinates": {"latitude": 12.9716, "longitude": 77.5946},
        "timestamp": "2026-03-26T19:30:45Z"
      }'
```

---

### 2.2 Submission Status Endpoint

**Endpoint**: `GET /api/v1/submissions/{submission_id}/status`

**Query Parameters:**
- `include_details` (boolean): Include full inference results (default: false)
- `include_timings` (boolean): Include processing timestamps (default: false)

**Response (200 OK - Processing):**
```json
{
    "submission_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "status": "PROCESSING",
    "submitted_at": "2026-03-26T19:30:45Z",
    "current_stage": "INFERENCE",
    "stage_details": {
        "preprocessing": {
            "status": "COMPLETED",
            "duration_ms": 85
        },
        "inference": {
            "status": "IN_PROGRESS",
            "progress": {
                "cnn_service": "COMPLETED (68 ms)",
                "quantum_service": "RUNNING (125 ms elapsed)",
                "svm_service": "COMPLETED (42 ms)",
                "convex_quantum_service": "QUEUED"
            }
        },
        "ensemble": {
            "status": "PENDING",
            "dependencies_ready": 3,
            "dependencies_total": 4
        }
    },
    "estimated_seconds_remaining": 2,
    "next_check_seconds": 2
}
```

**Response (200 OK - Completed):**
```json
{
    "submission_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "status": "COMPLETED",
    "submitted_at": "2026-03-26T19:30:45Z",
    "completed_at": "2026-03-26T19:30:53Z",
    "total_processing_time_ms": 8000,
    "result": {
        "inference_id": "87654321-4567-890a-bcde-f0123456789a",
        "predicted_class": "FLOOD",
        "confidence_score": 0.9087,
        "uncertainty_score": 0.0523,
        "ensemble_version": "2.0.1",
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
        },
        "prediction_explainability": {
            "contributing_models": [
                {
                    "model": "CONVEX_QUANTUM",
                    "contribution_weight": 0.40,
                    "confidence": 0.88,
                    "reasoning": "Quantum feature representation captured spatial patterns"
                },
                {
                    "model": "SVM",
                    "contribution_weight": 0.25,
                    "confidence": 0.76,
                    "reasoning": "Convex classifier boundary strongly separates FLOOD region"
                }
            ]
        }
    },
    "alert": {
        "alert_id": "al_550e8400-e29b-41d4-a716-446655440001",
        "risk_level": "HIGH",
        "message": "High-confidence flood detected in coastal region. Recommend evacuation of low-lying areas.",
        "recommended_actions": [
            "Issue Level 2 Warning",
            "Pre-position emergency response teams",
            "Notify population via emergency broadcast"
        ],
        "affected_area": {
            "region": "coastal_region_1",
            "coordinates": {
                "latitude": 12.9716,
                "longitude": 77.5946
            },
            "estimated_impact_radius_km": 50
        }
    }
}
```

**Response (404 Not Found):**
```json
{
    "error": "NOT_FOUND",
    "message": "Submission not found or expired",
    "submission_id": "invalid-id",
    "suggestion": "Check submission_id is correct. Results expire after 30 days."
}
```

---

### 2.3 Bulk Results Export Endpoint

**Endpoint**: `GET /api/v1/submissions/export`

**Query Parameters:**
```
?start_date=2026-03-01T00:00:00Z
&end_date=2026-03-31T23:59:59Z
&predicted_class=FLOOD,FIRE,EARTHQUAKE
&min_confidence=0.80
&format=csv|json|parquet
&include_images=false
```

**Response Headers:**
```
Content-Type: text/csv or application/json
Content-Disposition: attachment; filename="disaster_export_2026_03.csv"
Content-Encoding: gzip
X-Record-Count: 15234
X-Export-Date: 2026-03-26T20:15:30Z
```

**CSV Format Sample:**
```csv
submission_id,inference_id,predicted_class,confidence_score,uncertainty_score,inference_timestamp,region,source_type,user_id
f47ac10b-58cc-4372-a567-0e02b2c3d479,87654321-4567-890a-bcde-f0123456789a,FLOOD,0.9087,0.0523,2026-03-26T19:30:53Z,coastal_region_1,IOT_SENSOR,analyst_001
...
```

---

## 3. Message Queue (Event) Data Contracts

### 3.1 Message Format Specification

**Common Header (all events):**
```json
{
    "event_id": "UUID",
    "event_type": "string",
    "timestamp": "ISO8601",
    "correlation_id": "UUID",
    "causation_id": "UUID",
    "source_service": "string",
    "version": "string",
    "trace_parent": "string (W3C Trace Context)"
}
```

**Message Schema Versions:**
- Each event type versioned independently
- Backward compatibility maintained (new fields optional)
- Schema validation on publish/subscribe

---

### 3.2 Event: `disaster.images.submitted`

**Topic**: `disaster.images.submitted`  
**Partition Key**: `{submission_id}`  
**Priority**: NORMAL  
**Retention**: 7 days (for replay capability)  
**Subscribers**: 
- Preprocessing Service
- Results Service
- Analytics Pipeline

**Schema:**
```json
{
    "event_id": "UUID",
    "event_type": "ImageSubmitted",
    "event_version": "1.0.0",
    "timestamp": "ISO8601",
    "correlation_id": "UUID",
    "source_service": "api-gateway",
    
    "submission_id": "UUID",
    "user_id": "string",
    "source_type": "enum: API_UPLOAD|IOT_SENSOR|SATELLITE|BATCH",
    
    "image": {
        "filename": "string",
        "file_size_bytes": "integer",
        "format": "enum: JPG|PNG|TIFF",
        "dimensions": {
            "height": "integer",
            "width": "integer"
        },
        "hash": "SHA256 hex string"
    },
    
    "metadata": {
        "region": "string",
        "coordinates": {
            "latitude": "float",
            "longitude": "float"
        },
        "timestamp": "ISO8601",
        "sensor_id": "string (optional)",
        "alert_if_confident": "boolean",
        "custom_tags": ["string"]
    },
    
    "processing_config": {
        "priority": "enum: NORMAL|HIGH|CRITICAL",
        "enable_alert": "boolean",
        "models_to_run": ["CNN", "QUANTUM", "SVM", "CONVEX_QUANTUM"],
        "webhook_url": "URL (optional)"
    }
}
```

**Size**: ~2-3 KB  
**Frequency**: Real-time, 10-150 events/sec  
**Latency Requirements**: <100 ms from upload to queue

**Consumer Example (Python):**
```python
import json
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    'disaster.images.submitted',
    bootstrap_servers=['kafka-broker-1:9092'],
    group_id='preprocessing-service',
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest',
    enable_auto_commit=False
)

for message in consumer:
    event = message.value
    submission_id = event['submission_id']
    
    # Process image
    preprocessing_result = preprocess_image(event)
    
    # Emit next event
    publish_event('disaster.images.preprocessed', preprocessing_result)
    
    # Commit offset only after successful processing
    consumer.commit()
```

---

### 3.3 Event: `disaster.inference.predictions.ready`

**Topic**: `disaster.inference.predictions.ready`  
**Partition Key**: `{inference_id}`  
**Subscribers**: Ensemble Service, Analytics, Monitoring  
**Frequency**: 4 per ImageSubmitted (1 per model)

**Schema:**
```json
{
    "event_id": "UUID",
    "event_type": "PredictionReady",
    "event_version": "1.0.0",
    "timestamp": "ISO8601",
    "correlation_id": "UUID (same as image submission)",
    "source_service": "model-service-{model_name}",
    
    "inference_id": "UUID",
    "image_id": "UUID",
    "submission_id": "UUID",
    
    "model": {
        "name": "enum: CNN|QUANTUM|SVM|CONVEX_QUANTUM",
        "version": "string: 1.0.0",
        "processing_time_ms": "integer",
        "hardware_used": "enum: CPU|GPU"
    },
    
    "prediction": {
        "predicted_class_id": "integer: 0-6",
        "predicted_class_name": "enum: FLOOD|FIRE|EARTHQUAKE|CYCLONE|LANDSLIDE|NORMAL|UNKNOWN",
        "confidence_score": "float: 0.0-1.0",
        "class_probabilities": {
            "FLOOD": 0.68,
            "FIRE": 0.12,
            "EARTHQUAKE": 0.08,
            "CYCLONE": 0.07,
            "LANDSLIDE": 0.03,
            "NORMAL": 0.02
        },
        "raw_logits": "[0.456, 1.234, -0.789, ...]"
    },
    
    "metadata": {
        "model_weights_hash": "string",
        "batch_id": "UUID (if batched processing)",
        "inference_hardware_id": "string (GPU device"_id)",
        "queue_wait_time_ms": "integer",
        "model_load_time_ms": "integer"
    }
}
```

**Size**: ~5 KB per event  
**Frequency**: 4× prediction rate (40-600 events/sec peak)

---

### 3.4 Event: `disaster.ensemble.prediction.complete`

**Topic**: `disaster.ensemble.prediction.complete`  
**Partition Key**: `{submission_id}`  
**Subscribers**: Alert Service, Persistence Layer, Notification Service  
**Frequency**: Same as submissions (10-150 events/sec)

**Schema:**
```json
{
    "event_id": "UUID",
    "event_type": "EnsemblePredictionComplete",
    "event_version": "1.0.0",
    "timestamp": "ISO8601",
    "correlation_id": "UUID",
    "source_service": "ensemble-service",
    
    "inference_id": "UUID",
    "image_id": "UUID",
    "submission_id": "UUID",
    
    "ensemble": {
        "version": "string: 2.0.1",
        "final_prediction": {
            "class_id": "integer",
            "class_name": "enum: FLOOD|FIRE|...",
            "confidence": "float",
            "uncertainty": "float"
        },
        "component_predictions": [
            {
                "model": "CNN",
                "class_name": "FLOOD",
                "confidence": 0.68,
                "weight": 0.15
            },
            {
                "model": "QUANTUM",
                "class_name": "FLOOD",
                "confidence": 0.72,
                "weight": 0.20
            },
            {
                "model": "SVM",
                "class_name": "FLOOD",
                "confidence": 0.76,
                "weight": 0.25
            },
            {
                "model": "CONVEX_QUANTUM",
                "class_name": "FLOOD",
                "confidence": 0.88,
                "weight": 0.40
            }
        ],
        "fusion_method": "weighted_average|stacking|voting"
    },
    
    "timing": {
        "total_processing_ms": 625,
        "preprocessing_ms": 85,
        "model_inference_ms": 500,
        "ensemble_aggregation_ms": 40
    },
    
    "quality_metrics": {
        "all_models_completed": true,
        "timeout_models": [],
        "confidence_variance": 0.074
    }
}
```

**Size**: ~8 KB  
**Latency SLA**: <750 ms from submit to complete

---

### 3.5 Event: `disaster.alert.triggered`

**Topic**: `disaster.alert.triggered`  
**Partition Key**: `{alert_id}`  
**Subscribers**: Notification Service, Audit Log, Dashboard  
**Frequency**: ~10-50% of ensemble predictions (depends on confidence)

**Schema:**
```json
{
    "event_id": "UUID",
    "event_type": "AlertTriggered",
    "event_version": "2.0.0",
    "timestamp": "ISO8601",
    "correlation_id": "UUID",
    "source_service": "alert-service",
    
    "alert_id": "UUID",
    "inference_id": "UUID",
    "submission_id": "UUID",
    
    "disaster": {
        "type": "enum: FLOOD|FIRE|EARTHQUAKE|CYCLONE|LANDSLIDE",
        "confidence": 0.9087,
        "classification_version": "2.0.1"
    },
    
    "risk_assessment": {
        "risk_level": "enum: CRITICAL|HIGH|MEDIUM|LOW",
        "risk_score": 0.92,
        "reasoning": [
            "High-confidence FLOOD prediction (0.91)",
            "Peak flood season (March flooding)",
            "Sensor location near flood-prone zone"
        ]
    },
    
    "geographic_context": {
        "region": "coastal_region_1",
        "coordinates": {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "accuracy_meters": 50
        },
        "affected_population_estimate": 50000,
        "critical_infrastructure_nearby": [
            "hospital_id_123",
            "water_treatment_plant_456"
        ]
    },
    
    "recommended_actions": [
        {
            "priority": 1,
            "action": "ISSUE_DISASTER_WARNING",
            "details": "Level 2 warning for flood risk"
        },
        {
            "priority": 2,
            "action": "EVACUATE_ZONE",
            "details": "Evacuate 2 km radius low-lying areas"
        },
        {
            "priority": 3,
            "action": "POSITION_RESCUE_TEAMS",
            "details": "Pre-position NDRF teams at staging areas"
        }
    ],
    
    "notification_config": {
        "channels": {
            "email": {
                "recipients": ["emergency@state.gov"],
                "template": "FLOOD_ALERT_L2"
            },
            "sms": {
                "recipients": ["+91-9876543210"],
                "template": "FLOOD_WARNING"
            },
            "webhook": {
                "urls": ["https://external-system.example.com/alert"],
                "retry_policy": "exponential_backoff_3_attempts"
            },
            "internal_notification": {
                "channels": ["slack", "dashboard"],
                "teams": ["emergency_response"]
            }
        }
    },
    
    "compliance": {
        "regulation_references": ["NDMA_2016", "DM_ACT_2005"],
        "notification_deadline_seconds": 300,
        "audit_required": true
    }
}
```

**Size**: ~12 KB  
**Frequency**: 10-50 events/sec during peak alerts

---

## 4. Webhook Notification Contract

**Callback Pattern** - When user provides webhook_url in submission:

**POST {webhook_url}**  
**Headers:**
```
X-Signature: SHA256={HMAC_SIGNATURE}
X-Webhook-ID: {UUID}
X-Retry-Count: 0
Content-Type: application/json
```

**Request Body:**
```json
{
    "event_type": "prediction.completed|alert.triggered|processing.failed",
    "submission_id": "UUID",
    "inference_id": "UUID",
    "result": {
        "predicted_class": "FLOOD",
        "confidence": 0.9087,
        "processing_time_ms": 625
    },
    "timestamp": "ISO8601"
}
```

**Expected Response:**
```json
{
    "status": "RECEIVED",
    "acknowledged": true
}
```

**Retry Policy:**
- Retry up to 3 times on failure
- Exponential backoff: 5s, 25s, 125s
- Total retry window: 2.5 minutes

---

## 5. Data Exchange Performance Requirements

| Exchange Type | Latency P50 | Latency P99 | Throughput | Reliability |
|---------------|------------|-----------|-----------|------------|
| **REST API Upload** | <500 ms | <2 sec | 100-200 RPS | 99.95% |
| **Status Polling** | <100 ms | <500 ms | 1000+ RPS | 99.99% |
| **Kafka Events** | <50 ms | <200 ms | 10K+ msg/sec | At-least-once |
| **Database Writes** | <5 ms | <50 ms | 1000+ writes/sec | Transactions |
| **Webhook Callbacks** | <500 ms | <2 sec | 100 RPS | Retry logic |
| **WebSocket Updates** | <100 ms | <500 ms | Per-connection | Persistent |

---

## 6. Error Handling & Retry Strategies

### API Retry Policy (Client-side)

```python
def submit_with_retry(image_file, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.post(
                'https://api.disasterclassifier.io/api/v1/images/submit',
                files={'file': image_file},
                headers={
                    'Authorization': f'Bearer {token}',
                    'X-Request-ID': str(uuid4())
                },
                timeout=30
            )
            return response
        except requests.exceptions.Timeout:
            wait_time = 2 ** attempt  # Exponential backoff
            time.sleep(wait_time)
        except requests.exceptions.ConnectionError:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    
    raise Exception("Max retries exceeded")
```

### Event Consumer Failure Handling

```python
def process_event_with_error_handling(event, max_retries=3):
    for attempt in range(max_retries):
        try:
            # Process event
            result = process_prediction_event(event)
            
            # Only commit offset on success
            consumer.commit()
            return result
            
        except DeadLetterQueueException as e:
            # Unrecoverable error - move to DLQ
            poison_queue.send(event)
            consumer.commit()  # Don't retry
            break
            
        except TemporaryFailureException as e:
            if attempt < max_retries - 1:
                # Exponential backoff before retry
                time.sleep((2 ** attempt) + random.uniform(0, 1))
                continue
            else:
                # Max retries exceeded - DLQ
                poison_queue.send(event)
                consumer.commit()
                raise
                
        except Exception as e:
            # Unexpected error
            logger.error(f"Unexpected error: {e}", extra={"event": event})
            raise
```

---

## 7. Data Security & Encryption

### Transit Encryption
- **All APIs**: TLS 1.3, HSTS headers
- **Message Queues**: SASL/SSL for Kafka
- **Database**: SSL connections required
- **WebSocket**: WSS (WebSocket Secure)

### Data Encryption
```json
{
    "encryption": {
        "at_rest": {
            "database": "AES-256-GCM key rotation every 90 days",
            "object_storage": "SSE-S3 with user-managed keys",
            "secrets": "Encrypted in Vault"
        },
        "in_transit": {
            "api": "TLS 1.3",
            "kafka": "SASL_SSL",
            "internal_rpc": "mTLS with certificate rotation"
        }
    }
}
```

### Data Masking (PII)
```python
def mask_pii_in_logs(log_entry):
    """Remove sensitive data from logs"""
    log_entry['user_id'] = mask_substring(log_entry['user_id'])
    log_entry['coordinates'] = round_to_km(log_entry['coordinates'])
    log_entry['ip_address'] = mask_ip(log_entry['ip_address'])
    return log_entry
```

---

## 8. Compliance & Audit

### Data Retention Policy
```
Raw Images:     90 days (cold storage after 30 days)
Inference Results: Permanent (per regulation)
Audit Logs:     1 year minimum
Temporary Cache: Auto-expire (24 hours max)
```

### Audit Trail
All events logged with:
```json
{
    "timestamp": "ISO8601",
    "user_id": "masked",
    "action": "SUBMISSION|INFERENCE|ALERT|EXPORT",
    "resource_id": "UUID",
    "status": "SUCCESS|FAILURE",
    "details": {...},
    "ip_address": "masked",
    "regulation_tags": ["NDMA_2016", "DM_ACT_2005"]
}
```

---

## 9. Integration Examples

### Example 1: Real-time Alert Consumption (Python)

```python
import json
from kafka import KafkaConsumer
import requests

consumer = KafkaConsumer(
    'disaster.alert.triggered',
    bootstrap_servers=['kafka:9092'],
    group_id='notification-service',
    value_deserializer=lambda m: json.loads(m.decode())
)

for event in consumer:
    alert = event.value
    
    if alert['risk_level'] in ['CRITICAL', 'HIGH']:
        # Send to external emergency system
        payload = {
            'alert_id': alert['alert_id'],
            'disaster_type': alert['disaster']['type'],
            'risk_level': alert['risk_level'],
            'location': alert['geographic_context']['coordinates'],
            'actions': alert['recommended_actions']
        }
        
        response = requests.post(
            'https://external-system.example.com/emergencies',
            json=payload,
            headers={'Authorization': f'Bearer {api_key}'}
        )
        
        if response.ok:
            consumer.commit()
        else:
            # Retry on failure
            logger.error(f"Failed to send alert: {response.status_code}")
```

### Example 2: Webhook Integration (Node.js)

```javascript
const express = require('express');
const crypto = require('crypto');

const app = express();

// Middleware to verify webhook signature
app.use(express.json());
app.post('/webhooks/disaster-prediction', (req, res) => {
    const signature = req.headers['x-signature'];
    const webhookSecret = process.env.WEBHOOK_SECRET;
    
    // Verify HMAC signature
    const computedSignature = 'SHA256=' + 
        crypto.createHmac('sha256', webhookSecret)
               .update(JSON.stringify(req.body))
               .digest('hex');
    
    if (signature !== `SHA256=${computedSignature}`) {
        return res.status(401).json({ error: 'Invalid signature' });
    }
    
    const { event_type, result } = req.body;
    
    if (event_type === 'prediction.completed') {
        handlePrediction(result);
    } else if (event_type === 'alert.triggered') {
        notifyEmergencyTeam(result);
    }
    
    res.json({ status: 'RECEIVED', acknowledged: true });
});

app.listen(3000);
```

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **REST Endpoints** | 10+ endpoints for image submission, result retrieval, bulk export |
| **Event Topics** | 5 main topics covering full inference pipeline |
| **Message Format** | JSON with schema versioning for backward compatibility |
| **Data Exchange Modes** | REST (sync), Kafka (async), WebSocket (streaming), Webhooks (callbacks) |
| **Peak Load** | 150 RPS, ~375 MB/sec, sub-second latency |
| **Reliability** | 99.95% availability, at-least-once delivery, retry logic |
| **Security** | TLS 1.3, encryption at rest/transit, HMAC signatures |
| **Compliance** | Audit trail, data retention, PII masking, regulation references |
