"""
Integrated Hybrid Pipeline following the Major Project Architecture:
  1. CNN Feature Extraction -> CNN Feature Vector
     ├─ PCA Dimensionality Reduction -> Linear SVM + Variational Quantum Circuit (VQC) -> Convex-Quantum Fusion
     └─ XGBoost Classifier
  2. Transformer Features (Proposed Extension: Swin / ViT / DeiT)
     └─ Evaluate with Selected Classifiers (Linear/MLP + XGBoost)
  3. Two-Level Ensemble (Level-2 Meta-Learner) -> Final Disaster Class Prediction
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier

from .cnn import DisasterCNN
from .quantum_layer import QuantumLayer
from .transformer import DisasterTransformer
from .. import config


class IntegratedHybridPipeline:
    """
    End-to-end Two-Level Ensemble combining:
      - Level 1A: Convex-Quantum Fusion (PCA -> Linear SVM + VQC)
      - Level 1B: CNN-XGBoost Classifier
      - Level 1C: Transformer Classifier (Swin/ViT/DeiT head + Transformer XGBoost)
      - Level 2 : Meta-Learner (LogisticRegression stacking on Level-1 probabilities)
    """

    def __init__(
        self,
        num_classes: int = config.NUM_CLASSES,
        pca_dim: int = config.N_QUBITS,
        transformer_backbone: str = 'swin',
        device: torch.device = config.DEVICE,
    ):
        self.num_classes = num_classes
        self.pca_dim = pca_dim
        self.device = device
        self.transformer_backbone = transformer_backbone

        # Feature Extractors
        self.cnn = DisasterCNN(num_classes=num_classes).to(device)
        self.transformer = DisasterTransformer(
            backbone_name=transformer_backbone,
            num_classes=num_classes,
            pretrained=True,
        ).to(device)

        # Quantum Circuit (VQC)
        self.vqc = QuantumLayer(n_qubits=pca_dim).to(device)
        self.vqc_head = nn.Linear(pca_dim, num_classes).to(device)

        # Classical Level-1 Models (fitted on extracted features)
        self.pca = PCA(n_components=pca_dim)
        self.linear_svm = CalibratedClassifierCV(LinearSVC(C=config.SVM_C, max_iter=5000, random_state=config.SEED))
        self.cnn_xgb = XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            eval_metric='mlogloss',
            random_state=config.SEED,
            n_jobs=-1,
        )
        self.trans_xgb = XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            eval_metric='mlogloss',
            random_state=config.SEED,
            n_jobs=-1,
        )

        # Level-2 Meta-Learner
        self.meta_learner = LogisticRegression(max_iter=1000, random_state=config.SEED)
        self.temperature = 1.0  # For confidence calibration

    @torch.no_grad()
    def extract_all_features(self, loader):
        """Extract CNN features, CNN logits, Transformer features, Transformer logits, and labels."""
        self.cnn.eval()
        self.transformer.eval()
        cnn_feats_list, cnn_logits_list = [], []
        trans_feats_list, trans_logits_list = [], []
        labels_list = []

        for imgs, targets in loader:
            imgs = imgs.to(self.device)
            c_logits, c_feats = self.cnn(imgs)
            t_logits, t_feats = self.transformer(imgs)

            cnn_feats_list.append(c_feats.cpu().numpy())
            cnn_logits_list.append(c_logits.cpu().numpy())
            trans_feats_list.append(t_feats.cpu().numpy())
            trans_logits_list.append(t_logits.cpu().numpy())
            labels_list.append(targets.numpy())

        return {
            'cnn_feats': np.concatenate(cnn_feats_list, axis=0),
            'cnn_logits': np.concatenate(cnn_logits_list, axis=0),
            'trans_feats': np.concatenate(trans_feats_list, axis=0),
            'trans_logits': np.concatenate(trans_logits_list, axis=0),
            'labels': np.concatenate(labels_list, axis=0),
        }

    def _run_vqc(self, x_t: torch.Tensor) -> torch.Tensor:
        """Run VQC safely across a batch."""
        return torch.stack([self.vqc(s) for s in x_t])

    def _vqc_probs(self, pca_feats: np.ndarray) -> np.ndarray:
        """Run Variational Quantum Circuit + linear head on PCA features."""
        self.vqc.eval()
        self.vqc_head.eval()
        with torch.no_grad():
            x_t = torch.tensor(pca_feats, dtype=torch.float32, device=self.device)
            q_out = self._run_vqc(x_t)
            q_logits = self.vqc_head(q_out)
            return F.softmax(q_logits, dim=-1).cpu().numpy()

    def train_vqc(self, pca_feats: np.ndarray, labels: np.ndarray, epochs: int = 15, lr: float = 1e-2):
        """Train the VQC + linear head on PCA-reduced CNN features."""
        self.vqc.train()
        self.vqc_head.train()
        optimizer = torch.optim.AdamW(
            list(self.vqc.parameters()) + list(self.vqc_head.parameters()), lr=lr
        )
        criterion = nn.CrossEntropyLoss()
        x_t = torch.tensor(pca_feats, dtype=torch.float32, device=self.device)
        y_t = torch.tensor(labels, dtype=torch.long, device=self.device)

        batch_size = min(16, len(x_t))
        for _ in range(epochs):
            perm = torch.randperm(len(x_t), device=self.device)
            for i in range(0, len(x_t), batch_size):
                idx = perm[i:i + batch_size]
                optimizer.zero_grad()
                logits = self.vqc_head(self._run_vqc(x_t[idx]))
                loss = criterion(logits, y_t[idx])
                loss.backward()
                optimizer.step()

    def fit_level1_and_level2(self, train_data: dict, val_data: dict):
        """
        Fit PCA, Linear SVM, VQC, CNN-XGBoost, Transformer-XGBoost (Level 1),
        and Level-2 Meta-Learner on validation predictions.
        """
        X_cnn_tr, y_tr = train_data['cnn_feats'], train_data['labels']
        X_trans_tr = train_data['trans_feats']

        # 1. PCA + Linear SVM + VQC -> Convex-Quantum Fusion
        X_pca_tr = self.pca.fit_transform(X_cnn_tr)
        self.linear_svm.fit(X_pca_tr, y_tr)
        self.train_vqc(X_pca_tr, y_tr, epochs=25)

        # 2. XGBoost on CNN features & Transformer features
        self.cnn_xgb.fit(X_cnn_tr, y_tr)
        self.trans_xgb.fit(X_trans_tr, y_tr)

        # 3. Build Level-1 probability matrix on validation set for Level-2 Meta-Learner
        val_meta_X = self.get_level1_meta_features(val_data)
        self.meta_learner.fit(val_meta_X, val_data['labels'])

    def get_level1_meta_features(self, data: dict) -> np.ndarray:
        """Compute Level-1 probabilities from all branches."""
        X_pca = self.pca.transform(data['cnn_feats'])
        svm_probs = self.linear_svm.predict_proba(X_pca)
        vqc_probs = self._vqc_probs(X_pca)
        convex_quantum_probs = 0.5 * svm_probs + 0.5 * vqc_probs

        cnn_xgb_probs = self.cnn_xgb.predict_proba(data['cnn_feats'])
        trans_xgb_probs = self.trans_xgb.predict_proba(data['trans_feats'])

        # Softmax of fine-tuned Transformer head
        t_logits = torch.tensor(data['trans_logits'], dtype=torch.float32)
        trans_head_probs = F.softmax(t_logits, dim=-1).numpy()

        return np.hstack([convex_quantum_probs, cnn_xgb_probs, trans_xgb_probs, trans_head_probs])

    def predict_proba(self, data: dict) -> np.ndarray:
        """Final Two-Level Ensemble probability prediction."""
        meta_X = self.get_level1_meta_features(data)
        return self.meta_learner.predict_proba(meta_X)

    def predict(self, data: dict) -> np.ndarray:
        """Final Disaster Class Prediction."""
        return np.argmax(self.predict_proba(data), axis=1)
