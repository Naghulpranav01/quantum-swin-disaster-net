"""
Utility functions and classes for the DisasterClassifier project.
"""
import os
import json
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from . import config


class AverageMeter:
    """Compute and store the average and current value."""
    
    def __init__(self):
        self.reset()

    def reset(self):
        self.val = 0
        self.avg = 0
        self.sum = 0
        self.count = 0

    def update(self, val, n=1):
        """Update the meter with a new value."""
        self.val = val
        self.sum += val * n
        self.count += n
        self.avg = self.sum / self.count if self.count > 0 else 0


def plot_confusion(cm, class_names, save_path=None):
    """
    Plot confusion matrix as a heatmap.
    
    Args:
        cm: np.ndarray - confusion matrix
        class_names: list - class names
        save_path: str - path to save figure (optional)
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
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Saved confusion matrix to {save_path}")
    
    plt.show()


def plot_training_history(history, metric='loss', save_path=None):
    """
    Plot training history (loss or accuracy curves).
    
    Args:
        history: dict - with keys 'train_loss', 'val_loss', 'train_acc', 'val_acc', etc.
        metric: str - 'loss' or 'acc' or 'f1'
        save_path: str - path to save figure
    """
    plt.figure(figsize=(10, 6))
    
    if f'train_{metric}' in history:
        plt.plot(history[f'train_{metric}'], label=f'Train {metric}', linewidth=2)
    if f'val_{metric}' in history:
        plt.plot(history[f'val_{metric}'], label=f'Val {metric}', linewidth=2)
    
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel(metric.title(), fontsize=12)
    plt.title(f'Training History - {metric.title()}', fontsize=14)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Saved plot to {save_path}")
    
    plt.show()


def save_checkpoint(model, optimizer, epoch, loss, path):
    """
    Save model checkpoint.
    
    Args:
        model: torch.nn.Module
        optimizer: torch.optim.Optimizer
        epoch: int
        loss: float
        path: str
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    checkpoint = {
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'loss': loss,
    }
    torch.save(checkpoint, path)
    print(f"Saved checkpoint to {path}")


def load_checkpoint(model, optimizer, path):
    """
    Load model checkpoint.
    
    Args:
        model: torch.nn.Module
        optimizer: torch.optim.Optimizer
        path: str
        
    Returns:
        epoch, loss
    """
    import torch
    checkpoint = torch.load(path, map_location=config.DEVICE)
    model.load_state_dict(checkpoint['model_state_dict'])
    optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
    epoch = checkpoint['epoch']
    loss = checkpoint['loss']
    print(f"Loaded checkpoint from {path} (epoch {epoch})")
    return epoch, loss


def save_metrics(metrics, path):
    """
    Save metrics to JSON file.
    
    Args:
        metrics: dict
        path: str
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    # Convert numpy arrays to lists for JSON serialization
    metrics_json = {}
    for key, val in metrics.items():
        if hasattr(val, 'tolist'):
            metrics_json[key] = val.tolist()
        else:
            metrics_json[key] = val
    
    with open(path, 'w') as f:
        json.dump(metrics_json, f, indent=2)
    print(f"Saved metrics to {path}")


def load_metrics(path):
    """
    Load metrics from JSON file.
    
    Args:
        path: str
        
    Returns:
        metrics: dict
    """
    with open(path, 'r') as f:
        metrics = json.load(f)
    return metrics
