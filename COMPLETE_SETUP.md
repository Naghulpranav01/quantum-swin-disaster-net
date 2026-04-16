# Disaster Classifier - Complete Setup & Usage Guide

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 📊 Dataset Setup

### Option A: Download from Kaggle (Requires Kaggle API)

#### Step 1: Setup Kaggle Credentials
1. Go to https://www.kaggle.com/settings/account
2. Click "Create New API Token" (downloads kaggle.json)
3. Place kaggle.json in either:
   - `data/kaggle.json` (project folder), OR
   - `~/.kaggle/kaggle.json` (home directory)

#### Step 2: Download Disaster Datasets

```bash
# Download all datasets (50 images per class)
python data/utils/download_disaster_datasets.py --per-class 50

# Download specific dataset
python data/utils/download_disaster_datasets.py --dataset earthquake --per-class 100

# Download and organize datasets
python data/utils/download_disaster_datasets.py --mode download --per-class 100
```

**Supported Datasets:**
- 🌍 **Earthquake**: https://www.kaggle.com/datasets/warcoder/earthquake-dataset
- 🌀 **Cyclone**: https://www.kaggle.com/datasets/sshubam/insat3d-infrared-raw-cyclone-images-20132021
- 💧 **Flood**: https://www.kaggle.com/datasets/naiyakhalid/flood-prediction-dataset
- ⛰️ **Landslide**: https://www.kaggle.com/datasets/tekbahadurkshetri/landslide4sense

### Option B: Create Dummy Data (No Kaggle Required)

```bash
# Create dummy dataset for testing
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20
```

### Option C: Organize Existing Data

```bash
# Copy raw data to processed directory and organize
python data/utils/download_disaster_datasets.py --mode prepare
```

---

## 🎓 Training Models

### Supported Models

1. **CNN** - Convolutional Neural Network baseline
   ```bash
   python train.py --model cnn --epochs 100
   ```

2. **Quantum** - CNN + Quantum Layer
   ```bash
   python train.py --model quantum --epochs 150 --pca-dim 4
   ```

3. **SVM** - CNN + Convex SVM
   ```bash
   python train.py --model svm --epochs 50
   ```

4. **Hybrid** - CNN + SVM + Quantum (Full)
   ```bash
   python train.py --model hybrid --epochs 150 --pca-dim 4
   ```

5. **Convex Quantum** - CNN + Quantum + Convex SVM (NEW)
   ```bash
   python train.py --model convex_quantum --epochs 150 --pca-dim 4
   ```

### Training Parameters

```
--model          : Model type [cnn, quantum, svm, hybrid, convex_quantum]
--epochs         : Number of training epochs (default: 120)
--batch-size     : Batch size (default: 64)
--lr             : Learning rate (default: 3e-4)
--pca-dim        : PCA dimension for quantum (default: 4)
--seed           : Random seed (default: 42)
--data-mode      : Data source [processed, raw, auto] (default: processed)
```

### Training Examples

```bash
# Quick test with small dataset
python train.py --model cnn --epochs 10 --data-mode auto

# Train Convex Quantum Hybrid (recommended)
python train.py --model convex_quantum --epochs 150 --pca-dim 4 --data-mode processed

# Train all models in sequence
for model in cnn quantum svm hybrid convex_quantum; do
    python train.py --model $model --epochs 100
done
```

---

## 📈 Viewing Results & Metrics

### Display Performance Metrics

```bash
# View metrics in formatted tables
python view_results.py
```

**Features:**
- ✅ Comparison table across all models
- ✅ Per-class performance metrics
- ✅ Confusion matrix visualization
- ✅ Export to CSV
- ✅ Best model identification

### Output Includes:
- 📊 **Summary Box**: Quick overview of all model accuracies
- 📈 **Comparison Table**: Side-by-side metrics (Accuracy, Precision, Recall, F1)
- 🏆 **Leaderboard**: Best performers by metric
- 🎯 **Per-Model Details**: Detailed confusion matrices and per-class metrics
- 📁 **Results Location**: Where metrics and figures are saved

---

## 📁 Project Structure

```
DisasterClassifier/
├── data/
│   ├── raw/                  # Downloaded raw images
│   │   ├── earthquake/
│   │   ├── cyclone/
│   │   ├── flood/
│   │   ├── landslide/
│   │   └── normal/
│   ├── processed/            # Processed & organized images
│   │   ├── earthquake/
│   │   ├── cyclone/
│   │   ├── flood/
│   │   ├── landslide/
│   │   └── normal/
│   └── utils/
│       ├── download_disaster_datasets.py  (NEW)
│       ├── download_kaggle_sample.py
│       ├── kaggle_dataset_manager.py
│       └── prepare.py
├── src/
│   ├── config.py
│   ├── dataset.py
│   ├── evaluation.py
│   ├── loss.py
│   ├── trainer.py
│   ├── utils.py
│   └── models/
│       ├── __init__.py
│       ├── cnn.py
│       ├── quantum_layer.py
│       ├── convex_svm.py
│       ├── hybrid.py
│       └── convex_quantum.py      (NEW)
├── experiments/
│   └── results/
│       ├── cnn_metrics.json
│       ├── quantum_metrics.json
│       ├── svm_metrics.json
│       ├── hybrid_metrics.json
│       ├── convex_quantum_metrics.json  (NEW)
│       ├── metrics_comparison.csv       (NEW)
│       ├── figures/
│       │   ├── cnn_confusion.png
│       │   ├── quantum_confusion.png
│       │   ├── svm_confusion.png
│       │   ├── hybrid_confusion.png
│       │   └── convex_quantum_confusion.png (NEW)
│       └── checkpoints/
├── view_results.py          (Enhanced)
├── train.py                 (Updated)
├── requirements.txt
├── README.md
└── KAGGLE_SETUP.md
```

---

## 🔬 Model Details

### Convex Quantum Hybrid (NEW)

**Architecture:**
```
Input Image → CNN Backbone → Feature Extraction (512D)
                              ↓
                          PCA Reduction (4D)
                              ↓
                        ┌─────────────┐
                        ↓             ↓
                  Quantum Layer   Convex SVM
                        ↓             ↓
                   Classification   Decision
                        ↓             ↓
                        └─────┬───────┘
                              ↓
                       Fusion (Weighted Avg)
                              ↓
                        Final Prediction
```

**Key Features:**
- ✅ Quantum + Convex optimization combined
- ✅ Learnable fusion weights
- ✅ Globally optimal SVM margins
- ✅ Differentiable quantum circuits

---

## 📊 Key Classes

### ConvexQuantumHybrid
Combines quantum layer and convex SVM through parallel branches.
- **Input**: Images (B, 3, 224, 224)
- **Process**: CNN → PCA → Quantum + SVM branches → Fusion
- **Output**: Class predictions (B, 7)

### QuantumSVMEnsemble  
Ensemble voting between quantum and SVM predictions.
- **Method**: Weighted averaging or voting
- **Advantage**: Combines strengths of both approaches

---

## 🎯 Performance Metrics

All models are evaluated using:
- **Accuracy**: Overall correctness
- **Precision**: False positive rate (per-class)
- **Recall**: False negative rate (per-class)
- **F1-Score**: Harmonic mean of precision and recall
- **Confusion Matrix**: Detailed per-class breakdown

---

## 💾 Checkpoints & Results

### Saved Files:
- `experiments/results/[model]_metrics.json` - Performance metrics
- `experiments/results/figures/[model]_confusion.png` - Confusion matrix plot
- `experiments/results/checkpoints/[model]_best.pth` - Model weights
- `experiments/results/metrics_comparison.csv` - CSV export of metrics

### Loading Checkpoints:
```python
import torch
from src.models.convex_quantum import ConvexQuantumHybrid

model = ConvexQuantumHybrid()
model.load_state_dict(torch.load('experiments/results/checkpoints/convex_quantum_best.pth'))
model.eval()
```

---

## ⚙️ Configuration

Edit `src/config.py` to customize:
```python
IMG_SIZE = 224              # Input image size
NUM_CLASSES = 7             # Number of disaster classes
BATCH_SIZE = 64             # Training batch size
N_QUBITS = 4                # Number of qubits for quantum layer
N_Q_LAYERS = 2              # Quantum circuit layers
SVM_C = 0.5                 # SVM regularization
Q_LEARNING_RATE = 5e-4      # Quantum model learning rate
```

---

## 📝 Common Commands

```bash
# Setup project
pip install -r requirements.txt

# Download all Kaggle datasets
python data/utils/download_disaster_datasets.py --per-class 50

# Train Convex Quantum model
python train.py --model convex_quantum --epochs 150

# View all results
python view_results.py

# Export metrics to CSV
# (automatically done in view_results.py)

# Create dummy data for testing
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20

# Organize downloaded data
python data/utils/download_disaster_datasets.py --mode prepare
```

---

## 🐛 Troubleshooting

### Issue: Kaggle API Error
**Solution**: Ensure kaggle.json is placed in `data/` or `~/.kaggle/`

### Issue: Out of Memory
**Solution**: Reduce batch size: `--batch-size 32`

### Issue: No data found
**Solution**: Run: `python data/utils/download_disaster_datasets.py --mode dummy`

### Issue: Quantum layer errors
**Solution**: Install PennyLane: `pip install pennylane`

---

### Dependencies
- PyTorch >= 2.0.0
- PennyLane >= 0.33 (Quantum)
- CVXPY >= 1.5 (Convex optimization)
- scikit-learn >= 1.3 (PCA, metrics)
- Kaggle API (for dataset download)

---

## 📚 References

- [PennyLane Quantum Documentation](https://pennylane.ai/)
- [CVXPY Convex Optimization](https://www.cvxpy.org/)
- [PyTorch Documentation](https://pytorch.org/docs/stable/index.html)
- [Kaggle Datasets](https://www.kaggle.com/datasets)

---

**Happy Training! 🚀**
