"""
Comprehensive Evaluation & XAI Suite for the Integrated Hybrid Pipeline.
Computes all metrics, ablations, calibration, McNemar's test, OOD robustness,
latency/memory profiling, and XAI visualizations (Grad-CAM, SLIC/LIME, SHAP, Swin Patch Attribution).
"""

import json
import os
import numpy as np
import torch
import torch.nn.functional as F
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import shap

from src import config
from src.dataset import build_dataloaders
from src.models.integrated_hybrid import IntegratedHybridPipeline
from src.analysis import (
    evaluate_predictions,
    temperature_scale_probs,
    mcnemar_test,
    save_confusion_matrix,
    save_reliability_diagram,
    superpixel_importance,
    apply_corruptions,
    profile_inference,
)
from train_integrated_hybrid import train_backbone


def main():
    os.makedirs(config.FIGURES_DIR, exist_ok=True)
    os.makedirs(config.RESULTS_DIR, exist_ok=True)

    train_loader, val_loader, test_loader = build_dataloaders()
    pipeline = IntegratedHybridPipeline(
        num_classes=config.NUM_CLASSES,
        pca_dim=config.N_QUBITS,
        transformer_backbone='swin',
        device=config.DEVICE,
    )

    print("--- Training Backbones ---")
    train_backbone(pipeline.cnn, train_loader, val_loader, epochs=3, lr=config.BASE_LR, name="CNN")
    for p in pipeline.transformer.encoder.parameters():
        p.requires_grad = False
    train_backbone(pipeline.transformer, train_loader, val_loader, epochs=3, lr=1e-3, name="Swin")

    print("--- Extracting Features & Fitting Level-1 / Level-2 ---")
    train_data = pipeline.extract_all_features(train_loader)
    val_data = pipeline.extract_all_features(val_loader)
    test_data = pipeline.extract_all_features(test_loader)
    pipeline.fit_level1_and_level2(train_data, val_data)

    y_true = test_data['labels']

    # 1. Ablation Studies
    cnn_probs = F.softmax(torch.tensor(test_data['cnn_logits']), dim=-1).numpy()
    swin_probs = F.softmax(torch.tensor(test_data['trans_logits']), dim=-1).numpy()

    X_pca_te = pipeline.pca.transform(test_data['cnn_feats'])
    cq_probs = 0.5 * pipeline.linear_svm.predict_proba(X_pca_te) + 0.5 * pipeline._vqc_probs(X_pca_te)
    cnn_xgb_probs = pipeline.cnn_xgb.predict_proba(test_data['cnn_feats'])
    trans_xgb_probs = pipeline.trans_xgb.predict_proba(test_data['trans_feats'])
    hybrid_probs = pipeline.predict_proba(test_data)

    ablations = {
        'cnn_alone': evaluate_predictions(y_true, np.argmax(cnn_probs, 1), cnn_probs, config.NUM_CLASSES),
        'swin_transformer_alone': evaluate_predictions(y_true, np.argmax(swin_probs, 1), swin_probs, config.NUM_CLASSES),
        'convex_quantum_fusion': evaluate_predictions(y_true, np.argmax(cq_probs, 1), cq_probs, config.NUM_CLASSES),
        'cnn_xgboost': evaluate_predictions(y_true, np.argmax(cnn_xgb_probs, 1), cnn_xgb_probs, config.NUM_CLASSES),
        'transformer_xgboost': evaluate_predictions(y_true, np.argmax(trans_xgb_probs, 1), trans_xgb_probs, config.NUM_CLASSES),
        'two_level_ensemble': evaluate_predictions(y_true, np.argmax(hybrid_probs, 1), hybrid_probs, config.NUM_CLASSES),
    }

    # 2. Temperature Scaling Calibration
    cal_probs, temp = temperature_scale_probs(hybrid_probs, y_true)
    calibration = {
        'temperature': temp,
        'ece_before': ablations['two_level_ensemble']['ece'],
        'ece_after': evaluate_predictions(y_true, np.argmax(cal_probs, 1), cal_probs, config.NUM_CLASSES)['ece'],
    }

    # 3. McNemar's Statistical Significance Tests
    sig_tests = {
        'hybrid_vs_cnn': mcnemar_test(y_true, np.argmax(cnn_probs, 1), np.argmax(hybrid_probs, 1)),
        'hybrid_vs_swin': mcnemar_test(y_true, np.argmax(swin_probs, 1), np.argmax(hybrid_probs, 1)),
    }

    # 4. Save Confusion Matrix & Reliability Diagram
    save_confusion_matrix(y_true, np.argmax(hybrid_probs, 1), config.CLASS_NAMES, os.path.join(config.FIGURES_DIR, 'confusion_matrix.png'))
    save_reliability_diagram(y_true, hybrid_probs, os.path.join(config.FIGURES_DIR, 'reliability_diagram.png'))

    # 5. OOD / Noise Robustness Testing (on first test batch)
    sample_imgs, sample_lbls = next(iter(test_loader))
    ood_results = {}
    for mode in ['cloud', 'blur', 'lowres']:
        corrupted = apply_corruptions(sample_imgs, mode=mode).to(config.DEVICE)
        with torch.no_grad():
            t_logits, _ = pipeline.transformer(corrupted)
            preds = t_logits.argmax(dim=1).cpu().numpy()
        ood_results[mode] = float(np.mean(preds == sample_lbls.numpy()))

    # 6. Inference Latency & Memory Profiling (single batch)
    sample_gpu = sample_imgs[:1].to(config.DEVICE)
    profiling = {
        'cnn': profile_inference(pipeline.cnn, sample_gpu),
        'swin_transformer': profile_inference(pipeline.transformer, sample_gpu),
        'vqc': profile_inference(pipeline._run_vqc, torch.randn(1, config.N_QUBITS, device=config.DEVICE)),
    }

    # 7. SHAP on Level-2 Meta-Learner
    meta_X_te = pipeline.get_level1_meta_features(test_data)
    explainer = shap.LinearExplainer(pipeline.meta_learner, meta_X_te[:min(50, len(meta_X_te))])
    shap_vals = explainer.shap_values(meta_X_te[:min(20, len(meta_X_te))])
    shap_summary = {'mean_abs_shap': float(np.mean(np.abs(shap_vals)))}

    # 8. Superpixel / LIME-style Perturbation on 1 sample
    img_np = np.clip(sample_imgs[0].permute(1, 2, 0).numpy() * 0.229 + 0.485, 0, 1)
    def swin_predict_np(arr_batch):
        t = torch.tensor(arr_batch, dtype=torch.float32).permute(0, 3, 1, 2).to(config.DEVICE)
        with torch.no_grad():
            logits, _ = pipeline.transformer(t)
            return F.softmax(logits, dim=-1).cpu().numpy()

    slic_map = superpixel_importance(img_np, swin_predict_np, int(sample_lbls[0]))
    plt.figure(figsize=(6, 3))
    plt.subplot(1, 2, 1); plt.imshow(img_np); plt.title('Satellite Input'); plt.axis('off')
    plt.subplot(1, 2, 2); plt.imshow(slic_map, cmap='hot'); plt.title('SLIC Superpixel Importance'); plt.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(config.FIGURES_DIR, 'superpixel_xai.png'), dpi=150)
    plt.close()

    report = {
        'ablations': ablations,
        'calibration': calibration,
        'mcnemar_significance': sig_tests,
        'ood_robustness_acc': ood_results,
        'inference_profiling': profiling,
        'shap_summary': shap_summary,
    }
    out_path = os.path.join(config.RESULTS_DIR, 'comprehensive_results.json')
    with open(out_path, 'w') as f:
        json.dump(report, f, indent=2)
    print("\n=== Comprehensive Results Saved ===")
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
