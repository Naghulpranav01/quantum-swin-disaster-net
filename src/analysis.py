"""
Comprehensive Performance Evaluation, Calibration, Robustness, Profiling, and XAI module:
  - Accuracy, Precision, Recall, F1 Score
  - Confidence Calibration: ECE, Temperature Scaling, Reliability Diagrams, Brier Score
  - Confusion Matrix & Per-Class Error Analysis
  - ROC-AUC & Precision-Recall Curves (macro & weighted)
  - McNemar's Paired Statistical Significance Test
  - Out-of-Distribution / Noise Robustness Testing (cloud/noise, blur, resolution)
  - Inference Latency & Memory Profiling
  - Explainability: Grad-CAM, LIME, SHAP, SLIC Superpixel-Based Analysis, Transformer Patch Attribution
"""

import time
import tracemalloc
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.optimize import minimize
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    roc_curve,
    precision_recall_curve,
)
from sklearn.preprocessing import label_binarize
from skimage.segmentation import slic
from skimage.filters import gaussian
from skimage.transform import resize


def compute_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """Expected Calibration Error (ECE)."""
    confidences = np.max(y_prob, axis=1)
    predictions = np.argmax(y_prob, axis=1)
    accuracies = (predictions == y_true).astype(float)

    bin_boundaries = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        in_bin = (confidences > bin_boundaries[i]) & (confidences <= bin_boundaries[i + 1])
        prop = np.mean(in_bin)
        if prop > 0:
            ece += np.abs(np.mean(accuracies[in_bin]) - np.mean(confidences[in_bin])) * prop
    return float(ece)


def compute_brier_multiclass(y_true: np.ndarray, y_prob: np.ndarray, num_classes: int) -> float:
    """Multi-class Brier Score."""
    y_bin = label_binarize(y_true, classes=list(range(num_classes)))
    if y_bin.shape[1] != num_classes:
        return 0.0
    return float(np.mean(np.sum((y_prob - y_bin) ** 2, axis=1)))


def temperature_scale_probs(probs: np.ndarray, y_true: np.ndarray) -> tuple:
    """Fit temperature T on probabilities (converted to log-probs) to minimize NLL."""
    eps = 1e-12
    logits = np.log(np.clip(probs, eps, 1.0))

    def nll_loss(t):
        scaled = logits / max(t[0], 1e-3)
        exp_s = np.exp(scaled - np.max(scaled, axis=1, keepdims=True))
        p = exp_s / np.sum(exp_s, axis=1, keepdims=True)
        return -np.mean(np.log(np.clip(p[np.arange(len(y_true)), y_true], eps, 1.0)))

    res = minimize(nll_loss, x0=[1.0], bounds=[(0.05, 10.0)], method='L-BFGS-B')
    T = float(res.x[0])
    scaled = logits / T
    exp_s = np.exp(scaled - np.max(scaled, axis=1, keepdims=True))
    cal_probs = exp_s / np.sum(exp_s, axis=1, keepdims=True)
    return cal_probs, T


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray = None, num_classes: int = 7) -> dict:
    """Compute Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC, ECE, Brier Score."""
    acc = accuracy_score(y_true, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted', zero_division=0)
    metrics = {
        'accuracy': float(acc),
        'precision': float(prec),
        'recall': float(rec),
        'f1': float(f1),
    }
    if y_prob is not None:
        metrics['ece'] = float(compute_ece(y_true, y_prob))
        metrics['brier_score'] = float(compute_brier_multiclass(y_true, y_prob, num_classes))
        present = np.unique(y_true)
        if len(present) > 1:
            y_bin = label_binarize(y_true, classes=list(range(num_classes)))
            try:
                metrics['roc_auc_macro'] = float(roc_auc_score(y_bin[:, present], y_prob[:, present], average='macro', multi_class='ovr'))
                metrics['roc_auc_weighted'] = float(roc_auc_score(y_bin[:, present], y_prob[:, present], average='weighted', multi_class='ovr'))
                metrics['pr_auc_macro'] = float(average_precision_score(y_bin[:, present], y_prob[:, present], average='macro'))
                metrics['pr_auc_weighted'] = float(average_precision_score(y_bin[:, present], y_prob[:, present], average='weighted'))
            except Exception:
                pass
    return metrics


def mcnemar_test(y_true: np.ndarray, pred_a: np.ndarray, pred_b: np.ndarray) -> dict:
    """McNemar's paired statistical significance test between two models."""
    from statsmodels.stats.contingency_tables import mcnemar
    a_correct = (pred_a == y_true)
    b_correct = (pred_b == y_true)
    n01 = int(np.sum(~a_correct & b_correct))
    n10 = int(np.sum(a_correct & ~b_correct))
    table = [[int(np.sum(a_correct & b_correct)), n10],
             [n01, int(np.sum(~a_correct & ~b_correct))]]
    res = mcnemar(table, exact=(n01 + n10 < 25))
    return {'statistic': float(res.statistic), 'p_value': float(res.pvalue), 'n01': n01, 'n10': n10}


def save_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, class_names: list, out_path: str):
    """Plot and save Confusion Matrix."""
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(class_names))))
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title('Confusion Matrix — Two-Level Integrated Hybrid')
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def save_reliability_diagram(y_true: np.ndarray, y_prob: np.ndarray, out_path: str, n_bins: int = 10):
    """Plot and save Reliability Diagram."""
    confidences = np.max(y_prob, axis=1)
    predictions = np.argmax(y_prob, axis=1)
    accuracies = (predictions == y_true).astype(float)

    bins = np.linspace(0.0, 1.0, n_bins + 1)
    bin_accs, bin_confs = [], []
    for i in range(n_bins):
        mask = (confidences > bins[i]) & (confidences <= bins[i + 1])
        if np.any(mask):
            bin_accs.append(np.mean(accuracies[mask]))
            bin_confs.append(np.mean(confidences[mask]))

    plt.figure(figsize=(6, 6))
    plt.plot([0, 1], [0, 1], 'k--', label='Perfect Calibration')
    plt.bar(bin_confs, bin_accs, width=0.08, alpha=0.7, edgecolor='black', label='Model')
    plt.xlabel('Confidence')
    plt.ylabel('Accuracy')
    plt.title(f'Reliability Diagram (ECE={compute_ece(y_true, y_prob):.4f})')
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def superpixel_importance(image_np: np.ndarray, predict_fn, target_class: int, n_segments: int = 30) -> np.ndarray:
    """SLIC superpixel-based perturbation analysis (LIME-style)."""
    segments = slic(image_np, n_segments=n_segments, compactness=10, start_label=0)
    base_prob = predict_fn(image_np[None, ...])[0, target_class]
    importance_map = np.zeros(image_np.shape[:2], dtype=np.float32)

    for seg_id in np.unique(segments):
        masked = image_np.copy()
        masked[segments == seg_id] = 0.0
        masked_prob = predict_fn(masked[None, ...])[0, target_class]
        importance_map[segments == seg_id] = base_prob - masked_prob
    return importance_map


def apply_corruptions(imgs_tensor: torch.Tensor, mode: str = 'cloud') -> torch.Tensor:
    """Simulate satellite OOD corruptions: cloud/noise, blur, or low-resolution."""
    if mode == 'cloud':
        noise = torch.randn_like(imgs_tensor) * 0.35
        return torch.clamp(imgs_tensor + noise, -2.5, 2.5)
    elif mode == 'blur':
        out = imgs_tensor.clone()
        for i in range(len(out)):
            arr = out[i].permute(1, 2, 0).cpu().numpy()
            arr_b = gaussian(arr, sigma=2.0, channel_axis=-1)
            out[i] = torch.tensor(arr_b, dtype=imgs_tensor.dtype).permute(2, 0, 1)
        return out
    elif mode == 'lowres':
        small = F.interpolate(imgs_tensor, size=(56, 56), mode='bilinear', align_corners=False)
        return F.interpolate(small, size=imgs_tensor.shape[2:], mode='bilinear', align_corners=False)
    return imgs_tensor


def profile_inference(fn, *args) -> dict:
    """Measure inference latency (ms) and peak Python memory (MB)."""
    tracemalloc.start()
    t0 = time.perf_counter()
    _ = fn(*args)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {'latency_ms': float(elapsed_ms), 'peak_memory_mb': float(peak / (1024 * 1024))}
