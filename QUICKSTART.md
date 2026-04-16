# 🚀 DISASTER CLASSIFIER - QUICK START GUIDE

## ✅ All Updates Complete!

Your Disaster Classifier project has been successfully enhanced with:

1. ✅ **Performance metrics in table format** - Enhanced display with tabulate
2. ✅ **Convex Quantum method** - New hybrid model combining quantum + SVM
3. ✅ **Kaggle dataset downloader** - Download disaster datasets directly
4. ✅ **Dataset organization** - Automatic processing and organization
5. ✅ **PNG figures structure** - Organized results directory

---

## 📋 What's New?

### New Files Created:
- `src/models/convex_quantum.py` - Quantum+SVM hybrid models
- `data/utils/download_disaster_datasets.py` - Multi-dataset Kaggle downloader
- `train_all_models.py` - Batch training script for all models
- `COMPLETE_SETUP.md` - Detailed setup guide
- `README_NEW_FEATURES.md` - Features overview
- `IMPLEMENTATION_SUMMARY.md` - Technical details
- `QUICK_COMMANDS.py` - Command reference

### Files Enhanced:
- `view_results.py` - Much better metrics display with tables and CSV export
- `train.py` - Added convex_quantum training support
- `convex_svm.py` - Added predict_scores() method

---

## 🎯 Let's Start! (5 Minutes)

### Step 1: Quick Test with Dummy Data
```bash
# Create dummy dataset (no Kaggle needed)
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20

# Train CNN (quick test)
python train.py --model cnn --epochs 10

# View results in formatted tables!
python view_results.py
```

### Step 2: Train All Models
```bash
# Train all 5 models (cnn, quantum, svm, hybrid, convex_quantum)
python train_all_models.py --epochs 50

# View comprehensive metrics
python view_results.py
```

### Step 3: Download Real Data (Optional)
```bash
# Setup Kaggle (get API token from https://www.kaggle.com/settings/account)
# Place kaggle.json in data/ directory

# Download all disaster datasets
python data/utils/download_disaster_datasets.py --per-class 100

# Retrain with real data
python train_all_models.py --epochs 150
```

---

## 📊 5 Models Available

| # | Model | Command | Best For |
|---|-------|---------|----------|
| 1 | **CNN** | `python train.py --model cnn --epochs 100` | Baseline |
| 2 | **Quantum** | `python train.py --model quantum --epochs 150` | Quantum ML |
| 3 | **SVM** | `python train.py --model svm --epochs 50` | Optimization |
| 4 | **Hybrid** | `python train.py --model hybrid --epochs 150` | Combined |
| 5 | **Convex Quantum** ⭐ | `python train.py --model convex_quantum --epochs 150` | **Advanced** |

---

## 🎓 Training Examples

### Example 1: Train Convex Quantum (NEW!)
```bash
python train.py --model convex_quantum --epochs 150 --pca-dim 4
```

### Example 2: Train All Models at Once
```bash
python train_all_models.py --epochs 100
```

### Example 3: Download Specific Dataset
```bash
# Download earthquake dataset
python data/utils/download_disaster_datasets.py --dataset earthquake --per-class 100

# Download cyclone dataset  
python data/utils/download_disaster_datasets.py --dataset cyclone --per-class 100
```

### Example 4: View Results in Tables
```bash
python view_results.py
```
**Output includes:**
- 📊 Summary table
- 📈 Model comparison
- 🏆 Leaderboard
- 🎯 Per-class metrics
- 💾 CSV export

---

## 📁 Project Structure After Training

```
experiments/results/
├── figures/
│   ├── cnn_confusion.png
│   ├── quantum_confusion.png
│   ├── svm_confusion.png
│   ├── hybrid_confusion.png
│   └── convex_quantum_confusion.png
├── metrics/
│   ├── cnn_metrics.json
│   ├── quantum_metrics.json
│   ├── svm_metrics.json
│   ├── hybrid_metrics.json
│   └── convex_quantum_metrics.json
├── checkpoints/
│   ├── cnn_best.pth
│   ├── quantum_best.pth
│   ├── svm_best.pth
│   ├── hybrid_best.pth
│   └── convex_quantum_best.pth
└── metrics_comparison.csv
```

---

## 🔥 Most Popular Commands

```bash
# 1. Quick test (2 minutes)
python data/utils/download_disaster_datasets.py --mode dummy --per-class 5
python train.py --model cnn --epochs 3
python view_results.py

# 2. Full test (30 minutes)
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20
python train_all_models.py --epochs 50
python view_results.py

# 3. Full training with Kaggle data (2-4 hours)
python data/utils/download_disaster_datasets.py --per-class 100
python train_all_models.py --epochs 150
python view_results.py

# 4. Train just convex quantum
python train.py --model convex_quantum --epochs 150 --pca-dim 4
python view_results.py
```

---

## 💾 Save & Load Models

### Save (automatic):
```bash
# Models saved to experiments/results/checkpoints/[model]_best.pth
```

### Load:
```python
import torch
from src.models.convex_quantum import ConvexQuantumHybrid

model = ConvexQuantumHybrid()
model.load_state_dict(torch.load('experiments/results/checkpoints/convex_quantum_best.pth'))
model.eval()
```

---

## 📊 Metrics Explained

When you run `python view_results.py`, you get:

1. **Accuracy**: % of correct predictions
2. **Precision**: False positive rate (per class)
3. **Recall**: False negative rate (per class)
4. **F1-Score**: Balance of precision & recall
5. **Confusion Matrix**: Detailed per-class breakdown

Example output:
```
MODEL COMPARISON - ALL MODELS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Model              Accuracy  Acc %     Precision  Recall   F1-Score
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CNN                0.8234    82.34%    0.8156     0.8234   0.8194
QUANTUM            0.8567    85.67%    0.8512     0.8567   0.8539
CONVEX_QUANTUM     0.8812    88.12%    0.8756     0.8812   0.8783  ⭐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 🌍 Supported Disaster Types

| Class | Example |
|-------|---------|
| 🌊 Flood | Flood damage, water inundation |
| 🔥 Fire | Fire damage, burned areas |
| 🏚️ Earthquake | Collapsed buildings, earthquake damage |
| 🌀 Cyclone | Cyclone/hurricane damage patterns |
| ⛰️ Landslide | Landslide areas, terrain changes |
| ✅ Normal | Non-disaster areas |
| 📊 DisasterDataset | Multi-category disaster dataset |

---

## ⚙️ Configuration

Edit `src/config.py` to customize:
```python
IMG_SIZE = 224              # Image size
NUM_CLASSES = 7             # Number of classes
BATCH_SIZE = 64             # Batch size
N_QUBITS = 4                # Qubits for quantum
SVM_C = 0.5                 # SVM regularization
Q_LEARNING_RATE = 5e-4      # Learning rate
```

---

## 🐛 Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| Kaggle error | Place `kaggle.json` in `data/` directory |
| Out of memory | Reduce batch size: `--batch-size 32` |
| No data | Use dummy: `--mode dummy` |
| Import error | Reinstall: `pip install -r requirements.txt` |
| CUDA error | Use CPU: Python will auto-switch |

---

## 📖 Documentation Map

| File | Content |
|------|---------|
| `README_NEW_FEATURES.md` | Complete feature overview and examples |
| `COMPLETE_SETUP.md` | Detailed step-by-step setup guide |
| `IMPLEMENTATION_SUMMARY.md` | Technical implementation details |
| `QUICK_COMMANDS.py` | Runnable command reference |

---

## 🎯 Recommended Workflow

### Day 1: Test the System
```bash
# 1. Create dummy data
python data/utils/download_disaster_datasets.py --mode dummy --per-class 10

# 2. Train one model
python train.py --model cnn --epochs 5

# 3. View results
python view_results.py
```

### Day 2: Train All Models
```bash
# 1. Increase dummy data
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20

# 2. Train all models
python train_all_models.py --epochs 50

# 3. Compare results
python view_results.py
```

### Day 3: Real Data
```bash
# 1. Setup Kaggle API (get token)

# 2. Download real data
python data/utils/download_disaster_datasets.py --per-class 100

# 3. Train with real data
python train_all_models.py --epochs 150

# 4. Final evaluation
python view_results.py
```

---

## 🚀 Next Steps

1. **Run the quick test** (5 min):
   ```bash
   python data/utils/download_disaster_datasets.py --mode dummy --per-class 10
   python train.py --model cnn --epochs 5
   python view_results.py
   ```

2. **Explore the models** - Try each training command

3. **Download real data** - Setup Kaggle and use real datasets

4. **Fine-tune** - Adjust hyperparameters in `src/config.py`

5. **Deploy** - Use the saved `.pth` checkpoints

---

## 💡 Key Features

✅ **5 Models**: CNN, Quantum, SVM, Hybrid, Convex Quantum  
✅ **Table Metrics**: Beautiful formatted metrics display  
✅ **CSV Export**: Export metrics for external analysis  
✅ **Kaggle Integration**: Download disaster datasets directly  
✅ **Batch Training**: Train all models at once  
✅ **Confusion Matrix**: Automatic visualization  
✅ **Model Checkpoints**: Save and load models  
✅ **Dummy Data**: Test without Kaggle API  

---

## 🎓 Learning Resources

- **PennyLane Docs**: https://pennylane.ai/
- **CVXPY Docs**: https://www.cvxpy.org/
- **PyTorch Docs**: https://pytorch.org/
- **Kaggle Datasets**: https://www.kaggle.com/datasets

---

## ✨ Special Features

### Convex Quantum Hybrid (NEW!)
Combines:
- 🧠 Quantum computing (RY/RZ/CNOT gates)
- ⚖️ Convex optimization (SVM with CVXPY)
- 🔗 Learnable fusion weights

### Multi-Dataset Support (NEW!)
Download from:
- 🌍 Earthquake Dataset
- 🌀 Cyclone/Hurricane Dataset
- 💧 Flood Prediction Dataset
- ⛰️ Landslide Dataset

---

## 📞 Support

If you encounter any issues:

1. Check `COMPLETE_SETUP.md` for detailed guide
2. Review `IMPLEMENTATION_SUMMARY.md` for technical details
3. Try the quick test command above
4. Check file permissions in `data/` directory

---

## 🎉 Ready to Start!

```bash
# Just run this and enjoy!
python data/utils/download_disaster_datasets.py --mode dummy --per-class 20
python train_all_models.py --epochs 50
python view_results.py
```

**Happy Disaster Classification! 🌍**

---

*Document generated: February 23, 2026*
