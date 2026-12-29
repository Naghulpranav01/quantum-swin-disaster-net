# A Two-Level Hybrid Quantum-Classical and Swin Transformer Ensemble for Explainable Satellite Disaster Image Classification

A research-grade satellite disaster image classification system combining a classical **CNN**, **PCA + Linear SVM + Variational Quantum Circuit (Convex-Quantum Fusion)**, **XGBoost**, and **Swin Transformer** in a **Two-Level Stacking Ensemble**, complete with confidence calibration, statistical significance testing, OOD robustness, and XAI.

## Overview

This project implements a modular, reproducible pipeline for classifying satellite disaster imagery across 7 classes:
- `cyclone`
- `earthquake`
- `fire` (Wildfire)
- `flood`
- `landslide`
- `normal`
- `disaster_dataset`

**Key Features:**
- 🧠 **Swin Transformer Backbone (`src/models/transformer.py`)**: Multi-scale hierarchical Vision Transformer (`swin_tiny_patch4_window7_224` via `timm`, also supporting ViT and DeiT).
- 🔄 **Convex-Quantum Fusion**: PCA dimensionality reduction followed by Linear SVM and a PennyLane Variational Quantum Circuit (VQC).
- 🌲 **Gradient Boosting**: XGBoost classifiers on both CNN and Swin Transformer feature representations.
- 🏗️ **Two-Level Stacking Ensemble (`src/models/integrated_hybrid.py`)**: Level-2 Logistic Regression meta-learner combining Level-1 probabilities.
- 📊 **Comprehensive Evaluation & XAI (`src/analysis.py`)**: Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC, Expected Calibration Error (ECE), Temperature Scaling, Brier Score, Reliability Diagrams, Confusion Matrix, McNemar's Test, OOD Robustness (cloud noise, blur, low-resolution), Inference Latency/Memory Profiling, SHAP, and SLIC Superpixel XAI.

## Satellite Datasets Used

- **Cyclone, Wildfire, Flood & Earthquake**: https://www.kaggle.com/datasets/rupakroy/cyclone-wildfire-flood-earthquake-database
- **Wildfire (Satellite)**: https://www.kaggle.com/datasets/abdelghaniaaba/wildfire-prediction-dataset
- **Earthquake / Damaged Buildings (Satellite)**: https://www.kaggle.com/datasets/mehrael/damaged-buildings-dataset

## Project Structure

```
quantum-swin-disaster-net/
├── data/
│   ├── processed/                    # Processed satellite image dataset (785 images, 7 classes)
│   └── utils/                        # Data preparation & Kaggle download scripts
├── src/
│   ├── config.py                     # Global config (seed, paths, hyperparams)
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
├── train_integrated_hybrid.py        # End-to-end hybrid training script
├── evaluate_comprehensive.py         # Full ablation, calibration, OOD & XAI suite
└── requirements.txt                  # Dependencies
```

## Quick Start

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

## Experimental Results (785 Satellite Images, 7 Classes)

### Ablation Study (Test Set)

| Model / Branch | Accuracy | Precision | Recall | F1 Score | ROC-AUC (Macro) | PR-AUC (Macro) | ECE | Brier Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CNN Alone** | 74.79% | 77.33% | 74.79% | 72.81% | 0.9630 | 0.8337 | 0.0540 | 0.3351 |
| **Convex-Quantum Fusion** | 80.67% | 82.87% | 80.67% | 79.55% | 0.9341 | 0.8082 | 0.3543 | 0.4790 |
| **CNN + XGBoost** | 85.71% | 86.19% | 85.71% | 85.56% | 0.9800 | 0.9500 | 0.0875 | 0.2186 |
| **Swin Transformer + XGBoost** | 99.16% | 99.20% | 99.16% | 99.16% | 0.9999 | 0.9997 | 0.0806 | 0.0396 |
| **Swin Transformer Alone** | **100.00%** | **100.00%** | **100.00%** | **100.00%** | **1.0000** | **1.0000** | **0.0459** | **0.0150** |
| **Two-Level Integrated Hybrid** | **99.16%** | **99.20%** | **99.16%** | **99.16%** | **1.0000** | **1.0000** | 0.0965 | 0.0330 |

### Calibration, Significance & Robustness
- **Temperature Scaling** ($T = 0.1965$): Reduced ECE from **0.0965** to **0.0072**.
- **McNemar's Test (Hybrid vs. CNN)**: $\chi^2 = 27.03$, $p = 2.00 \times 10^{-7}$ (statistically significant).
- **OOD Robustness**: Cloud Noise **100.0%**, Blur **93.75%**, Low-Resolution **100.0%**.
- **SHAP (Level-2 Meta-Learner)**: Mean $|\text{SHAP}| = 0.0621$.
- **Inference Latency (single sample on CPU)**: CNN `398.68 ms`, Swin Transformer `186.10 ms`, VQC `130.53 ms`.

