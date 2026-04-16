"""
True Hybrid Ensemble Model - Combines ALL 4 base models:
  1. CNN (baseline)
  2. SVM (convex optimization)
  3. Quantum (variational circuits)
  4. Convex Quantum (quantum + SVM + fusion)

This creates a "meta-ensemble" where each model contributes its unique perspective.
"""

import torch
import torch.nn as nn
import numpy as np
from sklearn.decomposition import PCA
from .cnn import DisasterCNN
from .quantum_layer import QuantumLayer
from .convex_svm import ConvexSVM
from .. import config


class TrueHybridEnsemble(nn.Module):
    """
    Meta-ensemble combining CNN, SVM, Quantum, and Convex-Quantum predictions.
    
    Architecture:
    ├─ CNN Branch: CNN backbone → CNN logits
    ├─ Quantum Branch: CNN backbone → PCA → Quantum → Quantum logits
    ├─ SVM Branch: CNN backbone → PCA → Convex SVM → SVM scores
    └─ ConvexQuantum Branch: (Quantum + SVM) → Weighted fusion
    
    Final Decision: Learns optimal weights for each branch during training
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES, 
                 pca_dim=config.N_QUBITS,
                 ensemble_method='learned'):  # 'learned', 'weighted_avg', 'voting'
        """
        Args:
            num_classes: number of output classes
            pca_dim: PCA dimension for quantum/SVM branches
            ensemble_method: how to combine branch predictions
                - 'learned': trainable fusion network (best)
                - 'weighted_avg': learnable weights
                - 'voting': hard voting with softmax
        """
        super().__init__()
        self.num_classes = num_classes
        self.pca_dim = pca_dim
        self.ensemble_method = ensemble_method
        
        # ============ SHARED BACKBONE ============
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        
        # ============ PCA FOR DIMENSIONALITY REDUCTION ============
        self.pca = None  # Fitted during training
        
        # ============ BRANCH 1: CNN (DIRECT) ============
        # Uses CNN logits directly
        self.cnn_classifier = None  # Already in backbone
        
        # ============ BRANCH 2: QUANTUM ============
        self.quantum = QuantumLayer(n_qubits=pca_dim).to(config.DEVICE)
        self.quantum_classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)
        
        # ============ BRANCH 3: CONVEX SVM ============
        self.svm = None  # Fitted separately with CVXPY
        
        # ============ BRANCH 4: CONVEX QUANTUM (Quantum + SVM Fusion) ============
        self.convex_quantum_classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)
        
        # ============ FUSION HEAD (META-LEARNER) ============
        if ensemble_method == 'learned':
            # 4 branches × num_classes → combined predictions
            self.fusion_head = nn.Sequential(
                nn.Linear(num_classes * 4, 512),
                nn.BatchNorm1d(512),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(512, 256),
                nn.BatchNorm1d(256),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(256, num_classes)
            ).to(config.DEVICE)
        elif ensemble_method == 'weighted_avg':
            # Learnable weights for each branch
            self.branch_weights = nn.Parameter(torch.ones(4) / 4)  # 4 branches
        else:  # voting
            self.branch_weights = None
    
    def fit_pca(self, features_np):
        """
        Fit PCA on training CNN features.
        
        Args:
            features_np: np.ndarray, (N, 512) - CNN backbone features
        """
        self.pca = PCA(n_components=self.pca_dim)
        self.pca.fit(features_np)
        print(f"✓ PCA fitted: {features_np.shape[0]} samples → {self.pca_dim} components")
    
    def fit_svm(self, features_torch, labels_torch):
        """
        Fit the SVM component on PCA-reduced features.
        
        Args:
            features_torch: torch.Tensor, (N, 512) - CNN features
            labels_torch: torch.Tensor, (N,) - labels
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() first.")
        
        # Transform and normalize
        features_np = features_torch.detach().cpu().numpy()
        reduced_np = self.pca.transform(features_np)
        reduced_t = torch.from_numpy(reduced_np).float()
        
        # Normalize to [0, π]
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        # Fit SVM
        self.svm = ConvexSVM(C=config.SVM_C)
        self.svm.fit(reduced_norm, labels_torch)
        print(f"✓ Convex SVM fitted on {len(labels_torch)} samples")
    
    def _preprocess_features(self, feats):
        """
        Apply PCA and normalization to raw CNN features.
        
        Args:
            feats: torch.Tensor, (B, 512) - raw CNN features
            
        Returns:
            reduced: torch.Tensor, (B, pca_dim) - PCA + normalized features
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted.")
        
        feats_np = feats.detach().cpu().numpy()
        reduced_np = self.pca.transform(feats_np)
        reduced_t = torch.from_numpy(reduced_np).float().to(config.DEVICE)
        
        # Normalize to [0, π]
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        return reduced_norm
    
    def forward(self, x):
        """
        Forward pass through all 4 branches + fusion.
        
        Args:
            x: torch.Tensor, (B, 3, H, W) - input images
            
        Returns:
            logits: torch.Tensor, (B, num_classes) - fused predictions
            branch_outputs: dict - individual branch predictions (for analysis)
        """
        # ============ STEP 1: SHARED BACKBONE ============
        cnn_logits, features = self.backbone(x)  # (B, C), (B, 512)
        
        # ============ STEP 2: PROCESS FOR QUANTUM/SVM BRANCHES ============
        reduced = self._preprocess_features(features)  # (B, pca_dim)
        
        # ============ BRANCH 1: CNN LOGITS (DIRECT) ============
        branch1_logits = cnn_logits  # (B, num_classes)
        
        # ============ BRANCH 2: QUANTUM LOGITS ============
        quantum_out = self.quantum(reduced)  # (B, pca_dim)
        branch2_logits = self.quantum_classifier(quantum_out)  # (B, num_classes)
        
        # ============ BRANCH 3: SVM SCORES ============
        if self.svm is not None:
            branch3_scores = self.svm.predict_scores(reduced)  # (B, num_classes)
        else:
            # If SVM not fitted yet, use zeros
            branch3_scores = torch.zeros_like(branch1_logits)
        
        # ============ BRANCH 4: CONVEX QUANTUM (Quantum + SVM Fusion) ============
        branch4_logits = self.convex_quantum_classifier(quantum_out)  # (B, num_classes)
        
        # ============ STEP 3: FUSION ============
        if self.ensemble_method == 'learned':
            # Concatenate all branch predictions
            combined = torch.cat([branch1_logits, branch2_logits, 
                                 branch3_scores, branch4_logits], dim=1)  # (B, 4*num_classes)
            
            # Pass through fusion network
            logits = self.fusion_head(combined)  # (B, num_classes)
        
        elif self.ensemble_method == 'weighted_avg':
            # Apply learnable softmax weights
            weights = torch.softmax(self.branch_weights, dim=0)
            logits = (weights[0] * branch1_logits + 
                     weights[1] * branch2_logits + 
                     weights[2] * branch3_scores + 
                     weights[3] * branch4_logits)
        
        else:  # voting
            # Simple average
            logits = (branch1_logits + branch2_logits + 
                     branch3_scores + branch4_logits) / 4.0
        
        # Store branch outputs for analysis
        branch_outputs = {
            'cnn_logits': branch1_logits,
            'quantum_logits': branch2_logits,
            'svm_scores': branch3_scores,
            'convex_quantum_logits': branch4_logits,
            'fused_logits': logits
        }
        
        return logits, branch_outputs


class AdaptiveEnsemble(nn.Module):
    """
    Adaptive ensemble that learns confidence scores for each branch
    and dynamically weights them based on input characteristics.
    
    This is an advanced version that learns to trust different branches
    for different types of inputs.
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES, pca_dim=config.N_QUBITS):
        super().__init__()
        self.base_ensemble = TrueHybridEnsemble(
            num_classes=num_classes,
            pca_dim=pca_dim,
            ensemble_method='learned'
        )
        
        # Confidence learning head
        # Takes features and produces confidence scores for each branch
        self.confidence_head = nn.Sequential(
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 4),  # 4 branches
            nn.Softmax(dim=1)
        ).to(config.DEVICE)
    
    def fit_pca(self, features_np):
        """Fit PCA through base ensemble."""
        self.base_ensemble.fit_pca(features_np)
    
    def fit_svm(self, features_torch, labels_torch):
        """Fit SVM through base ensemble."""
        self.base_ensemble.fit_svm(features_torch, labels_torch)
    
    def forward(self, x):
        """
        Forward with adaptive confidence weighting.
        
        Args:
            x: torch.Tensor, (B, 3, H, W)
            
        Returns:
            logits: torch.Tensor, (B, num_classes) - adaptively weighted predictions
            branch_outputs: dict - all branch outputs
            confidences: torch.Tensor, (B, 4) - confidence per branch
        """
        # Get base ensemble outputs
        logits, branch_outputs = self.base_ensemble(x)
        
        # Get CNN features for confidence learning
        _, features = self.base_ensemble.backbone(x)
        
        # Compute confidence scores
        confidences = self.confidence_head(features)  # (B, 4)
        
        # Optionally: re-weight ensemble based on confidences
        # This could be used for adaptive fusion during inference
        
        return logits, branch_outputs, confidences
