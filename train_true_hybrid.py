"""
Training script for True Hybrid Ensemble model that combines all 4 base models.

This model combines:
  1. CNN (direct logits)
  2. Quantum (quantum circuits on PCA features)
  3. Convex SVM (globally optimal classifier)
  4. Convex-Quantum (quantum + SVM fusion)

The final fusion head learns optimal weights/combination for all branches.
"""

import torch
import torch.nn as nn
import numpy as np
import json
import os
from pathlib import Path
from src.dataset import build_dataloaders
from src.trainer import train_one_epoch, validate
from src.evaluation import compute_metrics
from src.models.true_hybrid_ensemble import TrueHybridEnsemble, AdaptiveEnsemble
from src import config
from src.loss import CELoss


def extract_features(loader, backbone, max_batches=None):
    """
    Extract features from CNN backbone for PCA fitting.
    
    Args:
        loader: DataLoader
        backbone: CNN model
        max_batches: int, max batches to process (for speed)
        
    Returns:
        features: (N, 512) feature tensor
        labels: (N,) label tensor
    """
    backbone.eval()
    all_features = []
    all_labels = []
    
    with torch.no_grad():
        for batch_idx, (imgs, targets) in enumerate(loader):
            if max_batches and batch_idx >= max_batches:
                break
            
            imgs = imgs.to(config.DEVICE)
            _, feats = backbone(imgs)
            all_features.append(feats.cpu().detach())
            all_labels.append(targets)
    
    features = torch.cat(all_features, dim=0)
    labels = torch.cat(all_labels, dim=0)
    return features, labels


def fit(model, train_loader, val_loader, criterion, optimizer, scheduler,
        max_epochs=50, early_patience=10):
    """
    Training loop for True Hybrid Ensemble.
    
    Args:
        model: TrueHybridEnsemble
        train_loader: training DataLoader
        val_loader: validation DataLoader
        criterion: loss function
        optimizer: optimizer
        scheduler: learning rate scheduler
        max_epochs: max training epochs
        early_patience: early stopping patience
        
    Returns:
        model: trained model
    """
    print(f"Training True Hybrid Ensemble for {max_epochs} epochs...")
    print(f"Ensemble Method: {model.ensemble_method}")
    
    best_val_loss = float('inf')
    patience_counter = 0
    best_model_state = None
    
    for epoch in range(max_epochs):
        # Training
        model.train()
        train_loss = 0.0
        train_acc = 0.0
        num_batches = 0
        
        for imgs, targets in train_loader:
            imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)
            
            optimizer.zero_grad()
            logits, branch_outputs = model(imgs)
            
            loss = criterion(logits, targets)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            preds = logits.argmax(dim=1)
            train_acc += (preds == targets).float().mean().item()
            num_batches += 1
        
        train_loss /= num_batches
        train_acc /= num_batches
        
        # Validation
        model.eval()
        val_loss = 0.0
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for imgs, targets in val_loader:
                imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)
                logits, _ = model(imgs)
                
                loss = criterion(logits, targets)
                val_loss += loss.item()
                
                preds = logits.argmax(dim=1)
                all_preds.append(preds.cpu())
                all_labels.append(targets.cpu())
        
        val_loss /= len(val_loader)
        all_preds = torch.cat(all_preds)
        all_labels = torch.cat(all_labels)
        val_acc = (all_preds == all_labels).float().mean().item()
        
        print(f"Epoch {epoch+1:3d}/{max_epochs} | "
              f"Train Loss: {train_loss:.4f}, Acc: {train_acc:.4f} | "
              f"Val Loss: {val_loss:.4f}, Acc: {val_acc:.4f}")
        
        # Early stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            best_model_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            patience_counter += 1
            if patience_counter >= early_patience:
                print(f"\nEarly stopping at epoch {epoch+1}")
                break
        
        scheduler.step()
    
    # Restore best model
    if best_model_state is not None:
        model.load_state_dict(best_model_state)
    
    return model


def train_true_hybrid(args):
    """
    Train the True Hybrid Ensemble model combining all 4 base models.
    
    Args:
        args: command line arguments
    """
    print("\n" + "="*70)
    print("Training TRUE HYBRID ENSEMBLE (CNN + Quantum + SVM + Convex-Quantum)")
    print("="*70)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = TrueHybridEnsemble(
        num_classes=config.NUM_CLASSES,
        pca_dim=args.pca_dim,
        ensemble_method='learned'  # Use learned fusion for best performance
    ).to(config.DEVICE)
    
    # Extract and fit PCA on training features
    print("\n📊 Extracting features for PCA fitting...")
    train_feat, train_lab = extract_features(train_loader, model.backbone)
    
    print("📐 Fitting PCA on training features...")
    model.fit_pca(train_feat.cpu().numpy())
    
    # Fit SVM on PCA-reduced features
    print("🔧 Fitting Convex SVM component...")
    model.fit_svm(train_feat, train_lab)
    
    # Optimizer and scheduler
    criterion = CELoss()
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.Q_LEARNING_RATE,
        weight_decay=config.WEIGHT_DECAY
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=1e-6
    )
    
    # Training
    print("\n🚀 Starting training...")
    model = fit(
        model, train_loader, val_loader, criterion,
        optimizer, scheduler, max_epochs=args.epochs,
        early_patience=config.EARLY_PATIENCE
    )
    
    # Evaluation on test set
    print("\n" + "-"*70)
    print("📊 Test Set Evaluation")
    print("-"*70)
    model.eval()
    
    all_preds = []
    all_labels = []
    branch_predictions = {
        'cnn': [],
        'quantum': [],
        'svm': [],
        'convex_quantum': [],
        'fused': []
    }
    
    with torch.no_grad():
        for imgs, targets in test_loader:
            imgs = imgs.to(config.DEVICE)
            logits, branch_outputs = model(imgs)
            
            # Store predictions
            all_preds.append(logits.argmax(dim=1).cpu())
            all_labels.append(targets)
            
            # Store branch predictions for analysis
            branch_predictions['cnn'].append(branch_outputs['cnn_logits'].argmax(dim=1).cpu())
            branch_predictions['quantum'].append(branch_outputs['quantum_logits'].argmax(dim=1).cpu())
            branch_predictions['svm'].append(branch_outputs['svm_scores'].argmax(dim=1).cpu())
            branch_predictions['convex_quantum'].append(branch_outputs['convex_quantum_logits'].argmax(dim=1).cpu())
            branch_predictions['fused'].append(logits.argmax(dim=1).cpu())
    
    all_preds = torch.cat(all_preds)
    all_labels = torch.cat(all_labels)
    
    # Compute metrics
    metrics = compute_metrics(all_labels.numpy(), all_preds.numpy())
    print(f"\n✅ Test Accuracy: {metrics['accuracy']*100:.2f}%")
    print(f"📈 Precision: {metrics['macro_precision']:.4f}")
    print(f"📈 Recall: {metrics['macro_recall']:.4f}")
    print(f"📈 F1-Score: {metrics['macro_f1']:.4f}")
    
    # Save model and metrics
    checkpoint_dir = Path(config.CHECKPOINTS_DIR)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    checkpoint_path = checkpoint_dir / 'true_hybrid_best.pth'
    torch.save(model.state_dict(), checkpoint_path)
    print(f"\n💾 Model saved to {checkpoint_path}")
    
    # Save metrics
    results_dir = Path(config.RESULTS_DIR)
    results_dir.mkdir(parents=True, exist_ok=True)
    
    metrics_path = results_dir / 'true_hybrid_metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"📊 Metrics saved to {metrics_path}")
    
    # Print branch comparison
    print("\n" + "="*70)
    print("BRANCH PERFORMANCE COMPARISON")
    print("="*70)
    
    for branch_name in ['cnn', 'quantum', 'svm', 'convex_quantum', 'fused']:
        branch_preds = torch.cat(branch_predictions[branch_name])
        branch_metrics = compute_metrics(all_labels.numpy(), branch_preds.numpy())
        print(f"\n{branch_name.upper():20s}: Acc={branch_metrics['accuracy']*100:5.2f}% "
              f"F1={branch_metrics['macro_f1']:.4f}")
    
    return metrics


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Train True Hybrid Ensemble Model')
    parser.add_argument('--epochs', type=int, default=150,
                       help='number of training epochs')
    parser.add_argument('--pca-dim', type=int, default=config.N_QUBITS,
                       help='PCA dimension')
    parser.add_argument('--data-mode', type=str, default='balanced',
                       choices=['balanced', 'imbalanced'],
                       help='data mode')
    
    args = parser.parse_args()
    train_true_hybrid(args)
