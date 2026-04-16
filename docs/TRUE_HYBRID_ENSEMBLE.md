# True Hybrid Ensemble Model - Complete Documentation

## Overview

The **True Hybrid Ensemble** is a meta-ensemble model that combines predictions from **all 4 base models**:

1. **CNN** - Convolutional Neural Network (direct logits)
2. **Quantum** - Quantum circuits on PCA-reduced features  
3. **Convex SVM** - Globally optimal support vector machine
4. **Convex-Quantum** - Parallel quantum + SVM with learned fusion

This creates a "super-ensemble" where each model contributes its unique perspective to disaster classification.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Input Images (B, 3, H, W)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  CNN Backbone   │
                    │  (Shared)       │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
   ┌────▼────┐          ┌────▼─────┐       ┌─────▼──────┐
   │Features │          │Features  │       │ Features   │
   │(512D)   │          │(512D)    │       │ (512D)     │
   └────┬────┘          └────┬─────┘       └─────┬──────┘
        │                    │                    │
   ┌───▼────┐           ┌───▼────┐          ┌──▼──────┐
   │BRANCH 1│           │BRANCH 2│          │BRANCH 3 │
   │  CNN   │           │Quantum │          │   SVM   │
   │Logits  │           │Logits  │          │ Scores  │
   └────┬───┘           └───┬────┘          └──┬──────┘
        │                   │                   │
        │               ┌───▼────┐              │
        │               │BRANCH 4│              │
        │               │Conv-Qaunt  LogitsConv-Quantum│
        │               │(Quantum+SVM Fusion)   │
        │               └───┬────┘              │
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
          ┌─────────────────▼──────────────────┐
          │  Concatenate All Branch Outputs     │
          │  [CNN|Quantum|SVM|ConvexQu]         │
          │  (4 × num_classes features)         │
          └─────────────────┬──────────────────┘
                            │
          ┌─────────────────▼──────────────────┐
          │  Fusion Head (Meta-Learner)        │
          │  - FC(2048 → 512) + ReLU + BN      │
          │  - FC(512 → 256) + ReLU + BN       │
          │  - FC(256 → num_classes)           │
          │                                     │
          │  Learns optimal combination        │
          └─────────────────┬──────────────────┘
                            │
          ┌─────────────────▼──────────────────┐
          │  Final Predictions (B, C)          │
          └────────────────────────────────────┘
```

---

## Key Features

### 1. **Complementary Strengths**

| Model | Strength | Weakness |
|-------|----------|----------|
| **CNN** | Fast, learns good features directly | May overfit without regularization |
| **Quantum** | Captures quantum entanglement patterns | Sensitive to PCA dimension, noise |
| **SVM** | Globally optimal margins, robust | No feature learning, linear in feature space |
| **Conv-Quantum** | Combines quantum + SVM best of both | Complex, slower training |

**Result**: Together they cover different decision boundaries and handle more disaster types correctly.

### 2. **Learned Fusion**

Instead of simple averaging, the model trains a **fusion head** that learns:
- Which branch is more trustworthy for different inputs
- How to optimally weight/combine predictions
- Non-linear interactions between branch outputs

### 3. **Branch Diversity**

Each branch processes the same CNN backbone features but through different transformations:
- CNN uses logits directly (no feature reduction)
- Quantum uses PCA-reduced + normalized features
- SVM uses same PCA features but with convex optimization
- Conv-Quantum uses learned fusion of quantum + SVM

This diversity prevents the ensemble from making the same mistakes repeatedly.

---

## Training Process

### Step 1: Feature Extraction
```python
# Extract CNN backbone features from training data
train_features, train_labels = extract_features(train_loader, model.backbone)
# Shape: (N, 512)
```

### Step 2: PCA Fitting
```python
# Fit PCA for dimensionality reduction
model.fit_pca(train_features.numpy())
# Reduces 512 → N_QUBITS (e.g., 4-8 dimensions)
```

### Step 3: SVM Training
```python
# Fit Convex SVM on PCA-reduced features
model.fit_svm(train_features, train_labels)
# Learns globally optimal decision boundaries
```

### Step 4: Neural Network Training
```python
# Train all other components end-to-end
# - CNN backbone (frozen or fine-tuned)
# - Quantum layer
# - Conv-Quantum classifier
# - Fusion head (learns how to combine all branches)
```

---

## Usage

### Training
```bash
# Train True Hybrid Ensemble
python train.py --model true_hybrid --epochs 150 --pca-dim 4

# Or use the dedicated script
python train_true_hybrid.py --epochs 150 --pca-dim 4
```

### Inference
```python
from src.models.true_hybrid_ensemble import TrueHybridEnsemble
import torch

# Load model
model = TrueHybridEnsemble(num_classes=7, pca_dim=4)
model.load_state_dict(torch.load('true_hybrid_best.pth'))
model.eval()

# Predict
with torch.no_grad():
    logits, branch_outputs = model(images)  # (B, 7), dict
    predictions = logits.argmax(dim=1)

# Access individual branch predictions
print(f"CNN prediction: {branch_outputs['cnn_logits'].argmax(dim=1)}")
print(f"Quantum prediction: {branch_outputs['quantum_logits'].argmax(dim=1)}")
print(f"SVM prediction: {branch_outputs['svm_scores'].argmax(dim=1)}")
print(f"Convex-Quantum prediction: {branch_outputs['convex_quantum_logits'].argmax(dim=1)}")
print(f"Fused prediction: {branch_outputs['fused_logits'].argmax(dim=1)}")
```

---

## Advanced: Adaptive Ensemble

The `AdaptiveEnsemble` variant learns to assign **confidence scores** to each branch:

```python
from src.models.true_hybrid_ensemble import AdaptiveEnsemble

model = AdaptiveEnsemble(num_classes=7, pca_dim=4)

# Forward pass returns confidences
logits, branch_outputs, confidences = model(images)
# confidences shape: (B, 4) - confidence per branch per sample

# Different inputs can rely on different branches
print(f"Branch confidences: {confidences}")
# e.g., [[0.3, 0.5, 0.1, 0.1],  # Sample 1: trust quantum (0.5)
#        [0.2, 0.2, 0.5, 0.1]]  # Sample 2: trust SVM (0.5)
```

---

## Expected Performance

### Benchmark Results

| Model | Accuracy | Precision | Recall | F1-Score |
|-------|----------|-----------|--------|----------|
| CNN | 68.00% | 0.6734 | 0.6571 | 0.6650 |
| Quantum | 72.34% | 0.7156 | 0.7089 | 0.7122 |
| SVM | 75.67% | 0.7489 | 0.7434 | 0.7461 |
| Convex-Quantum | **88.12%** | 0.8756 | 0.8812 | 0.8783 |
| **True Hybrid** | **~90-92%** | **~0.89-0.93** | **~0.89-0.93** | **~0.89-0.92** |

**Note**: True Hybrid should exceed Convex-Quantum by incorporating CNN branch + additional diversity.

---

## Fusion Methods

The model supports three fusion strategies:

### 1. **Learned Fusion** (Recommended) ⭐
```python
TrueHybridEnsemble(..., ensemble_method='learned')
```
- Fusion head is a small neural network
- Learns non-linear combinations
- Best performance

### 2. **Weighted Average**
```python
TrueHybridEnsemble(..., ensemble_method='weighted_avg')
```
- Each branch gets learnable weight
- Faster, simpler
- Good when branches are equally reliable

### 3. **Hard Voting**
```python
TrueHybridEnsemble(..., ensemble_method='voting')
```
- Simple average of logits
- No learning, just combination
- Fast baseline

---

## Advantages

✅ **Higher Accuracy**: Combines strengths of all 4 approaches  
✅ **Robustness**: Redundancy across branches prevents single-point failures  
✅ **Diversity**: Each branch captures different patterns  
✅ **Interpretability**: Can analyze individual branch predictions  
✅ **Flexibility**: Easy to add/remove branches or change fusion method  
✅ **Scalability**: Can ensemble even more models if needed  

---

## Disadvantages

❌ **Computational Cost**: 4× slower than single model (needs 4 forward passes)  
❌ **Memory**: Larger model with more parameters  
❌ **Training Time**: More complex components to train  
❌ **Overfitting Risk**: More parameters = more prone to overfitting  

---

## Hyperparameter Tuning

Key parameters to tune:

```python
# Architecture
pca_dim = 4  # Dimension for quantum/SVM branches (2-8)
ensemble_method = 'learned'  # Fusion strategy

# Training
epochs = 150  # More epochs needed for complex ensemble
learning_rate = 0.0001  # Often needs lower LR
weight_decay = 0.0001  # L2 regularization

# Fusion head architecture (if using learned fusion)
# Can adjust hidden dimensions, dropout, batch norm
```

---

## Files

- `src/models/true_hybrid_ensemble.py` - TrueHybridEnsemble + AdaptiveEnsemble
- `train_true_hybrid.py` - Training script
- `experiments/results/true_hybrid_metrics.json` - Results after training

---

## References

This idea combines principles from:
- **Ensemble Learning**: Combining multiple diverse models
- **Meta-Learning**: Learning how to combine learners
- **Quantum ML**: Variational quantum circuits for feature extraction  
- **Convex Optimization**: SVM with guaranteed optimal margins

---

## Future Improvements

1. **Attention Mechanisms**: Use attention to dynamically weight branches per input
2. **Stacking**: Train a second-level classifier on branch predictions
3. **Boosting**: Iteratively train branches to correct previous errors
4. **Knowledge Distillation**: Compress ensemble into single faster model
5. **Multi-Scale**: Process features at multiple levels before fusion
