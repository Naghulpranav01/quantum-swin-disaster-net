# 🌍 A Two-Level Hybrid Quantum-Classical and Swin Transformer Ensemble for Explainable Satellite Disaster Image Classification

Advanced machine learning system for classifying disaster types using CNN, Quantum Computing, and Convex Optimization.

## ✨ New Features (Latest Update)

### 🆕 Convex Quantum Hybrid Model
- **ConvexQuantumHybrid**: Combines quantum circuits with convex SVM optimization
- **QuantumSVMEnsemble**: Ensemble-based fusion of quantum and SVM predictions
- Learnable fusion weights for adaptive weighting
- Supports multiple fusion strategies: weighted average, voting, learned fusion

### 📊 Enhanced Metrics Display
- **Table-format performance metrics**: Easy-to-read comparison tables
- **Per-class performance breakdown**: Precision, recall, F1-score per disaster type
- **CSV export support**: Export metrics for analysis
- **Leaderboard visualization**: Quick identification of best models

### 📥 Multi-Dataset Kaggle Integration
Download directly from Kaggle:
- 🌍 **Earthquake Dataset**: https://www.kaggle.com/datasets/warcoder/earthquake-dataset
- 🌀 **Cyclone Dataset**: https://www.kaggle.com/datasets/sshubam/insat3d-infrared-raw-cyclone-images-20132021
- 💧 **Flood Dataset**: https://www.kaggle.com/datasets/naiyakhalid/flood-prediction-dataset
- ⛰️ **Landslide Dataset**: https://www.kaggle.com/datasets/tekbahadurkshetri/landslide4sense

### 🎯 Batch Training Script
- `train_all_models.py`: Train all models in sequence
- Automatically organizes results and PNG figures
- Generates summary reports

---

## 🎯 Supported Disaster Classes

| Class | Description |
|-------|-------------|
| 🌊 **Flood** | Flood damage and water inundation |
| 🔥 **Fire** | Fire damage and burned areas |
| 🏚️ **Earthquake** | Earthquake damage and collapsed structures |
| 🌀 **Cyclone** | Cyclone/hurricane damage patterns |
| ⛰️ **Landslide** | Landslide areas and terrain changes |
| ✅ **Normal** | Non-disaster areas |
| 📊 **DisasterDataset** | Multi-category disaster dataset |

---

## 🚀 Quick Start

### 1. Installation
```bash
# Clone or navigate to project
cd DisasterClassifier

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup Kaggle (Optional, for real datasets)
```bash
# Get API token from https://www.kaggle.com/settings/account
# Place kaggle.json in data/ or ~/.kaggle/

# Download all disaster datasets
python data/utils/download_disaster_datasets.py --per-class 50
```

### 3. Or Use Dummy Data (No Kaggle Required)
```bash
# Create dummy dataset for quick testing
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20
```

### 4. Train Models
```bash
# Train all models
python train_all_models.py --epochs 100

# Train specific model
python train.py --model convex_quantum --epochs 150

# Train CNN baseline
python train.py --model cnn --epochs 100
```

### 5. View Results
```bash
# Display metrics in formatted tables
python view_results.py
```

---

## 📚 Available Models

### 1. **CNN** (Baseline)
Simple convolutional neural network.
```bash
python train.py --model cnn --epochs 100
```

### 2. **Quantum** 
CNN with variational quantum circuit processing.
```bash
python train.py --model quantum --epochs 150 --pca-dim 4
```

### 3. **SVM**
CNN features + Globally optimal convex SVM classifier.
```bash
python train.py --model svm --epochs 50
```

### 4. **Hybrid** 
CNN + SVM + Quantum combined.
```bash
python train.py --model hybrid --epochs 150
```

### 5. **Convex Quantum** ⭐
**NEW**: Quantum + Convex SVM fusion with learnable weights.
```bash
python train.py --model convex_quantum --epochs 150 --pca-dim 4
```

---

## 📊 Model Architectures

### Convex Quantum Hybrid
```
Image Input
    ↓
CNN Backbone (Feature Extraction: 512D)
    ↓
PCA Reduction (4D)
    ↓
┌─────────────────────┬──────────────────┐
↓                     ↓                  ↓
Quantum Layer    Convex SVM          Options:
(RY/RZ/CNOT)     (One-vs-Rest)      • Weighted Avg
↓                 ↓                  • Voting
Classifier    Decision Function      • Learned Fusion
↓                 ↓
└─────────────────────┬──────────────────┘
                ↓
        Fusion Head (Optional)
                ↓
        Final Prediction (7-way)
```

### QuantumSVMEnsemble
Both quantum and SVM process features independently, then:
- **Voting**: Average logits
- **Weighted Average**: Learnable weighted sum
- Provides robustness through ensemble approach

---

## 📊 Metrics & Performance

### Evaluated Metrics
- **Accuracy**: Percentage of correct predictions
- **Precision**: False positive rate (per-class)
- **Recall**: False negative rate (per-class)
- **F1-Score**: Harmonic mean of precision and recall
- **Confusion Matrix**: Detailed per-class breakdown

### Viewing Results
```bash
python view_results.py
```

**Output includes:**
- 📊 Summary box with all model accuracies
- 📈 Comprehensive comparison table
- 🏆 Leaderboard by metric
- 🎯 Per-model detailed reports
- 📁 File organization summary
- 💾 CSV export of metrics

---

## 📁 Project Structure

```
DisasterClassifier/
├── data/
│   ├── raw/                          # Downloaded raw images
│   ├── processed/                    # Organized training data
│   └── utils/
│       ├── download_disaster_datasets.py  (NEW - Multi-dataset downloader)
│       ├── kaggle_dataset_manager.py
│       └── prepare.py
├── src/
│   ├── config.py                     # Configuration
│   ├── dataset.py                    # Data loading
│   ├── trainer.py                    # Training loop
│   ├── evaluation.py                 # Metrics computation
│   ├── loss.py                       # Loss functions
│   └── models/
│       ├── cnn.py                    # CNN backbone
│       ├── quantum_layer.py           # Quantum circuit
│       ├── convex_svm.py              # Convex SVM
│       ├── hybrid.py                  # Hybrid models
│       └── convex_quantum.py           (NEW)
├── experiments/
│   └── results/
│       ├── figures/                  # PNG confusion matrices
│       ├── metrics/                  # JSON metric files
│       └── checkpoints/              # Model weights
├── notebooks/                        # Jupyter notebooks
├── train.py                          # Single model training
├── train_all_models.py               (NEW - Batch training)
├── view_results.py                   # Results viewer
├── requirements.txt
├── COMPLETE_SETUP.md                 (NEW - Detailed guide)
└── README.md
```

---

## 🔧 Configuration

Edit `src/config.py`:

```python
# Dataset
IMG_SIZE = 224              # Input image size
NUM_CLASSES = 7             # Number of classes
BATCH_SIZE = 64             # Training batch size

# Quantum
N_QUBITS = 4                # Number of qubits
N_Q_LAYERS = 2              # Circuit depth

# SVM
SVM_C = 0.5                 # Regularization strength

# Training
BASE_LR = 3e-4              # Learning rate
MAX_EPOCHS = 120            # Max epochs
EARLY_PATIENCE = 10         # Early stopping patience
```

---

## 📖 Usage Examples

### Example 1: Quick Test with Dummy Data
```bash
# Create dummy dataset
python data/utils/download_disaster_datasets.py --mode dummy --per-class 10

# Train CNN quickly
python train.py --model cnn --epochs 5

# View results
python view_results.py
```

### Example 2: Train All Models
```bash
# Download real data
python data/utils/download_disaster_datasets.py --dataset all --per-class 50

# Train all models in batch
python train_all_models.py --epochs 100

# View comprehensive results
python view_results.py
```

### Example 3: Focus on Convex Quantum
```bash
# Download earthquake and cyclone
python data/utils/download_disaster_datasets.py --dataset earthquake --per-class 100
python data/utils/download_disaster_datasets.py --dataset cyclone --per-class 100

# Train convex quantum model
python train.py --model convex_quantum --epochs 150 --pca-dim 4

# View detailed metrics
python view_results.py
```

### Example 4: Custom Training
```bash
# Train with custom settings
python train.py \
  --model convex_quantum \
  --epochs 200 \
  --batch-size 32 \
  --lr 5e-4 \
  --pca-dim 6 \
  --data-mode processed
```

---

## 🧪 Testing the System

### Minimal Test (No Data Download)
```bash
# 1. Create dummy data
python data/utils/download_disaster_datasets.py --mode dummy --per-class 5

# 2. Simple train
python train.py --model cnn --epochs 3

# 3. View results
python view_results.py
```

**Expected Output:**
- Metrics in table format
- Confusion matrix
- Model comparison
- CSV export

---

## 💻 System Requirements

### Hardware
- GPU: NVIDIA CUDA (optional but recommended)
- RAM: 8GB minimum
- Storage: 10GB+ for datasets

### Software
- Python 3.8+
- CUDA 11.8+ (optional)
- PyTorch 2.0.0+

---

## 📦 Dependencies

```
torch>=2.0.0            # Deep learning
torchvision>=0.15.0     # Image processing
pennylane>=0.33         # Quantum computing
cvxpy>=1.5              # Convex optimization
scikit-learn>=1.3       # ML utilities
numpy>=1.24
pandas>=2.0
matplotlib>=3.7
seaborn>=0.13
kaggle>=1.5             # Kaggle API
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Kaggle API error | Place `kaggle.json` in `data/` or `~/.kaggle/` |
| Out of memory | Reduce batch size: `--batch-size 32` |
| No data found | Run: `python data/utils/download_disaster_datasets.py --mode dummy` |
| Quantum errors | Ensure PennyLane installed: `pip install pennylane` |
| Import errors | Reinstall requirements: `pip install -r requirements.txt` |

---

## 📚 Key Features Summary

| Feature | Status |
|---------|--------|
| CNN baseline | ✅ Implemented |
| Quantum circuits | ✅ Implemented |
| Convex SVM | ✅ Implemented |
| Hybrid models | ✅ Implemented |
| **Convex Quantum Hybrid** | ✅ **NEW** |
| **Multi-dataset Kaggle downloader** | ✅ **NEW** |
| **Table-format metrics** | ✅ **Enhanced** |
| **Batch training script** | ✅ **NEW** |
| Confusion matrices | ✅ Implemented |
| CSV export | ✅ Implemented |
| Early stopping | ✅ Implemented |

---

## 📝 License

This project uses open-source components. See individual library licenses.

---

## 🙋 Support

For issues or questions:
1. Check COMPLETE_SETUP.md for detailed guide
2. Review src/config.py for configuration options
3. Check existing results in experiments/results/
4. Verify data is in data/processed/

---

## 🚀 Future Enhancements

- [ ] Transfer learning from ImageNet
- [ ] Attention mechanisms
- [ ] Multi-scale feature extraction
- [ ] Real-time inference API
- [ ] Web interface for predictions
- [ ] More quantum circuit architectures

---

**Happy Disaster Classification! 🌍**
