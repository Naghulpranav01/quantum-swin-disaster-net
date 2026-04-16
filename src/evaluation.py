"""
Evaluation metrics and utilities for the DisasterClassifier project.
"""
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score,
                             confusion_matrix, roc_auc_score, classification_report)
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from . import config


def compute_metrics(y_true, y_pred, num_classes):
    """
    Compute evaluation metrics.
    
    Args:
        y_true: np.ndarray, (N,) - true labels
        y_pred: np.ndarray, (N,) - predicted labels
        num_classes: int
        
    Returns:
        metrics: dict with accuracy, precision, recall, f1, and confusion matrix
    """
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average='macro', zero_division=0)
    rec = recall_score(y_true, y_pred, average='macro', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='macro', zero_division=0)

    metrics = {
        'accuracy': acc,
        'macro_precision': prec,
        'macro_recall': rec,
        'macro_f1': f1,
        'confusion': confusion_matrix(y_true, y_pred, labels=range(num_classes))
    }
    return metrics


def print_classification_report(y_true, y_pred, class_names):
    """
    Print detailed classification report.
    
    Args:
        y_true: np.ndarray - true labels
        y_pred: np.ndarray - predicted labels
        class_names: list - class names
    """
    report = classification_report(y_true, y_pred, target_names=class_names, digits=4)
    print("\nClassification Report:")
    print(report)


def plot_confusion(cm, class_names, save_path=None):
    """
    Plot confusion matrix as a heatmap.
    
    Args:
        cm: np.ndarray - confusion matrix
        class_names: list - class names for labels
        save_path: str, optional - path to save the figure
    """
    plt.figure(figsize=(8, 7))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=class_names, yticklabels=class_names,
                cbar_kws={'label': 'Count'})
    plt.xlabel('Predicted Label', fontsize=12)
    plt.ylabel('True Label', fontsize=12)
    plt.title('Confusion Matrix', fontsize=14)
    plt.tight_layout()
    
    if save_path:
        import os
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Saved confusion matrix to {save_path}")
    
    plt.show()