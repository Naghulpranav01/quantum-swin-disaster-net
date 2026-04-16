"""
Training loop and utilities for model optimization.
"""
import torch
import time
import copy
from .utils import AverageMeter
from .evaluation import compute_metrics
from . import config

def train_one_epoch(model, loader, criterion, optimizer, scheduler, epoch, log_interval=50):
    """
    Train the model for one epoch.
    
    Args:
        model: torch.nn.Module - the model to train
        loader: DataLoader - training data loader
        criterion: loss function
        optimizer: torch.optim.Optimizer
        scheduler: learning rate scheduler
        epoch: int - current epoch number
        log_interval: int - frequency of logging
        
    Returns:
        loss_meter.avg: float - average training loss
        acc_meter.avg: float - average training accuracy
    """
    model.train()
    loss_meter = AverageMeter()
    acc_meter = AverageMeter()

    for batch_idx, (imgs, targets) in enumerate(loader):
        imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)

        optimizer.zero_grad()
        logits, _ = model(imgs)
        loss = criterion(logits, targets)
        loss.backward()
        optimizer.step()

        # Compute metrics
        preds = logits.argmax(dim=1)
        acc = (preds == targets).float().mean().item()
        loss_meter.update(loss.item(), imgs.size(0))
        acc_meter.update(acc, imgs.size(0))

        if (batch_idx + 1) % log_interval == 0:
            print(f"  Epoch {epoch:3d} [{batch_idx+1:3d}/{len(loader)}] "
                  f"Loss {loss_meter.avg:.4f} Acc {acc_meter.avg:.4f}")

    scheduler.step()
    return loss_meter.avg, acc_meter.avg

@torch.no_grad()
def validate(model, loader, criterion, epoch, mode='Val'):
    """
    Validate the model on a dataset.
    
    Args:
        model: torch.nn.Module
        loader: DataLoader
        criterion: loss function
        epoch: int - current epoch
        mode: str - 'Val' or 'Test'
        
    Returns:
        loss_meter.avg: float - average loss
        metrics: dict - computed metrics
    """
    model.eval()
    loss_meter = AverageMeter()
    all_preds, all_labels = [], []

    for imgs, targets in loader:
        imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)
        logits, _ = model(imgs)
        loss = criterion(logits, targets)
        loss_meter.update(loss.item(), imgs.size(0))

        preds = logits.argmax(dim=1)
        all_preds.append(preds.cpu())
        all_labels.append(targets.cpu())

    all_preds = torch.cat(all_preds)
    all_labels = torch.cat(all_labels)
    metrics = compute_metrics(all_labels.numpy(), all_preds.numpy(),
                              num_classes=config.NUM_CLASSES)
    
    print(f"  {mode:4s} Loss {loss_meter.avg:.4f} | "
          f"Acc {metrics['accuracy']:.4f} F1 {metrics['macro_f1']:.4f}")
    
    return loss_meter.avg, metrics

def fit(model, train_loader, val_loader, criterion, optimizer,
        scheduler, max_epochs=config.MAX_EPOCHS, early_patience=config.EARLY_PATIENCE):
    """
    Main training loop with early stopping.
    
    Args:
        model: torch.nn.Module
        train_loader, val_loader: DataLoaders
        criterion: loss function
        optimizer: torch.optim.Optimizer
        scheduler: learning rate scheduler
        max_epochs: int - maximum epochs
        early_patience: int - epochs without improvement before stopping
        
    Returns:
        model: torch.nn.Module - best model
    """
    best_state = None
    best_f1 = -1
    patience = 0

    for epoch in range(1, max_epochs + 1):
        t0 = time.time()
        
        # Training phase
        train_loss, train_acc = train_one_epoch(
            model, train_loader, criterion, optimizer, scheduler, epoch)

        # Validation phase
        val_loss, val_metrics = validate(
            model, val_loader, criterion, epoch, mode='Val')

        # Early stopping based on macro-F1
        if val_metrics['macro_f1'] > best_f1:
            best_f1 = val_metrics['macro_f1']
            best_state = copy.deepcopy(model.state_dict())
            patience = 0
        else:
            patience += 1

        elapsed = time.time() - t0
        print(f"Epoch {epoch:3d} ({elapsed:5.1f}s) | "
              f"Train: L={train_loss:.4f} A={train_acc:.4f} | "
              f"Val: L={val_loss:.4f} F1={val_metrics['macro_f1']:.4f}")

        if patience >= early_patience:
            print(f"Early stopping triggered at epoch {epoch}.")
            break

    # Load best model
    if best_state is not None:
        model.load_state_dict(best_state)
    
    return model