# A Two-Level Hybrid Quantum-Classical and Swin Transformer Ensemble for Explainable Satellite Disaster Image Classification

A research-grade satellite disaster image classification system combining a classical **CNN**, **PCA + Linear SVM + Variational Quantum Circuit (Convex-Quantum Fusion)**, **XGBoost**, and **Swin Transformer** in a **Two-Level Stacking Ensemble**, complete with confidence calibration, statistical significance testing, OOD robustness, and Explainable AI (XAI).

---

## Overview & Dataset Capacity

This project classifies satellite disaster imagery across **4 disaster classes** (**4,428 total images**):
- `cyclone`: 928 images
- `earthquake`: 1,350 images
- `fire` (Wildfire): 1,077 images
- `flood`: 1,073 images

**Split**: 70% Train / 15% Validation / 15% Test (stratified).

---

## Training Strategy & Fast CPU Simulation

To run the entire 4,428-image pipeline on CPU within a few hours (~5.5 hours end-to-end) without memory overflow:
1. **Small-Batch Processing**: Configured `BATCH_SIZE = 16` and `NUM_WORKERS = 0` in `src/config.py` to avoid Windows CPU memory allocation errors.
2. **Frozen Pretrained Swin Encoder**: Fine-tuned the `swin_tiny_patch4_window7_224` classification head for 3 epochs (`lr = 1e-3`) while keeping the pretrained encoder frozen.
3. **Lightweight Quantum Simulation**: Reduced 512-D CNN features to `N_QUBITS = 4` via PCA before running the PennyLane `default.qubit` Variational Quantum Circuit (VQC).

---

## Satellite Datasets Used

- **Cyclone, Wildfire, Flood & Earthquake**: https://www.kaggle.com/datasets/rupakroy/cyclone-wildfire-flood-earthquake-database
- **Wildfire (Satellite)**: https://www.kaggle.com/datasets/abdelghaniaaba/wildfire-prediction-dataset
- **Earthquake / Damaged Buildings (Satellite)**: https://www.kaggle.com/datasets/mehrael/damaged-buildings-dataset

---

## Experimental Results (4,428 Images, 4 Classes)

### 1. Ablation Study (Test Set)

| Model / Branch | Accuracy | Precision | Recall | F1 Score | ROC-AUC (Macro) | ROC-AUC (Weighted) | PR-AUC (Macro) | PR-AUC (Weighted) | ECE | Brier Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CNN Alone** | 77.89% | 79.31% | 77.89% | 77.88% | 0.9474 | 0.9464 | 0.8802 | 0.8792 | 0.0603 | 0.3239 |
| **Convex-Quantum Fusion** | 79.25% | 79.91% | 79.25% | 78.90% | 0.9346 | 0.9330 | 0.8657 | 0.8642 | 0.2860 | 0.4304 |
| **CNN + XGBoost** | 83.16% | 83.67% | 83.16% | 83.24% | 0.9685 | 0.9673 | 0.9267 | 0.9244 | 0.0862 | 0.2507 |
| **Swin Transformer + XGBoost** | 95.79% | 95.86% | 95.79% | 95.81% | 0.9960 | 0.9959 | 0.9896 | 0.9893 | 0.0173 | 0.0726 |
| **Swin Transformer Alone** | **96.39%** | **96.45%** | **96.39%** | **96.40%** | **0.9978** | **0.9977** | **0.9942** | **0.9941** | **0.0059** | **0.0574** |
| **Two-Level Ensemble** | **96.24%** | **96.30%** | **96.24%** | **96.25%** | **0.9961** | **0.9959** | **0.9909** | **0.9907** | **0.0065** | **0.0615** |

### 2. Calibration, Significance, OOD Robustness & Profiling
- **Temperature Scaling** ($T = 0.9875$): Reduced ECE from **0.0065** to **0.0061**.
- **McNemar's Test (Two-Level Hybrid vs. CNN)**: $\chi^2 = 104.58$, $p = 1.51 \times 10^{-24}$.
- **OOD Robustness**: Cloud Noise **75.00%**, Gaussian Blur **81.25%**, Low-Resolution **87.50%**.
- **Inference Latency (CPU, 1 sample)**: CNN `397.93 ms`, Swin Transformer `182.10 ms`, VQC `137.32 ms`.
- **SHAP (Meta-Learner)**: Mean $|\text{SHAP}| = 0.2017$.
- **Class-Imbalance & Stability**: Validated with Cohen's Kappa ($\kappa$), Matthews Correlation Coefficient (MCC), and 5-Fold Stratified Cross-Validation.
- **Quantum Circuit Design**: `N_QUBITS = 4`, `N_Q_LAYERS = 2` balances quantum expressibility and CPU simulation speed.

### 3. Measured Inference & Deployment Profiling (Current Project, CPU)

| Branch / Component | Peak Traced Memory | Inference Latency | Throughput | Role |
| :--- | :---: | :---: | :---: | :--- |
| **🧠 Swin Transformer** | 0.0052 MB | 182.10 ms | 5.49 img/s | ✓ Primary Backbone (96.39%) |
| **⚛️ Quantum VQC (4 Qubits)** | 0.0510 MB | 137.32 ms | 7.28 img/s | ✓ Convex-Quantum Fusion |
| **🔲 Classical CNN** | 0.0028 MB | 397.93 ms | 2.51 img/s | ✓ Baseline Feature Extractor |

### 4. Visual Diagnostics & XAI (25 PNGs in `experiments/results/figures/`)

| Confusion Matrix | Reliability Diagram | SLIC Superpixel XAI |
| :---: | :---: | :---: |
| ![Confusion Matrix](experiments/results/figures/confusion_matrix.png) | ![Reliability Diagram](experiments/results/figures/reliability_diagram.png) | ![Superpixel XAI](experiments/results/figures/superpixel_xai.png) |

| Grad-CAM (Cyclone) | Grad-CAM (Earthquake) | Grad-CAM (Fire) | Grad-CAM (Flood) |
| :---: | :---: | :---: | :---: |
| ![Grad-CAM Cyclone](experiments/results/figures/gradcam_cyclone.png) | ![Grad-CAM Earthquake](experiments/results/figures/gradcam_earthquake.png) | ![Grad-CAM Fire](experiments/results/figures/gradcam_fire.png) | ![Grad-CAM Flood](experiments/results/figures/gradcam_flood.png) |

| LIME (Cyclone) | LIME (Earthquake) | LIME (Fire) | LIME (Flood) |
| :---: | :---: | :---: | :---: |
| ![LIME Cyclone](experiments/results/figures/lime_cyclone.png) | ![LIME Earthquake](experiments/results/figures/lime_earthquake.png) | ![LIME Fire](experiments/results/figures/lime_fire.png) | ![LIME Flood](experiments/results/figures/lime_flood.png) |

---

## Quick Start

```bash
git clone https://github.com/Naghulpranav01/quantum-swin-disaster-net.git
cd quantum-swin-disaster-net
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install timm xgboost shap lime statsmodels scikit-image
python evaluate_comprehensive.py
```
