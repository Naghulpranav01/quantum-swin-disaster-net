# A Two-Level Hybrid Quantum-Classical and Swin Transformer Ensemble for Explainable Satellite Disaster Image Classification

A research-grade satellite disaster image classification system combining a classical **CNN**, **PCA + Linear SVM + Variational Quantum Circuit (Convex-Quantum Fusion)**, **XGBoost**, and **Swin Transformer** in a **Two-Level Stacking Ensemble**, complete with confidence calibration, statistical significance testing, OOD robustness, and Explainable AI (XAI).

---

## Overview

This project implements a modular, reproducible pipeline for classifying satellite disaster imagery across 7 classes:
- `cyclone` (150 satellite images)
- `earthquake` (150 satellite/building-damage images)
- `fire` (150 satellite wildfire images)
- `flood` (150 satellite/disaster flood images)
- `landslide` (15 images)
- `normal` (150 satellite non-disaster images)
- `disaster_dataset` (20 images)

**Total**: 785 images (70% Train / 15% Validation / 15% Test, stratified split).

---

## Architecture

1. **CNN Feature Extraction (`src/models/cnn.py`)**:
   - 8-layer ConvNet with Batch Normalization, GELU activations, and Global Average Pooling, producing a 512-dimensional feature vector.
   - **PCA + Convex-Quantum Fusion**: Reduces 512-D CNN features to `N_QUBITS = 4` dimensions via PCA, then feeds them into:
     - **Linear SVM** (`LinearSVC` with `CalibratedClassifierCV`)
     - **Variational Quantum Circuit (VQC)** (`src/models/quantum_layer.py` using PennyLane `default.qubit` with angle encoding, 2 variational layers, and Pauli-Z measurements)
   - **CNN-XGBoost**: Gradient-boosted trees (`XGBClassifier`, 200 estimators, `max_depth=5`) trained on the 512-D CNN features.
2. **Transformer Feature Extraction (`src/models/transformer.py`)**:
   - Pretrained **Swin Transformer** (`swin_tiny_patch4_window7_224` via `timm`; also supports `vit_base_patch16_224` and `deit_small_patch16_224`).
   - Evaluated with both a fine-tuned classification head and **Transformer-XGBoost** (`XGBClassifier` on Swin features).
3. **Two-Level Stacking Ensemble (`src/models/integrated_hybrid.py`)**:
   - **Level 1**: Outputs probability distributions from Convex-Quantum Fusion, CNN-XGBoost, Swin Transformer Head, and Transformer-XGBoost.
   - **Level 2**: `LogisticRegression` meta-learner trained on Level-1 validation probabilities to produce the final disaster class prediction.

---

## Satellite Datasets Used

- **Cyclone, Wildfire, Flood & Earthquake**: https://www.kaggle.com/datasets/rupakroy/cyclone-wildfire-flood-earthquake-database
- **Wildfire (Satellite)**: https://www.kaggle.com/datasets/abdelghaniaaba/wildfire-prediction-dataset
- **Earthquake / Damaged Buildings (Satellite)**: https://www.kaggle.com/datasets/mehrael/damaged-buildings-dataset

---

## Project Structure

```
quantum-swin-disaster-net/
├── data/
│   ├── processed/                    # Processed satellite image dataset (785 images, 7 classes)
│   └── utils/                        # Data preparation & Kaggle download scripts
├── src/
│   ├── config.py                     # Global config (seed=42, paths, hyperparams)
│   ├── dataset.py                    # PyTorch Dataset + augmentations
│   ├── analysis.py                   # Metrics, calibration, McNemar, OOD, profiling, XAI
│   └── models/
│       ├── cnn.py                    # Classical CNN backbone
│       ├── transformer.py            # Swin Transformer / ViT / DeiT backbone
│       ├── quantum_layer.py          # PennyLane variational quantum circuit
│       ├── convex_svm.py             # CVXPY-based SVM head
│       └── integrated_hybrid.py      # Two-Level Integrated Hybrid Pipeline
├── experiments/
│   └── results/
│       ├── integrated_hybrid_results.json
│       ├── comprehensive_results.json
│       └── figures/
│           ├── confusion_matrix.png
│           ├── reliability_diagram.png
│           └── superpixel_xai.png
├── documents/                        # Project PDFs, specs, and markdown docs
├── useless/                          # Archived demo scripts and templates
├── train_integrated_hybrid.py        # End-to-end hybrid training script
├── evaluate_comprehensive.py         # Full ablation, calibration, OOD & XAI suite
└── requirements.txt                  # Dependencies
```

---

## Installation & Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Naghulpranav01/quantum-swin-disaster-net.git
cd quantum-swin-disaster-net

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate   # On Linux/macOS: source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
pip install timm xgboost shap lime statsmodels scikit-image

# 4. Run end-to-end training & comprehensive evaluation
python evaluate_comprehensive.py
```

---

## Configuration (`src/config.py`)

- `IMG_SIZE = 224` (RGB)
- `NUM_CLASSES = 7`
- `BATCH_SIZE = 16`, `NUM_WORKERS = 0`
- `BASE_LR = 3e-4`, `WEIGHT_DECAY = 1e-4`
- `N_QUBITS = 4`, `N_Q_LAYERS = 2`
- `SVM_C = 0.5`
- `SEED = 42` (deterministic PyTorch & NumPy)

---

## Experimental Results (785 Satellite Images, 7 Classes)

### 1. Ablation Study (Test Set)

| Model / Branch | Accuracy | Precision | Recall | F1 Score | ROC-AUC (Macro) | PR-AUC (Macro) | ECE | Brier Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CNN Alone** | 74.79% | 77.33% | 74.79% | 72.81% | 0.9630 | 0.8337 | 0.0540 | 0.3351 |
| **Convex-Quantum Fusion** | 80.67% | 82.87% | 80.67% | 79.55% | 0.9341 | 0.8082 | 0.3543 | 0.4790 |
| **CNN + XGBoost** | 85.71% | 86.19% | 85.71% | 85.56% | 0.9800 | 0.9500 | 0.0875 | 0.2186 |
| **Swin Transformer + XGBoost** | 99.16% | 99.20% | 99.16% | 99.16% | 0.9999 | 0.9997 | 0.0806 | 0.0396 |
| **Swin Transformer Alone** | **100.00%** | **100.00%** | **100.00%** | **100.00%** | **1.0000** | **1.0000** | **0.0459** | **0.0150** |
| **Two-Level Integrated Hybrid** | **99.16%** | **99.20%** | **99.16%** | **99.16%** | **1.0000** | **1.0000** | 0.0965 | 0.0330 |

### 2. Confidence Calibration & Statistical Significance
- **Temperature Scaling** ($T = 0.1965$): Reduced Expected Calibration Error (ECE) from **0.0965** to **0.0072**.
- **McNemar's Paired Test (Hybrid vs. CNN)**: $\chi^2 = 27.03$, $p = 2.00 \times 10^{-7}$ (statistically significant improvement over CNN baseline).
- **McNemar's Paired Test (Hybrid vs. Swin)**: $\chi^2 = 0.00$, $p = 1.00$.

### 3. OOD / Noise Robustness Testing
- **Cloud / Gaussian Noise**: `100.0%` accuracy
- **Gaussian Blur ($\sigma = 2.0$)**: `93.75%` accuracy
- **Low-Resolution Downsampling (56×56 → 224×224)**: `100.0%` accuracy

### 4. Inference Latency & Memory Profiling (Single Sample, CPU)
- **CNN**: `398.68 ms` (`0.0028 MB` peak)
- **Swin Transformer**: `186.10 ms` (`0.0052 MB` peak)
- **Variational Quantum Circuit (VQC)**: `130.53 ms` (`0.0506 MB` peak)

### 5. Explainable AI (XAI) & Visualizations
- **SHAP (Level-2 Meta-Learner)**: Mean $|\text{SHAP}| = 0.0621$.
- **Confusion Matrix**: `experiments/results/figures/confusion_matrix.png`
- **Reliability Diagram**: `experiments/results/figures/reliability_diagram.png`
- **SLIC Superpixel Perturbation Map**: `experiments/results/figures/superpixel_xai.png`
