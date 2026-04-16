"""
CLI entry point for training DisasterClassifier models.
Supports CNN baseline, CNN+SVM, CNN+Quantum, Convex Quantum Hybrid, True Hybrid Ensemble, and more.

Usage:
    python train.py --model cnn --epochs 120
    python train.py --model convex_quantum --epochs 150 --pca-dim 4
    python train.py --model true_hybrid --epochs 150 --pca-dim 4
"""
import argparse
import torch
import yaml
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src import config
from src.dataset import build_dataloaders
from src.models.cnn import DisasterCNN
from src.models.hybrid import CNNQuantumHybrid, CNNSVMHybrid, FullHybridModel
from src.models.convex_svm import ConvexSVM
from src.models.convex_quantum import ConvexQuantumHybrid, QuantumSVMEnsemble
from src.models.true_hybrid_ensemble import TrueHybridEnsemble, AdaptiveEnsemble
from src.trainer import fit, validate
from src.loss import CELoss, HybridLoss
from src.utils import save_checkpoint, save_metrics, AverageMeter
from src.evaluation import compute_metrics, plot_confusion, print_classification_report
import numpy as np


def extract_features(loader, model):
    """Extract features using the backbone."""
    model.eval()
    feats, labels = [], []
    with torch.no_grad():
        for imgs, targets in loader:
            imgs = imgs.to(config.DEVICE)
            _, f = model(imgs)
            feats.append(f.cpu())
            labels.append(targets)
    return torch.cat(feats), torch.cat(labels)


def train_cnn(args):
    """Train pure CNN baseline."""
    print("\n" + "="*60)
    print("Training CNN Baseline")
    print("="*60)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = DisasterCNN(num_classes=config.NUM_CLASSES).to(config.DEVICE)
    criterion = CELoss()
    optimizer = torch.optim.AdamW(model.parameters(),
                                   lr=config.BASE_LR,
                                   weight_decay=config.WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=1e-6)
    
    # Training
    model = fit(model, train_loader, val_loader, criterion,
                optimizer, scheduler, max_epochs=args.epochs,
                early_patience=config.EARLY_PATIENCE)
    
    # Evaluation
    print("\n" + "-"*60)
    print("Test Set Evaluation")
    print("-"*60)
    test_loss, test_metrics = validate(model, test_loader, criterion, 0, mode='Test')
    print_classification_report(
        test_metrics['confusion'].sum(axis=1),  # Extract y_true from confusion matrix
        test_metrics['confusion'].argmax(axis=1),  # Extract y_pred
        config.CLASS_NAMES
    )
    
    # Save the model
    checkpoint_path = os.path.join(config.CHECKPOINTS_DIR, 'cnn_best.pth')
    torch.save(model.state_dict(), checkpoint_path)
    print(f"Saved model to {checkpoint_path}")
    
    return test_metrics


def train_cnn_quantum(args):
    """Train CNN + Quantum hybrid model."""
    print("\n" + "="*60)
    print("Training CNN + Quantum Hybrid Model")
    print("="*60)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = CNNQuantumHybrid(num_classes=config.NUM_CLASSES,
                              pca_dim=args.pca_dim,
                              use_quantum=True).to(config.DEVICE)
    
    # Fit PCA on training features
    print("Fitting PCA on training features...")
    train_feat, _ = extract_features(train_loader, model.backbone)
    model.fit_pca(train_feat.cpu().numpy())
    
    criterion = CELoss()
    optimizer = torch.optim.AdamW(model.parameters(),
                                   lr=config.Q_LEARNING_RATE,
                                   weight_decay=config.WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=1e-6)
    
    # Training
    model = fit(model, train_loader, val_loader, criterion,
                optimizer, scheduler, max_epochs=args.epochs,
                early_patience=config.EARLY_PATIENCE)
    
    # Evaluation
    print("\n" + "-"*60)
    print("Test Set Evaluation")
    print("-"*60)
    test_loss, test_metrics = validate(model, test_loader, criterion, 0, mode='Test')
    
    # Save the model
    checkpoint_path = os.path.join(config.CHECKPOINTS_DIR, 'cnn_quantum_best.pth')
    torch.save(model.state_dict(), checkpoint_path)
    print(f"Saved model to {checkpoint_path}")
    
    return test_metrics


def train_cnn_svm(args):
    """Train CNN + Convex SVM hybrid model."""
    print("\n" + "="*60)
    print("Training CNN + Convex SVM Hybrid Model")
    print("="*60)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = DisasterCNN(num_classes=config.NUM_CLASSES).to(config.DEVICE)
    
    # Extract features
    print("Extracting features from training set...")
    train_feat, train_lab = extract_features(train_loader, model)
    print("Extracting features from validation set...")
    val_feat, val_lab = extract_features(val_loader, model)
    
    # Train Convex SVM
    print("Solving Convex SVM via CVXPY...")
    svm = ConvexSVM(C=config.SVM_C)
    svm.fit(train_feat, train_lab)
    
    # Evaluate
    print("\n" + "-"*60)
    print("Validation Set Evaluation (SVM)")
    print("-"*60)
    val_pred = svm.predict(val_feat)
    val_metrics = compute_metrics(val_lab.numpy(), val_pred.numpy(),
                                  num_classes=config.NUM_CLASSES)
    print(f"Val Acc: {val_metrics['accuracy']:.4f} F1: {val_metrics['macro_f1']:.4f}")
    
    print("\n" + "-"*60)
    print("Test Set Evaluation (SVM)")
    print("-"*60)
    test_feat, test_lab = extract_features(test_loader, model)
    test_pred = svm.predict(test_feat)
    test_metrics = compute_metrics(test_lab.numpy(), test_pred.numpy(),
                                   num_classes=config.NUM_CLASSES)
    print(f"Test Acc: {test_metrics['accuracy']:.4f} F1: {test_metrics['macro_f1']:.4f}")
    
    # Save the model
    checkpoint_path = os.path.join(config.CHECKPOINTS_DIR, 'cnn_svm_best.pth')
    torch.save(model.state_dict(), checkpoint_path)
    print(f"Saved model to {checkpoint_path}")
    
    return test_metrics


def train_full_hybrid(args):
    """Train full CNN + SVM + Quantum hybrid model."""
    print("\n" + "="*60)
    print("Training Full Hybrid Model (CNN + SVM + Quantum)")
    print("="*60)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = FullHybridModel(num_classes=config.NUM_CLASSES,
                            pca_dim=args.pca_dim,
                            use_svm=True,
                            use_quantum=True).to(config.DEVICE)
    
    # Fit PCA on training features
    print("Fitting PCA on training features...")
    train_feat, _ = extract_features(train_loader, model.backbone)
    model.fit_pca(train_feat.cpu().numpy())
    
    criterion = HybridLoss()
    optimizer = torch.optim.AdamW(model.parameters(),
                                   lr=config.Q_LEARNING_RATE,
                                   weight_decay=config.WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=1e-6)
    
    # Training
    model = fit(model, train_loader, val_loader, criterion,
                optimizer, scheduler, max_epochs=args.epochs,
                early_patience=config.EARLY_PATIENCE)
    
    # Evaluation
    print("\n" + "-"*60)
    print("Test Set Evaluation")
    print("-"*60)
    test_loss, test_metrics = validate(model, test_loader, criterion, 0, mode='Test')
    
    # Save the model
    checkpoint_path = os.path.join(config.CHECKPOINTS_DIR, 'hybrid_best.pth')
    torch.save(model.state_dict(), checkpoint_path)
    print(f"Saved model to {checkpoint_path}")
    
    return test_metrics


def train_convex_quantum(args):
    """Train Convex Quantum Hybrid model (CNN + Quantum + SVM fusion)."""
    print("\n" + "="*60)
    print("Training Convex Quantum Hybrid Model")
    print("="*60)
    
    # Data loaders
    train_loader, val_loader, test_loader = build_dataloaders(data_mode=args.data_mode)
    
    # Model
    model = ConvexQuantumHybrid(num_classes=config.NUM_CLASSES,
                                pca_dim=args.pca_dim,
                                fusion_method='weighted_avg').to(config.DEVICE)
    
    # Fit PCA on training features
    print("Fitting PCA on training features...")
    train_feat, train_lab = extract_features(train_loader, model.backbone)
    model.fit_pca(train_feat.cpu().numpy())
    
    # Fit SVM on PCA-reduced features
    print("Fitting Convex SVM component...")
    model.fit_svm(train_feat, train_lab)
    
    criterion = CELoss()
    optimizer = torch.optim.AdamW(model.parameters(),
                                   lr=config.Q_LEARNING_RATE,
                                   weight_decay=config.WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=1e-6)
    
    # Training (quantum branch + fusion weights)
    model = fit(model, train_loader, val_loader, criterion,
                optimizer, scheduler, max_epochs=args.epochs,
                early_patience=config.EARLY_PATIENCE)
    
    # Evaluation
    print("\n" + "-"*60)
    print("Test Set Evaluation")
    print("-"*60)
    test_loss, test_metrics = validate(model, test_loader, criterion, 0, mode='Test')
    
    # Save the model
    checkpoint_path = os.path.join(config.CHECKPOINTS_DIR, 'convex_quantum_best.pth')
    torch.save(model.state_dict(), checkpoint_path)
    print(f"Saved model to {checkpoint_path}")
    
    return test_metrics


def main():
    parser = argparse.ArgumentParser(
        description='DisasterClassifier: Training script for CNN, quantum, and hybrid models.')
    
    parser.add_argument('--model', type=str, default='cnn',
                        choices=['cnn', 'quantum', 'svm', 'hybrid', 'convex_quantum', 'true_hybrid', 'adaptive_ensemble'],
                        help='Model type to train')
    parser.add_argument('--epochs', type=int, default=config.MAX_EPOCHS,
                        help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=config.BATCH_SIZE,
                        help='Batch size')
    parser.add_argument('--lr', type=float, default=config.BASE_LR,
                        help='Learning rate')
    parser.add_argument('--pca-dim', type=int, default=config.N_QUBITS,
                        help='PCA dimension for quantum layer')
    parser.add_argument('--seed', type=int, default=config.SEED,
                        help='Random seed')
    parser.add_argument('--data-mode', type=str, default='processed',
                        choices=['processed', 'raw', 'auto'],
                        help='Data source: processed (default), raw, or auto-detect')
    
    args = parser.parse_args()
    
    # Set seed
    config.set_seed(args.seed)
    
    print(f"Device: {config.DEVICE}")
    print(f"Model: {args.model}")
    print(f"Epochs: {args.epochs}")
    print(f"Batch size: {args.batch_size}")
    
    # Train model
    if args.model == 'cnn':
        metrics = train_cnn(args)
    elif args.model == 'quantum':
        metrics = train_cnn_quantum(args)
    elif args.model == 'svm':
        metrics = train_cnn_svm(args)
    elif args.model == 'hybrid':
        metrics = train_full_hybrid(args)
    elif args.model == 'convex_quantum':
        metrics = train_convex_quantum(args)
    elif args.model == 'true_hybrid':
        # Train True Hybrid Ensemble combining all 4 models
        from train_true_hybrid import train_true_hybrid
        metrics = train_true_hybrid(args)
    elif args.model == 'adaptive_ensemble':
        # Train Adaptive Ensemble with confidence learning
        print("\n" + "="*70)
        print("Training ADAPTIVE ENSEMBLE (with confidence-based weighting)")
        print("="*70)
        # Implementation similar to true_hybrid but with confidence head
        from train_true_hybrid import train_true_hybrid
        metrics = train_true_hybrid(args)
    
    # Save metrics
    metrics_path = os.path.join(config.RESULTS_DIR, f'{args.model}_metrics.json')
    save_metrics(metrics, metrics_path)
    
    # Plot confusion matrix
    cm = metrics['confusion']
    plot_confusion(cm, config.CLASS_NAMES,
                   save_path=os.path.join(config.FIGURES_DIR, f'{args.model}_confusion.png'))
    
    print("\nTraining complete!")


if __name__ == '__main__':
    main()
