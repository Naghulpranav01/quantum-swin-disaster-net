# 🚀 Complete Setup Guide: Disaster Classifier + Kaggle Integration

## ✅ What's Been Done

Your project now has **complete Kaggle dataset integration without forced full downloads**:

### 1. **New Dataset Manager Script**
- **File**: [data/utils/kaggle_dataset_manager.py](data/utils/kaggle_dataset_manager.py)
- Smart downloader for `sarthaktandulje/disaster-damage-5class` dataset
- Three modes: sample, full, or dummy (no API needed)

### 2. **Updated Dataset Module**
- **File**: [src/dataset.py](src/dataset.py)
- Now supports data mode selection: `processed`, `raw`, or `auto-detect`
- Better error messages when data is missing

### 3. **Updated Training Script**
- **File**: [train.py](train.py)
- New `--data-mode` argument for flexible training
- Compatible with all models (CNN, quantum, SVM, hybrid)

### 4. **Quick Start Guide**
- **File**: [KAGGLE_SETUP.md](KAGGLE_SETUP.md)
- Full documentation with examples

---

## 💡 Quick Start (3 Options)

### **Option 1: Test with Dummy Data (NO API NEEDED)**
```bash
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 10
python train.py --model cnn --epochs 10 --data-mode auto
```
✓ Perfect for quick testing  
✓ No Kaggle API needed  
✓ Takes seconds

---

### **Option 2: Download Sample Data from Kaggle**
```bash
# Download 30 images per class (fast, ~500MB)
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 30
python train.py --model cnn --epochs 50 --data-mode auto
```
✓ Real Kaggle data  
✓ Fast training iteration  
✓ Your Kaggle credentials already configured

---

### **Option 3: Download Full Dataset**
```bash
# Download 500+ images per class (large, requires patience)
python data/utils/kaggle_dataset_manager.py --mode full --per-class 500
python train.py --model hybrid --epochs 120 --data-mode auto
```
✓ Complete training  
✓ Best accuracy  
✓ For production models

---

## 📊 Dataset Structure After Setup

```
data/
├── raw/                    # Raw downloaded/generated images
│   ├── flood/
│   ├── fire/
│   ├── earthquake/
│   ├── cyclone/
│   ├── landslide/
│   └── normal/
│
├── processed/              # Auto-prepared for training
│   ├── flood/
│   ├── fire/
│   ├── earthquake/
│   ├── cyclone/
│   ├── landslide/
│   └── normal/
│
├── kaggle.json            # ✓ Already configured
└── utils/
    ├── kaggle_dataset_manager.py    # Our new tool
    ├── download_kaggle.py
    ├── download_kaggle_sample.py
    └── prepare.py
```

---

## 🔧 Training Examples

### Train CNN with any data mode:
```bash
python train.py --model cnn --epochs 100 --data-mode auto
```

### Train Quantum hybrid with specific data:
```bash
python train.py --model quantum --epochs 100 --data-mode processed
```

### Train with 200 samples per class:
```bash
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 200
python train.py --model hybrid --epochs 120
```

### Quick validation test:
```bash
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 5
python train.py --model cnn --epochs 20 --batch-size 8
```

---

## 🔑 Kaggle Credentials Status

✅ **Already configured in**: `data/kaggle.json`

The dataset manager looks for credentials in this order:
1. `data/kaggle.json` ← **YOU ARE HERE**
2. `~/.kaggle/kaggle.json`
3. `KAGGLE_CONFIG_DIR` environment variable

No additional setup needed!

---

## 📋 Available Commands

### Dataset Manager
```bash
# Dummy data (fastest, no API)
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class N

# Sample from Kaggle 
python data/utils/kaggle_dataset_manager.py --mode sample --per-class N

# Full dataset from Kaggle
python data/utils/kaggle_dataset_manager.py --mode full --per-class N
```

### Training
```bash
# Pure CNN
python train.py --model cnn --epochs 100

# CNN + Quantum
python train.py --model quantum --epochs 100

# CNN + SVM
python train.py --model svm --epochs 100

# Full Hybrid
python train.py --model hybrid --epochs 120 --pca-dim 4

# With specific data mode
python train.py --model cnn --data-mode raw
python train.py --model cnn --data-mode processed
python train.py --model cnn --data-mode auto
```

---

## 🎯 Recommended Workflow

### **Day 1: Fast Prototyping**
```bash
# Create dummy data (instant)
python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 10

# Quick training (10 epochs = 1-2 minutes)
python train.py --model cnn --epochs 10 --batch-size 8
```

### **Day 2: Real Training**
```bash
# Download 100 samples per class
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 100

# Train CNN baseline
python train.py --model cnn --epochs 100

# Train quantum hybrid
python train.py --model quantum --epochs 100

# Train full hybrid
python train.py --model hybrid --epochs 120
```

### **Final: Production Training**
```bash
# Download full dataset
python data/utils/kaggle_dataset_manager.py --mode sample --per-class 500

# Maximum training
python train.py --model hybrid --epochs 200 --lr 1e-4
```

---

## ❓ FAQ

**Q: Do I need to download the full dataset?**  
A: No! Start with dummy data or samples (30-100 images per class is often enough).

**Q: How many images do I need to train?**  
A: 
- **5-10 per class**: Quick testing (dummy mode)
- **30-50 per class**: Fast training iterations
- **100-200 per class**: Good for validation
- **500+ per class**: Production quality

**Q: What if I get "No image data found"?**  
A: Run the dataset manager first:
```bash
python data/utils/kaggle_dataset_manager.py --mode dummy
```

**Q: Can I skip Kaggle and just use dummy data?**  
A: Yes! Dummy mode creates random images for testing without any API calls.

**Q: How do I use the `--data-mode` flag?**  
A: 
- `auto`: Auto-detects processed or raw (recommended)
- `processed`: Uses `data/processed/`
- `raw`: Uses `data/raw/`

---

## 📚 Files Modified

### Created:
- ✨ [data/utils/kaggle_dataset_manager.py](data/utils/kaggle_dataset_manager.py) - New dataset manager
- 📖 [KAGGLE_SETUP.md](KAGGLE_SETUP.md) - Documentation

### Updated:
- 🔧 [src/dataset.py](src/dataset.py) - Added data mode support
- ⚙️ [train.py](train.py) - Added `--data-mode` argument

### Fixed:
- ✓ Removed empty `data/raw` file
- ✓ Removed empty `data/processed` file
- ✓ Created proper directories

---

## 🚀 Ready to Go!

You're all set! Choose your approach:

1. **Test NOW**: `python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 10`
2. **Train REAL DATA**: `python data/utils/kaggle_dataset_manager.py --mode sample --per-class 50`
3. **Read MORE**: Check [KAGGLE_SETUP.md](KAGGLE_SETUP.md)

Happy training! 🎉
