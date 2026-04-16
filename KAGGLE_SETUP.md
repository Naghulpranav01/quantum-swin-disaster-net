# Quick Start: Disaster Classifier with Kaggle Integration

## 1. Download Dataset Samples (No Large Downloads!)

### Option A: Download Sample Data (30 images per class - Fast)
```bash
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 30
```

### Option B: Create Dummy Data (No Kaggle API needed)
Perfect for quick testing without API credentials!
```bash
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 5
```

### Option C: Download Full Dataset (When Ready)
```bash
python data/utils/kaggle_dataset_manager.py --mode full --per-class 500
```

---

## 2. Train Models with Your Data

### Train CNN baseline with sample data:
```bash
python train.py --model cnn --epochs 50 --data-mode auto
```

### Train with dummy data (quick test):
```bash
python train.py --model cnn --epochs 10 --data-mode auto
```

### Train full hybrid model with downloaded data:
```bash
python train.py --model hybrid --epochs 120 --pca-dim 4 --data-mode processed
```

---

## 3. Data Mode Options

| Mode | Use Case | Data Source |
|------|----------|------------|
| `auto` | Recommended | Auto-detects processed or raw data |
| `processed` | Default | Uses `data/processed/` directory |
| `raw` | Alternative | Uses `data/raw/` directory |

---

## 4. Complete Workflow Example

### First Time Setup (Using Dummy Data):
```bash
# Create dummy dataset
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 10

# Train CNN quickly
python train.py --model cnn --epochs 20 --data-mode auto
```

### Real Training (Using Kaggle Samples):
```bash
# Download 100 samples per class from Kaggle
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 100

# Train all models
python train.py --model cnn --epochs 100 --data-mode auto
python train.py --model quantum --epochs 100 --data-mode auto
python train.py --model svm --data-mode auto
python train.py --model hybrid --epochs 120 --data-mode auto
```

---

## 5. Kaggle Credentials Setup

Your `kaggle.json` is already in `data/` directory. The script looks for credentials in this order:
1. **`data/kaggle.json`** (Already configured)
2. `~/.kaggle/kaggle.json` (User home)
3. Environment variable `KAGGLE_CONFIG_DIR`

✓ You're ready to use the API!

---

## 6. Dataset Structure

After running the manager, your data will be organized as:

```
data/
├── raw/                    # Downloaded from Kaggle
│   ├── flood/
│   ├── fire/
│   ├── earthquake/
│   ├── cyclone/
│   ├── landslide/
│   └── normal/
│
└── processed/              # Prepared for training
    ├── flood/
    ├── fire/
    ├── earthquake/
    ├── cyclone/
    ├── landslide/
    └── normal/
```

---

## 7. Available Models

```bash
--model cnn       # CNN baseline
--model quantum   # CNN + Quantum hybrid
--model svm       # CNN + SVM hybrid
--model hybrid    # Full hybrid (CNN + SVM + Quantum)
```

---

## 8. Example Commands

```bash
# Quick test with 10 dummy samples
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 10
python train.py --model cnn --epochs 5 --batch-size 8

# Medium training with 50 Kaggle samples
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 50
python train.py --model cnn --epochs 50 --batch-size 32

# Full training with 300+ samples
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 300
python train.py --model hybrid --epochs 120
```

---

## 9. Troubleshooting

**Issue**: "No image data found"
```
Solution: Run data manager first
python data/utils/kaggle_dataset_manager.py --mode dummy
```

**Issue**: "kaggle.json not found"
```
Solution: Ensure data/kaggle.json contains your Kaggle API credentials
{
  "username": "your_username",
  "key": "your_api_key"
}
```

**Issue**: "Module not found: kaggle"
```
Solution: Install from requirements
pip install kaggle
```

---

## 10. Dataset Info

**Source**: [Disaster Damage 5-Class](https://www.kaggle.com/datasets/sarthaktandulje/disaster-damage-5class)
**Classes**: Flood, Fire, Earthquake, Cyclone, Landslide, Normal
**Size**: ~3000+ images total

---

**Happy training! 🚀**
