"""
End-to-end training & evaluation script for the Integrated Hybrid Pipeline
(Major Project Architecture: CNN + PCA/SVM/VQC + XGBoost + Swin Transformer + Two-Level Ensemble).
"""

import json
import os
import torch
import torch.nn as nn
import numpy as np

from src import config
from src.dataset import build_dataloaders
from src.models.integrated_hybrid import IntegratedHybridPipeline
from src.analysis import evaluate_predictions


def train_backbone(model: nn.Module, train_loader, val_loader, epochs: int = 5, lr: float = 3e-4, name: str = "Model"):
    """Fine-tune a PyTorch backbone (CNN or Transformer) with CrossEntropyLoss."""
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=config.WEIGHT_DECAY)
    criterion = nn.CrossEntropyLoss()

    best_acc = 0.0
    best_state = None

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for imgs, targets in train_loader:
            imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)
            optimizer.zero_grad()
            logits, _ = model(imgs)
            loss = criterion(logits, targets)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # Validation
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, targets in val_loader:
                imgs, targets = imgs.to(config.DEVICE), targets.to(config.DEVICE)
                logits, _ = model(imgs)
                preds = logits.argmax(dim=1)
                correct += (preds == targets).sum().item()
                total += targets.size(0)
        val_acc = correct / max(total, 1)
        print(f"[{name}] Epoch {epoch+1}/{epochs} | Loss: {total_loss/max(len(train_loader),1):.4f} | Val Acc: {val_acc:.4f}")
        if val_acc >= best_acc:
            best_acc = val_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict({k: v.to(config.DEVICE) for k, v in best_state.items()})
    return model


def main():
    print(f"Using device: {config.DEVICE}")
    train_loader, val_loader, test_loader = build_dataloaders()

    pipeline = IntegratedHybridPipeline(
        num_classes=config.NUM_CLASSES,
        pca_dim=config.N_QUBITS,
        transformer_backbone='swin',
        device=config.DEVICE,
    )

    # 1. Train CNN & Transformer backbones
    print("\n--- Step 1: Fine-tuning CNN Backbone ---")
    train_backbone(pipeline.cnn, train_loader, val_loader, epochs=5, lr=config.BASE_LR, name="CNN")

    print("\n--- Step 2: Fine-tuning Swin Transformer Backbone ---")
    train_backbone(pipeline.transformer, train_loader, val_loader, epochs=5, lr=1e-4, name="Swin-Transformer")

    # 2. Extract features
    print("\n--- Step 3: Extracting CNN & Transformer Features ---")
    train_data = pipeline.extract_all_features(train_loader)
    val_data = pipeline.extract_all_features(val_loader)
    test_data = pipeline.extract_all_features(test_loader)

    # 3. Fit Level-1 (PCA+SVM+VQC, CNN-XGBoost, Transformer-XGBoost) & Level-2 Meta-Learner
    print("\n--- Step 4: Fitting Level-1 Classifiers & Level-2 Two-Level Ensemble ---")
    pipeline.fit_level1_and_level2(train_data, val_data)

    # 4. Evaluate on Test Set
    print("\n--- Step 5: Evaluating on Test Set ---")
    y_true = test_data['labels']
    final_probs = pipeline.predict_proba(test_data)
    final_preds = np.argmax(final_probs, axis=1)
    ensemble_metrics = evaluate_predictions(y_true, final_preds, final_probs)

    cnn_preds = np.argmax(test_data['cnn_logits'], axis=1)
    cnn_metrics = evaluate_predictions(y_true, cnn_preds)

    trans_preds = np.argmax(test_data['trans_logits'], axis=1)
    trans_metrics = evaluate_predictions(y_true, trans_preds)

    results = {
        'cnn_baseline': cnn_metrics,
        'swin_transformer': trans_metrics,
        'two_level_integrated_hybrid': ensemble_metrics,
    }
    print("\n=== Test Results ===")
    print(json.dumps(results, indent=2))

    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    out_path = os.path.join(config.RESULTS_DIR, 'integrated_hybrid_results.json')
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved results to {out_path}")


if __name__ == '__main__':
    main()
